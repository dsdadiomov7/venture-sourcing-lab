import { env } from "cloudflare:workers";
import { companies, type SearchCompany } from "./company-search";
import { dailyFilingItems, newsItems, parseAnnouncement, parseFiling, settledDates, type FilingItem } from "./funding-parser";
import { downloadSource, SourceError } from "./funding-http";
import { fundingDb, hasSignal, knownSignals, saveSignals, heldFilings, saveIngestionIssue, clearIngestionIssues } from "./funding-store";

import { NEWS_SOURCES, SOURCE_NAMES } from "./funding-sources";

const pause = (ms: number) => new Promise(resolve => setTimeout(resolve, ms));
type Collection = { seen: number; saved: number; pending: number; warning: string | null; retryAt?: string | null; indexDates?: string[]; reviewCount?: number; deferredCount?: number; canContinue?: boolean };
function validContact(value: string) { return /[^\s@()]+@[^\s@()]+\.[^\s@()]+/.test(value) && !/@(?:example\.com|yourdomain\.com)/i.test(value); }
async function fingerprint(value: string) { const bytes = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(value)); return [...new Uint8Array(bytes)].map(b => b.toString(16).padStart(2, "0")).join(""); }

async function collectNews(source: typeof NEWS_SOURCES[number], at: string): Promise<Collection> {
  const items = newsItems(await downloadSource(source.url, { host: new URL(source.url).hostname, userAgent: "VentureSourcingLab/1.0" }), new URL(source.url).hostname);
  const cutoff = new Date(Date.parse(at) - 30 * 86400_000).toISOString().slice(0,10);
  const records = items.filter(i => i.date >= cutoff && i.date <= at.slice(0,10)).map(i => parseAnnouncement(i, source.id)).filter((r): r is SearchCompany => r !== null);
  if (source.fallbackFor) for (const record of records) record.extractionNote = `Discovered through Google News's index of ${SOURCE_NAMES[source.fallbackFor]}; direct publisher feed unavailable. Coverage and excerpts may be incomplete. ${record.extractionNote}`;
  let saved = 0;
  for (let offset = 0; offset < records.length; offset += 40) saved += await saveSignals(source.id, records.slice(offset, offset + 40), at);
  return { seen: items.length, saved, pending: 0, warning: null };
}

export async function collectSec(at: string): Promise<Collection> {
  const userAgent = env.SEC_USER_AGENT ?? "";
  if (!validContact(userAgent)) throw new SourceError("SEC contact configuration is missing a real email address. No request was sent.");
  const entries: FilingItem[] = [], warnings: string[] = [], indexDates: string[] = [];
  for (const date of settledDates(new Date(at))) {
    const [year, month] = date.split("-");
    const url = `https://www.sec.gov/Archives/edgar/daily-index/${year}/QTR${Math.ceil(Number(month) / 3)}/form.${date.replace(/-/g, "")}.idx`;
    try {
      await pause(550);
      entries.push(...dailyFilingItems(await downloadSource(url, { host: "www.sec.gov", userAgent }), date));
      indexDates.push(date);
    } catch (error) {
      if (error instanceof SourceError && error.status === 404) continue; // Holiday/no published daily index.
      throw error; // Access refusals stop the source; do not try another day or endpoint.
    }
  }
  if (!indexDates.length) throw new SourceError("No SEC daily indexes were available in the four-day window. Collection could not be verified.");
  const unique = [...new Map(entries.map(item => [item.accession, item])).values()];
  const known = await knownSignals(unique.map(item => `sec:${item.accession}`));
  const held = await heldFilings(at, [...indexDates].sort()[0]);
  const heldIds = new Set(held.map(issue => issue.id));
  let reviewCount = held.filter(issue => !issue.retry_after).length, deferredCount = held.length - reviewCount;
  const todo = unique.filter(item => !known.has(`sec:${item.accession}`) && !heldIds.has(`sec:${item.accession}`));
  let saved = 0, completed = 0, retryAt: string | null = null;
  const pending: SearchCompany[] = [], excluded: SearchCompany[] = [];
  async function flush() {
    const ids = [...pending, ...excluded].map(record => record.id);
    saved += await saveSignals("sec", pending, at);
    await saveSignals("sec-excluded", excluded, at);
    await clearIngestionIssues(ids);
    pending.length = 0; excluded.length = 0;
  }
  // Small resumable batches keep each hosted request bounded. Known accession IDs avoid repeats.
  for (const item of todo.slice(0, 40)) {
    let record: SearchCompany | null;
    try {
      await pause(550);
      const url = `https://www.sec.gov/Archives/edgar/data/${item.cik}/${item.accession.replace(/-/g, "")}/primary_doc.xml`;
      record = parseFiling(await downloadSource(url, { host: "www.sec.gov", userAgent, maxBytes: 2_000_000 }), item);
    } catch (error) {
      const message = error instanceof Error ? error.message : "Source processing failed";
      if (error instanceof SourceError && [403,429].includes(error.status)) { warnings.push(message); retryAt = error.retryAt; break; }
      const deferUntil = error instanceof SourceError ? (error.retryAt ?? new Date(Date.parse(at) + 60 * 60_000).toISOString()) : null;
      await saveIngestionIssue(item, message, at, deferUntil);
      if (deferUntil) deferredCount++; else reviewCount++;
      completed++;
      continue; // Isolate a bad filing so it cannot block the rest of the queue.
    }
    if (record) pending.push(record);
    else excluded.push({ id: `sec:${item.accession}`, company: item.company, companyKey: `excluded:${item.accession}`, date: item.date, stage: "Unspecified", sector: "Excluded", summary: "Excluded pooled fund or debt-only offering", amount_millions: null, currency: null, amount_basis: "undisclosed", source_url: item.url, kind: "sec_filing", amendment: true });
    completed++;
    if (pending.length + excluded.length >= 10) await flush();
  }
  await flush();
  const remaining = todo.length - completed;
  if (reviewCount) warnings.push(`${reviewCount} filings held for data review; valid filings continue.`);
  if (deferredCount) warnings.push(`${deferredCount} filings deferred until their retry time.`);
  if (remaining) warnings.push(`${remaining} filings pending in the four-day index window.`);
  return { seen: unique.length, saved, pending: remaining, warning: warnings.length ? warnings.slice(0,4).join(" ") : null, retryAt, indexDates, reviewCount, deferredCount, canContinue: remaining > 0 && !retryAt };
}

export async function releaseRefreshLease(db: ReturnType<typeof fundingDb>, until: string) {
  for (let attempt = 0; attempt < 3; attempt++) {
    try {
      await db.prepare("UPDATE funding_sources SET lease_until=NULL WHERE id='refresh-lock' AND lease_until=?").bind(until).run();
      return true;
    } catch (error) {
      if (attempt === 2) console.error("Funding lock release failed", error instanceof Error ? error.message : "Database request failed");
      else await pause(250 * (attempt + 1));
    }
  }
  return false;
}

export async function refreshFunding(onlySec = false) {
  const db = fundingDb(), at = new Date().toISOString(), until = new Date(Date.now() + 10 * 60_000).toISOString();
  const lease = await db.prepare(`INSERT INTO funding_sources (id,lease_until) VALUES ('refresh-lock',?) ON CONFLICT(id) DO UPDATE SET lease_until=excluded.lease_until WHERE funding_sources.lease_until IS NULL OR funding_sources.lease_until < ? RETURNING id`).bind(until, at).first();
  if (!lease) return { busy: true, sources: [], continueSec: false };
  const results: Array<Collection & { source: string; status: string }> = [];
  const response = { busy: false, checkedAt: at, sources: results, continueSec: false, cleanupWarning: null as string | null };
  try {
    if (!await hasSignal(companies[0].id)) await saveSignals("pilot", companies.map(company => ({ ...company, kind: "pilot", companyKey: `pilot:${company.company}` })), at);
    const collectors = [...(onlySec ? [] : NEWS_SOURCES.map(source => ({ id: source.id, configuration: source.url, fallbackFor: source.fallbackFor, run: () => collectNews(source, at) }))), ...(onlySec ? [{ id: "sec", configuration: "daily-index-v1:" + (env.SEC_USER_AGENT ?? ""), run: () => collectSec(at) }] : [])];
    for (const source of collectors) {
      if ("fallbackFor" in source && source.fallbackFor && results.find(result => result.source === source.fallbackFor)?.status === "complete") continue;
      const hash = await fingerprint(source.configuration);
      const previous = await db.prepare("SELECT retry_after,configuration_hash,last_error,pending_count FROM funding_sources WHERE id=?").bind(source.id).first<{ retry_after: string | null; configuration_hash: string | null; last_error: string | null; pending_count: number }>();
      if (previous?.configuration_hash === hash && previous.retry_after && previous.retry_after > at) {
        results.push({ source: source.id, status: "paused", seen: 0, saved: 0, pending: previous.pending_count, warning: previous.last_error, retryAt: previous.retry_after }); continue;
      }
      await db.prepare(`INSERT INTO funding_sources (id,last_attempt,status,configuration_hash) VALUES (?,?,'running',?) ON CONFLICT(id) DO UPDATE SET last_attempt=excluded.last_attempt,status='running',configuration_hash=excluded.configuration_hash`).bind(source.id, at, hash).run();
      try {
        const result = await source.run();
        const status = result.warning ? "partial" : "complete";
        await db.prepare(`UPDATE funding_sources SET last_success=CASE WHEN ? IS NULL THEN ? ELSE last_success END,last_error=?,seen_count=?,saved_count=?,pending_count=?,status=?,retry_after=? WHERE id=?`).bind(result.warning, at, result.warning, result.seen, result.saved, result.pending, status, result.retryAt ?? null, source.id).run();
        results.push({ source: source.id, status, ...result });
      } catch (error) {
        const warning = error instanceof Error ? error.message.slice(0,600) : "Source collection failed";
        const retryAt = error instanceof SourceError ? error.retryAt : new Date(Date.now() + 15 * 60_000).toISOString();
        await db.prepare("UPDATE funding_sources SET last_error=?,saved_count=0,seen_count=0,status='failed',retry_after=? WHERE id=?").bind(warning, retryAt, source.id).run();
        results.push({ source: source.id, status: "failed", seen: 0, saved: 0, pending: 0, warning, retryAt });
      }
    }
    const sec = results.find(r => r.source === "sec");
    response.continueSec = !onlySec || !!sec && sec.status === "partial" && sec.pending > 0 && !sec.retryAt && sec.canContinue === true;
    return response;
  } finally {
    if (!await releaseRefreshLease(db, until)) {
      response.continueSec = false;
      response.cleanupWarning = `Records were saved, but the refresh lock could not be released. Retry after ${until}.`;
    }
  }
}
