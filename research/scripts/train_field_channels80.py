"""Run the previously specified development candidate once; preserve first results."""
import json, hashlib, warnings
from pathlib import Path
import numpy as np
import sklearn, scipy
from scipy.sparse import csr_matrix,hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.exceptions import ConvergenceWarning
from compare_operating68 import features
from compare_refreshed80 import measure
R=Path(__file__).resolve().parents[1];ROOT=R.parent
O=R/'outputs/field_channels80_2026-11-16'
S=R/'outputs/refreshed80_error_audit_2026-11-16/next-experiment.json'
B=R/'outputs/refreshed80_comparison_2026-11-16'
CL=['Low','Medium','High']
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(O/n).write_text(json.dumps(v,indent=2,allow_nan=False)+'\n')
def summary(records,prior):
 # Existing metric implementation expects all four original arms.
 # Substitute only the refreshed indicator arm, then extract only that arm.
 retained=[r for r in prior if (r['version'],r['method'])!=('refreshed','quarter_indicators')]
 adapted=[dict(r,version='refreshed',method='quarter_indicators') for r in records]
 m=measure(retained+adapted)
 per=[r for r in m['per_seed'] if (r['version'],r['method'])==('refreshed','quarter_indicators')]
 for r in per:
  rows=[a for a in records if a['seed']==r['seed'] and a['actual']=='Medium']
  r['medium_recall']=sum(a['predicted']=='Medium' for a in rows)/len(rows)
 keys=['macro_f1','precision','recall','precision_at_10','ndcg_at_10','medium_recall']
 return dict(mean={k:float(np.mean([r[k] for r in per])) for k in keys},per_seed=per)
def main():
 if O.exists():raise RuntimeError('Preserve first results; output exists')
 spec=read(S);base=read(B/'protocol.json')
 for key,path in [('refreshed',spec['dataset']),('targets',spec['targets']),('folds',spec['folds'])]:
  assert sha(ROOT/path)==base['input_sha256'][key],key
 assert sha(R/'scripts/compare_operating68.py')==base['indicator_script_sha256']
 assert sha(R/'scripts/compare_refreshed80.py')==base['script_sha256']
 prior=read(B/'predictions.json')['records'];assert measure(prior)==read(B/'metrics.json')
 rows=read(ROOT/spec['dataset'])['records'];targets={r['review_id']:r['capability_fit'] for r in read(ROOT/spec['targets'])['records']}
 ids=[r['review_id'] for r in rows];assert len(ids)==len(set(ids))==80 and set(ids)==set(targets)
 by={i:n for n,i in enumerate(ids)};y=np.array([targets[i] for i in ids]);texts=[r['text'] for r in rows]
 channels=spec['candidate']['channels'];allowed={f for ch in channels for f in ch};parsed=[]
 for t in texts:
  fields={}
  for line in t.splitlines():
   k,sep,value=line.partition(':')
   assert sep and k in allowed and k not in fields
   fields[k]=value.strip()
  assert {'Customer','Market','Product','Workflow'} <= set(fields)
  parsed.append(['\n'.join(fields.get(k,'') for k in ch) for ch in channels])
 X=np.array(parsed);extra=np.array([features(t) for t in texts]);folds=read(ROOT/spec['folds'])['assignments'];assert len(folds)==20
 O.mkdir()
 save('protocol.json',dict(specification=spec,specification_sha256=sha(S),source_commit='676ac950959a28109df5d5ef6d5af157b1f939b0',inputs_sha256={p:sha(ROOT/p) for p in [spec['dataset'],spec['targets'],spec['folds']]},comparator_predictions_sha256=sha(B/'predictions.json'),script_sha256=sha(Path(__file__)),dependencies_sha256={n:sha(R/'scripts'/n) for n in ['compare_operating68.py','compare_refreshed80.py']},versions=dict(numpy=np.__version__,scipy=scipy.__version__,sklearn=sklearn.__version__),note='Equal channel weights retain independent L2 norms; no post-concatenation normalization, so both representation and total feature norm differ from comparator.'))
 predictions=[]
 warnings.filterwarnings('error',category=ConvergenceWarning)
 for f in folds:
  tr=np.array([by[i] for i in f['train_ids']]);va=np.array([by[i] for i in f['validation_ids']])
  assert len(tr)==60 and len(va)==20 and not set(tr)&set(va)
  assert not {rows[i]['group_id'] for i in tr}&{rows[i]['group_id'] for i in va}
  aa=[];zz=[]
  for j,w in enumerate(spec['candidate']['channel_weights']):
   opts=dict(spec['candidate']['vectorizer_each']);opts['ngram_range']=tuple(opts['ngram_range'])
   v=TfidfVectorizer(**opts);aa.append(w*v.fit_transform(X[tr,j]));zz.append(w*v.transform(X[va,j]))
  aa.append(csr_matrix(.25*extra[tr]));zz.append(csr_matrix(.25*extra[va]))
  c=LogisticRegression(**spec['candidate']['classifier']).fit(hstack(aa),y[tr])
  q=c.predict_proba(hstack(zz))[:,[list(c.classes_).index(k) for k in CL]]
  assert np.isfinite(q).all() and np.allclose(q.sum(1),1)
  for i,prob in zip(va,q):predictions.append(dict(seed=f['seed'],fold=f['fold'],review_id=ids[i],actual=str(y[i]),predicted=CL[int(prob.argmax())],probabilities=prob.tolist()))
 assert len(predictions)==len({(r['seed'],r['review_id']) for r in predictions})==400
 save('predictions.json',dict(class_order=CL,records=predictions))
 comparator=[r for r in prior if (r['version'],r['method'])==('refreshed','quarter_indicators')]
 a=summary(comparator,prior);b=summary(read(O/'predictions.json')['records'],prior)
 paired=[dict(seed=x['seed'],**{k:z[k]-x[k] for k in a['mean']}) for x,z in zip(a['per_seed'],b['per_seed'])]
 save('metrics.json',dict(comparator=a,candidate=b,paired_per_seed=paired))
 gate=b['mean']['macro_f1']>a['mean']['macro_f1'] and b['mean']['ndcg_at_10']>a['mean']['ndcg_at_10'] and b['mean']['precision_at_10']>=a['mean']['precision_at_10'] and b['mean']['medium_recall']>=a['mean']['medium_recall']
 save('decision.json',dict(passed_development_gate=gate,rule=spec['gate'],deployed=False,independent_test=False,fit_count=20,labels_changed=False,descriptions_changed=False))
 print(json.dumps(dict(comparator=a['mean'],candidate=b['mean'],passed_development_gate=gate),indent=2))
if __name__=='__main__':main()

