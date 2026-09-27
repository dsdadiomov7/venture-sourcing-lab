import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import ts from "typescript";

// Compile this pure module in memory so the checks run without a dev server.
const source = new URL("../lib/company-search.ts", import.meta.url);
const compiled = ts.transpileModule(readFileSync(source, "utf8"), { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022, esModuleInterop: true } });
const module = { exports: {} };
new Function("require", "module", "exports", compiled.outputText)(createRequire(source), module, module.exports);
const { companies, EMPTY_FILTERS, filterError, searchCompanies, fundingLabel } = module.exports;
const search = (filters) => searchCompanies({ ...EMPTY_FILTERS, ...filters });

assert.equal(companies.length, 48, "Round updates must not duplicate companies");
assert.equal(search({ query: "hydration monitoring" })[0].amount_millions, 32, "Keep the original business description while using the updated round total");
assert.equal(search({ query: "pReVeNtIvE care" })[0].company, "Sprinter Health", "Search discovers companies by capability, case-insensitively");
assert.equal(search({ query: "preventive robotics" }).length, 0, "Every theme term must match");
assert.equal(search({ query: "Sprinter Health" }).length, 0, "Company names do not satisfy theme search");
assert.equal(search({ query: "Max Cohen" }).length, 0, "Founder names do not satisfy theme search");
assert.equal(search({ query: "General Catalyst" }).length, 0, "Investor names do not satisfy theme search");
assert.equal(search({ investor: "General Catalyst" })[0].company, "Sprinter Health");
assert.equal(search({ founder: "Max Cohen" })[0].company, "Sprinter Health");
assert.equal(search({ profilesOnly: true }).length, 3, "Only researched profiles satisfy the coverage filter");
assert.equal(search({ sectors: ["Healthcare"], stages: ["Series B"], minAmount: "50", maxAmount: "60" })[0].company, "Sprinter Health");
assert.equal(search({ query: "preventive care", exclude: "robotics, healthcare" }).length, 0);
assert.equal(search({ minAmount: "0" }).some(c => c.currency !== "USD" || ["mixed_debt_equity", "prior_year_round", "lower_bound", "lower_bound_round_update", "undisclosed"].includes(c.amount_basis)), false, "Incomparable amounts must not satisfy USD filters");
assert.equal(search({ after: "2025-12-22", before: "2025-12-22" })[0].company, "Truemed", "Date endpoints are inclusive");
assert.ok(filterError({ ...EMPTY_FILTERS, minAmount: "60", maxAmount: "50" }));
assert.ok(filterError({ ...EMPTY_FILTERS, after: "2025-12-01", before: "2025-01-01" }));
assert.ok(filterError({ ...EMPTY_FILTERS, minAmount: "NaN" }));
assert.equal(fundingLabel(companies.find(c => c.company === "Climatiq")), "€10M");
console.log("18 company search checks passed.");
