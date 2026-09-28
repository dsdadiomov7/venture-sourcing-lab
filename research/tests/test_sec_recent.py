import json
import tempfile
import unittest
from pathlib import Path
from venture_sourcing.sec_recent import index_record,parse_filing,sec_gate,candidate_links,search_url
from urllib.parse import urlparse,parse_qs
from venture_sourcing.combined_sources import create_manifest,load_discovery,prepare_sec_review
from venture_sourcing.focused_study import eligibility,fingerprint
from venture_sourcing.model_study import validate
import test_focused_study as focused_fixture

THESIS={'version':'fixture','recency_days':90,'preferred_stages':['pre-seed','seed','series a','series b']}
HIT={'_id':'0000000123-26-000001:primary_doc.xml','_source':{'adsh':'0000000123-26-000001','form':'D','file_date':'2026-09-20','ciks':['0000000123'],'display_names':['Example Health, Inc. (CIK 0000000123)'],'sics':[]}}
XML=b'''<edgarSubmission><primaryIssuer><cik>123</cik><entityName>Example Health, Inc.</entityName></primaryIssuer><offeringData><industryGroup><industryGroupType>Other Health Care</industryGroupType></industryGroup><typeOfFiling><newOrAmendment><isAmendment>false</isAmendment></newOrAmendment><dateOfFirstSale><value>2026-09-01</value></dateOfFirstSale></typeOfFiling><typesOfSecuritiesOffered><isEquityType>true</isEquityType></typesOfSecuritiesOffered><offeringSalesAmounts><totalOfferingAmount>10000000</totalOfferingAmount><totalAmountSold>4000000</totalAmountSold><totalRemaining>6000000</totalRemaining></offeringSalesAmounts></offeringData></edgarSubmission>'''

def filing():return parse_filing(XML,index_record(HIT,'health','2026-06-30','2026-09-27'))

class SecRecentTests(unittest.TestCase):
    def test_query_selects_form_d_family_not_amendments_only(self):
        q=parse_qs(urlparse(search_url('health','2026-06-30','2026-09-27',100)).query)
        self.assertEqual(q['forms'],['D'])
        self.assertEqual(q['from'],['100'])
        amendment={**HIT,'_source':{**HIT['_source'],'form':'D/A'}}
        self.assertFalse(index_record(HIT,'health','2026-06-30','2026-09-27')['amendment'])
        self.assertTrue(index_record(amendment,'health','2026-06-30','2026-09-27')['amendment'])
    def test_original_fields_and_amount_bases_not_stage_inference(self):
        r=filing()
        self.assertEqual(r['amount_sold']['usd'],'4000000')
        self.assertEqual(r['offering_amount']['usd'],'10000000')
        self.assertEqual(r['stage'],'unknown')
        self.assertFalse(r['source_verified'])
        self.assertFalse(r['funding_event_verified'])
        self.assertEqual(sec_gate(r,'2026-09-27')['status'],'review')
    def test_xml_safety_identity_and_no_unvalidated_dates(self):
        with self.assertRaises(ValueError):parse_filing(b'<!DOCTYPE a>'+XML,filing())
        with self.assertRaises(ValueError):parse_filing(XML.replace(b'<cik>123',b'<cik>999'),filing())
        with self.assertRaises(ValueError):parse_filing(XML.replace(b'2026-09-01',b'not-a-date'),filing())
        self.assertIsNone(index_record(HIT,'health','2026-09-21','2026-09-27'))
    def test_nonstartup_and_old_round_gates(self):
        r=filing()
        for change,reason in [({'pooled_fund':True},'pooled_investment_fund'),({'amendment':True},'amendment_not_new_round'),
            ({'first_sale_date':'2020-01-01'},'first_sale_outside_recent_window'),({'debt':True,'equity':False},'debt_without_confirmed_equity'),
            ({'amount_sold':{'usd':'0'}},'no_confirmed_sales'),({'first_sale_date':'2026-10-01'},'first_sale_after_snapshot')]:
            self.assertEqual(sec_gate({**r,**change},'2026-09-27')['reason'],reason)
    def test_links_are_provisional_and_do_not_copy_stage(self):
        r=filing();news=[{'id':'n','company_name':'Example Health','published_date':'2026-09-19','stage':'series a'}]
        links=candidate_links([r],news)
        self.assertEqual(len(links),1);self.assertFalse(links[0]['entity_match_verified'])
        self.assertEqual(r['stage'],'unknown');self.assertFalse(r['funding_event_verified'])
    def test_human_verified_sec_round_can_enter_later_model_corpus(self):
        r=filing();r['stage']='series a'
        self.assertEqual(eligibility(r,THESIS,'2026-09-27')['status'],'review')
        r['funding_event_verified']=True
        r['funding_verification']={'verified':True,'reviewer_id':'synthetic-human','funding_date':'2026-09-01',
            'source_published_date':'2026-09-02',
            'stage':'Series A','source_url':'https://fixture.test/announcement','evidence':'Synthetic evidence only'}
        self.assertEqual(eligibility(r,THESIS,'2026-09-27')['status'],'eligible')
        r['funding_verification']['stage']='series b'
        self.assertEqual(eligibility(r,THESIS,'2026-09-27')['status'],'review')
    def test_combined_manifest_retains_unmatched_sec_and_checks_hashes(self):
        news={'dataset_id':'news','as_of':'2026-09-27','records':[]}
        r=filing();r['eligibility']=sec_gate(r,'2026-09-27');links=candidate_links([r],[])
        sec={'dataset_id':'sec','as_of':'2026-09-27','news_dataset_sha256':fingerprint(news),'records':[r],'candidate_links':links,'audit':{}}
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp);(d/'news.json').write_text(json.dumps(news));(d/'sec.json').write_text(json.dumps(sec))
            create_manifest(d/'news.json',d/'sec.json',d/'combined.json')
            combined=load_discovery(d/'combined.json')
            self.assertEqual(len(combined['records']),1)
            out=prepare_sec_review(combined,THESIS,[],d/'review')
            self.assertEqual(out['selected'],1);self.assertEqual(out['without_news_match_in_loaded_snapshot'],1)
            a=json.loads((d/'review/batch_01/reviewer_R1.json').read_text())
            self.assertIsNone(a['records'][0]['relevance_label'])
            self.assertNotIn('candidate_news_ids',a['records'][0])
            self.assertIn('cumulative',a['records'][0]['filing_facts'])
            (d/'news.json').write_text(json.dumps({**news,'changed':True}))
            with self.assertRaisesRegex(ValueError,'hash'):load_discovery(d/'combined.json')
    def test_same_cik_cannot_leak_through_different_aliases(self):
        d,l,m=focused_fixture.FocusedStudyTests().fixture()
        d['records'][0]['cik']='123';d['records'][-1]['cik']='0000000123'
        m['dataset_sha256']=l['dataset_sha256']=fingerprint(d)
        with self.assertRaisesRegex(ValueError,'CIK leakage'):validate(d,l,m,json.loads((Path(__file__).resolve().parents[1]/'config/life_health_thesis.json').read_text()))

class SecDownloadTests(unittest.TestCase):
    def collector(self):
        import importlib.util
        spec=importlib.util.spec_from_file_location('recent_sec_collector',Path(__file__).resolve().parents[1]/'scripts/collect_recent_sec.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        return module
    def test_server_error_retried_once_and_success_cached(self):
        from unittest.mock import patch,MagicMock
        from urllib.error import HTTPError
        module=self.collector();url='https://efts.sec.gov/LATEST/search-index?q=fixture'
        response=MagicMock();response.__enter__.return_value.read.return_value=b'{}'
        opener=MagicMock();opener.open.side_effect=[HTTPError(url,500,'server',{},None),response]
        with tempfile.TemporaryDirectory() as tmp,patch.object(module,'build_opener',return_value=opener),patch.object(module.time,'sleep'):
            a=module.fetch(url,Path(tmp),'Fixture',100)
            self.assertEqual(a['status'],'complete');self.assertEqual(len(a['attempts']),2)
            module.fetch(url,Path(tmp),'Fixture',100)
            self.assertEqual(opener.open.call_count,2)
    def test_access_denial_is_not_retried_even_on_resume(self):
        from unittest.mock import patch,MagicMock
        from urllib.error import HTTPError
        module=self.collector();url='https://www.sec.gov/Archives/fixture.xml'
        opener=MagicMock();opener.open.side_effect=HTTPError(url,403,'denied',{},None)
        with tempfile.TemporaryDirectory() as tmp,patch.object(module,'build_opener',return_value=opener),patch.object(module.time,'sleep'):
            self.assertEqual(module.fetch(url,Path(tmp),'Fixture',100)['http_status'],403)
            self.assertEqual(module.fetch(url,Path(tmp),'Fixture',100)['http_status'],403)
            self.assertEqual(opener.open.call_count,1)
    def test_document_denial_stops_before_next_batch(self):
        from unittest.mock import patch
        module=self.collector()
        records=[{'document_url':f'https://www.sec.gov/Archives/{i}.xml'} for i in range(6)]
        def response(url,*args):
            return {'url':url,'status':'failed','http_status':403} if url.endswith('/0.xml') else {'url':url,'status':'complete','body':'<fixture/>'}
        with tempfile.TemporaryDirectory() as tmp,patch.object(module,'fetch',side_effect=response) as call:
            out=list(module.fetch_documents(records,Path(tmp),'Fixture'))
        self.assertEqual(len(out),2);self.assertEqual(call.call_count,2)
