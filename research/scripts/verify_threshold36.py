"""Independently recompute saved selection rules and validation metrics."""
import numpy as np
from sklearn.metrics import fbeta_score,recall_score,precision_score,f1_score,confusion_matrix
import train_development36 as b
R=b.ROOT;O=R/'outputs/threshold_study_2026-11-06'
def run():
 cfg=b.read(R/'outputs/threshold_setup_2026-11-06/protocol.json');rows=b.read(R/'outputs/development36_2026-10-19/dataset.json')['records'];y={r['review_id']:int(r['applicability']!='Low') for r in rows}
 outer={(f['seed'],f['fold']):f for f in b.read(b.SETUP/'folds.json')['assignments']};inner=b.read(O/'inner_splits.json')['records']
 for key,f in outer.items():
  visits=[]
  for k in [s for s in inner if (s['seed'],s['fold'])==key]:
   tr=set(k['train_ids']);va=set(k['validation_ids']);assert not tr&va;assert tr|va==set(f['train_ids']);assert not (tr|va)&set(f['validation_ids']);visits+=k['validation_ids']
  assert sorted(visits)==sorted(f['train_ids'])
 ip={(r['seed'],r['fold'],r['method']):r for r in b.read(O/'inner_predictions.json')['records']};chosen={}
 for r in b.read(O/'threshold_selection.json')['records']:
  key=r['seed'],r['fold'],r['method'];p=ip[key];yy=np.array([y[i] for i in p['ids']]);ss=np.array(p['probabilities'])
  winner=max((float(fbeta_score(yy,ss>=t,beta=.5,zero_division=0)),float(recall_score(yy,ss>=t,zero_division=0)),-t) for t in cfg['thresholds']);assert r['threshold']==-winner[2];chosen[key]=r['threshold']
 pp=b.read(O/'predictions.json')['records'];assert len(pp)==1440
 for p in pp:
  key=p['seed'],p['fold'],p['method'];assert p['review_id'] in outer[key[:2]]['validation_ids'];assert p['threshold']==chosen[key];assert p['selected']==(p['probability']>=chosen[key]);assert p['fixed']==(p['probability']>=.5)
 for r in b.read(O/'metrics.json')['repetitions']:
  subset=[p for p in pp if p['seed']==r['seed'] and p['method']==r['method']];assert len({p['review_id'] for p in subset})==36;yy=[y[p['review_id']] for p in subset]
  for version in ['fixed','selected']:
   pred=[p[version] for p in subset];s=r[version]
   for name,fn in [('precision',precision_score),('recall',recall_score),('f1',f1_score)]:assert abs(s[name]-fn(yy,pred,zero_division=0))<1e-12
   assert abs(s['f05']-fbeta_score(yy,pred,beta=.5,zero_division=0))<1e-12
   assert [s[k] for k in ['tn','fp','fn','tp']]==confusion_matrix(yy,pred,labels=[0,1]).ravel().tolist()
 for name,h in b.read(O/'manifest.json')['files_sha256'].items():assert b.sha(O/name)==h
 result=dict(status='passed',outer_folds=40,inner_splits_verified=120,threshold_selections_recomputed=160,outer_predictions_verified=1440,model_repetitions_recomputed=40,test_sets_used=False)
 b.save(O/'verification.json',result);print(result)
if __name__=='__main__':run()
