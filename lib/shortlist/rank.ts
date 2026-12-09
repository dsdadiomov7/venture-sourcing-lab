import { workflowScore } from "./score";
import november from "./november.json";
import type { SearchCompany } from "../company-search";

import type { Evidence } from "./evidence";
import { webURL } from "./evidence";
type Lead = typeof november[number] & { evidenceUrl?: string };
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
  return records.filter(row => row.kind !== "pilot" && !row.amendment && row.date >= start && row.date <= today &&
    !/series\s+[c-z]\b|\bgrowth\b|post[- ]ipo/i.test(row.stage) && !!webURL(row.source_url));
}
export function liveShortlist(records: SearchCompany[], now: Date, evidenceRows: Evidence[] = []) {
  const pool = weeklyCandidates(records,now);
  const evidenceBySource = new Map(evidenceRows.map(row => [row.source,row]));
  const candidates = new Map<string,Lead>();
  for (const row of pool) {
    const exact = evidenceBySource.get(row.source_url);
    const archived = november.find(r => r.source === row.source_url && r.name.toLowerCase() === row.company.toLowerCase());
    if (!exact && !archived) continue;
    const lead = exact ? {
      name:exact.name,website:exact.website,source:row.source_url,date:row.date,stage:row.stage,
      customer:exact.customer,product:exact.product,workflow:exact.workflow,evidenceUrl:exact.evidenceUrl,
      evidence:`Customer: ${exact.customer}\nProduct: ${exact.product}\nWorkflow: ${exact.workflow}`,tieKey:row.id,
    } : { ...archived!, date:row.date };
    const key=new URL(lead.website).hostname.toLowerCase().replace(/^www\./,"") + "|" + lead.name.trim().toLowerCase();
    const prev=candidates.get(key);
    if (!prev || lead.date>prev.date || (lead.date===prev.date && lead.tieKey<prev.tieKey)) candidates.set(key,lead);
  }
  return { ...weekBounds(now), count:candidates.size, signalCount:pool.length, companies:rankLeads([...candidates.values()]) };
}
