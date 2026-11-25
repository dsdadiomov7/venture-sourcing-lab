"""Finish serialization from preserved first-run predictions; no model reruns."""
from compare_development80 import *
def main():
 assert (O/'predictions.json').exists() and not (O/'metrics.json').exists()
 pp=read(O/'predictions.json')['records'];p=read(S/'protocol.json');metrics=[];ranks=[]
 for seed in sorted({x['seed'] for x in pp}):
  for method in p['methods']:
   rr=[r for r in pp if r['seed']==seed and r['method']==method]
   for subset in ['all','prior68','D13']:
    ss=[r for r in rr if subset=='all' or r['batch']==subset];y=[r['actual'] for r in ss];pred=[r['predicted'] for r in ss]
    metrics.append(dict(seed=seed,method=method,subset=subset,n=len(ss),macro_f1=float(f1_score(y,pred,labels=CL,average='macro',zero_division=0)),accuracy=sum(a==b for a,b in zip(y,pred))/len(y),**binary([a!='Low' for a in y],[a!='Low' for a in pred])))
   for fold in range(4):
    ss=[r for r in rr if r['fold']==fold];ranks.append(dict(seed=seed,fold=fold,method=method,**ranking([GAIN[r['actual']] for r in ss],[r['probabilities'][1]+3*r['probabilities'][2] for r in ss],10)))
 summary=[]
 for method in p['methods']:
  mm=[m for m in metrics if m['method']==method and m['subset']=='all'];rk=[m for m in ranks if m['method']==method];summary.append(dict(method=method,**{k:float(np.mean([m[k] for m in mm])) for k in ['macro_f1','accuracy','precision','recall','f1']},precision_at_10=float(np.mean([m['precision'] for m in rk])),ndcg_at_10=float(np.mean([m['ndcg'] for m in rk]))))
 advance=all(summary[2][k]>s[k] for s in summary[:2] for k in ['macro_f1','ndcg_at_10']);save('metrics.json',dict(summary=summary,per_seed=metrics,within_fold_ranking=ranks));save('decision.json',dict(advance_to_future_test=advance,rule=p['decision'],independent_test=False,deployed=False,hyperparameter_search=False,labels_modified=False,training_companies=80,fit_count=60,serialization_recovery='First predictions were saved; metrics serialization failed on numpy integers. Metrics recovered from those same predictions without refitting.',setup_commit='f87c281d592e0292448841c8bd92fd75b5d636b5',input_sha256={str(x.relative_to(R)):sha(x) for x in [S/'protocol.json',S/'dataset.json',S/'folds.json',R/'scripts/compare_development80.py',Path(__file__),R/'scripts/compare_operating68.py',R/'scripts/evaluate_h10.py']}));print(json.dumps(summary,indent=2));print('Advance:',advance)
if __name__=='__main__':main()
