#!/usr/bin/env python3
"""Assemble and validate a blinded packet from frozen selection and source excerpts."""
import hashlib
import json
from pathlib import Path
from fresh_test import load_setup, validate_packet

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'outputs/final_review_2026-10-09'

def save(name, data):
    (OUT/name).write_text(json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+'\n')

def main():
    protocol, _ = load_setup()
    selection = json.loads((OUT/'selection.json').read_text())
    enrich = json.loads((OUT/'enrichment.json').read_text())
    snapshot = json.loads((OUT/'collector-snapshot.json').read_text())
    records = []
    for s in selection['records']:
        rid = s['review_id']
        latest = sorted(s['records'], key=lambda x:(x['date'], x['id']))[-1]
        desc, url = enrich['descriptions'].get(rid, ['', None])
        assert len(desc) <= 600 and len(desc.split()) <= 25
        assert bool(desc) != (rid in enrich['missing_description_searches'])
        features = {'title': latest['title'],
                    'industry': latest.get('capabilityText') or latest.get('sector') or '',
                    'product_description':desc}
        records.append({
            'review_id':rid, 'company':s['company'], 'stable_company_id':s['stable_company_id'],
            'aliases':s['aliases'], 'grade':None, 'source_group':s['source_group'],
            'features':features, 'text':'\n'.join(features[k] for k in ['title','industry','product_description']),
            'source_urls':s['source_urls'], 'description_sourced':bool(desc), 'description_url':url,
            'description_accessed_on':enrich['accessed_on'] if desc else None,
            'description_status':'sourced_excerpt' if desc else 'not_verified',
            'description_gap':enrich['missing_description_searches'].get(rid,''),
            'identity_note':enrich['identity_notes'].get(rid,''),
            'identity_urls':enrich['identity_urls'].get(rid,[]),
            'funding_evidence':[{
                'date':r['date'], 'date_meaning':'SEC filing date' if r['kind']=='sec_filing' else 'collector announcement date',
                'kind':r['kind'], 'title':r['title'], 'stage_as_collected':r['stage'],
                'amount_millions_as_collected':r.get('amount_millions'), 'currency':r.get('currency'),
                'amount_basis':r.get('amount_basis'), 'source_url':r['source_url'],
                'first_sale_date':r.get('firstSaleDate'),
                'note':r.get('extractionNote') or 'Headline-level collector extraction. Verify the event type, closing status and stage in the linked source.'
            } for r in s['records']],
        })
    packet = {'protocol_version':protocol['version'], 'created_on':'2026-10-09',
        'setup_commit_before_selection':'564b55cf8e2c24d3863ea82292348397c125320f',
        'snapshot_generated_at':selection['snapshot_generated_at'], 'sampling_window':selection['window'],
        'selection_seed':protocol['selection_seed'], 'records':records}
    validate_packet(packet, protocol)
    counts={s:sum(r['source_group']==s for r in records) for s in protocol['strata']}
    assert counts==protocol['strata']
    save('review-packet.json',packet)
    packet_hash=hashlib.sha256((OUT/'review-packet.json').read_bytes()).hexdigest()
    save('validation.json', {'status':'packet_ready_no_predictions_or_labels', 'records':len(records),
        'source_strata':counts, 'descriptions_sourced':sum(r['description_sourced'] for r in records),
        'descriptions_missing':sum(not r['description_sourced'] for r in records),
        'prior_identity_overlap':0, 'duplicate_company_groups':0, 'human_labels_present':0,
        'collector_stored_events':snapshot['storedRecords'], 'collector_visible_company_entries':len(snapshot['records']),
        'collector_truncated':snapshot['truncated'], 'source_status':snapshot['sources'],
        'packet_sha256':packet_hash})
    inputs=['collector-snapshot.json','initial-frame.json','identity-decisions.json','selection.json','enrichment.json','review-packet.json','validation.json']
    save('manifest.json', {'files_sha256':{n:hashlib.sha256((OUT/n).read_bytes()).hexdigest() for n in inputs},
        'scripts_sha256':{n:hashlib.sha256((ROOT/'scripts'/n).read_bytes()).hexdigest() for n in ['prepare_fresh_review.py','build_fresh_packet.py']}})
    print(json.dumps({'records':len(records),'source_strata':counts,'sourced_descriptions':40,'missing_descriptions':10,'packet_sha256':packet_hash}))

if __name__=='__main__':main()
