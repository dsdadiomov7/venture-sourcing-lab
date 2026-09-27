"""Collect bounded public RSS queries with resumable per-query checkpoints."""
import argparse, hashlib, json, re, time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode, urlparse
from urllib.request import Request, build_opener, HTTPRedirectHandler
import xml.etree.ElementTree as ET
from venture_sourcing.expanded_discovery import query_plan, audit
from venture_sourcing.focused_study import stage
from venture_sourcing.normalize import normalize_company_name

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs): return None

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--checkpoint',type=Path,required=True)
    p.add_argument('--as-of',required=True)
    p.add_argument('--window-days',type=int,default=15)
    p.add_argument('--seed-snapshot',type=Path,help='Retain in-window records from an earlier discovery snapshot')
    p.add_argument('--thesis',type=Path,default=Path(__file__).resolve().parents[1]/'config/life_health_thesis.json')
    a=p.parse_args()
    if a.output.exists(): raise SystemExit('Refusing to overwrite a snapshot')
    thesis=json.loads(a.thesis.read_text())
    plan=query_plan(a.as_of,int(thesis['recency_days']),a.window_days)
    a.checkpoint.mkdir(parents=True,exist_ok=True)
    records={};sources=[];seed_provenance=None
    if a.seed_snapshot:
        seed_body=a.seed_snapshot.read_bytes();seed=json.loads(seed_body)
        seed_provenance={'dataset_id':seed.get('dataset_id'),'file_sha256':hashlib.sha256(seed_body).hexdigest(),
                         'sources':seed.get('sources',[])}
        for row in seed['records']:
            if plan[0]['start'] <= row.get('published_date','') <= a.as_of:
                records[row['id']]={**row,'query_ids':row.get('query_ids',[]),'seed_dataset_id':seed.get('dataset_id')}
    for index, spec in enumerate(plan):
        url='https://news.google.com/rss/search?'+urlencode({'q':spec['query'],'hl':'en-US','gl':'US','ceid':'US:en'})
        cache=a.checkpoint/(hashlib.sha256(url.encode()).hexdigest()+'.json')
        if cache.exists(): result=json.loads(cache.read_text())
        else:
            result={**spec,'url':url,'collected_at':datetime.now(timezone.utc).isoformat(),'records':[]}
            stop=False
            try:
                with build_opener(NoRedirect()).open(Request(url,headers={'User-Agent':'VentureSourcingLabResearch/0.4','Accept':'application/rss+xml'}),timeout=25) as response:
                    body=response.read(4_000_001)
                if len(body)>4_000_000 or re.search(br'<!DOCTYPE|<!ENTITY',body,re.I): raise ValueError('Oversize or unsafe XML')
                items=ET.fromstring(body).findall('./channel/item')
                result.update(status='complete',items=len(items),possibly_capped=len(items)>=100,response_sha256=hashlib.sha256(body).hexdigest(),outside_window=0)
                for item in items:
                    title=item.findtext('title','').strip();link=item.findtext('link','').strip()
                    if urlparse(link).scheme!='https' or urlparse(link).hostname!='news.google.com': continue
                    try: published=parsedate_to_datetime(item.findtext('pubDate','')).date().isoformat()
                    except (ValueError,TypeError): continue
                    if not spec['start']<=published<=spec['end']:
                        result['outside_window']+=1;continue
                    match=re.match(r'^(.{2,100}?)\s+(?:raises?|raised|secures?|closes?|announces?|lands?)\b',title,re.I)
                    company=match.group(1).split(',')[0].strip() if match else ''
                    result['records'].append({'id':'rss:'+hashlib.sha256(link.encode()).hexdigest()[:24],
                        'title':title,'source_url':link,'publisher':item.findtext('source',''),
                        'company_name':company,'company_name_status':'headline_extraction_unverified' if company else 'unresolved',
                        'company_key_provisional':normalize_company_name(company),'published_date':published,
                        'collection_timestamp':result['collected_at'],'stage':stage(title),'stage_status':'headline_extraction_unverified',
                        'kind':'announcement','discovery_queries':[spec['topic']],'query_ids':[spec['query_id']],
                        'source_text':'','source_text_sha256':None,'text_origin':'not_collected','text_permission':'pending',
                        'source_verified':False,'funding_event_verified':False,'relevance_label':None})
            except Exception as error:
                result.update(status='failed',error=str(error))
                if isinstance(error,HTTPError): result['http_status']=error.code
                stop=isinstance(error,HTTPError) and error.code in (403,429)
            cache.write_text(json.dumps(result)+'\n')
            time.sleep(1)
            if stop:
                print('Provider denied or rate-limited access; checkpoint saved, stopping without retries.',flush=True)
                raise SystemExit(2)
        if result.get('http_status') in (403,429):
            raise SystemExit('Checkpoint records an access denial/rate limit. Resolve provider access before resuming.')
        sources.append({k:v for k,v in result.items() if k!='records'})
        for row in result['records']:
            if row['id'] not in records: records[row['id']]=dict(row)
            else:
                existing=records[row['id']]
                existing['discovery_queries']=sorted(set(existing['discovery_queries']+row['discovery_queries']))
                existing['query_ids']=sorted(set(existing['query_ids']+row['query_ids']))
        print(json.dumps({'query':index+1,'of':len(plan),'topic':spec['topic'],'status':result['status'],'unique_urls':len(records)}),flush=True)
    rows=sorted(records.values(),key=lambda r:r['id'])
    summary=audit(rows,thesis,a.as_of)
    summary.update(queries=len(sources),failed_queries=sum(s['status']=='failed' for s in sources),possibly_capped_queries=sum(s.get('possibly_capped',False) for s in sources),raw_items=sum(s.get('items',0) for s in sources))
    dataset={'dataset_id':'life-health-expanded-'+a.as_of,'as_of':a.as_of,'collection_timestamp':datetime.now(timezone.utc).isoformat(),
        'sampling':'Insurance capability queries in disjoint publication windows; broad controls reported separately. English-language US-edition discovery, not global coverage.',
        'model_input_eligible':False,'audit':summary,'seed_snapshot':seed_provenance,'sources':sources,'records':rows}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(dataset,indent=2)+'\n')
    print(json.dumps(summary,indent=2),flush=True)

if __name__=='__main__': main()
