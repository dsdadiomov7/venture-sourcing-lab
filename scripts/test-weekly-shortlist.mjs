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
const evidence={source:record.source_url,website:"https://example.org/",evidenceUrl:"https://example.org/product",name:"Test Lead",customer:"Insurance brokers",product:"Benefits software",workflow:"Benefits enrollment"};
const chosen=liveShortlist([record,{...record,id:"two",company:"test lead",date:"2026-12-08"},{...record,company:"Old",date:"2026-12-06"},{...record,company:"Future",date:"2026-12-10"},{...record,company:"Late",stage:"Series D"},{...record,company:"Fake",kind:"pilot"},{...record,company:"Fund",kind:"sec_filing"},{...record,company:"Amended",amendment:true}],today,[evidence]);
assert.equal(chosen.signalCount,3);assert.equal(chosen.count,1);assert.equal(chosen.companies[0].date,"2026-12-08");assert.equal(chosen.companies[0].website,evidence.website);assert.equal(chosen.start,"2026-12-07");assert.equal(chosen.end,"2026-12-13");
assert.equal(liveShortlist([],today).count,0);assert.equal(liveShortlist([record],today).count,0);assert.equal(liveShortlist([record],today,[{...evidence,source:"https://wrong.example/"}]).count,0);
console.log("All 40 research scores, top ten, date boundaries, source eligibility and deduplication passed.");
