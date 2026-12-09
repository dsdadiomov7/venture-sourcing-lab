import { env } from "cloudflare:workers";
import type { SearchCompany } from "./company-search";

export function fundingDb() { if (!env.DB) throw new Error("Funding storage unavailable"); return env.DB; }
export async function saveSignal(source: string, record: SearchCompany, at: string) {
  return fundingDb().prepare(`INSERT INTO funding_signals (id,source,company_key,event_date,payload,collected_at) VALUES (?,?,?,?,?,?)
    ON CONFLICT(id) DO NOTHING`).bind(record.id, source, record.companyKey ?? record.company, record.date, JSON.stringify(record), at).run();
}
export async function hasSignal(id: string) { return !!await fundingDb().prepare("SELECT id FROM funding_signals WHERE id=?").bind(id).first(); }
export async function knownSignals(ids: string[]) {
  if (!ids.length) return new Set<string>();
  const known = new Set<string>();
  for (let offset = 0; offset < ids.length; offset += 90) {
    const batch = ids.slice(offset, offset + 90);
    const rows = await fundingDb().prepare(`SELECT id FROM funding_signals WHERE id IN (${batch.map(() => "?").join(",")})`).bind(...batch).all<{ id: string }>();
    for (const row of rows.results) known.add(row.id);
  }
  return known;
}
export async function heldFilings(at: string, since: string) {
  const rows = await fundingDb().prepare("SELECT id,retry_after FROM funding_ingestion_issues WHERE source='sec' AND event_date >= ? AND (retry_after IS NULL OR retry_after > ?)").bind(since, at).all<{ id: string; retry_after: string | null }>();
  return rows.results;
}
export async function saveIngestionIssue(item: { accession: string; url: string; date: string }, message: string, at: string, retryAt: string | null) {
  await fundingDb().prepare(`INSERT INTO funding_ingestion_issues (id,source,source_url,event_date,message,last_attempt,retry_after) VALUES (?,'sec',?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET message=excluded.message,last_attempt=excluded.last_attempt,retry_after=excluded.retry_after`).bind(`sec:${item.accession}`, item.url, item.date, message.slice(0,600), at, retryAt).run();
}
export async function clearIngestionIssues(ids: string[]) {
  if (ids.length) await fundingDb().prepare(`DELETE FROM funding_ingestion_issues WHERE id IN (${ids.map(() => "?").join(",")})`).bind(...ids).run();
}
export async function saveSignals(source: string, records: SearchCompany[], at: string) {
  if (!records.length) return 0;
  const db = fundingDb();
  const results = await db.batch(records.map(record => db.prepare(`INSERT INTO funding_signals (id,source,company_key,event_date,payload,collected_at) VALUES (?,?,?,?,?,?) ON CONFLICT(id) DO NOTHING`)
    .bind(record.id, source, record.companyKey ?? record.company, record.date, JSON.stringify(record), at)));
  return results.reduce((n, result) => n + result.meta.changes, 0);
}
export async function fundingSnapshot() {
  const db = fundingDb();
  const [rows, sources, count] = await Promise.all([
    db.prepare("SELECT payload,collected_at FROM funding_signals WHERE source != 'sec-excluded' AND COALESCE(json_extract(payload, '$.amendment'), 0) = 0 ORDER BY event_date DESC,id LIMIT 1500").all<{ payload: string; collected_at: string }>(),
    db.prepare("SELECT id,last_attempt,last_success,last_error,seen_count,saved_count,status,retry_after,pending_count FROM funding_sources WHERE id != 'refresh-lock' ORDER BY id").all(),
    db.prepare("SELECT COUNT(*) AS count FROM funding_signals WHERE source != 'sec-excluded' AND COALESCE(json_extract(payload, '$.amendment'), 0) = 0").first<{ count: number }>(),
  ]);
  const latest = new Map<string, SearchCompany>();
  for (const row of rows.results) {
    const record = JSON.parse(row.payload) as SearchCompany;
    if (record.amendment) continue; // Amendments stay in storage, not the new-funding results.
    const key = record.companyKey ?? record.id;
    if (!latest.has(key)) latest.set(key, { ...record, discoveredAt: row.collected_at });
  }
  return { records: [...latest.values()], sources: sources.results, storedRecords: count?.count ?? 0,
    truncated: (count?.count ?? 0) > 1500, generatedAt: new Date().toISOString() };
}
