"""Record the second submitted R2 workbook without overwriting the first test.

Default: verify the saved revision against original labels and frozen predictions.
With --extract and --workbook: import an artifact-tool extraction of the revised
workbook. The workbook is read only to hash its bytes; it is never edited.
"""
import argparse
import copy
import csv
import hashlib
import json
from pathlib import Path
import re

import numpy as np
from evaluate_r2_holdout import classify, rank_metrics

ROOT=Path(__file__).resolve().parents[1]
ORIGINAL=ROOT/'data/labels/r2_2026-10-06.json'
REVISED=ROOT/'data/labels/r2_2026-10-06-revision-2.json'
INITIAL=ROOT/'outputs/r2_holdout_2026-10-06'
OUT=ROOT/'outputs/r2_revision_2026-10-06'

REVIEW={
 'R2-001': {'status':'replacement_link_verified','note':'Miter company release dated September 30, 2026 supports Series B financing. Broken-link issue resolved.','sources':['https://www.prnewswire.com/news-releases/miter-the-ai-platform-for-construction-raises-40-million-for-the-built-world-302893778.html']},
 'R2-012': {'status':'replacement_recorded_verification_open','note':'Numeral link replaced by PitchBook profile. Page could not be retrieved. Numerant identity, stage and High-relevance rationale remain unverified.','sources':['https://pitchbook.com/profiles/company/1513059-04#overview']},
 'R2-018': {'status':'replacement_link_verified_rationale_open','note':'Replacement article and company release support mutex Series A on September 30, 2026. Reze assists medical institutions with claims preparation/checking. This is assistant-sourced evidence, not a human-written rationale or proof of an insurer-side buyer.','sources':['https://www.thesaasnews.com/news/mutex-co-ltd-raises-281-6m-series-a/','https://prtimes.jp/main/html/rd/p/000000021.000133022.html']},
 'R2-027': {'status':'stage_conflict_resolved','note':'Series A changed to Seed, consistent with the linked article reporting a September 23, 2026 seed round.','sources':['https://www.thesaasnews.com/news/usawa-raises-3m-seed/']},
 'R2-033': {'status':'logical_conflict_resolved_verification_open','note':'Financing evidence changed from Unclear to Venture round. This removes the label inconsistency with recent financing Yes. The event and date have not been independently verified.','sources':['https://pitchbook.com/profiles/company/1510590-52']},
 'R2-049': {'status':'replacement_recorded_verification_open','note':'Automotive article replaced with Acuitive-named Fundz URL; stage changed from Unknown to Seed. Page could not be retrieved, so stage, event and date remain unverified.','sources':['https://app.fundz.net/fundings/acuitive-technologies-funding-round-8aa6e6']},
}

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def dump(path,data):
 path.parent.mkdir(parents=True,exist_ok=True)
 path.write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+'\n')

def main():
 p=argparse.ArgumentParser();p.add_argument('--extract',type=Path);p.add_argument('--workbook',type=Path);a=p.parse_args()
 original=json.loads(ORIGINAL.read_text())
 if a.extract:
  assert a.workbook and a.workbook.exists()
  ext=json.loads(a.extract.read_text());updated=ext['updated']
  rows=[r for r in updated['Review'] if str(r[0]).startswith('R2-')]
  by={r[0]:r for r in rows};assert len(rows)==len(by)==50
  assert set(by)=={r['review_id'] for r in original['records']}
  assert all(c['sheet']=='Review' and c['col'] in [6,7,9] for c in ext['changes'])
  protocol=json.loads((ROOT/'outputs/r2_review_2026-10-06/protocol.json').read_text())
  revised=copy.deepcopy(original)
  for r in revised['records']:
   row=by[r['review_id']];assert row[1]==r['company']
   new=dict(zip(['relevance','funding_stage','financing_evidence','recent_financing','reason_or_link'],row[4:9]))
   assert new['relevance']==r['labels_original']['relevance']
   assert new['funding_stage'] in protocol['stage_categories']
   assert new['financing_evidence'] in protocol['financing_categories']
   assert new['recent_financing'] in ['Yes','No','Unknown'] and new['reason_or_link']
   r['labels_original']=new
   r['reason_is_url_only']=bool(re.fullmatch(r'https?://\S+',new['reason_or_link'].strip()))
   r['initial_quality_flags']=r.pop('quality_flags')
   r['quality_flags']=['No written product/buyer rationale; URL only.'] if r['reason_is_url_only'] else []
   if r['review_id'] in REVIEW:r['revision_review']=REVIEW[r['review_id']]
   r['factual_verification']='Not comprehensively verified; targeted revision checks recorded separately.'
  revised.update({'dataset_role':'post_test_user_correction_sensitivity','source_workbook':a.workbook.name,'source_workbook_sha256':sha(a.workbook),'source_library_file_id':'libfile_0d00e682c66c8191a94977ea9527550a','supersedes_for_current_labels':str(ORIGINAL.relative_to(ROOT)),'initial_labels_sha256':sha(ORIGINAL),'changes_from_first_submission':ext['changes'],'revision_date_pacific':'2026-10-06','policy':'Preserve first-submission labels and initial held-out results. These are post-result reviewer corrections, not a new independent test. No model fitting or feature changes.'})
  dump(REVISED,revised)
 else:revised=json.loads(REVISED.read_text())
 assert revised['initial_labels_sha256']==sha(ORIGINAL)
 by={r['review_id']:r for r in revised['records']};old={r['review_id']:r for r in original['records']}
 assert all(by[k]['relevance_grade']==old[k]['relevance_grade'] for k in by)
 pred=list(csv.DictReader((INITIAL/'predictions.csv').open()))
 assert len(pred)==len({r['review_id'] for r in pred})==50 and set(by)=={r['review_id'] for r in pred}
 known=[r for r in pred if by[r['review_id']]['relevance_grade'] is not None]
 y=np.asarray([by[r['review_id']]['relevance_grade'] for r in known]);classes=['Low','Medium','High']
 initial=json.loads((INITIAL/'metrics.json').read_text());models={}
 for name,col,score in [('Trained classifier','classifier_label','classifier_score'),('Keyword baseline','keyword_label','keyword_score')]:
  result=classify(y,np.asarray([classes.index(r[col]) for r in known]))
  assert result==initial['models'][name]['classification']
  ranks=[rank_metrics(y.tolist(),[float(r[score]) for r in known],k) for k in [10,20]]
  assert ranks==initial['models'][name]['ranking']
  models[name]={'classification':result,'ranking':ranks}
 change_rows={c['row'] for c in revised['changes_from_first_submission']}
 result={'status':'post_test_correction_sensitivity','total':50,'known':48,'unknown':2,'changed_cells':len(revised['changes_from_first_submission']),'changed_rows':len(change_rows),'relevance_changes':0,'model_features_changed':False,'trained_or_tuned':False,'classification_and_ranking_equal_initial':True,'models':models,'checks':REVIEW,'url_only_reason_count':sum(r['reason_is_url_only'] for r in revised['records']),'provenance':{'original_labels_sha256':sha(ORIGINAL),'revised_labels_sha256':sha(REVISED),'frozen_predictions_sha256':sha(INITIAL/'predictions.csv'),'initial_metrics_sha256':sha(INITIAL/'metrics.json'),'source_workbook_sha256':revised['source_workbook_sha256']}}
 dump(OUT/'comparison.json',result)
 lines=['# R2 reviewer corrections','', 'October 6, 2026. Seven cells changed across six companies: four source/reason cells, two stage labels, and one financing-evidence label. All 50 relevance labels, all recency labels, company descriptions and the Evidence/Guide sheets are unchanged.','',
 'The original held-out report remains intact. Recomputed classification and ranking metrics using the original saved predictions match exactly. No training, threshold changes or new model features were used. This is a post-result correction check, not a second independent experiment.','',
 '| Measure | Classifier | Keywords | Change |','|---|---:|---:|---|',
 '| Precision, Medium/High | 48.3% | 100.0% | None |','| Recall, Medium/High | 87.5% | 25.0% | None |','| Binary F1 | 62.2% | 40.0% | None |','| Macro F1, three classes | 32.9% | 33.6% | None |','| Precision@10, known-label pool | 90.0% | 56.4% | None |','',
 '48 known labels and two unknowns; ranking averages keyword score ties. These estimates describe this small single-reviewer sample. The classifier finds more relevant cases but still produces false positives and confuses Medium with High.','',
 '| Company | Revision check |','|---|---|']
 for rid,v in REVIEW.items():lines.append(f"| {by[rid]['company']} | {v['note']} |")
 lines+=['',f"{result['url_only_reason_count']} rows now contain only a URL in the reason field. Numerant and mutex still lack a reviewer-written relevance explanation. Links supplied by the reviewer are retained even when the page could not be retrieved. No relevance judgments were fabricated or silently corrected.",'',
 '## Source checks','', 'Retrieved October 6, 2026. Only Miter, mutex and Usawa were substantively checked; the remainder are not independently validated.']
 for rid in ['R2-001','R2-018','R2-027']:
  for url in REVIEW[rid]['sources']:lines.append(f"- {by[rid]['company']}: {url}")
 lines+=['','## Next step','','Clarify Numerant’s business and the reviewer’s High-relevance reason. Preserve original test results; resolve entity uncertainty before reusing that row for training. Continue model-development comparisons using a new untouched test set for any tuned model.','',
 'Reproduce: `python research/scripts/record_r2_revision.py`. This uses the saved revised labels and original predictions, and asserts exact metric equality. The original workbook remains unchanged.','']
 (OUT/'report.md').write_text('\n'.join(lines))
 print(json.dumps({k:result[k] for k in ['changed_cells','changed_rows','relevance_changes','classification_and_ranking_equal_initial','url_only_reason_count']}))

if __name__=='__main__':main()
