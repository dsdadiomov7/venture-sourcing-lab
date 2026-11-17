"""Audit saved development predictions; does not fit models or read test sets."""
import json,hashlib
from pathlib import Path
from collections import Counter
R=Path(__file__).resolve().parents[1]
O=R/'outputs/refreshed80_error_audit_2026-11-16'
P=R/'outputs/refreshed80_comparison_2026-11-16/predictions.json'
E=R/'outputs/evidence80_v3_2026-11-16/evidence.json'
def main():
 rows=json.loads(P.read_text())['records'];names={r['review_id']:r['company'] for r in json.loads(E.read_text())['records']}
 classes=['Low','Medium','High'];matrices=[];companies=[]
 for method in ['baseline','quarter_indicators']:
  for version in ['old','refreshed']:
   rr=[r for r in rows if r['method']==method and r['version']==version]
   assert len(rr)==400
   counts=Counter((r['actual'],r['predicted']) for r in rr)
   matrices.append(dict(method=method,version=version,rows_actual_columns_predicted=classes,matrix=[[counts[a,b] for b in classes] for a in classes],note='400 repeated predictions on 80 companies, not 400 independent observations'))
  for rid in sorted(names):
   rr=[r for r in rows if r['review_id']==rid and r['method']==method]
   item=dict(review_id=rid,company=names[rid],method=method,actual=rr[0]['actual'])
   for version in ['old','refreshed']:
    a=[r for r in rr if r['version']==version];assert len(a)==5
    item[version]=dict(correct=sum(r['actual']==r['predicted'] for r in a),predictions=dict(Counter(r['predicted'] for r in a)))
   item['correct_change']=item['refreshed']['correct']-item['old']['correct'];companies.append(item)
 out=dict(predictions_sha256=hashlib.sha256(P.read_bytes()).hexdigest(),evidence_sha256=hashlib.sha256(E.read_bytes()).hexdigest(),confusion_matrices=matrices,companies=sorted(companies,key=lambda r:(r['method'],r['correct_change'],r['review_id'])))
 dest=O/'audit.json'
 if dest.exists():raise RuntimeError('Preserve first audit')
 dest.write_text(json.dumps(out,indent=2)+'\n')
 print('Audited 1600 saved predictions; no retraining or label changes.')
if __name__=='__main__':main()

