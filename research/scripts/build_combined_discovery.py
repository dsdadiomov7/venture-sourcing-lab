"""Build a combined SEC/news manifest and additional SEC review packets."""
import argparse,json
from pathlib import Path
from venture_sourcing.combined_sources import create_manifest,load_discovery,prepare_sec_review
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__)
for name in ('news','sec','manifest','review-output'):p.add_argument('--'+name,required=True,type=Path)
p.add_argument('--target',type=int,default=50)
a=p.parse_args();read=lambda p:json.loads(p.read_text())
manifest=create_manifest(a.news,a.sec,a.manifest)
pilot=read(ROOT/'outputs/life_health_2026-09-27/pilot_registry.json')['records']+read(ROOT/'data/pilot/announcements.json')['records']
report=prepare_sec_review(load_discovery(a.manifest),read(ROOT/'config/life_health_thesis.json'),pilot,a.review_output,a.target)
print(json.dumps({'audit':manifest['audit'],'review':{k:v for k,v in report.items() if k!='batches'}},indent=2))
