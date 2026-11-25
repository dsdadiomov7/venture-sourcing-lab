"""Rebuild the unlabeled packet from the saved workbook's text extract.

Python standard library only. This reads exported CSV text; it does not modify
the workbook, query sources, run predictions, train a model or assign labels.
"""
import csv, hashlib, html, io, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
def norm(s):
    return re.sub(r'[^a-z0-9]', '', re.sub(r'\b(incorporated|inc|llc|ltd|corp|corporation|co|holdings|limited|pllc)\b', '', s.lower()))
def cik(u):
    m=re.search(r'/edgar/data/(\d+)/',u)
    return m.group(1).lstrip('0') if m else None
def build():
    source=ROOT/'workbook-extract.json'
    original=json.loads(source.read_text())
    assert len(original['parts'])==2
    parts=original['parts'][0]
    assert len(parts)==6
    review=list(csv.reader(io.StringIO(parts[1])))[6:]
    evidence=list(csv.reader(io.StringIO(parts[3])))[6:]
    guide_rows=list(csv.reader(io.StringIO(parts[5]+'\n'+'\n'.join(original['parts'][1]))))[1:]
    assert len(review)==50 and len(evidence)==105
    guide={r[1]:r[2] for r in guide_rows if len(r)>2 and r[1]}
    records=[]
    for r in review:
        assert len(r)==11 and not any(r[5:10]), 'Expected unlabeled review fields'
        rid,name=r[1:3]
        rows=[v for v in evidence if v[1]==rid]
        assert all(len(v)==8 and v[2]==name for v in rows)
        descriptions=[v for v in rows if v[3] not in ('SEC filing','News candidate')]
        assert len(descriptions)==1
        d=descriptions[0]; sourced=d[3]!='Missing'
        desc=d[5] if sourced else ''
        sources=[]; titles=[]; industries=[]
        for v in rows:
            if v[3] not in ('SEC filing','News candidate'):continue
            title,summary=v[5].split('\n',1)
            date=v[4][:10]
            assert re.fullmatch(r'2026-\d\d-\d\d',date)
            assert v[6].startswith('https://')
            sources.append({'type':v[3],'record_date':date,'title':title,'summary':summary,'url':v[6],'note':v[7]})
            if v[3]=='SEC filing':
                titles.append(f'{name} — SEC {title} filed {date}')
                m=re.search(r'Issuer-reported industry: (.*?)\.',summary)
                if m:industries.append(m.group(1))
            else:titles.append(html.unescape(title))
        assert sources
        features={'title':'\n'.join(sorted(set(titles))),'industry':'\n'.join(sorted(set(industries))), 'product_description':desc,'stage_normalized':'unknown'}
        records.append({'review_id':rid,'company':name,'description':desc,
          'description_status':'sourced' if sourced else 'missing_or_ambiguous',
          'description_source_url':d[6],'description_source_type':d[3],
          'description_checked_date':d[4][:10],'identity_note':d[7],
          'evidence':sources,'features':features,
          'model_text':'\n'.join(features[k] for k in ['title','industry','product_description']),
          'labels':{'relevance':None,'stage':None,'financing_evidence':None,'recent_financing':None,'reason':None}})
    assert {r['review_id'] for r in records}=={f'R2-{i:03d}' for i in range(1,51)}
    assert len({norm(r['company']) for r in records})==50
    owner={}
    for r in records:
        for e in r['evidence']:
            for key in [('url',e['url']),('cik',cik(e['url']))]:
                if not key[1]:continue
                assert key not in owner or owner[key]==r['review_id'], 'Cross-company evidence overlap'
                owner[key]=r['review_id']
    # Optional independent R1 overlap check; use the frozen calibration labels.
    old_path=ROOT/'r1-labels.json'
    if not old_path.exists():old_path=ROOT.parents[1]/'data/labels/r1_2026-10-04.json'
    if not old_path.exists():raise FileNotFoundError('Frozen R1 labels are required for exclusion verification')
    old=json.loads(old_path.read_text())
    old_urls={e['values_as_supplied']['Source URL'] for r in old['records'] for e in r['evidence']}
    assert not old_urls.intersection(k[1] for k in owner if k[0]=='url')
    assert not ({cik(u) for u in old_urls}-{None}).intersection(k[1] for k in owner if k[0]=='cik')
    assert not {norm(r['company_as_supplied']) for r in old['records']}.intersection(norm(r['company']) for r in records)
    packet={'version':'r2-recovered-v2-2026-10-06','status':'unlabeled; no predictions run',
      'provenance':{'library_file_id':original['library_file_id'],'file_id':original['file_id'],
        'workbook_modified_at':original['modified_at'],
        'extract_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
        'r1_labels_sha256':hashlib.sha256(old_path.read_bytes()).hexdigest(),
        'recovery':'Review, Evidence and Guide cell text recovered from persistent workbook extraction. Binary download returned HTTP 502 twice.',
        'unrecoverable':'Original full collector snapshot, complete sampling frame, candidate hashes and byte-identical original feature manifest.',
        'feature_change':'SEC titles use workbook display names; original issuer spelling in the lost feature manifest may differ. This v2 feature definition is frozen before any R2 labels or model predictions.'},
      'counts':{'companies':len(records),'evidence_rows':len(evidence),'source_records':sum(len(r['evidence']) for r in records),
        'sec_containing':sum(any(e['type']=='SEC filing' for e in r['evidence']) for r in records),
        'sourced_descriptions':sum(r['description_status']=='sourced' for r in records)},
      'guide':guide,'records':records}
    assert packet['counts']=={'companies':50,'evidence_rows':105,'source_records':55,'sec_containing':21,'sourced_descriptions':40}
    (ROOT/'review-packet.json').write_text(json.dumps(packet,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({'counts':packet['counts'],'labels_blank':True,'r1_overlap_checks':'passed'}))
if __name__=='__main__':build()
