"""Prepare additional blinded review batches, preserving existing calibration packets."""
import argparse,json
from pathlib import Path
from venture_sourcing.expanded_review import prepare_expanded
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--dataset',required=True,type=Path)
p.add_argument('--output',required=True,type=Path)
p.add_argument('--target',type=int,default=300)
p.add_argument('--batch-size',type=int,default=50)
a=p.parse_args()
read=lambda p:json.loads(p.read_text())
pilot=read(ROOT/'outputs/life_health_2026-09-27/pilot_registry.json')['records']+read(ROOT/'data/pilot/announcements.json')['records']
summary=prepare_expanded(read(a.dataset),read(ROOT/'config/life_health_thesis.json'),pilot,a.output,a.target,a.batch_size)
print(json.dumps({k:v for k,v in summary.items() if k!='batches'},indent=2))
