"""Collect official SEC search metadata and bounded full Form D documents. No news dependency."""
import argparse,hashlib,json,re,time
from datetime import date,datetime,timedelta,timezone
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.error import HTTPError
from urllib.parse import urlparse
from urllib.request import Request,build_opener,HTTPRedirectHandler
from venture_sourcing.sec_recent import SEARCH_TERMS,search_url,index_record,parse_filing,sec_gate,candidate_links,summarize
from venture_sourcing.sec import normalized_name
from venture_sourcing.focused_study import fingerprint

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None


def fetch(url, cache, user_agent, max_bytes):
    host=urlparse(url).hostname
    if host not in {'efts.sec.gov','www.sec.gov'} or urlparse(url).scheme!='https': raise ValueError('SEC HTTPS hosts only')
    p=cache/(hashlib.sha256(url.encode()).hexdigest()+'.json')
    result=json.loads(p.read_text()) if p.exists() else None
    history=result.get('attempts',[]) if result else []
    if result and not history:history=[{k:v for k,v in result.items() if k not in ('body','attempts')}]
    while True:
        if result:
            retryable=result.get('http_status') in (500,502,503,504) or 'timed out' in result.get('error','').lower()
            if result['status']=='complete' or not retryable or len(history)>=2:return result
            time.sleep(2)  # One bounded retry for server errors; never retry 403/429.
        result={'url':url,'collected_at':datetime.now(timezone.utc).isoformat()}
        try:
            with build_opener(NoRedirect()).open(Request(url,headers={'User-Agent':user_agent}),timeout=25) as response:body=response.read(max_bytes+1)
            if len(body)>max_bytes: raise ValueError('Response exceeds size limit')
            result.update(status='complete',body=body.decode('utf-8'),sha256=hashlib.sha256(body).hexdigest())
        except Exception as e:
            result.update(status='failed',error=str(e))
            if isinstance(e,HTTPError):result['http_status']=e.code
        history.append({k:v for k,v in result.items() if k not in ('body','attempts')})
        result['attempts']=history
        temporary=p.with_suffix('.tmp')
        temporary.write_text(json.dumps(result)+'\n');temporary.replace(p);time.sleep(1)



def fetch_documents(records, cache, user_agent):
    # Only one two-document batch is in flight. A denial prevents the next batch.
    with ThreadPoolExecutor(max_workers=2) as pool:
        for offset in range(0,len(records),2):
            batch=records[offset:offset+2]
            futures=[pool.submit(fetch,r['document_url'],cache,user_agent,2_000_000) for r in batch]
            results=[f.result() for f in futures]
            for r,result in zip(batch,results):yield r,result
            if any(result.get('http_status') in (403,429) for result in results):break


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--as-of',required=True);p.add_argument('--news',required=True,type=Path)
    p.add_argument('--output',required=True,type=Path);p.add_argument('--checkpoint',required=True,type=Path)
    p.add_argument('--max-filings',type=int,default=200);p.add_argument('--max-pages',type=int,default=20)
    p.add_argument('--skip-fundlike-documents',action='store_true',help='Defer name-flagged fund documents; retain their unverified index records')
    p.add_argument('--user-agent',default='VentureSourcingLabResearch/0.5 https://github.com/dsdadiomov7/venture-sourcing-lab')
    a=p.parse_args()
    if a.output.exists():raise SystemExit('Refusing to overwrite snapshot')
    if not 1<=a.max_pages<=100 or not 0<=a.max_filings<=2000:raise ValueError('Invalid collection limit')
    if '\n' in a.user_agent or '\r' in a.user_agent:raise ValueError('Invalid user agent')
    end=date.fromisoformat(a.as_of);start=(end-timedelta(days=89)).isoformat()
    news=json.loads(a.news.read_text())
    if news['as_of']!=a.as_of:raise ValueError('News and SEC snapshots must share the as-of date')
    a.checkpoint.mkdir(parents=True,exist_ok=True);rows={};queries=[];access_denied=False
    for term in SEARCH_TERMS:
        log={'term':term,'pages':[],'complete':False};queries.append(log)
        for page in range(a.max_pages):
            url=search_url(term,start,a.as_of,page*100)
            result=fetch(url,a.checkpoint,a.user_agent,4_000_000)
            log['pages'].append({k:v for k,v in result.items() if k!='body'})
            if result['status']!='complete':
                access_denied=result.get('http_status') in (403,429);break
            payload=json.loads(result['body']);hits=payload['hits']['hits'];total=payload['hits']['total'];log['reported_total']=total
            if payload.get('timed_out') or payload.get('_shards',{}).get('failed',0):log['partial_response']=True;break
            for hit in hits:
                r=index_record(hit,term,start,a.as_of)
                if r:
                    if r['id'] in rows:rows[r['id']]['discovery_queries']=sorted(set(rows[r['id']]['discovery_queries']+r['discovery_queries']))
                    else:rows[r['id']]=r
            count=total['value'] if isinstance(total,dict) else total
            if len(hits)<100 or (page+1)*100>=count and (not isinstance(total,dict) or total.get('relation')=='eq'):
                log['complete']=True;break
        print(json.dumps({'term':term,'unique_filings':len(rows),'query_complete':log['complete']}),flush=True)
        if access_denied:break
    names={normalized_name(n.get('company_name','')) for n in news['records']} - {''}
    def priority(r):
        name=r['company_name'].lower()
        fundlike=bool(re.search(r'\bfund\b|separate account|private placement|\bseries interests\b',name))
        theme=bool(re.search(r'insur|benefit|disability|dental|payer|claim',name))
        return (fundlike,r['amendment'],normalized_name(name) not in names,not theme,r['filing_date'],r['id'])
    documents=[];blocked=False
    if not access_denied:
        retrieval_pool=sorted(rows.values(),key=priority)
        if a.skip_fundlike_documents:retrieval_pool=[r for r in retrieval_pool if not priority(r)[0]]
        for i,(r,result) in enumerate(fetch_documents(retrieval_pool[:a.max_filings],a.checkpoint,a.user_agent)):
            document_log={k:v for k,v in result.items() if k!='body'};document_log['record_id']=r['id'];documents.append(document_log)
            if result['status']=='complete':
                try:rows[r['id']]=parse_filing(result['body'].encode('utf-8'),r)
                except Exception as e:r['filing_retrieval_status']='parse_failed';r['filing_error']=str(e);document_log.update(status='parse_failed',error=str(e))
            else:r['filing_retrieval_status']='fetch_failed';r['filing_error']=result.get('error')
            if result.get('http_status') in (403,429):blocked=True;break
            if (i+1)%10==0:print(json.dumps({'documents_checked':i+1,'of':min(len(rows),a.max_filings)}),flush=True)
    records=sorted(rows.values(),key=lambda r:r['id'])
    for r in records:r['eligibility']=sec_gate(r,a.as_of)
    links=candidate_links(records,news['records']);report=summarize(records,links)
    report.update(search_queries_complete=sum(q['complete'] for q in queries),search_queries_planned=len(SEARCH_TERMS),search_access_blocked=access_denied,filing_access_blocked=blocked,filing_fetch_limit=a.max_filings,name_flagged_fund_documents_deferred=a.skip_fundlike_documents)
    dataset={'dataset_id':'life-health-sec-'+a.as_of,'as_of':a.as_of,'collection_timestamp':datetime.now(timezone.utc).isoformat(),
        'news_dataset_id':news['dataset_id'],'news_dataset_sha256':fingerprint(news),'model_input_eligible':False,
        'sampling':'Official SEC full-text search for insurance/health/benefits capabilities. Query membership does not prove sector fit. New filings and amendments retained; bounded document retrieval, no population-completeness claim.',
        'queries':queries,'documents':documents,'audit':report,'candidate_links':links,'records':records}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('x') as output:json.dump(dataset,output,indent=2);output.write('\n')
    print(json.dumps(report,indent=2),flush=True)

if __name__=='__main__':main()
