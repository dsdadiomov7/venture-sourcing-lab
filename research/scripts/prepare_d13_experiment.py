"""Validate D13 unchanged; prepare development-only 80-company comparison."""
import json,hashlib,shutil
from pathlib import Path
from collections import Counter
from sklearn.model_selection import StratifiedKFold
R=Path(__file__).resolve().parents[1];O=R/'outputs/d13_setup_2026-11-11';U=Path('/workspace/scratch/31b01e5af9bd/upload/d13-review-answers.json');P=R/'outputs/d13_workflow_review_2026-11-11/review-packet.json';D=R/'outputs/development68_setup_2026-11-09/operating-dataset.json'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):(O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
PATTERNS={
'leave_workflow':r'\b(leave|return to work|absence)\b',
'benefits_workflow':r'\b(benefits administration|benefits enrollment|employee benefits|benefits systems|enrollment changes)\b',
'disability_or_life':r'\b(disability|life insurance|life and health|life health|income protection)\b',
'pc_market':r'\b(property and casualty|p c insurance|motor claims|auto insurers|automotive insurance|commercial property insurance)\b',
'provider_market':r'\b(healthcare provider|healthcare providers|clinical documentation|patient intake|post acute|hospital|hospitals)\b',
'health_plan_market':r'\b(health plans|health plan|prior authorization|utilization management)\b',
'document_workflow':r'\b(records|documentation|forms|documents|claims|reconciliation)\b'}
def main():
 if O.exists():raise ValueError('Preserve frozen setup')
 p=read(P);a=read(U);h=p.pop('packet_sha256');assert hashlib.sha256(json.dumps(p,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()==h
 assert a['version']==p['version'] and a['packet_sha256']==h;by={x['review_id']:x for x in a['answers']};assert len(by)==len(a['answers'])==len(p['records'])==12
 for r in p['records']:
  x=by[r['review_id']];assert r['company']==x['company'] and isinstance(x['reviewer_note'],str)
  assert all(x[f] in ['High','Medium','Low','Unknown'] for f in ['capability_fit','strategic_priority'])
 assert all(x['capability_fit']!='Unknown' for x in a['answers'])
 old=read(D)['records'];records=[dict(review_id=r['review_id'],company=r['company'],group_id=r['group_id'],batch='prior68',evidence_description=r['evidence_description'],applicability=r['applicability']) for r in old]
 for r in p['records']:records.append(dict(review_id=r['review_id'],company=r['company'],group_id='d13:'+r['company'].lower(),batch='D13',evidence_description=r['evidence_description'],applicability=by[r['review_id']]['capability_fit']))
 assert len(records)==80==len({r['review_id'] for r in records})==len({r['group_id'] for r in records})
 O.mkdir();shutil.copyfile(U,O/'raw-answers.json');save('frozen-labels.json',dict(labels_frozen=True,complete=True,packet_sha256=h,packet_file_sha256=sha(P),raw_sha256=sha(U),answers=a['answers']))
 save('label-summary.json',dict(n=12,capability=dict(Counter(x['capability_fit'] for x in a['answers'])),priority=dict(Counter(x['strategic_priority'] for x in a['answers'])),agreements=sum(x['capability_fit']==x['strategic_priority'] for x in a['answers']),labels_changed=False,notes_used_as_features=False))
 save('dataset.json',dict(status='development_only',target='capability_fit for D13, original applicability for prior68; prior labels preserved',predictor_allowlist=['evidence_description'],records=records));folds=[]
 for seed in range(20261111,20261116):
  for fold,(tr,va) in enumerate(StratifiedKFold(4,shuffle=True,random_state=seed).split(records,[x['applicability'] for x in records])):
   folds.append(dict(seed=seed,fold=fold,train_ids=[records[i]['review_id'] for i in tr],validation_ids=[records[i]['review_id'] for i in va]))
 save('folds.json',dict(assignments=folds))
 save('protocol.json',dict(methods=['baseline','quarter_indicators','workflow_indicators'],workflow_patterns=PATTERNS,workflow_weight=.25,workflow_scope='Each indicator is a regex presence feature in the sourced evidence description; not an exclusion rule.',target='Operating capability relevance. Do not merge Unum priority into this target.',classifier=dict(C=1,class_weight='balanced',solver='lbfgs',max_iter=2000,random_state=20261021),vectorizer=dict(stop_words='english',strip_accents='unicode',sublinear_tf=True,ngram_range=[1,2]),fold_policy='Five fixed seeds, four folds each; same 60/20 train/validation splits for every method. Unique affiliated groups, fold-local vocabulary and IDF. No test labels or notes.',ranking='Expected ties, linear gains 0/1/3, rank P(Medium)+3P(High). Within-fold P@10 and NDCG@10; macro F1 from all out-of-fold predictions per seed.',decision='Report all three methods; no parameter search, no threshold tuning, no deployment. Prefer workflow candidate for future independent test only if mean macro F1 AND within-fold NDCG@10 exceed both comparators.',limitations=['Adaptive development after examining H12 and D13 labels, not independent validation.','D13 purposively sampled; all five High companies already familiar to reviewer.','Agreement of both targets on 12 examples does not establish equivalent labels generally.','Older development labels may still mix capability and strategic preferences.','No causal improvement claim versus earlier 68-company metrics: populations and splits changed.'],input_sha256={str(x.relative_to(R)):sha(x) for x in [P,D,Path(__file__)]},dataset_sha256=sha(O/'dataset.json'),folds_sha256=sha(O/'folds.json'),prior_indicator_script_sha256=sha(R/'scripts/compare_operating68.py'),protected_test_policy='No H12 or other historical test rows used for training, selection of hyperparameters, or re-scoring. H12 failure informed only the stated development hypothesis.'))
 print(read(O/'label-summary.json'))
if __name__=='__main__':main()
