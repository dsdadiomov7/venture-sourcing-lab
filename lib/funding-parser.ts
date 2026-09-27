import { XMLParser, XMLValidator } from "fast-xml-parser";
import type { SearchCompany } from "./company-search";

const parser = new XMLParser({ ignoreAttributes: false, parseTagValue: false, processEntities: false, removeNSPrefix: true });
export function xml(value: string) {
  if (/<!DOCTYPE|<!ENTITY/i.test(value) || XMLValidator.validate(value) !== true) throw new Error("Invalid source XML");
  return parser.parse(value);
}
export function list<T>(value: T | T[] | undefined): T[] { return value === undefined ? [] : Array.isArray(value) ? value : [value]; }
export function clean(value: unknown): string {
  const text = typeof value === "object" && value !== null ? String((value as Record<string, unknown>)["#text"] ?? "") : String(value ?? "");
  return text.replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, "$1").replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi, " ").replace(/<[^>]*>/g, " ")
    .replace(/&(?:amp|lt|gt|quot|apos|nbsp);/g, c => ({ "&amp;": "&", "&lt;": "<", "&gt;": ">", "&quot;": '"', "&apos;": "'", "&nbsp;": " " }[c] ?? c))
    .replace(/&#(\d+);/g, (_, n) => Number(n) <= 0x10ffff ? String.fromCodePoint(Number(n)) : " ").replace(/<[^>]*>/g, " ").replace(/\s+/g, " ").trim();
}
export function day(value: unknown): string | null { const date = new Date(clean(value)); return Number.isNaN(date.getTime()) ? null : date.toISOString().slice(0, 10); }
export function canonicalUrl(value: string, host: string): string {
  const u = new URL(value); if (u.protocol !== "https:" || u.hostname !== host || u.username || u.password) throw new Error("Unexpected source URL");
  u.search = ""; u.hash = ""; return u.href;
}
function key(value: string) { return value.toLowerCase().replace(/[^a-z0-9]+/g, " ").trim(); }
function sector(text: string) {
  const s = text.toLowerCase();
  if (/insurance|insurtech|underwriting/.test(s)) return "Insurance technology";
  if (/employee benefits|benefits navigation|payroll/.test(s)) return "Employee benefits";
  if (/health|medical|clinical|patient|therap|biotech/.test(s)) return "Healthcare";
  if (/robot/.test(s)) return "Robotics";
  if (/climate|carbon|energy|battery/.test(s)) return "Climate and energy";
  if (/workforce|recruit|human resources/.test(s)) return "Workforce software";
  if (/software|computers|other technology|artificial intelligence|\bai\b|data platform|saas/.test(s)) return "Enterprise software";
  return "Other / unclassified";
}
export type SourceItem = { title: string; description: string; url: string; date: string; issuer: string };
export function newsItems(body: string, host: string): SourceItem[] {
  const channel = xml(body).rss?.channel;
  if (!channel) throw new Error("Source did not return an RSS feed");
  return list<Record<string, unknown>>(channel.item).flatMap(item => {
    const date = day(item.pubDate); if (!date) return [];
    try { return [{ title: clean(item.title), description: clean(item.encoded ?? item.description), date, url: canonicalUrl(clean(item.link), host), issuer: clean(item.contributor ?? item.creator) }]; } catch { return []; }
  });
}
export function parseAnnouncement(item: SourceItem, source: string): SearchCompany | null {
  const { date, url } = item;
  const title = item.title.replace(/\s+[-|]\s+(?:FinSMEs|Tech Funding News|TechCrunch).*$/i, "");
  if (/\b(?:NASDAQ|NYSE|TSX|TSXV|OTCQB|OTCQX|CSE)\s*[:(]/i.test(item.description)) return null;
  // Conservative candidate extraction: reject investment-fund closings, public-market transactions and debt.
  if (/\b(fund\s+[IVX\d]+|fund closing|fund closes|investment fund|credit facility|debt|loan|public offering|IPO|acquisition|stock offering|grant|government funding|proposed financing|plans to|recapitalization|previously announced financing|preference shares|common shares)\b/i.test(title)) return null;
  const fundingWords = /\b(funding|financing|round|seed|series\s+[a-h])\b/i.test(title);
  const raisedMoney = /\b(raises?|raised|secures?|closes?|lands?)\b/i.test(title) && /(?:US\$|USD|[$€£])\s*[\d,.]+\s*(?:million|billion|m|b|k)\b/i.test(title);
  if (!fundingWords && !raisedMoney) return null;
  const rawName = title.match(/^(.{2,100}?)\s+(?:raises?|raised|secures?|closes?|announces?|lands?)\b/i)?.[1]?.split(",")[0].trim();
  const name = rawName?.replace(/^(?:(?:AI|fintech|insurtech|healthtech|biotech|medtech|climate|enterprise|digital health)\s+)+(?:startup|company|platform)\s+/i, "");
  if (!name || /\b(partners|capital|ventures|fund)\b/i.test(name)) return null;
  const stageMatch = title.match(/\bseries\s+([a-h])\b/i);
  const stage = stageMatch ? `Series ${stageMatch[1].toUpperCase()}` : /pre[- ]seed/i.test(title) ? "Pre-seed" : /\bseed\b/i.test(title) ? "Seed" : "Unspecified";
  const amountMatch = title.match(/\b(?:raises?|raised|secures?|closes?|announces?|lands?)\s+(?:(?:a|an|its)\s+)?(?:US\$|USD\s*)\s*([\d,.]+)\s*(million|billion|m|b)\b/i);
  // A bare dollar sign is not sufficient evidence of USD; keep its amount unconfirmed.
  const amount = amountMatch ? Number(amountMatch[1].replace(/,/g, "")) * (/^(b|billion)$/i.test(amountMatch[2]) ? 1000 : 1) : null;
  const summary = item.description.slice(0, 2200) || title;
  return { id: `${source}:${url}`, company: name, companyKey: `news:${key(name)}`, date, stage,
    sector: sector(title + " " + summary), summary, capabilityText: summary,
    amount_millions: amount, currency: amount === null ? null : "USD", amount_basis: amount === null ? "undisclosed" : "round",
    source_url: url, title, kind: "announcement", extractionNote: "Automatically extracted announcement candidate; stage and sector tags require review. Amounts are shown only when explicitly identified as USD." };
}
export type FilingItem = { accession: string; company: string; cik: string; date: string; url: string; amendment: boolean };
export function filingItems(body: string): FilingItem[] {
  const feed = xml(body).feed; if (!feed) throw new Error("Source did not return an SEC Atom feed");
  return list<Record<string, unknown>>(feed.entry).flatMap(entry => {
    const title = clean(entry.title); const match = title.match(/^(D(?:\/A)?)\s+-\s+(.+)\s+\((\d+)\)\s+\(Filer\)/);
    const accession = clean(entry.id).match(/accession-number=([\d-]+)/)?.[1];
    const date = clean(entry.summary).match(/Filed:(?:&lt;[^;]+&gt;|\s)*\s*(\d{4}-\d{2}-\d{2})/)?.[1] ?? day(entry.updated);
    const link = list<Record<string, unknown>>(entry.link as Record<string, unknown>).find(l => l["@_rel"] === "alternate");
    if (!match || !accession || !date || !link) return [];
    try { return [{ accession, company: match[2], cik: match[3].replace(/^0+/, ""), date, amendment: match[1] === "D/A", url: canonicalUrl(clean(link["@_href"]), "www.sec.gov") }]; } catch { return []; }
  });
}
function dollars(value: unknown) { const s = clean(value).replace(/,/g, ""); return /^\d+(\.\d+)?$/.test(s) && Number.isFinite(Number(s)) ? Number(s) : null; }
export function parseFiling(body: string, item: FilingItem): SearchCompany | null {
  const doc = xml(body).edgarSubmission; const issuer = doc?.primaryIssuer; const offer = doc?.offeringData;
  if (!issuer || !offer || !clean(issuer.entityName)) throw new Error("Incomplete Form D document");
  const industry = clean(offer.industryGroup?.industryGroupType);
  // A multi-issuer fund can be indexed under a co-issuer CIK. It is excluded
  // regardless of which issuer's index row supplied the accession.
  if (/pooled investment fund/i.test(industry) || clean(offer.typesOfSecuritiesOffered?.isPooledInvestmentFundType) === "true") return null;
  if (clean(issuer.cik).replace(/^0+/, "") !== item.cik) throw new Error("SEC issuer mismatch");
  // Exclude debt-only offers; do not equate sold securities with an equity round.
  if (clean(offer.typesOfSecuritiesOffered?.isDebtType) === "true" && clean(offer.typesOfSecuritiesOffered?.isEquityType) !== "true") return null;
  const sold = dollars(offer.offeringSalesAmounts?.totalAmountSold);
  const total = dollars(offer.offeringSalesAmounts?.totalOfferingAmount);
  const firstSaleDate = day(offer.typeOfFiling?.dateOfFirstSale?.value);
  const amendment = item.amendment || clean(offer.typeOfFiling?.newOrAmendment?.isAmendment) === "true";
  const summary = `Issuer-reported industry: ${industry || "not specified"}. ${amendment ? "Amended" : "New"} Form D notice filed ${item.date}. A detailed business description and funding stage are not established by this filing.`;
  return { id: `sec:${item.accession}`, company: clean(issuer.entityName), companyKey: `sec:${item.cik}`, date: item.date, stage: "Unspecified", sector: sector(industry),
    summary, capabilityText: industry, amount_millions: sold === null ? null : sold / 1e6, currency: "USD", amount_basis: "sec_amount_sold",
    source_url: item.url, kind: "sec_filing", title: `Form ${amendment ? "D/A" : "D"}`, amendment, firstSaleDate, offeringAmount: total,
    extractionNote: "Amount sold is cumulative and issuer-reported, not a verified round size. Offering targets, amendments and prior sales are not new capital raised. Current fundraising is unconfirmed." };
}

/** Parse SEC's fixed-width daily form index; the tail fields are unambiguous. */
export function dailyFilingItems(body: string, expectedDate: string): FilingItem[] {
  if (!/Form Type\s+Company Name\s+CIK\s+Date Filed\s+File Name/i.test(body)) throw new Error("SEC did not return a daily form index");
  const found = new Map<string, FilingItem>();
  for (const line of body.split(/\r?\n/)) {
    if (!/^\s*D(?:\/A)?\s/.test(line)) continue;
    const m = line.match(/^\s*(D(?:\/A)?)\s+(.+?)\s+(\d+)\s+(\d{4}-?\d{2}-?\d{2})\s+edgar\/data\/(\d+)\/(\d{10}-\d{2}-\d{6})\.txt\s*$/);
    if (!m) throw new Error("Invalid Form D index row format; collection is incomplete");
    const filedDate = m[4].replace(/^(\d{4})(\d{2})(\d{2})$/, "$1-$2-$3");
    if (filedDate !== expectedDate || Number(m[3]) !== Number(m[5])) continue;
    const cik = String(Number(m[3])), accession = m[6], compact = accession.replace(/-/g, "");
    found.set(accession, { accession, cik, company: clean(m[2]), date: filedDate, amendment: m[1] === "D/A", url: `https://www.sec.gov/Archives/edgar/data/${cik}/${compact}/${accession}-index.htm` });
  }
  return [...found.values()];
}
export function settledDates(now = new Date(), count = 4): string[] {
  // Some edge runtimes fall back to US locale ordering; never parse formatted display text.
  const parts = new Intl.DateTimeFormat("en-US", { timeZone: "America/New_York", year: "numeric", month: "2-digit", day: "2-digit" }).formatToParts(now);
  const field = (type: string) => parts.find(part => part.type === type)?.value;
  const eastern = `${field("year")}-${field("month")}-${field("day")}`;
  const end = new Date(`${eastern}T12:00:00Z`), dates: string[] = [];
  if (Number.isNaN(end.getTime())) throw new Error("Could not determine SEC index dates");
  // Prior days only: today's daily index is not complete until overnight.
  for (let offset = 1; offset <= count; offset++) {
    const d = new Date(end); d.setUTCDate(d.getUTCDate() - offset);
    if (![0, 6].includes(d.getUTCDay())) dates.push(d.toISOString().slice(0, 10));
  }
  return dates;
}
