import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import ts from "typescript";
function load(path) {
  const source = new URL(path, import.meta.url);
  const compiled = ts.transpileModule(readFileSync(source, "utf8"), { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022, esModuleInterop: true } });
  const module = { exports: {} };
  new Function("require", "module", "exports", compiled.outputText)(createRequire(source), module, module.exports);
  return module.exports;
}
const p = load("../lib/funding-parser.ts");
const search = load("../lib/company-search.ts");
const item = { title: "Example raises US$12 million Series A funding", description: "Clinical software for patient navigation", date: "2026-09-25", url: "https://www.prnewswire.com/news-releases/example.html", issuer: "Example" };
const news = p.parseAnnouncement(item, "prnewswire");
assert.equal(news.amount_millions, 12);
assert.equal(news.stage, "Series A");
assert.equal(news.sector, "Healthcare");
assert.equal(p.parseAnnouncement({ ...item, title: item.title.replace("US$", "$") }, "prnewswire").amount_millions, null);
for (const title of ["Example closes Fund IV", "Example announces $12 million debt financing", "Example announces public offering financing"]) assert.equal(p.parseAnnouncement({ ...item, title }, "prnewswire"), null);
assert.equal(p.parseAnnouncement({ ...item, description: "Example (NASDAQ: EX)" }, "prnewswire"), null);
assert.throws(() => p.xml('<!DOCTYPE a [<!ENTITY e "test">]><a>&e;</a>'));
assert.throws(() => p.canonicalUrl("https://other.example/a", "www.sec.gov"));
assert.equal(p.clean("&lt;b&gt;Filed:&lt;/b&gt; 2026-09-25"), "Filed: 2026-09-25");
const filing = { accession: "0000000123-26-000001", company: "Example", cik: "123", date: "2026-09-25", url: "https://www.sec.gov/Archives/edgar/data/123/example-index.htm", amendment: false };
const doc = `<edgarSubmission><primaryIssuer><cik>0000000123</cik><entityName>Example</entityName></primaryIssuer><offeringData><industryGroup><industryGroupType>Healthcare</industryGroupType></industryGroup><typeOfFiling><dateOfFirstSale><value>2025-12-01</value></dateOfFirstSale><newOrAmendment><isAmendment>false</isAmendment></newOrAmendment></typeOfFiling><offeringSalesAmounts><totalAmountSold>250000</totalAmountSold><totalOfferingAmount>10000000</totalOfferingAmount></offeringSalesAmounts><typesOfSecuritiesOffered><isEquityType>true</isEquityType></typesOfSecuritiesOffered></offeringData></edgarSubmission>`;
const sec = p.parseFiling(doc, filing);
assert.equal(sec.amount_millions, .25, "Use sold amount, not offering target");
assert.equal(sec.offeringAmount, 10000000);
assert.equal(sec.firstSaleDate, "2025-12-01");
assert.equal(sec.date, "2026-09-25");
assert.equal(p.parseFiling(doc, { ...filing, amendment: true }).amendment, true);
assert.equal(p.parseFiling(doc.replace("Healthcare", "Pooled Investment Fund"), filing), null);
assert.equal(p.parseFiling(doc.replace("Healthcare", "Pooled Investment Fund"), { ...filing, cik: "456" }), null, "A pooled fund indexed under a co-issuer must be excluded without stalling collection");
assert.throws(() => p.parseFiling(doc, { ...filing, cik: "456" }));
assert.equal(search.searchCompanies({ ...search.EMPTY_FILTERS, minAmount: "0" }, [sec]).length, 0);
assert.equal(search.searchCompanies({ ...search.EMPTY_FILTERS, query: "patient navigation" }, [news, sec]).length, 1);
assert.equal(p.parseFiling(doc.replace("250000", "0"), filing).amount_millions, 0);
assert.equal(p.parseFiling(doc.replace("250000", "Indefinite"), filing).amount_millions, null);
console.log("Funding parser checks passed: currency, dates, SEC amounts, exclusions, amendments, theme search and malformed sources.");
// Optional captured public feeds for a read-only smoke check; never committed as test fixtures.
for (const [path, host, source] of process.argv.slice(2).map(v => v.split(","))) {
  const items = source === "sec" ? p.filingItems(readFileSync(path, "utf8")) : p.newsItems(readFileSync(path, "utf8"), host);
  const candidates = source === "sec" ? items : items.map(i => p.parseAnnouncement(i, source)).filter(Boolean);
  console.log(JSON.stringify({ source, items: items.length, candidates: candidates.length, sample: candidates.slice(0, 3) }));
}
const index = `Form Type   Company Name   CIK   Date Filed   File Name
D    Example Health, Inc.    123    2026-09-25    edgar/data/123/0000000123-26-000001.txt
D/A  Example Health, Inc.    123    2026-09-25    edgar/data/123/0000000123-26-000002.txt
10-K Public Co               456    2026-09-25    edgar/data/456/0000000456-26-000001.txt
D    Mismatched CIK           999    2026-09-25    edgar/data/123/0000000123-26-000003.txt`;
assert.equal(p.dailyFilingItems(index, "2026-09-25").length, 2);
assert.equal(p.dailyFilingItems(index.replaceAll("2026-09-25", "20260925"), "2026-09-25").length, 2, "Live SEC daily indexes use compact dates");
assert.throws(() => p.dailyFilingItems(index + "\nD Example malformed-row", "2026-09-25"), /Invalid Form D index row/);
assert.equal(p.dailyFilingItems(index, "2026-09-25")[1].amendment, true);
assert.equal(p.dailyFilingItems(index, "2026-09-24").length, 0);
assert.throws(() => p.dailyFilingItems("<html>Access denied</html>", "2026-09-25"));
assert.deepEqual(p.settledDates(new Date("2026-09-27T20:00:00Z")), ["2026-09-25", "2026-09-24", "2026-09-23"]);
assert.deepEqual(p.settledDates(new Date("2026-09-28T01:00:00Z")), ["2026-09-25", "2026-09-24", "2026-09-23"], "Use SEC's Eastern calendar rather than UTC");
const DateTimeFormat = Intl.DateTimeFormat;
try {
  Intl.DateTimeFormat = function (_locale, options) { return new DateTimeFormat("en-US", options); };
  assert.deepEqual(p.settledDates(new Date("2026-09-27T20:00:00Z")), ["2026-09-25", "2026-09-24", "2026-09-23"], "Locale fallback must not silently skip SEC collection");
} finally { Intl.DateTimeFormat = DateTimeFormat; }
assert.throws(() => p.settledDates(new Date("invalid")));
assert.equal(p.parseAnnouncement({ ...item, title: "Example Raises $10M" }, "finsmes").company, "Example");
assert.equal(p.parseAnnouncement({ ...item, title: "Example announces US$5 billion valuation" }, "finsmes"), null);
assert.equal(p.parseAnnouncement({ ...item, title: "Healthtech startup Example lands US$5M seed funding" }, "finsmes").company, "Example");
assert.equal(p.parseAnnouncement({ ...item, title: "Example reports US$5M revenues" }, "finsmes"), null);
console.log("Daily-index, Eastern-date and broader-headline regression checks passed.");
