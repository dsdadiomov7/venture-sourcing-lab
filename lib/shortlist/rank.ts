import { workflowScore } from "./score";
import november from "./november.json";
import type { SearchCompany } from "../company-search";

import type { Evidence, Finding } from "./evidence";
import { webURL } from "./evidence";
type Lead = typeof november[number] & Pick<Evidence, "founders" | "announcementDate" | "announcementUrl" | "customerName" | "customerStoryUrl"> & { evidenceUrl?: string; discoveredOn?: string };

export function rankLeads(leads: Lead[]) {
  return leads.map(({ evidence, tieKey, ...lead }) => ({ ...lead, tieKey, score: workflowScore(evidence) }))
    .sort((a,b) => b.score - a.score || a.tieKey.localeCompare(b.tieKey))
    .slice(0, 10).map(({ tieKey, ...lead }) => lead);
}
export const studyList = { start: "2026-11-23", end: "2026-11-29", count: november.length, companies: rankLeads(november) };

export function weekBounds(now: Date) {
  const start = new Date(now); start.setUTCDate(start.getUTCDate() - (start.getUTCDay() + 6) % 7);
  const end = new Date(start); end.setUTCDate(start.getUTCDate() + 6);
  return { start: start.toISOString().slice(0,10), end: end.toISOString().slice(0,10) };
}
export function weeklyCandidates(records: SearchCompany[], now: Date) {
  const {start} = weekBounds(now), today=now.toISOString().slice(0,10);
  return records.filter(row => row.kind !== "pilot" && !row.amendment && discoveryDay(row) >= start && discoveryDay(row) <= today && row.date <= today &&
    !/series\s+[c-z]\b|\bgrowth\b|post[- ]ipo/i.test(row.stage) && !!webURL(row.source_url));
}
function discoveryDay(row: SearchCompany) {
  return row.discoveredAt?.slice(0,10) ?? row.date;
}
export function liveShortlist(records: SearchCompany[], now: Date, findings: Finding[] = []) {
  const pool = weeklyCandidates(records, now);
  const bySource = new Map(findings.map(item => [item.source, item]));
  const eligible: Lead[] = [];
  let excludedSignals = 0;
  for (const row of pool) {
    const evidence = bySource.get(row.source_url);
    if (!evidence) continue;
    if ("exclusion" in evidence) { excludedSignals++; continue; }
    const { customer, product, workflow, name, website, evidenceUrl, founders, announcementDate, announcementUrl, customerName, customerStoryUrl } = evidence;
    eligible.push({
      name, website, source:row.source_url, date:row.date, discoveredOn:discoveryDay(row), stage:row.stage,
      customer, product, workflow, evidenceUrl, founders, announcementDate, announcementUrl, customerName, customerStoryUrl,
      evidence:`Customer: ${customer}\nProduct: ${product}\nWorkflow: ${workflow}`, tieKey:row.id
    });
  }
  const { start, end } = weekBounds(now);
  const today = now.toISOString().slice(0,10);
  const current = new Map<string,Lead>(), earlier = new Map<string,Lead>(), pending = new Map<string,Lead>();
  for (const lead of eligible) {
    if (lead.announcementDate && lead.announcementDate > today) continue;
    const group = !lead.announcementDate ? pending : lead.announcementDate < start ? earlier : current;
    const key = new URL(lead.website).hostname.toLowerCase().replace(/^www\./,"") + "|" + lead.name.trim().toLowerCase();
    const prev = group.get(key);
    if (!prev || (lead.announcementDate ?? "") > (prev.announcementDate ?? "") ||
        (lead.announcementDate === prev.announcementDate && (lead.date > prev.date || (lead.date === prev.date && lead.tieKey < prev.tieKey)))) {
      group.set(key,lead);
    }
  }
  // A syndicated story without a verified date cannot create a second company entry.
  for (const key of current.keys()) { earlier.delete(key); pending.delete(key); }
  for (const key of earlier.keys()) pending.delete(key);
  return { start, end, count:current.size, signalCount:pool.length, excludedSignals, companies:rankLeads([...current.values()]),
    earlier:[...earlier.values()], pending:[...pending.values()] };
}
