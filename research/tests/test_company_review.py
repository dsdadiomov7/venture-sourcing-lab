import unittest
from venture_sourcing.company_review import company_groups, reviewable_news, prepare_company_review


def news(rid, name, scope='focus'):
    return {'id':rid,'company_name':name,'source_kind':'news','published_date':'2026-09-01',
            'source_url':'https://fixture.test/'+rid,'title':name+' raises Series A funding',
            'stage':'series a','eligibility':{'status':'eligible'},'sampling_scope':scope,'headline_financing_signal':True}


def sec(rid, name, cik):
    return {**news(rid,name),'source_kind':'sec','cik':cik,'stage':'unknown',
            'filing_retrieval_status':'retrieved','eligibility':{'reason':'stage_and_insurance_use_case_unconfirmed'}}


class CompanyReviewTests(unittest.TestCase):
    def test_ambiguous_names_never_merge_distinct_ciks(self):
        rows=[sec('s1','Example Health','001'),sec('s2','Example Health','002'),news('n','Example Health')]
        groups=company_groups({'records':rows,'candidate_links':[{'sec_id':s,'news_id':'n'} for s in ('s1','s2')]})
        self.assertEqual(len(groups),3)
        self.assertEqual(sum(len(g['source_ids']) for g in groups),3)
        self.assertTrue(all(any('Ambiguous' in f for f in g['flags']) for g in groups))

    def test_link_preserves_source_stages_and_unknown_names(self):
        rows=[sec('s','Example Health, Inc.','001'),news('n','Example Health'),news('x',''),news('y','')]
        groups=company_groups({'records':rows,'candidate_links':[{'sec_id':'s','news_id':'n'}]})
        self.assertEqual(len(groups),3)
        mixed=next(g for g in groups if len(g['source_ids'])==2)
        self.assertFalse(mixed['identity_verified'])
        self.assertEqual({s['stage'] for s in mixed['sources']},{'unknown','series a'})

    def test_packets_blinded_disjoint_order_and_reproducible(self):
        rows=([sec('s'+str(i),'Issuer '+str(i),str(i)) for i in range(25)] +
              [news('n'+str(i),'Company '+str(i)) for i in range(30)] +
              [news('c'+str(i),'Control '+str(i),'control') for i in range(20)])
        d={'dataset_id':'fixture','as_of':'2026-09-27','records':rows}
        args=(d,{'recency_days':90},[])
        a=prepare_company_review(*args);b=prepare_company_review(*args)
        self.assertEqual(a,b)
        r1,r2=a[1],a[2]
        self.assertEqual(len(r1['records']),50);self.assertEqual(len(r2['records']),15)
        self.assertTrue({r['review_id'] for r in r2['records']} <= {r['review_id'] for r in r1['records']})
        for packet in (r1,r2):
            for r in packet['records']:
                self.assertIsNone(r['relevance']);self.assertIsNone(r['stage_eligibility'])
                for s in r['sources']:
                    self.assertNotIn('sampling_scope',s);self.assertNotIn('eligibility',s)

    def test_nonfinancing_headlines_excluded_from_pilot(self):
        r=news('n','Amazon');r['title']='Amazon raises minimum starting pay'
        self.assertFalse(reviewable_news(r))
        self.assertTrue(reviewable_news(news('n','Example Health')))
