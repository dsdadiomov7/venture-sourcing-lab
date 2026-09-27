"""Measure independent agreement against the exact blank source packets."""
import argparse,json
from pathlib import Path
from venture_sourcing.annotation import agreement_report
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('reviewer_1',type=Path);p.add_argument('reviewer_2',type=Path)
p.add_argument('--blank-packets',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
a=p.parse_args();packets=[]
for path,reviewer in [(a.reviewer_1,'R1'),(a.reviewer_2,'R2')]:
    packet=json.loads(path.read_text());blank=json.loads((a.blank_packets/f'reviewer_{reviewer}.json').read_text())
    for key in ('dataset_sha256','dataset_id','schema_version','rubric_version','phase','reviewer_id'):
        if packet.get(key)!=blank[key]: raise ValueError('Packet provenance mismatch: '+key)
    actual={r['record_id']:r for r in packet['records']}
    if len(actual)!=len(packet['records']) or set(actual)!={r['record_id'] for r in blank['records']}:raise ValueError('Review coverage differs from blank packet')
    for record in blank['records']:
        for key in ('company','source_url','publication_date'):
            if actual[record['record_id']].get(key)!=record[key]:raise ValueError('Source metadata was changed')
    packets.append(packet)
report=agreement_report(*packets);a.output.parent.mkdir(parents=True,exist_ok=True)
with a.output.open('x') as f:json.dump(report,f,indent=2)
print(json.dumps({'complete_pairs':report['paired_complete'],'expected':report['expected_records'],'agreement':report['percent_agreement']},indent=2))
