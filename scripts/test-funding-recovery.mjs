import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import ts from "typescript";

// Exercise the real collector with controlled transport/storage failures.
const source = readFileSync(new URL("../lib/funding-collector.ts", import.meta.url), "utf8");
const compiled = ts.transpileModule(source, { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022 } }).outputText;
class SourceError extends Error { constructor(message, status = 0, retryAt = null) { super(message); this.status = status; this.retryAt = retryAt; } }
const at = "2026-09-27T20:00:00Z";
const entries = ["invalid", "unavailable", "valid"].map(accession => ({ accession, cik: "123", date: "2026-09-25", url: `https://www.sec.gov/${accession}`, company: accession }));
const issues = new Map(), saved = new Set(), requests = [];
let refuse = false;
const dependencies = {
  "cloudflare:workers": { env: { SEC_USER_AGENT: "RecoveryTest (contact@fixture.test)" } },
  "./company-search": { companies: [{ id: "pilot" }] },
  "./funding-sources": { NEWS_SOURCES: [], SOURCE_NAMES: {} },
  "./funding-parser": {
    settledDates: () => ["2026-09-25"], dailyFilingItems: () => entries,
    parseFiling: (_body, item) => { if (item.accession === "invalid") throw new Error("SEC issuer mismatch"); return { id: `sec:${item.accession}` }; },
  },
  "./funding-http": { SourceError, downloadSource: async url => {
    requests.push(url);
    if (!url.endsWith(".idx") && refuse) throw new SourceError("Source refused access", 403, "9999-01-01T00:00:00Z");
    if (url.includes("/unavailable/")) throw new SourceError("HTTP 500", 500, "2026-09-27T21:00:00Z");
    return "fixture";
  } },
  "./funding-store": {
    hasSignal: async () => true,
    fundingDb: () => ({ prepare: () => ({ bind() { return this; }, first: async () => ({ id: "refresh-lock" }), run: async () => ({}) }) }),
    knownSignals: async () => saved,
    heldFilings: async () => [...issues].map(([id, value]) => ({ id, retry_after: value.retryAt })),
    saveIngestionIssue: async (item, message, _at, retryAt) => issues.set(`sec:${item.accession}`, { message, retryAt }),
    clearIngestionIssues: async ids => ids.forEach(id => issues.delete(id)),
    saveSignals: async (_source, records) => { records.forEach(record => saved.add(record.id)); return records.length; },
  },
};
const module = { exports: {} };
new Function("require", "module", "exports", "setTimeout", compiled)(name => dependencies[name], module, module.exports, callback => callback());
let result = await module.exports.collectSec(at);
assert.equal(result.saved, 1, "A bad filing must not starve valid filings behind it");
assert.equal(result.reviewCount, 1);
assert.equal(result.deferredCount, 1);
assert.equal(result.pending, 0);
assert.match(issues.get("sec:invalid").message, /issuer mismatch/);
requests.length = 0;
result = await module.exports.collectSec(at);
assert.equal(requests.length, 1, "Only the index is fetched: held and completed filings must not loop");
assert.equal(result.canContinue, false);
issues.clear(); saved.clear(); requests.length = 0; refuse = true;
result = await module.exports.collectSec(at);
assert.equal(requests.length, 2, "An access refusal stops SEC after the first document");
assert.equal(issues.size, 0, "Access refusals are source-level failures, not data review items");
assert.equal(result.canContinue, false);
assert.equal(result.pending, 3);
requests.length = 0;
result = await module.exports.refreshFunding();
assert.equal(requests.length, 0, "The initial news request must not also run SEC downloads");
assert.equal(result.continueSec, true, "News completion asks the client for a separate SEC batch");
let attempts = 0;
const flakyDb = { prepare: () => ({ bind(value) { assert.equal(value, "lease-token"); return this; }, run: async () => { if (++attempts === 1) throw new Error("Temporary database failure"); } }) };
assert.equal(await module.exports.releaseRefreshLease(flakyDb, "lease-token"), true);
assert.equal(attempts, 2, "Retry an idempotent lock release after a transient database failure");
console.log("Recovery checks passed: bad-record isolation, cooldown, no repeated filing loop, and stop on refusal.");
