"""Run the focused study; missing human evidence produces a blocked report, not fake metrics."""
import argparse,json
from pathlib import Path
from venture_sourcing.model_study import compare
from venture_sourcing.normalize import normalize_company_name
from venture_sourcing.combined_sources import load_discovery
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__)
for name in ('dataset','labels','manifest','output'): p.add_argument('--'+name,required=True,type=Path)
p.add_argument('--thesis',type=Path,default=ROOT/'config/life_health_thesis.json')
p.add_argument('--embeddings-model',type=Path)
p.add_argument('--llm-predictions',type=Path)
a=p.parse_args(); read=lambda path:json.loads(path.read_text())
pilot={normalize_company_name(r['company']) for r in read(ROOT/'data/pilot/announcements.json')['records']}
registry=ROOT/'outputs/life_health_2026-09-27/pilot_registry.json'
if registry.exists():
    for r in read(registry)['records']:pilot.update([normalize_company_name(r['company_name']),r['id'],r['source_url']])
print(json.dumps(compare(load_discovery(a.dataset),read(a.labels),read(a.manifest),read(a.thesis),a.output,a.embeddings_model,a.llm_predictions,pilot),indent=2))
