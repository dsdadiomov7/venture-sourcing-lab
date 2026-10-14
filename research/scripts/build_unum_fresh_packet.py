"""Assemble a blinded packet and validate identities without loading predictions."""
import hashlib
import json
from collections import Counter
from pathlib import Path
from compare_development import identity_keys, legal_name
from evaluate_unum_fresh import load_setup

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'outputs/unum_fresh_review_2026-10-13'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    protocol = load_setup()
    selection = json.loads((OUT/'selection.json').read_text())
    enrichment = json.loads((OUT/'enrichment.json').read_text())
    by_id = {r['review_id']: r for r in enrichment['records']}
    assert len(by_id) == len(enrichment['records']) == 50
    records = []
    for row in selection['records']:
        e = by_id[row['review_id']]
        assert len(e['description'].split()) <= 60
        assert bool(e['description']) == bool(e['url'])
        evidence = [{
            'kind': f['kind'], 'date': f['date'], 'title': f['title'],
            'stage_as_collected': f['stage'], 'industry_as_collected': f['capabilityText'] if f['kind']=='sec_filing' else f['sector'],
            'amount_millions_as_collected': f.get('amount_millions'), 'currency': f.get('currency'),
            'amount_basis': f.get('amount_basis'), 'first_sale_date': f.get('firstSaleDate'),
            'source_url': f['source_url'], 'note': f.get('extractionNote','')
        } for f in row['records']]
        company = e.get('company_corrected', row['company'])
        industry = ' | '.join(dict.fromkeys(f['industry_as_collected'] for f in evidence))
        records.append({
            'review_id':row['review_id'], 'company':company, 'company_as_collected':row['company'],
            'stable_company_id':row['stable_company_id'], 'aliases':sorted(set(row['aliases']+[company])),
            'source_group':row['source_group'], 'features':{'title':'', 'industry':industry, 'product_description':e['description']},
            'source_urls':row['source_urls'], 'description_sourced':bool(e['description']),
            'description_url':e['url'], 'description_accessed_on':enrichment['checked_date'],
            'description_status':'sourced_paraphrase' if e['description'] else 'not_verified',
            'description_gap':e.get('gap',''), 'identity_note':e.get('identity_note',''),
            'identity_urls':[e['identity_url']] if e.get('identity_url') else [],
            'event_note':e.get('event_note',''), 'funding_evidence':evidence,
            'public_fit':None, 'unum_priority':None, 'reviewer_notes':None
        })
    registry=json.loads((ROOT/'outputs/final_test_boundary_2026-10-06/registry.json').read_text())['records']
    previous=json.loads((ROOT/'outputs/final_review_2026-10-09/review-packet.json').read_text())['records']
    prior_keys={tuple(k) for r in registry for k in r['identity_keys']}
    for r in previous:
        prior_keys.update(identity_keys(r))
        prior_keys.update(('name',legal_name(a)) for a in r.get('aliases',[]))
    seen=set()
    for row in records:
        keys=set(identity_keys(row))|{('name',legal_name(a)) for a in row['aliases']}
        assert not keys & prior_keys, (row['company'], 'prior identity overlap', keys & prior_keys)
        assert not keys & seen, (row['company'], 'within-packet duplicate', keys & seen)
        seen.update(keys)
    assert dict(Counter(r['source_group'] for r in records))==protocol['strata']
    packet={
        'protocol_version':protocol['version'], 'setup_commit_before_selection':selection['setup_commit_before_selection'],
        'snapshot_generated_at':selection['snapshot_generated_at'], 'sampling_window':selection['sampling_window'],
        'description_accessed_on':enrichment['checked_date'], 'labels_frozen':False,
        'prediction_status':'Not run. Collect and freeze public-fit labels first.',
        'records':records
    }
    (OUT/'review-packet.json').write_text(json.dumps(packet,indent=2,ensure_ascii=False)+'\n')
    validation={
        'packet_sha256':digest(OUT/'review-packet.json'), 'protocol_sha256':digest(ROOT/'outputs/unum_test_setup_2026-10-13/protocol.json'),
        'selection_sha256':digest(OUT/'selection.json'), 'enrichment_sha256':digest(OUT/'enrichment.json'),
        'count':len(records),'source_counts':dict(Counter(r['source_group'] for r in records)),
        'descriptions_sourced':sum(r['description_sourced'] for r in records),
        'description_coverage_by_source':{s:sum(r['description_sourced'] for r in records if r['source_group']==s) for s in protocol['strata']},
        'prior_exclusion_registry_entries':len(registry), 'prior_fresh_test_records':len(previous), 'verified_prior_overlap':0, 'within_packet_duplicates':0,
        'identity_checks':['normalized legal names and aliases','SEC CIK','source URLs','verified company website host / LinkedIn company slug'],
        'unresolved_identity_policy':'Keep missing descriptions and Unknown option; unseen status is relative to verified identities, not proof against hidden aliases.',
        'replacements':[], 'corrections':[{'review_id':r['review_id'],'from':r['company_as_collected'],'to':r['company']} for r in records if r['company']!=r['company_as_collected']],
        'blank_required_labels':sum(r['public_fit'] is None for r in records), 'real_company_predictions_generated':False,
        'protocol_deviations':enrichment['protocol_deviations']
    }
    (OUT/'validation.json').write_text(json.dumps(validation,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(validation,indent=2))


if __name__=='__main__':main()
