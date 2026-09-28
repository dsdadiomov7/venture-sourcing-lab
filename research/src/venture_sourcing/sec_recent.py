"""Recent SEC discovery, filing extraction and unconfirmed cross-source linkage."""
import hashlib
import re
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import date, timedelta
from urllib.parse import urlencode
from .sec import amount, flag, normalized_name

SEARCH_TERMS = ('insurance', 'health', 'benefits', 'disability', 'underwriting', 'claims', 'payer', 'dental', '"Health Care"', '"Health"')


def search_url(term, start, end, offset=0):
    # EFTS root form D includes D/A. Supplying D,D/A adds an exact-form D/A filter.
    return 'https://efts.sec.gov/LATEST/search-index?'+urlencode({'dateRange':'custom','startdt':start,'enddt':end,'forms':'D','q':term,'from':offset,'size':100})


def index_record(hit, query, start, end):
    s=hit['_source']; accession=s.get('adsh',''); form=s.get('form'); filed=s.get('file_date','')
    if not re.fullmatch(r'\d{10}-\d{2}-\d{6}',accession) or form not in ('D','D/A'): raise ValueError('Invalid SEC accession/form')
    if not start<=filed<=end: return None
    ciks=s.get('ciks',[])
    if not ciks or any(not re.fullmatch(r'\d{1,10}',c) for c in ciks): raise ValueError('Invalid SEC CIK')
    names=[re.sub(r'\s*\(CIK \d+\)\s*$','',n).strip() for n in s.get('display_names',[])]
    filename=hit['_id'].split(':',1)[-1]
    if not re.fullmatch(r'[A-Za-z0-9_.-]+\.xml',filename): raise ValueError('Unexpected Form D document name')
    base=f"https://www.sec.gov/Archives/edgar/data/{int(ciks[0])}/{accession.replace('-','')}"
    return {'id':'sec:'+accession,'accession':accession,'issuer_ciks':[c.zfill(10) for c in ciks],
        'issuer_names':names,'company_name':names[0] if len(names)==1 else '',
        'company_name_status':'sec_index_issuer_not_yet_verified','cik':ciks[0].zfill(10) if len(ciks)==1 else None,
        'title':f"{'; '.join(names)} — SEC Form {form} filed {filed}",
        'source_url':base+'/'+accession+'-index.html','document_url':base+'/'+filename,
        'publisher':'U.S. Securities and Exchange Commission','published_date':filed,'filing_date':filed,
        'date_basis':'filing_date_not_funding_close_or_announcement_date','form_type':form,'amendment':form=='D/A',
        'stage':'unknown','stage_status':'not_established_by_Form_D','kind':'sec_filing',
        'discovery_queries':['sec:'+query],'sic_codes':s.get('sics',[]),
        'source_text':'','source_text_sha256':None,'text_origin':'not_collected','text_permission':'pending',
        'source_verified':False,'funding_event_verified':False,'relevance_label':None,
        'filing_retrieval_status':'not_fetched','sector_fit':'unverified'}


def parse_filing(body, record):
    if len(body)>2_000_000 or re.search(br'<!DOCTYPE|<!ENTITY',body,re.I): raise ValueError('Oversize or unsafe XML')
    root=ET.fromstring(body)
    for node in root.iter(): node.tag=node.tag.rsplit('}',1)[-1]
    if root.tag!='edgarSubmission': raise ValueError('Not an SEC submission')
    issuer=root.find('primaryIssuer'); offer=root.find('offeringData')
    if issuer is None or offer is None: raise ValueError('Missing issuer/offering')
    cik=(issuer.findtext('cik','')).strip().zfill(10)
    if cik not in record['issuer_ciks']: raise ValueError('Issuer does not match SEC index')
    val=lambda path: (offer.findtext(path,'') or '').strip()
    industry=val('industryGroup/industryGroupType')
    name=(issuer.findtext('entityName','') or '').strip()
    if not name: raise ValueError('Missing issuer name')
    first_sale=val('typeOfFiling/dateOfFirstSale/value')
    if first_sale: date.fromisoformat(first_sale)
    amendment=flag(val('typeOfFiling/newOrAmendment/isAmendment'))
    if amendment is not None and amendment!=record['amendment']: raise ValueError('Amendment status disagrees with index')
    previous=val('typeOfFiling/newOrAmendment/previousAccessionNumber')
    if previous and not re.fullmatch(r'\d{10}-\d{2}-\d{6}',previous): raise ValueError('Invalid predecessor accession')
    return {**record,'company_name':name,'company_name_status':'sec_primary_issuer_as_filed','cik':cik,
        'industry_as_filed':industry,'amendment':record['amendment'] or amendment is True,
        'previous_accession':previous or None,'first_sale_date':first_sale or None,
        'first_sale_yet_to_occur':flag(val('typeOfFiling/dateOfFirstSale/yetToOccur')),
        'equity':flag(val('typesOfSecuritiesOffered/isEquityType')),
        'debt':flag(val('typesOfSecuritiesOffered/isDebtType')),
        'pooled_fund':('pooled investment' in industry.lower() or flag(val('typesOfSecuritiesOffered/isPooledInvestmentFundType')) is True),
        'business_combination':flag(val('businessCombinationTransaction/isBusinessCombinationTransaction')),
        'offering_amount':amount(val('offeringSalesAmounts/totalOfferingAmount')),
        'amount_sold':amount(val('offeringSalesAmounts/totalAmountSold')),
        'remaining_amount':amount(val('offeringSalesAmounts/totalRemaining')),
        'investor_count_as_filed':val('investors/totalNumberAlreadyInvested') or None,
        'filing_retrieval_status':'retrieved','filing_sha256':hashlib.sha256(body).hexdigest(),
        'filing_bytes':len(body),'extraction_status':'structured_fields_only_not_human_verified'}


def sec_gate(r, as_of, days=90):
    start=(date.fromisoformat(as_of)-timedelta(days=days-1)).isoformat()
    if not start<=r['filing_date']<=as_of: return {'status':'excluded','reason':'filing_outside_window'}
    if r.get('pooled_fund') is True: return {'status':'excluded','reason':'pooled_investment_fund'}
    if r['amendment']: return {'status':'review','reason':'amendment_not_new_round'}
    if r.get('filing_retrieval_status')!='retrieved': return {'status':'review','reason':'full_filing_not_retrieved'}
    if r.get('debt') is True and r.get('equity') is not True: return {'status':'excluded','reason':'debt_without_confirmed_equity'}
    if r.get('business_combination') is True: return {'status':'excluded','reason':'business_combination'}
    if r.get('first_sale_date') and r['first_sale_date']<start: return {'status':'review','reason':'first_sale_outside_recent_window'}
    if r.get('first_sale_date') and r['first_sale_date']>as_of: return {'status':'review','reason':'first_sale_after_snapshot'}
    if r.get('first_sale_yet_to_occur') is True or r.get('amount_sold',{}).get('usd')=='0': return {'status':'review','reason':'no_confirmed_sales'}
    return {'status':'review','reason':'stage_and_insurance_use_case_unconfirmed'}


def candidate_links(sec_rows, news_rows):
    by_name=defaultdict(list)
    for n in news_rows:
        key=normalized_name(n.get('company_name',''))
        if len(key)>=4: by_name[key].append(n)
    links=[]
    for s in sec_rows:
        possible=[]
        for n in by_name.get(normalized_name(s.get('company_name','')),[]):
            gap=abs((date.fromisoformat(s['filing_date'])-date.fromisoformat(n['published_date'])).days)
            if gap<=90:
                possible.append(n['id']);links.append({'sec_id':s['id'],'news_id':n['id'],'name_match':'exact_after_legal_suffix_normalization',
                    'date_gap_days':gap,'entity_match_verified':False,'same_round_verified':False})
        s['candidate_news_ids']=sorted(set(possible))
        s['coverage_status']='possible_news_match' if possible else 'no_news_match_in_loaded_snapshot'
    return links


def summarize(rows, links):
    return {'sec_filings':len(rows),'retrieved_full_filings':sum(r['filing_retrieval_status']=='retrieved' for r in rows),
        'distinct_indexed_ciks':len({c for r in rows for c in r['issuer_ciks']}),
        'new_notices':sum(not r['amendment'] for r in rows),'amendments':sum(r['amendment'] for r in rows),
        'gate_reasons':dict(Counter(r['eligibility']['reason'] for r in rows)),
        'possible_sec_news_links':len(links),'filings_with_possible_news_match':sum(bool(r['candidate_news_ids']) for r in rows),
        'filings_without_news_match_in_snapshot':sum(not r['candidate_news_ids'] for r in rows),
        'verified_entity_matches':0,'verified_early_stage_insurance_companies':0,'human_labels':0}
