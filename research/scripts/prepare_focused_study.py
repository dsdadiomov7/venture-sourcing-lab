import argparse,json
from pathlib import Path
from venture_sourcing.focused_study import prepare
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description='Prepare blinded review packets and a headline-only discovery audit.')
p.add_argument('--dataset',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
p.add_argument('--as-of',required=True);p.add_argument('--thesis',type=Path,default=ROOT/'config/life_health_thesis.json')
a=p.parse_args();print(json.dumps(prepare(json.loads(a.dataset.read_text()),json.loads(a.thesis.read_text()),a.as_of,a.output),indent=2))
