"""One fixed post-H14 development experiment; never score H14 or tune a grid."""
import json,hashlib,re,warnings
from pathlib import Path
import numpy as np
import sklearn,scipy
from scipy.sparse import csr_matrix,hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.exceptions import ConvergenceWarning
from compare_operating68 import features,PATTERNS
from train_field_channels80 import summary
R=Path(__file__).resolve().parents[1];O=R/'outputs/buyer_workflow80_2026-11-16';S=R/'outputs/h14_error_audit_2026-11-16/next-experiment.json'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):(O/n).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def candidate_features(t,spec):
 f=features(t);customer=t.split('Product:')[0].lower();lower=t.lower();rule=spec['replacement']
 f[list(PATTERNS).index('corporate_workflow')]=int(bool(re.search(rule['business_customer'],customer)) and not bool(re.search(rule['consumer_led_customer'],customer)) and bool(re.search(rule['enterprise_workflow'],lower)))
 return f
def main():
 if O.exists():raise ValueError('Preserve first experiment')
 spec=read(S);paths={k:R.parent/v for k,v in spec['inputs'].items()}
 for k,p in paths.items():assert sha(p)==spec['input_sha256'][k],k
 cfg=read(R/'outputs/corrected80_comparison_2026-11-16/protocol.json');rows=sorted(read(paths['data'])['records'],key=lambda r:r['review_id']);labels={r['review_id']:r['capability_fit'] for r in read(paths['targets'])['records']};ids=[r['review_id'] for r in rows];index={i:j for j,i in enumerate(ids)};assert len(ids)==80 and set(ids)==set(labels)
 texts=np.array([r['text'] for r in rows]);y=np.array([labels[i] for i in ids]);folds=read(paths['folds'])['assignments'];old=np.array([features(t) for t in texts]);new=np.array([candidate_features(t,spec) for t in texts]);j=list(PATTERNS).index('corporate_workflow');assert np.array_equal(np.delete(old,j,1),np.delete(new,j,1))
 ref={(r['seed'],r['review_id']):r for r in read(R/'outputs/corrected80_comparison_2026-11-16/predictions.json')['records'] if r['version']=='v4'};prior=read(R/'outputs/refreshed80_comparison_2026-11-16/predictions.json')['records']
 O.mkdir();save('protocol.json',dict(specification=spec,specification_sha256=sha(S),script_sha256=sha(Path(__file__)),dependencies={n:sha(R/'scripts'/n) for n in ['compare_operating68.py','train_field_channels80.py','compare_refreshed80.py']},versions=dict(numpy=np.__version__,scipy=scipy.__version__,sklearn=sklearn.__version__),classifier=cfg['classifier'],vectorizer=cfg['vectorizer'],indicator_weight=.25,fit_count=40,scope='Post-H14 development analysis only; no H14 scoring or training; same 80 labels and 20 folds.'))
 save('feature-changes.json',[dict(review_id=r['review_id'],label=labels[r['review_id']],old=int(old[i,j]),new=int(new[i,j]),text=r['text']) for i,r in enumerate(rows) if old[i,j]!=new[i,j]])
 warnings.filterwarnings('error',category=ConvergenceWarning);records=[];delta=0
 for arm,extra in [('baseline',old),('buyer_aware',new)]:
  for fold in folds:
   tr=np.array([index[i] for i in fold['train_ids']]);va=np.array([index[i] for i in fold['validation_ids']]);assert not set(tr)&set(va)
   assert not {rows[i]['group_id'] for i in tr}&{rows[i]['group_id'] for i in va}
   opts=dict(cfg['vectorizer']);opts['ngram_range']=tuple(opts['ngram_range']);v=TfidfVectorizer(**opts);a=v.fit_transform(texts[tr]);z=v.transform(texts[va]);a=hstack([a,csr_matrix(.25*extra[tr])]);z=hstack([z,csr_matrix(.25*extra[va])]);c=LogisticRegression(**cfg['classifier']).fit(a,y[tr]);q=c.predict_proba(z)[:,[list(c.classes_).index(k) for k in ['Low','Medium','High']]]
   for i,p in zip(va,q):
    r=dict(arm=arm,seed=fold['seed'],fold=fold['fold'],review_id=ids[i],actual=str(y[i]),predicted=['Low','Medium','High'][int(p.argmax())],probabilities=p.tolist());records.append(r)
    if arm=='baseline':delta=max(delta,float(np.max(np.abs(p-np.array(ref[(fold['seed'],ids[i])]['probabilities'])))))
  if arm=='baseline':assert delta<1e-10,delta
 save('predictions.json',dict(class_order=['Low','Medium','High'],records=records));records=read(O/'predictions.json')['records'];a=summary([r for r in records if r['arm']=='baseline'],prior);b=summary([r for r in records if r['arm']=='buyer_aware'],prior)
 gate=b['mean']['macro_f1']>a['mean']['macro_f1'] and b['mean']['ndcg_at_10']>a['mean']['ndcg_at_10'] and b['mean']['precision_at_10']>=a['mean']['precision_at_10'] and b['mean']['medium_recall']>=a['mean']['medium_recall']
 save('metrics.json',dict(baseline=a,candidate=b,delta={k:b['mean'][k]-a['mean'][k] for k in a['mean']},paired_per_seed=[dict(seed=x['seed'],**{k:z[k]-x[k] for k in a['mean']}) for x,z in zip(a['per_seed'],b['per_seed'])]))
 save('decision.json',dict(passed_development_gate=gate,baseline_reproduction_max_probability_difference=delta,changed_development_flags=int(sum(old[:,j]!=new[:,j])),labels_changed=False,descriptions_changed=False,h14_rescored=False,deployed=False,independent_test=False))
 print(json.dumps(dict(baseline=a['mean'],candidate=b['mean'],gate=gate,changed_flags=int(sum(old[:,j]!=new[:,j]))),indent=2))
if __name__=='__main__':main()
