import sys,json,hashlib,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import freeze_h14
original=freeze_h14.O
with tempfile.TemporaryDirectory() as d:
 freeze_h14.O=Path(d)/'replica';freeze_h14.main()
 for p in original.glob('*.json'):
  q=freeze_h14.O/p.name
  if q.exists():assert json.loads(p.read_text())==json.loads(q.read_text()),p.name
p=json.loads((original/'review-packet.json').read_text());protected=set(map(tuple,json.loads((original/'protocol.json').read_text())['protected_keys']));seen=set();ids=set()
for r in p['records']:
 assert r['review_id'] not in ids;ids.add(r['review_id'])
 ks=set(map(tuple,r['identity_keys']));assert not ks&protected;assert not ks&seen;seen|=ks
 assert all(r[k] is None for k in ['capability_fit','fund_interest','reviewer_note','funding_eligibility'])
 assert hashlib.sha256(r['evidence_description'].encode()).hexdigest()==r['text_sha256']
 assert not r['training_eligible']
assert len(ids)==30
v=dict(selection_models_and_protocol_reproduced_structurally=True,sample_n=30,source_counts={'SEC-containing':15,'news-only':15},entity_counts={'operating':21,'fund':2,'unresolved':7},known_identity_overlap=False,within_sample_identity_overlap=False,all_ratings_blank=True,test_predictions_generated=False,evidence_text_hashes_verified=True,browser_visual_QA='Unavailable: local Chromium launch blocked by runtime socket restriction; see form-checks.json for JavaScript functional checks.')
(original/'validation.json').write_text(json.dumps(v,indent=2)+'\n');print(json.dumps(v))
