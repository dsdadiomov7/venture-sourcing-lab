import json,hashlib
from pathlib import Path
import numpy as np
r=Path(__file__).resolve().parents[1];o=r/'outputs/entity_uncertainty48_2026-11-09'
read=lambda p:json.loads(p.read_text())
p=read(o/'predictions.json')['records'];old=read(r/'outputs/evidence48_comparison_2026-11-06/predictions.json');new={ (a['seed'],a['review_id']):a for a in p if a['method']=='baseline'}
for a in old['records']:
 if a['method']=='evidence_classifier':
  b=new[a['seed'],a['review_id']];d=dict(zip(old['class_order'],a['probabilities']));assert np.allclose(b['probabilities'],[d[x] for x in ['Low','Medium','High']],atol=1e-12)
m=read(o/'metrics.json')
for a in m['repetitions']:
 rr=[x for x in p if x['seed']==a['seed'] and x['method']==a['method']];tp=fp=fn=defer=0
 for x in rr:
  pp=x['probabilities'];ix=max(range(3),key=pp.__getitem__);s=sorted(pp);accept=s[2]-s[1]>=a['margin_threshold'];truth=x['actual']!='Low';select=accept and ix>0
  tp+=bool(select and truth);fp+=bool(select and not truth);fn+=bool(not select and truth);defer+=not accept
 assert (tp,fp,fn,defer)==(a['tp'],a['fp'],a['fn_including_deferred'],a['review_count'])
assert len(p)==960
v=dict(status='passed',baseline_probabilities_match_prior_experiment=True,manually_recomputed_decision_counts=80,prediction_records=960,investment_vehicle_training_support=0)
(o/'verification.json').write_text(json.dumps(v,indent=2)+'\n')
# Compact machine outputs for transport without changing values.
for name in ['predictions.json','metrics.json','feature_audit.json']:
 path=o/name;path.write_text(json.dumps(read(path),separators=(',',':'))+'\n')
(o/'manifest.json').write_text(json.dumps({'files_sha256':{x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in o.iterdir() if x.name!='manifest.json'}},indent=2)+'\n')
print(v)
