import json,hashlib,math
from pathlib import Path
from collections import Counter
R=Path(__file__).resolve().parents[1];S=R/'outputs/d13_setup_2026-11-11';O=R/'outputs/development80_comparison_2026-11-11'
def read(p):return json.loads(p.read_text())
def main():
 d=read(S/'dataset.json')['records'];by={r['review_id']:r for r in d};p=read(O/'predictions.json')['records'];m=read(O/'metrics.json');folds=read(S/'folds.json')['assignments'];assert len(p)==1200
 for f in folds:
  assert not set(f['train_ids'])&set(f['validation_ids']);assert set(f['train_ids'])|set(f['validation_ids'])==set(by)
  for method in ['baseline','quarter_indicators','workflow_indicators']:
   rr=[x for x in p if x['seed']==f['seed'] and x['fold']==f['fold'] and x['method']==method];assert len(rr)==20 and {x['review_id'] for x in rr}==set(f['validation_ids'])
 for x in p:assert x['actual']==by[x['review_id']]['applicability'] and abs(sum(x['probabilities'])-1)<1e-10 and x['predicted']==['Low','Medium','High'][max(range(3),key=lambda i:x['probabilities'][i])]
 for x in m['per_seed']:
  rr=[r for r in p if r['seed']==x['seed'] and r['method']==x['method'] and (x['subset']=='all' or r['batch']==x['subset'])];f=[]
  for c in ['Low','Medium','High']:
   tp=sum(r['actual']==c and r['predicted']==c for r in rr);den=sum(r['actual']==c for r in rr)+sum(r['predicted']==c for r in rr);f.append(2*tp/den if den else 0)
  assert abs(sum(f)/3-x['macro_f1'])<1e-12
 for x in m['within_fold_ranking']:
  rr=[r for r in p if r['seed']==x['seed'] and r['method']==x['method'] and r['fold']==x['fold']];pairs=[(round(r['probabilities'][1]+3*r['probabilities'][2],12),{'Low':0,'Medium':1,'High':3}[r['actual']]) for r in rr];pos=0;dcg=0;hits=0
  for score in sorted({s for s,g in pairs},reverse=True):
   gg=[g for s,g in pairs if s==score];take=min(len(gg),max(0,10-pos));hits+=sum(g>0 for g in gg)/len(gg)*take;dcg+=sum(gg)/len(gg)*sum(1/math.log2(i+2) for i in range(pos,pos+take));pos+=len(gg)
  ideal=sum(g/math.log2(i+2) for i,g in enumerate(sorted([g for s,g in pairs],reverse=True)[:10]));assert abs(hits/10-x['precision'])<1e-12 and abs(dcg/ideal-x['ndcg'])<1e-12
 for path,h in read(O/'decision.json')['input_sha256'].items():assert hashlib.sha256((R/path).read_bytes()).hexdigest()==h
 audit=[]
 for r in d:
  errors={method:sum(x['predicted']!=x['actual'] for x in p if x['review_id']==r['review_id'] and x['method']==method) for method in ['baseline','quarter_indicators','workflow_indicators']};audit.append(dict(review_id=r['review_id'],company=r['company'],actual=r['applicability'],errors_out_of_5=errors))
 (O/'error-audit.json').write_text(json.dumps(audit,indent=2)+'\n');(O/'verification.json').write_text(json.dumps(dict(passed=True,predictions=1200,fold_method_groups=60,classification_groups=45,ranking_groups=60,fold_disjointness=True,probabilities=True,independent_macro_f1=True,independent_tie_ranking=True,input_hashes=True),indent=2)+'\n');print('Verified 1200 out-of-fold predictions; no refitting.')
 print('D13 errors:',json.dumps([r for r in audit if r['review_id'].startswith('D13')]))
if __name__=='__main__':main()
