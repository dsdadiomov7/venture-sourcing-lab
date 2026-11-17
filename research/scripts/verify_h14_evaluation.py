"""Verify saved H14 metrics independently, without refitting or rescoring models."""
import json,math,hashlib
from pathlib import Path
from collections import Counter
R=Path(__file__).resolve().parents[1];O=R/'outputs/h14_evaluation_2026-11-16';L=R/'outputs/h14_labels_2026-11-16';P=R/'outputs/h14_review_2026-11-16'
def read(p):return json.loads(p.read_text())
rs=read(O/'predictions.json')['records'];ms=read(O/'metrics.json');ys={r['review_id']:r for r in read(L/'submitted-answers.json')['records']};protocol=read(O/'protocol.json');cl=['Low','Medium','High'];expected=set(protocol['primary_ids'])
assert len(rs)==63
for name in ms:
 rows=[r for r in rs if r['model']==name];assert len(rows)==21 and {r['review_id'] for r in rows}==expected
 cm=[[0]*3 for _ in cl]
 for r in rows:
  assert r['actual']==ys[r['review_id']]['capability_fit'];p=r['probabilities'];assert abs(sum(p)-1)<1e-12 and all(0<=x<=1 for x in p)
  assert r['predicted']==cl[max(range(3),key=lambda i:p[i])]
  assert r['ranking_score']==round(p[1]+3*p[2],12);cm[cl.index(r['actual'])][cl.index(r['predicted'])]+=1
 m=ms[name]['overall'];assert cm==m['confusion_matrix'];f=[]
 for i in range(3):
  denom=sum(cm[i])+sum(row[i] for row in cm);f.append(2*cm[i][i]/denom if denom else 0)
 assert abs(sum(f)/3-m['macro_f1'])<1e-12
 sortedrows=sorted(rows,key=lambda r:-r['ranking_score']);assert len({r['ranking_score'] for r in rows})==len(rows)
 gains={'Low':0,'Medium':1,'High':3}
 for k in [10,20]:
  top=sortedrows[:k];precision=sum(r['actual']!='Low' for r in top)/k
  ideal=sorted([gains[r['actual']] for r in rows],reverse=True)[:k]
  dcg=sum(gains[r['actual']]/math.log2(i+2) for i,r in enumerate(top));idcg=sum(g/math.log2(i+2) for i,g in enumerate(ideal))
  assert abs(precision-m['ranking'][str(k)]['precision'])<1e-12
  assert abs(dcg/idcg-m['ranking'][str(k)]['ndcg'])<1e-12
for name,h in protocol['model_hashes'].items():assert hashlib.sha256((P/name).read_bytes()).hexdigest()==h
print('PASS: 63 predictions, fixed denominator, unchanged labels/model hashes, independent confusion/F1/P@K/NDCG calculations.')
