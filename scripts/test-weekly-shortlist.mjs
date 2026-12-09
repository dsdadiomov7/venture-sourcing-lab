import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import ts from "typescript";

function loadModule(name, overrides = {}) {
  const path = new URL("../lib/shortlist/" + name + ".ts", import.meta.url);
  const built = ts.transpileModule(readFileSync(path, "utf8"), { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022, esModuleInterop:true } });
  const mod = { exports: {} }, load = createRequire(path);
  new Function("require", "module", "exports", built.outputText)(id => overrides[id] ?? load(id), mod, mod.exports);
  return mod.exports;
}
const scorer = loadModule("score");
const { studyList, liveShortlist } = loadModule("rank", { "./score": scorer, "./evidence": loadModule("evidence") });
const expected = ["CorVita","Recoop Disaster Insurance","Matters AI","Neem","Orchestra Health Technologies","Inqase","Apricity Robotics","Q.security","Acorda","Good Heat"];
assert.deepEqual(studyList.companies.map(c=>c.name), expected);
const frozen = JSON.parse(readFileSync(new URL("../lib/shortlist/november.json",import.meta.url)));
const fixture = JSON.parse(readFileSync(new URL("./fixtures/weekly-reference-scores.json",import.meta.url)));
assert.equal(fixture.length,40);
for (const {website,score} of fixture) {
  const row=frozen.find(c=>c.website===website);
  assert.ok(Math.abs(scorer.workflowScore(row.evidence)-score)<1e-10,website);
}
const record={company:"Test Lead",stage:"Seed",sector:"Insurance",summary:"Software for insurance brokers",kind:"announcement",date:"2026-12-07",source_url:"https://example.org/round",id:"news:one"};
const today=new Date("2026-12-09T12:00:00Z");
const evidence={announcementDate:"2026-12-07",announcementUrl:"https://example.org/news",source:record.source_url,website:"https://example.org/",evidenceUrl:"https://example.org/product",name:"Test Lead",customer:"Insurance brokers",product:"Benefits software",workflow:"Benefits enrollment"};
const chosen=liveShortlist([record,{...record,id:"two",company:"test lead",date:"2026-12-08"},{...record,company:"Old",date:"2026-12-06"},{...record,company:"Future",date:"2026-12-10"},{...record,company:"Late",stage:"Series D"},{...record,company:"Fake",kind:"pilot"},{...record,company:"Fund",kind:"sec_filing"},{...record,company:"Amended",amendment:true}],today,[evidence]);
assert.equal(chosen.signalCount,3);assert.equal(chosen.count,1);assert.equal(chosen.companies[0].date,"2026-12-08");assert.equal(chosen.companies[0].website,evidence.website);assert.equal(chosen.start,"2026-12-07");assert.equal(chosen.end,"2026-12-13");
assert.equal(liveShortlist([],today).count,0);assert.equal(liveShortlist([record],today).count,0);assert.equal(liveShortlist([record],today,[{...evidence,source:"https://wrong.example/"}]).count,0);
console.log("All 40 research scores, top ten, date boundaries, source eligibility and deduplication passed.");

const {isFinding} = loadModule("evidence");
const recent = {...evidence, customerName:"Gusto", customerStoryUrl:"https://example.org/gusto"};
const late = {...evidence,source:"https://example.org/kernel-round",name:"Kernel",website:"https://kernel.example",announcementDate:"2026-12-01"};
const priorNews = {...record, id:"older", date:"2026-12-01", discoveredAt:"2026-12-09T13:20:00Z", source_url:late.source};
const pending = {...evidence,name:"Unknown date",website:"https://undated.example",source:"https://example.org/no-date"};
delete pending.announcementDate; delete pending.announcementUrl;
const excluded={source:"https://example.org/reservation",name:"Reservation",exclusion:"not-financing",exclusionUrl:"https://example.org/release"};
const split=liveShortlist([record,priorNews,{...record,source_url:pending.source},{...record,source_url:excluded.source}],today,[recent,late,pending,excluded]);
assert.equal(split.count,1);assert.equal(split.companies[0].customerName,"Gusto");
assert.equal(split.earlier[0].name,"Kernel");assert.equal(split.earlier[0].discoveredOn,"2026-12-09");
assert.equal(split.pending[0].name,"Unknown date");assert.equal(split.excludedSignals,1);
assert.ok([recent,late,pending,excluded].every(isFinding));
assert.ok(!isFinding({...evidence,announcementDate:"2026-02-30"}));
assert.ok(!isFinding({...pending,customerName:"Unverified"}));
assert.ok(!isFinding({...pending,announcementDate:"2026-12-08"}));
console.log("Issuer dates, first discovery, legacy evidence, customer provenance and exclusions passed.");

const founder = { name: "Test Founder", linkedinUrl: "https://www.linkedin.com/in/test-founder", sourceUrl: "https://example.org/team" };
const withFounder = { ...evidence, founders: [founder] };
assert.ok(isFinding(withFounder));
for (const linkedinUrl of ["https://linkedin.com.evil.test/in/name", "https://linkedin.com/company/example", "https://bad@linkedin.com/in/name", "http://linkedin.com/in/name"]) {
  assert.equal(isFinding({ ...evidence, founders: [{ ...founder, linkedinUrl }] }), false);
}
assert.equal(isFinding({ ...evidence, founders: [{ ...founder, sourceUrl: "" }] }), false);
const ranked = liveShortlist([record], today, [withFounder]).companies[0];
assert.deepEqual(ranked.founders, [founder]);
assert.equal(ranked.score, chosen.companies[0].score);
console.log("Founder verification fields and score independence passed.");
