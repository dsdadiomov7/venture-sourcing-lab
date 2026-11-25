import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
import {Workbook, SpreadsheetFile} from '@oai/artifact-tool';

const root=process.argv[2];
const out=process.argv[3];
if(!root || !out)throw new Error('Pass the packet directory and output directory');
await fs.mkdir(out,{recursive:true});
const packet=JSON.parse(await fs.readFile(`${root}/review-packet.json`,'utf8'));
const audit=JSON.parse(await fs.readFile(`${root}/validation.json`,'utf8'));
const wb=Workbook.create();
const review=wb.worksheets.add('Review');
const evidence=wb.worksheets.add('Evidence');
const guide=wb.worksheets.add('Guide');
const ink='#172D46',muted='#53677C',amber='#FFF3CD',soft='#F1F5F9';
const link=(url,label)=>`=IFERROR(HYPERLINK("${url.replaceAll('"','""')}","${label}"),"${label}")`;
const header=(s,r)=>{s.getRange(r).format={fill:ink,font:{name:'Arial',size:11,bold:true,color:'#FFFFFF'},wrapText:true,verticalAlignment:'center',rowHeight:36};};
const title=(s,text)=>{s.getRange('A2').values=[[text]];s.getRange('A2').format.font={name:'Arial',size:17,bold:true,color:ink};s.getRange('A2').format.rowHeight=30;};
for(const s of [review,evidence,guide]){s.showGridLines=false;s.getRange('A1:L90').format.font={name:'Arial',size:11,color:ink};s.getRange('A1:L90').format.verticalAlignment='center';}
review.tabColor=ink;evidence.tabColor='#73909C';guide.tabColor='#A7B8C6';
title(review,'Unum capability review');
review.getRange('A3').values=[['50 companies from the October 9 archive. Read the Guide, then complete the yellow Public fit column.']];
review.getRange('A3').format.font.color=muted;
review.getRange('A4').values=[['Reviewed']];
review.getRange('B4').formulas=[['=COUNTIF(C8:C57,"High")+COUNTIF(C8:C57,"Medium")+COUNTIF(C8:C57,"Low")+COUNTIF(C8:C57,"Unknown")']];
review.getRange('B4').setNumberFormat('0" / 50"');
review.getRange('D4').values=[['Unum priority and notes are optional. Unknown is a valid answer.']];
review.getRange('A5').values=[['Rate capability fit separately from funding stage. Company links and evidence are supplied; no model predictions are shown.']];
review.getRange('A7:I7').values=[['Review ID','Company','Public fit (required)','Company description','Unum priority (optional)','Your notes (optional)','Company source','Industry as collected','Source group']];
[12,25,17,63,18,38,19,27,20].forEach((w,i)=>review.getRangeByIndexes(0,i,58,1).format.columnWidth=w);
const rows=packet.records.map(r=>[r.review_id,r.company,null,r.description_sourced?r.features.product_description:`Description not verified. ${r.description_gap}`,null,null,r.description_sourced?'Read company source':'Not verified',r.features.industry,r.source_group==='SEC-containing'?'SEC-containing':'News-only']);
review.getRange('A8:I57').values=rows;
review.getRange('A8:I57').format.wrapText=true;
review.getRange('A8:I57').format.rowHeight=98;
review.getRange('D8:F57').format.verticalAlignment='top';
review.tables.add('A7:I57',true,'UnumPublicFitReview').style='TableStyleLight1';
header(review,'A7:I7');
review.getRange('C8:C57').format.fill=amber;
review.getRange('E8:F57').format.fill=soft;
for(const r of ['C8:C57','E8:E57'])review.getRange(r).dataValidation={rule:{type:'list',values:['High','Medium','Low','Unknown']}};
review.getRange('C8:C57').conditionalFormats.add('notContainsBlanks',{format:{fill:'#E7F0EB'}});
review.getRange('G8:G57').format.font.color='#2457A7';
packet.records.forEach((r,i)=>{if(r.description_url)review.getCell(i+7,6).formulas=[[link(r.description_url,'Read company source')]];});
review.freezePanes.freezeRows(7);review.freezePanes.freezeColumns(2);

title(evidence,'Collected signals and source limitations');
evidence.getRange('A3').values=[['A Form D amount sold is cumulative securities sold, not a confirmed round size or proof of a current raise.']];
evidence.getRange('A4').values=[['Stages and amounts are collector fields. Contracts, purchase orders and late-stage rounds stay visible in this broad sample.']];
evidence.getRange('A6:K6').values=[['Review ID','Company','Source type','Evidence date','Stage as collected','Amount (millions)','Currency','Amount meaning','Headline / notice','Source','Identity / information gaps']];
const ev=[];const urls=[];
for(const r of packet.records)for(const f of r.funding_evidence){
ev.push([r.review_id,r.company,f.kind==='sec_filing'?'SEC Form D':'News',new Date(f.date+'T00:00:00Z'),f.stage_as_collected,f.amount_millions_as_collected,f.currency,f.amount_basis==='sec_amount_sold'?'Issuer-reported cumulative securities sold':f.amount_basis==='undisclosed'?'Not established by extraction':f.amount_basis||'Unverified',f.title,'Read original source',[r.identity_note,r.description_gap,r.event_note,f.note].filter(Boolean).join(' ')]);urls.push(f.source_url);}
const end=6+ev.length;
evidence.getRange(`A7:K${end}`).values=ev;
[12,25,19,15,21,18,12,36,65,21,82].forEach((w,i)=>evidence.getRangeByIndexes(0,i,end,1).format.columnWidth=w);
evidence.getRange(`A7:K${end}`).format.wrapText=true;evidence.getRange(`A7:K${end}`).format.rowHeight=126;
evidence.getRange(`H7:K${end}`).format.verticalAlignment='top';
evidence.getRange(`D7:D${end}`).setNumberFormat('mm/dd/yy');evidence.getRange(`F7:F${end}`).setNumberFormat('0.00');
evidence.tables.add(`A6:K${end}`,true,'UnumCollectedSignals').style='TableStyleLight1';header(evidence,'A6:K6');
urls.forEach((u,i)=>{evidence.getCell(i+6,9).formulas=[[link(u,'Read original source')]];});
evidence.getRange(`J7:J${end}`).format.font.color='#2457A7';
evidence.freezePanes.freezeRows(6);evidence.freezePanes.freezeColumns(2);

title(guide,'How to review');
guide.getRange('A4:B4').values=[['Field','Guidance']];header(guide,'A4:B4');
const guidance=[
['Your search scope','Back-office automation in insurance, related InsurTech, and AI companies in employee benefits. Look for a supported capability and a concrete application to Unum activities.'],
['High','The public evidence clearly supports a concrete insurance-automation, related InsurTech or employee-benefits AI use case relevant to Unum.'],
['Medium','A plausible application exists, but transfer to Unum activities or direct evidence is incomplete.'],
['Low','Enough evidence indicates no meaningful target use case. Provider / clinical care and P&C-only activity without supported transfer may fall here.'],
['Unknown','Evidence is insufficient to judge. A missing description is not automatically Low. Do not infer capabilities from a company name.'],
['Required: Public fit','Choose High, Medium, Low or Unknown in Review column C for every row. Use supplied descriptions and links. This is the label used to measure model performance.'],
['Optional: Unum priority','Column E is your internal priority for exploring the company. Consider vendor overlap, past diligence and current demand here. It may differ from public capability fit. Leave blank if you do not want to make this separate judgment.'],
['Optional: Your notes','Column F can explain your judgment, uncertainty or a source problem. Record URLs for additional evidence consulted. Keep private considerations separate from public evidence. Do not ask an AI to choose the ratings.'],
['Evidence gaps','32 descriptions are sourced from company websites. Eighteen exact issuer descriptions remain unverified. Use Unknown when the supplied material does not support a judgment; there is no need to research indefinitely.'],
['Funding is separate','Rate the capability even when the collected event is not eligible funding. Series B-or-earlier and recent funding remain search preferences, but this sample intentionally includes other event types and unknown stages.'],
['Sample','25 SEC-containing and 25 news-only companies were chosen by a fixed hash order after screening historical identities. They are new to this study review, not necessarily newly founded or high-quality investment targets.'],
['Dates','The collector snapshot is October 9, 2026, using signals dated July 12–October 9. Descriptions were checked October 13 (Pacific). Website evidence can be newer than the funding signal. This is an archived sample, not a live refresh.'],
['Editing','Fill the input columns only. Keep every row and its ID, company name and evidence. You may sort the whole table. If an identity looks wrong, record that in Your notes.'],
['After review','Save and upload the workbook here. We will freeze your labels, run the three frozen methods once, and report precision, recall, F1, ranking results, coverage and uncertainty. No terminal commands are needed.'],
['Study limits','One human reviewer. The target is now public capability fit, with internal priority separate, so absolute results are not a controlled comparison with the earlier review. Some company identities remain unresolved.'],
['Preparation note','An extra identity-search query was made for Arceus beyond the two-query limit. It produced no usable description. The protocol deviation is logged; no row was replaced and no company was scored.'],
['Review minutes (optional)',null],
['Packet SHA-256',audit.packet_sha256]
];
guide.getRange(`A5:B${4+guidance.length}`).values=guidance;
guide.getRange('A1:A23').format.columnWidth=29;guide.getRange('B1:B23').format.columnWidth=110;
guide.getRange('A5:B22').format.wrapText=true;guide.getRange('A5:B22').format.rowHeight=62;
guide.getRange('A5:A22').format.font.bold=true;
guide.getRange('B21').format.fill=soft;guide.getRange('B21').dataValidation={rule:{type:'decimal',operator:'greaterThanOrEqual',formula1:0}};
guide.getRange('B22').format.font={name:'Arial',size:10,color:muted};

review.getRange('C8').values=[['Unknown']];assert.equal(review.getRange('B4').values[0][0],1);
review.getRange('E9').values=[['High']];assert.equal(review.getRange('B4').values[0][0],1);
review.getRange('C8').clear({applyTo:'contents'});review.getRange('E9').clear({applyTo:'contents'});
wb.recalculate();
assert.equal(review.getRange('B4').values[0][0],0);
assert.equal(review.getRange('C8:C57').values.flat().filter(Boolean).length,0);
assert.equal(review.getRange('E8:F57').values.flat().filter(Boolean).length,0);
console.log((await wb.inspect({kind:'table',range:'Review!A4:D10',include:'values,formulas',tableMaxRows:7,tableMaxCols:4,maxChars:1800})).ndjson);
console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:20},summary:'formula error scan'})).ndjson);
for(const [s,r] of [['Review','A1:F11'],['Evidence','A1:F9'],['Evidence','G6:K8'],['Guide','A1:B12'],['Guide','A13:B22']]){
const preview=await wb.render({sheetName:s,range:r,scale:1.3,format:'png'});
await fs.writeFile(`${out}/${s.toLowerCase()}-${r.replace(':','-')}.png`,new Uint8Array(await preview.arrayBuffer()));}
const xlsx=await SpreadsheetFile.exportXlsx(wb);
await xlsx.save(`${out}/Unum_Public_Capability_Review_50.xlsx`);
await fs.writeFile(`${out}/workbook-check.json`,JSON.stringify({review_rows:50,blank_public_labels:50,blank_optional_priority:50,completion_formula_checked:true,optional_priority_does_not_increment_completion:true,packet_sha256:audit.packet_sha256},null,2));
console.log('Workbook created with 50 blank public-fit labels.');
