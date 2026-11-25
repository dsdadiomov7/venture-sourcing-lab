"""Independently recount H12 classifications and expected-tie ranking metrics."""
import json,math,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];O=R/'outputs/h12_evaluation_2026-11-11'
def read(p):return json.loads(p.read_text())
def main():
 rr=read(O/'predictions.json')['records'];metrics=read(O/'metrics.json');prov=read(O/'provenance.json')
 for p,h in prov['input_sha256'].items():assert hashlib.sha256((R/p).read_bytes()).hexdigest()==h
 assert len(rr)==28 and sum(r['scored'] for r in rr)==22
 checked=0
 for group,mm in metrics['groups'].items():
  rows=[r for r in rr if r['scored'] and r['human_label'] in ['Low','Medium','High'] and (group=='all' or r['source_group']==group)]
  for method,v in mm.items():
   truth=[r['human_label']!='Low' for r in rows];pred=[r['methods'][method]['relevant'] for r in rows];b=v['binary']
   for key,val in [('tp',sum(a and z for a,z in zip(truth,pred))),('fp',sum(not a and z for a,z in zip(truth,pred))),('fn',sum(a and not z for a,z in zip(truth,pred))),('tn',sum(not a and not z for a,z in zip(truth,pred)))]:assert b[key]==val
   if method in ['candidate','baseline']:
    cm=[[sum(r['human_label']==a and r['methods'][method]['predicted_label']==b for r in rows) for b in ['Low','Medium','High']] for a in ['Low','Medium','High']];assert cm==v['confusion_matrix'];fs=[2*cm[i][i]/(sum(cm[i])+sum(row[i] for row in cm)) if sum(cm[i])+sum(row[i] for row in cm) else 0 for i in range(3)];assert abs(sum(fs)/3-v['macro_f1'])<1e-12
   pairs=[(round(r['methods'][method]['score'],12),{'Low':0,'Medium':1,'High':3}[r['human_label']]) for r in rows]
   for kk,m in v['ranking'].items():
    k=int(kk);pos=0;dcg=0;hits=0
    for score in sorted({s for s,g in pairs},reverse=True):
     gains=[g for s,g in pairs if s==score];take=min(len(gains),max(0,k-pos));dcg+=sum(gains)/len(gains)*sum(1/math.log2(j+2) for j in range(pos,pos+take));hits+=sum(g>0 for g in gains)/len(gains)*take;pos+=len(gains)
    ideal=sum(g/math.log2(i+2) for i,g in enumerate(sorted([g for s,g in pairs],reverse=True)[:k]));assert abs(m['precision']-hits/k)<1e-12
    if ideal:assert abs(m['ndcg']-dcg/ideal)<1e-12
   checked+=1
 (O/'verification.json').write_text(json.dumps(dict(passed=True,method_group_comparisons=checked,source_and_label_counts_checked=True,independent_confusion_and_macro_f1=True,independent_expected_tie_ranking=True,input_hashes_unchanged=True,refitting=False),indent=2)+'\n');print('Verified',checked,'method/group comparisons')
if __name__=='__main__':main()
