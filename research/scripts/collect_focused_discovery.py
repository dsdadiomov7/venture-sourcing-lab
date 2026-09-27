"""Collect public RSS headline metadata only; never fabricate original text or labels."""
import argparse,hashlib,json,re,time
from datetime import date,datetime,timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlencode,urlparse
from urllib.request import Request,build_opener,HTTPRedirectHandler
import xml.etree.ElementTree as ET
from venture_sourcing.focused_study import stage
from venture_sourcing.normalize import normalize_company_name
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',required=True,type=Path);p.add_argument('--as-of',required=True)
a=p.parse_args();date.fromisoformat(a.as_of)
if a.output.exists(): raise SystemExit('Refusing to overwrite a snapshot')
queries={
'insurance_focus':'("life insurance" OR "health insurance" OR "employee benefits" OR insurtech OR underwriting OR "claims automation") (raises OR funding OR "series a" OR "series b" OR seed) when:90d',
'broad_controls':'(raises OR secures) ("series a" OR "series b" OR seed) when:90d'
}
records={};sources=[];collected=datetime.now(timezone.utc).isoformat()
for scope,query in queries.items():
    url='https://news.google.com/rss/search?'+urlencode({'q':query,'hl':'en-US','gl':'US','ceid':'US:en'})
    try:
        request=Request(url,headers={'User-Agent':'VentureSourcingLabResearch/0.3','Accept':'application/rss+xml'})
        with build_opener(NoRedirect()).open(request,timeout=25) as response: body=response.read(4_000_001)
        if len(body)>4_000_000 or re.search(br'<!DOCTYPE|<!ENTITY',body,re.I): raise ValueError('Oversize or unsafe XML')
        root=ET.fromstring(body);items=root.findall('./channel/item')
        sources.append({'scope':scope,'url':url,'status':'complete','items':len(items),'response_sha256':hashlib.sha256(body).hexdigest()})
        for item in items:
            title=item.findtext('title','').strip();link=item.findtext('link','').strip()
            if urlparse(link).scheme!='https' or urlparse(link).hostname!='news.google.com': continue
            try: published=parsedate_to_datetime(item.findtext('pubDate','')).date().isoformat()
            except (ValueError,TypeError): continue
            rid='rss:'+hashlib.sha256(link.encode()).hexdigest()[:24]
            if rid in records: records[rid]['discovery_queries'].append(scope);continue
            match=re.match(r'^(.{2,100}?)\s+(?:raises?|raised|secures?|closes?|announces?|lands?)\b',title,re.I)
            company=match.group(1).split(',')[0].strip() if match else ''
            records[rid]={'id':rid,'title':title,'source_url':link,'publisher':item.findtext('source',''),
              'company_name':company,'company_name_status':'headline_extraction_unverified' if company else 'unresolved',
              'company_key_provisional':normalize_company_name(company),'published_date':published,
              'collection_timestamp':collected,'stage':stage(title),'stage_status':'headline_extraction_unverified',
              'kind':'announcement','discovery_queries':[scope],
              'source_text':'','source_text_sha256':None,'text_origin':'not_collected','text_permission':'pending',
              'source_verified':False,'funding_event_verified':False,'relevance_label':None}
    except Exception as error:
        sources.append({'scope':scope,'url':url,'status':'failed','error':str(error)})
    time.sleep(.5)
snapshot={'dataset_id':'life-health-discovery-'+a.as_of,'as_of':a.as_of,'collection_timestamp':collected,
  'sampling':'Two bounded Google News queries; convenience sample with broad controls, not comprehensive coverage.',
  'model_input_eligible':False,'sources':sources,'records':sorted(records.values(),key=lambda r:r['id'])}
a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(snapshot,indent=2)+'\n')
print(json.dumps({'path':str(a.output),'records':len(records),'sources':sources},indent=2))
