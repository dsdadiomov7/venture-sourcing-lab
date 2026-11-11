import json,hashlib,shutil
from pathlib import Path
from collections import Counter
R=Path(__file__).resolve().parents[1];O=R/'outputs/h12_labels_2026-11-11';P=R/'outputs/h12_review_2026-11-09/review-packet.json';U=Path('/workspace/scratch/31b01e5af9bd/upload/h12-review-answers.json')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 if O.exists():raise ValueError('Preserve frozen labels')
 p=json.loads(P.read_text());a=json.loads(U.read_text());h=p.pop('packet_sha256');assert hashlib.sha256(json.dumps(p,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()==h
 assert a['packet_sha256']==h and a['version']==p['version'];by={x['review_id']:x for x in a['answers']};assert len(by)==len(a['answers'])==len(p['records'])==28
 for r in p['records']:
  x=by[r['review_id']];assert x['company']==r['company'] and x['label_track']==r['label_track'] and x['rating'] in ['High','Medium','Low','Unknown'] and isinstance(x['reviewer_note'],str)
 O.mkdir();shutil.copyfile(U,O/'raw-answers.json');f=dict(labels_frozen=True,complete=True,packet_sha256=h,packet_file_sha256=sha(P),raw_sha256=sha(U),records=[dict(review_id=r['review_id'],company=r['company'],label_track=r['label_track'],public_fit=by[r['review_id']]['rating'] if r['label_track']=='public_fit' else None,fund_interest=by[r['review_id']]['rating'] if r['label_track']=='fund_interest' else None,reviewer_note=by[r['review_id']]['reviewer_note']) for r in p['records']]);(O/'frozen-labels.json').write_text(json.dumps(f,indent=2)+'\n');v=dict(valid=True,answers=28,ratings=dict(Counter(x['rating'] for x in a['answers'])),labels_changed=False,notes_model_input=False);(O/'validation.json').write_text(json.dumps(v,indent=2)+'\n');print(v)
if __name__=='__main__':main()
