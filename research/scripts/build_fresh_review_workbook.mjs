import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {Workbook, SpreadsheetFile} from '@oai/artifact-tool';

const root=process.argv[2] || path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../outputs/final_review_2026-10-09');
const out=process.argv[3] || path.join(root,'workbook');
await fs.mkdir(out,{recursive:true});
const packet=JSON.parse(await fs.readFile(`${root}/review-packet.json`,'utf8'));
const validation=JSON.parse(await fs.readFile(`${root}/validation.json`,'utf8'));
const wb=Workbook.create();
const review=wb.worksheets.add('Review');
const evidence=wb.worksheets.add('Evidence');
const guide=wb.worksheets.add('Guide');
const ink='#172D46', muted='#56677A', amber='#FFF3CD', pale='#F1F5F9', blue='#2457A7';
const header=(s,address)=>{s.getRange(address).format={fill:ink,font:{name:'Arial',size:11,bold:true,color:'#FFFFFF'},horizontalAlignment:'center',verticalAlignment:'center',wrapText:true,rowHeight:36};};
// Excel evaluates the native hyperlink. The authoring renderer returns a diagnostic
// string for this function, so supply the same friendly text for its preview/cache.
const hyperlink=(u,label)=>{const f=`HYPERLINK("${u.replaceAll('"','""')}","${label}")`;return `=IFERROR(${f},"${label}")`;};
for(const s of [review,evidence,guide]){s.showGridLines=false;s.getRange('A1:L100').format.font={name:'Arial',size:11,color:ink};s.getRange('A1:L100').format.verticalAlignment='center';}
review.tabColor=ink;guide.tabColor='#91A3B5';
review.getRange('A2').values=[['Venture Sourcing Lab — fresh company review']];review.getRange('A2').format.font={name:'Arial',size:16,bold:true,color:ink};
review.getRange('A3').values=[['50 companies · 25 SEC-containing / 25 news-only · Evidence checked October 9, 2026']];review.getRange('A3').format.font.color=muted;
review.getRange('A4').values=[['Reviewed']];
review.getRange('B4').formulas=[['=COUNTIF(C8:C57,"Low")+COUNTIF(C8:C57,"Medium")+COUNTIF(C8:C57,"High")+COUNTIF(C8:C57,"Unknown")']];
review.getRange('B4').setNumberFormat('0" / 50"');
review.getRange('D4').values=[['Choose a relevance label in column C. Notes and funding checks are optional.']];
review.getRange('A5').values=[['Read the Guide first. Missing information can receive Unknown. Keep all 50 rows.']];
review.getRange('A7:I7').values=[['Review ID','Company','Your relevance','Company description — excerpt','Your notes','Company source','Funding eligibility','Funding source','Industry as collected']];
const widths=[12,28,16,58,30,18,23,18,26];widths.forEach((w,i)=>review.getRangeByIndexes(0,i,58,1).format.columnWidth=w);
header(review,'A7:I7');
const rows=packet.records.map(r=>[r.review_id,r.company,null,r.description_sourced?r.features.product_description:'Description not verified. See the filing / announcement and Evidence tab.',null,r.description_sourced?'Company source':'Not verified',null,'Funding source',r.features.industry]);
review.getRange('A8:I57').values=rows;
review.getRange('A8:I57').format.wrapText=true;review.getRange('A8:I57').format.rowHeight=68;
review.getRange('D8:E57').format.verticalAlignment='top';
review.getRange('C8:C57').format.fill=amber;review.getRange('E8:E57').format.fill=amber;review.getRange('G8:G57').format.fill=amber;
review.getRange('C8:C57').dataValidation={rule:{type:'list',values:['Low','Medium','High','Unknown']}};
review.getRange('G8:G57').dataValidation={rule:{type:'list',values:['Supported early round','Later / public','Other financing / event','Unknown']}};
review.getRange('C8:C57').conditionalFormats.add('notContainsBlanks',{format:{fill:'#EAF0F6'}});
review.getRange('F8:H57').format.font.color=blue;
packet.records.forEach((r,i)=>{
  if(r.description_url)review.getCell(i+7,5).formulas=[[hyperlink(r.description_url,'Read description')]];
  const primary=[...r.funding_evidence].sort((a,b)=>a.date.localeCompare(b.date)).at(-1);
  review.getCell(i+7,7).formulas=[[hyperlink(primary.source_url,'Read funding source')]];
});
review.tables.add('A7:I57',true,'FreshCompanyReview').style='TableStyleLight1';
review.freezePanes.freezeRows(7);review.freezePanes.freezeColumns(2);

evidence.getRange('A2').values=[['Funding evidence and information gaps']];evidence.getRange('A2').format.font={name:'Arial',size:16,bold:true,color:ink};
evidence.getRange('A3').values=[['Amounts and stages below are collector fields. A Form D amount sold is not a confirmed round size or proof of a current raise.']];
evidence.getRange('A4').values=[['The source frame contains unprocessed filings. Missing descriptions and funding stages remain visible. No relevance labels are supplied.']];
evidence.getRange('A6:L6').values=[['Review ID','Company','Source type','Evidence date','Stage as collected','Amount (millions)','Currency','Amount meaning','First sale date','Headline / notice','Source','Identity / information gaps']];
const ev=[];
for(const r of packet.records)for(const f of r.funding_evidence)ev.push([r.review_id,r.company,f.kind==='sec_filing'?'SEC Form D':'News announcement',new Date(f.date+'T00:00:00Z'),f.stage_as_collected,f.amount_millions_as_collected,f.currency,f.amount_basis==='sec_amount_sold'?'Issuer-reported cumulative securities sold; not round size':f.amount_basis||'Unverified headline extraction',f.first_sale_date?new Date(f.first_sale_date+'T00:00:00Z'):null,f.title,'Read source',[r.identity_note,r.description_gap,f.note].filter(Boolean).join(' ')]);
const last=6+ev.length;
evidence.getRange(`A7:L${last}`).values=ev;
const ew=[12,28,22,16,24,19,11,44,16,62,18,72];ew.forEach((w,i)=>evidence.getRangeByIndexes(0,i,last,1).format.columnWidth=w);
header(evidence,'A6:L6');evidence.getRange(`A7:L${last}`).format.wrapText=true;evidence.getRange(`A7:L${last}`).format.rowHeight=90;
evidence.getRange(`H7:L${last}`).format.verticalAlignment='top';
evidence.getRange(`D7:D${last}`).setNumberFormat('mm/dd/yy');evidence.getRange(`I7:I${last}`).setNumberFormat('mm/dd/yy');evidence.getRange(`F7:F${last}`).setNumberFormat('0.00');
let n=6;for(const r of packet.records)for(const f of r.funding_evidence)evidence.getCell(n++,10).formulas=[[hyperlink(f.source_url,'Read source')]];
evidence.tables.add(`A6:L${last}`,true,'CollectedEvidence').style='TableStyleLight1';evidence.freezePanes.freezeRows(6);evidence.freezePanes.freezeColumns(2);

guide.getRange('A2').values=[['How to review']];guide.getRange('A2').format.font={name:'Arial',size:16,bold:true,color:ink};
guide.getRange('A4:B4').values=[['Item','Guidance']];header(guide,'A4:B4');
const guidance=[
 ['What you are judging','Relevance to life and health insurance: underwriting, claims, fraud, policy administration, insurance distribution, payer operations, benefits, disability, absence management and return to work.'],
 ['High','The supplied evidence explicitly supports a core life / health insurer, health-plan or insurance distribution workflow.'],
 ['Medium','The supplied evidence supports an adjacent benefits, disability or return-to-work capability with a plausible insurance application.'],
 ['Low','The evidence describes a clearly unrelated business, generic AI, property/casualty-only insurance, or general hospital / clinical care or products without supported life / health insurance use.'],
 ['Unknown','There is not enough evidence to judge. Do not infer customers or capabilities from the company name. Missing evidence is different from clearly unrelated activity.'],
 ['Which evidence to use','Use the description excerpt, collected industry, and announcement headline / filing. Links help verify the source and identity. If your decision requires extra business information, choose Unknown and explain it in Your notes so the evidence can be investigated separately.'],
 ['Required input','Choose one label for every company in Review column C. Do not delete, reorder the IDs, replace rows, or overwrite the source text. Ordinary whole-table sorting is fine.'],
 ['Optional notes','Use column E for uncertainty, source problems, and your reason. Do not ask a model to produce the labels. Model predictions are absent from this workbook.'],
 ['Funding is separate','Use column G only for financing eligibility. A recent filing, offering target, purchase order, acquisition, or debt financing does not by itself establish a recently completed Series B-or-earlier equity round.'],
 ['Supported early round','The linked evidence supports a recent pre-seed, seed, Series A or Series B equity financing. This does not automatically make the company relevant.'],
 ['Later / public','Evidence supports Series C or later, or a public company. Use Unknown if the stage or status cannot be established.'],
 ['Other financing / event','The item concerns debt, project finance, purchase orders, acquisition financing, or another event outside the early-stage equity target.'],
 ['Unknown funding','Stage, event type or completion is not established. SEC Form D often leaves the venture round stage unspecified. Leave uncertain amounts and open-raise status unconfirmed.'],
 ['Date window','The collector snapshot is October 9, 2026. Selection uses evidence dated July 12–October 9, 2026 inclusive. A filing date can be much later than the first sale date.'],
 ['Sample scope','50 deterministic selections: 25 SEC-containing and 25 news-only. Companies already used in development were excluded by known identities. Broad-source sampling includes companies outside your thesis.'],
 ['Information coverage','40 rows have short excerpts from a matched company website or company LinkedIn page. 10 have no verified description. Some excerpts are complete headings; a link provides context.'],
 ['Collector coverage','983 stored events; 824 visible company entries at the snapshot. 80 SEC filings remained unprocessed. This is a test of the collected candidate pool, not complete coverage of the venture market.'],
 ['Reviewers','One independent human labeling pass by you. There is no second reviewer or inter-reviewer agreement estimate.'],
 ['After review','Save this workbook and upload it back here. Labels will be frozen before the one-time model comparison. Precision, recall, macro-F1 and ranking results will be reported with uncertainty and sample limitations.'],
 ['Time spent (optional)','Enter your total review minutes in B25. This records elapsed analyst effort, not proven time saved.'],
 ['Total review minutes',null],
 ['Packet identity',validation.packet_sha256]
];
guide.getRange(`A5:B${4+guidance.length}`).values=guidance;guide.getRange(`A5:B${4+guidance.length}`).format.wrapText=true;
guide.getRange(`A1:A${4+guidance.length}`).format.columnWidth=28;guide.getRange(`B1:B${4+guidance.length}`).format.columnWidth=116;
for(let i=0;i<guidance.length;i++)guide.getRange(`A${i+5}:B${i+5}`).format.rowHeight=[5,6,8,15,16,18].includes(i)?63:46;
guide.getRange('A5:A26').format.font.bold=true;guide.getRange('B25').format.fill=amber;guide.getRange('B25').dataValidation={rule:{type:'decimal',operator:'greaterThanOrEqual',formula1:0}};
guide.getRange('B26').format.font={name:'Arial',size:10,color:muted};
// A disposable input change verifies the completion formula, then restores the blank packet.
review.getRange('C8').values=[['Unknown']];assert.equal(review.getRange('B4').values[0][0],1);
review.getRange('C8').clear({applyTo:'contents'});
wb.recalculate();
assert.equal(review.getRange('B4').values[0][0],0);
assert.equal(review.getRange('C8:C57').values.flat().filter(Boolean).length,0);
assert.equal(review.getRange('A8:A57').values.flat().length,50);
console.log((await wb.inspect({kind:'table',range:'Review!A7:F10',include:'values,formulas',tableMaxRows:4,tableMaxCols:6,maxChars:2000})).ndjson);
console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:20},summary:'formula error scan'})).ndjson);
for(const [s,r] of [['Review','A1:F11'],['Evidence','A1:F10'],['Guide','A1:B12'],['Review','F6:I10'],['Evidence','G6:L9']]){
 const b=await wb.render({sheetName:s,range:r,scale:1.5,format:'png'});
 await fs.writeFile(`${out}/${s.toLowerCase()}-${r.replace(':','-')}-preview.png`,new Uint8Array(await b.arrayBuffer()));
}
const xlsx=await SpreadsheetFile.exportXlsx(wb);await xlsx.save(`${out}/Venture_Sourcing_Fresh_Review_50.xlsx`);
await fs.writeFile(`${out}/workbook-check.json`,JSON.stringify({review_rows:50,evidence_rows:ev.length,blank_relevance_labels:50,completion_formula_checked:true,packet_sha256:validation.packet_sha256},null,2));
console.log(`${out}/Venture_Sourcing_Fresh_Review_50.xlsx`);
