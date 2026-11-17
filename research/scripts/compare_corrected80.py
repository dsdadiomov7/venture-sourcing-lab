"""Fixed v3/v4 paired development comparison; preserve first completed results."""
import json, hashlib, warnings
from pathlib import Path
import numpy as np
import scipy, sklearn
from scipy.sparse import csr_matrix, hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.exceptions import ConvergenceWarning
from compare_operating68 import features
from compare_refreshed80 import measure
from train_field_channels80 import summary
R=Path(__file__).resolve().parents[1]
O=R/'outputs/corrected80_comparison_2026-11-16'
B=R/'outputs/refreshed80_comparison_2026-11-16'
CL=['Low','Medium','High']
def read(p): return json.loads(p.read_text())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v): (O/n).write_text(json.dumps(v,indent=2,allow_nan=False)+'\n')
def main():
 if O.exists(): raise RuntimeError('Preserve first results; output exists')
 base=read(B/'protocol.json')
 paths=dict(v3=R/'outputs/evidence80_v3_2026-11-16/model-inputs.json',
            v4=R/'outputs/evidence80_v4_2026-11-16/model-inputs.json',
            targets=R/'outputs/evidence80_v3_2026-11-16/targets-revised.json',
            folds=R/'outputs/d13_setup_2026-11-11/folds.json')
 for k,bk in [('v3','refreshed'),('targets','targets'),('folds','folds')]:
  # GitHub committed JSON omits the final newline used in the original run.
  assert base['input_sha256'][bk] in [sha(paths[k]),hashlib.sha256(paths[k].read_bytes()+b'\n').hexdigest()]
 assert sha(R/'scripts/compare_operating68.py')==base['indicator_script_sha256']
 assert sha(R/'scripts/compare_refreshed80.py')==base['script_sha256']
 prior=read(B/'predictions.json')['records']
 assert measure(prior)==read(B/'metrics.json')
 rows={k:{r['review_id']:r for r in read(paths[k])['records']} for k in ['v3','v4']}
 targets={r['review_id']:r['capability_fit'] for r in read(paths['targets'])['records']}
 ids=sorted(targets);index={i:n for n,i in enumerate(ids)}
 assert len(ids)==80 and all(set(v)==set(ids) for v in rows.values())
 assert all(rows['v3'][i]['group_id']==rows['v4'][i]['group_id'] for i in ids)
 changed=[i for i in ids if rows['v3'][i]['text']!=rows['v4'][i]['text']]
 validation=read(R/'outputs/evidence80_v4_2026-11-16/validation.json')
 assert set(changed)==set(validation['changed_ids']) and len(changed)==6
 for rr in rows.values():
  for row in rr.values():
   assert hashlib.sha256(row['text'].encode()).hexdigest()==row['text_sha256']
 y=np.array([targets[i] for i in ids]);folds=read(paths['folds'])['assignments']
 assert len(folds)==20
 O.mkdir()
 save('protocol.json',dict(source_commit='cf52c2edb6b3a550f2d88b26292347e73d65630f',
  input_paths={k:str(p.relative_to(R.parent)) for k,p in paths.items()},
  input_sha256={k:sha(p) for k,p in paths.items()},
  script_sha256=sha(Path(__file__)),
  dependency_sha256={n:sha(R/'scripts'/n) for n in ['compare_operating68.py','compare_refreshed80.py','train_field_channels80.py']},
  comparator_predictions_sha256=sha(B/'predictions.json'),
  classifier=base['classifier'],vectorizer=base['vectorizer'],indicator_weight=base['indicator_weight'],
  versions=dict(numpy=np.__version__,scipy=scipy.__version__,sklearn=sklearn.__version__),
  fit_count=40,changed_ids=changed,labels_changed=False,
  ranking=base['ranking'],scope='Development only; six descriptions selected after error inspection; no tuning or deployment; no independent test',
  comparison='Refit both arms identically; reproduce saved v3 probabilities before fitting v4. Report all metrics regardless of direction.'))
 warnings.filterwarnings('error',category=ConvergenceWarning)
 preds=[]
 saved={(r['seed'],r['review_id']):r for r in prior if (r['version'],r['method'])==('refreshed','quarter_indicators')}
 max_delta=0.
 for version in ['v3','v4']:
  texts=np.array([rows[version][i]['text'] for i in ids]);extra=np.array([features(t) for t in texts])
  arm=[]
  for f in folds:
   tr=np.array([index[i] for i in f['train_ids']]);va=np.array([index[i] for i in f['validation_ids']])
   assert len(tr)==60 and len(va)==20 and not set(tr)&set(va)
   assert not {rows[version][ids[i]]['group_id'] for i in tr}&{rows[version][ids[i]]['group_id'] for i in va}
   opts=dict(base['vectorizer']);opts['ngram_range']=tuple(opts['ngram_range'])
   v=TfidfVectorizer(**opts);a=v.fit_transform(texts[tr]);z=v.transform(texts[va])
   a=hstack([a,csr_matrix(base['indicator_weight']*extra[tr])]);z=hstack([z,csr_matrix(base['indicator_weight']*extra[va])])
   c=LogisticRegression(**base['classifier']).fit(a,y[tr])
   q=c.predict_proba(z)[:,[list(c.classes_).index(k) for k in CL]]
   assert np.isfinite(q).all() and np.allclose(q.sum(1),1)
   for i,prob in zip(va,q):
    r=dict(version=version,seed=f['seed'],fold=f['fold'],review_id=ids[i],actual=str(y[i]),predicted=CL[int(prob.argmax())],probabilities=prob.tolist())
    arm.append(r)
    if version=='v3':
     old=saved[(f['seed'],ids[i])]
     max_delta=max(max_delta,float(np.max(np.abs(prob-np.array(old['probabilities'])))))
     assert r['predicted']==old['predicted'] and r['actual']==old['actual']
  assert len(arm)==len({(r['seed'],r['review_id']) for r in arm})==400
  if version=='v3': assert max_delta<1e-10, max_delta
  preds+=arm
 save('predictions.json',dict(class_order=CL,records=preds))
 reloaded=read(O/'predictions.json')['records']
 a=summary([r for r in reloaded if r['version']=='v3'],prior)
 b=summary([r for r in reloaded if r['version']=='v4'],prior)
 save('metrics.json',dict(v3=a,v4=b,delta={k:b['mean'][k]-a['mean'][k] for k in a['mean']},
  paired_per_seed=[dict(seed=x['seed'],**{k:z[k]-x[k] for k in a['mean']}) for x,z in zip(a['per_seed'],b['per_seed'])]))
 old={(r['seed'],r['review_id']):r for r in reloaded if r['version']=='v3'}
 changes=[]
 for r in reloaded:
  if r['version']!='v4':continue
  p=old[(r['seed'],r['review_id'])]
  if p['predicted']!=r['predicted']:
   changes.append(dict(seed=r['seed'],review_id=r['review_id'],actual=r['actual'],v3=p['predicted'],v4=r['predicted'],description_changed=r['review_id'] in changed))
 save('prediction-changes.json',changes)
 save('validation.json',dict(records_per_arm=400,unique_companies=80,folds_per_arm=20,
  v3_max_absolute_probability_difference=max_delta,labels_unchanged=True,
  group_overlap=False,changed_descriptions=len(changed),independent_test=False,deployed=False))
 print(json.dumps(read(O/'metrics.json'),indent=2))
if __name__=='__main__':main()

