"""Prepare combined company groups and independent 50/15 review packets."""
import argparse
import json
from pathlib import Path
from venture_sourcing.combined_sources import load_discovery
from venture_sourcing.company_review import prepare_company_review

ROOT = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--dataset', type=Path, required=True)
p.add_argument('--output', type=Path, required=True)
a = p.parse_args()
if a.output.exists(): raise SystemExit('Refusing to overwrite review output')
read = lambda path: json.loads(path.read_text())
pilots = read(ROOT/'outputs/life_health_2026-09-27/pilot_registry.json')['records'] + read(ROOT/'data/pilot/announcements.json')['records']
groups, r1, r2, report = prepare_company_review(load_discovery(a.dataset), read(ROOT/'config/life_health_thesis.json'), pilots)
a.output.mkdir(parents=True)
for name, data in [('company_groups',groups),('reviewer_R1',r1),('reviewer_R2',r2),('selection_audit',report)]:
    (a.output/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k not in ('selected_strata','overlap_ids')},indent=2))
