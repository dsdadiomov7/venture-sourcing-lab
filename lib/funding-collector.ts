import { env } from "cloudflare:workers";
import { companies } from "./company-search";
import { canonicalUrl, filingItems, newsItems, parseAnnouncement, parseFiling } from "./funding-parser";
import { fundingDb, hasSignal, knownSignals, saveSignal, saveSignals } from "./funding-store";

export const NEWS_FEED = "https://www.prnewswire.com/rss/news-releases-list.rss";
export const SEC_FEED = "https://www.sec.gov/cgi-bin/browse-edgar?action=getcurrent&type=D&count=100&output=atom";
const pause = (ms: number) => new Promise(resolve => setTimeout(resolve, ms));

async function download(url: string, sec = false, redirects = 0): Promise<string> {
  const host = new URL(url).hostname;
  if (!(sec ? ["www.sec.gov"] : ["www.prnewswire.com", "www.globenewswire.com"]).includes(host)) throw new Error("Source host is not allowed");
  const parsed = new URL(url);
  if (parsed.protocol !== "https:" || parsed.hostname !== host || parsed.username || parsed.password) throw new Error("Source host is not allowed");
  const response = await fetch(url, { redirect: "manual", headers: { "User-Agent": sec ? env.SEC_USER_AGENT ?? "VentureSourcingLab/1.0 https://github.com/dsdadiomov7/venture-sourcing-lab" : "VentureSourcingLab/1.0", Accept: "application/xml,text/xml,text/html" }, signal: AbortSignal.timeout(20000) });
  if ([301, 302, 303, 307, 308].includes(response.status)) {
    const location = response.headers.get("location");
    if (!location || redirects >= 3) throw new Error("Source redirect limit reached");
    const next = new URL(location, url);
    if (next.protocol !== "https:" || next.hostname !== host || next.username || next.password) throw new Error("Source redirected outside its allowed origin");
    await response.body?.cancel();
    return download(next.href, sec, redirects + 1);
  }
  if (!response.ok) throw new Error(`Source returned HTTP ${response.status}`);
  if (Number(response.headers.get("content-length") ?? 0) > 2_000_000) throw new Error("Source exceeded size limit");
  const reader = response.body?.getReader(); if (!reader) throw new Error("Empty source response");
  const chunks: Uint8Array[] = []; let size = 0;
  while (true) { const part = await reader.read(); if (part.done) break; size += part.value.length; if (size > 2_000_000) { await reader.cancel(); throw new Error("Source exceeded size limit"); } chunks.push(part.value); }
  const bytes = new Uint8Array(size); let offset = 0; for (const chunk of chunks) { bytes.set(chunk, offset); offset += chunk.length; }
  return new TextDecoder().decode(bytes);
}

async function collectNews(at: string, source = "prnewswire") {
  const url = source === "globenewswire" ? "https://www.globenewswire.com/RssFeed/subjectcode/17-Financing%20Agreements/feedTitle/GlobeNewswire%20-%20Financing%20Agreements" : NEWS_FEED;
  const body = await download(url);
  const items = newsItems(body, new URL(url).hostname); let saved = 0;
  for (const item of items) {
    if (item.date > at.slice(0, 10)) continue;
    const record = parseAnnouncement(item, source); if (!record) continue;
    const result = await saveSignal(source, record, at); saved += result.meta.changes;
  }
  return { seen: items.length, saved, warning: null as string | null };
}
async function collectSec(at: string) {
  const entries = filingItems(await download(SEC_FEED, true)); let saved = 0; let attempted = 0;
  const warnings: string[] = [];
  const known = await knownSignals(entries.map(item => `sec:${item.accession}`));
  const pending: Array<NonNullable<ReturnType<typeof parseFiling>>> = [];
  const excluded: Array<NonNullable<ReturnType<typeof parseFiling>>> = [];
  async function flush() { saved += await saveSignals("sec", pending, at); pending.length = 0; await saveSignals("sec-excluded", excluded, at); excluded.length = 0; }
  // Bounded window, explicit coverage. Fail closed on rate limits; no retry or alternate-host bypass.
  for (const item of entries) {
    if (item.date > at.slice(0, 10) || known.has(`sec:${item.accession}`)) continue;
    if (attempted >= 100) break;
    attempted++;
    try {
      await pause(550);
      const index = await download(item.url, true);
      const links = [...index.matchAll(/href=["']([^"']+\.xml)["']/gi)].map(m => new URL(m[1], item.url));
      const document = links.find(u => u.hostname === "www.sec.gov" && u.pathname.startsWith(new URL(item.url).pathname.slice(0, new URL(item.url).pathname.lastIndexOf("/") + 1)) && !u.pathname.includes("/xsl"));
      if (!document) throw new Error("Form D XML document not found");
      await pause(550);
      const record = parseFiling(await download(canonicalUrl(document.href, "www.sec.gov"), true), item);
      if (record) pending.push(record);
      else {
        // Remember exclusions so funds/debt-only filings do not consume every refresh window.
        excluded.push({ id: `sec:${item.accession}`, company: item.company, companyKey: `excluded:${item.accession}`, date: item.date, stage: "Unspecified", sector: "Excluded", summary: "Excluded pooled fund or debt-only offering", amount_millions: null, currency: null, amount_basis: "undisclosed", source_url: item.url, kind: "sec_filing", amendment: true });
      }
      known.add(`sec:${item.accession}`);
      if (pending.length + excluded.length >= 10) await flush();
    } catch (error) {
      const message = error instanceof Error ? error.message : "Source processing failed";
      warnings.push(`${item.accession}: ${message}`);
      if (/HTTP (403|429)|timeout|aborted/i.test(message)) break;
    }
  }
  await flush();
  const remaining = entries.filter(item => !known.has(`sec:${item.accession}`)).length;
  if (remaining) warnings.push(`${remaining} recent filings remain unprocessed in the bounded 100-filing source window.`);
  return { seen: entries.length, saved, warning: warnings.length ? warnings.slice(0, 4).join(" ") : null };
}

export async function refreshFunding() {
  const db = fundingDb(); const at = new Date().toISOString(); const until = new Date(Date.now() + 10 * 60_000).toISOString();
  const lease = await db.prepare(`INSERT INTO funding_sources (id,lease_until) VALUES ('refresh-lock',?)
    ON CONFLICT(id) DO UPDATE SET lease_until=excluded.lease_until WHERE funding_sources.lease_until IS NULL OR funding_sources.lease_until < ? RETURNING id`).bind(until, at).first();
  if (!lease) return { busy: true, sources: [] };
  const results: Array<{ source: string; seen: number; saved: number; warning: string | null }> = [];
  try {
    // Explicit runtime bootstrap, separate from schema migrations. Never mix pilot with current coverage.
    if (!await hasSignal(companies[0].id)) await saveSignals("pilot", companies.map(company => ({ ...company, kind: "pilot", companyKey: `pilot:${company.company}` })), at);
    for (const [source, collect] of [["prnewswire", collectNews], ["globenewswire", (at: string) => collectNews(at, "globenewswire")], ["sec", collectSec]] as const) {
      const previous = await db.prepare("SELECT last_attempt,last_error FROM funding_sources WHERE id=?").bind(source).first<{ last_attempt: string | null; last_error: string | null }>();
      if (previous?.last_error && /HTTP (403|429)/.test(previous.last_error) && previous.last_attempt && Date.now() - Date.parse(previous.last_attempt) < 20 * 60 * 60_000) {
        results.push({ source, seen: 0, saved: 0, warning: previous.last_error + ". Collection paused until the next daily window." });
        continue;
      }
      await db.prepare("INSERT INTO funding_sources (id,last_attempt) VALUES (?,?) ON CONFLICT(id) DO UPDATE SET last_attempt=excluded.last_attempt").bind(source, at).run();
      try {
        const result = await collect(at);
        await db.prepare(`UPDATE funding_sources SET last_success=CASE WHEN ? IS NULL THEN ? ELSE last_success END,last_error=?,seen_count=?,saved_count=? WHERE id=?`).bind(result.warning, at, result.warning, result.seen, result.saved, source).run();
        results.push({ source, ...result });
      } catch (error) {
        const warning = error instanceof Error ? error.message.slice(0, 600) : "Source collection failed";
        await db.prepare("UPDATE funding_sources SET last_error=?,saved_count=0 WHERE id=?").bind(warning, source).run();
        results.push({ source, seen: 0, saved: 0, warning });
      }
    }
    return { busy: false, checkedAt: at, sources: results };
  } finally { await db.prepare("UPDATE funding_sources SET lease_until=NULL WHERE id='refresh-lock' AND lease_until=?").bind(until).run(); }
}
