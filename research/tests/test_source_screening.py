"""Failure-oriented checks for event contamination, identity mistakes and leakage."""
import copy
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'scripts')]
from venture_sourcing.source_screening import screen_event, screen_company, validate_profile
from prepare_screening_development import prepare


def row(name='Sample Systems, Inc.'):
    return {'stable_company_id':'sample:1','company':name,'aliases':[name],
            'source_group':'SEC-containing','source_urls':['https://www.sec.gov/Archives/edgar/data/123/notice.htm'],
            'records':[{'id':'sec:1','kind':'sec_filing','date':'2026-10-01','title':'Form D',
                        'amount_millions':25,'amount_basis':'sec_amount_sold','stage':'Series A',
                        'source_url':'https://www.sec.gov/Archives/edgar/data/123/notice.htm'}]}


def profile():
    return {'stable_company_id':'sample:1','company':'Sample Systems, Inc.',
            'website':'https://sample.example/','description_url':'https://sample.example/',
            'description':'Workflow software for insurers.','checked_on':'2026-10-14',
            'analyst_checked':True,'limitations':[],
            'identity_evidence':[{'kind':'legal_name','issuer_name':'Sample Systems, Inc.',
                                  'url':'https://sample.example/terms','excerpt':'Sample Systems, Inc.'}]}


class ScreeningTests(unittest.TestCase):
    def test_sec_amount_and_stored_stage_never_become_round_facts(self):
        result=screen_company(row(),profile())
        self.assertEqual(result['funding']['stage'],'Unknown')
        self.assertIsNone(result['events'][0]['round_size'])
        self.assertIsNone(result['funding']['current_open_raise'])

    def test_contract_money_is_not_funding_confirmation(self):
        event={'id':'news:1','source_url':'https://news.example/1','kind':'announcement','title':'Example secures $50 million Navy contract'}
        self.assertEqual(screen_event(event)['type'],'other_event_candidate')
        self.assertIsNone(screen_event(event)['round_size'])

    def test_mixed_headline_not_discarded(self):
        event={'id':'news:2','source_url':'https://news.example/2','kind':'announcement','title':'Example raises Series A and wins customer contract'}
        self.assertEqual(screen_event(event)['type'],'mixed_event_needs_review')

    def test_operating_company_with_vehicle_word_retained(self):
        result=screen_company(row('Hotel Software, Inc.'))
        self.assertIn('possible_vehicle_or_asset_name',result['review_reasons'])
        self.assertFalse(result['excluded'])

    def test_missing_is_unresolved_not_negative_relevance(self):
        result=screen_company(row())
        self.assertFalse(result['ready_for_relevance_review'])
        self.assertNotIn('public_fit',result)

    def test_similar_name_is_not_identity_match(self):
        p=profile();p['identity_evidence'][0]['issuer_name']='Sample Insurance Systems, Inc.'
        self.assertEqual(validate_profile(row(),p)['status'],'unresolved')

    def test_legal_name_must_be_in_excerpt(self):
        p=profile();p['identity_evidence'][0]['excerpt']='Sample is a workflow tool'
        self.assertEqual(validate_profile(row(),p)['status'],'unresolved')

    def test_wrong_domain_description_rejected(self):
        p=profile();p['description_url']='https://different.example/'
        with self.assertRaises(ValueError):validate_profile(row(),p)

    def test_unchecked_profile_rejected(self):
        p=profile();p['analyst_checked']=False
        with self.assertRaises(ValueError):validate_profile(row(),p)

    def test_old_primary_round_not_recent_because_news_reposted(self):
        p=profile();p['funding_evidence']={'stage':'Series A','url':'https://sample.example/round','announced_on':'2025-01-01','analyst_checked':True}
        self.assertEqual(screen_company(row(),p)['funding']['eligibility'],'outside_recency_window_or_missing_date')

    def test_later_round_separate_from_business_relevance(self):
        p=profile();p['funding_evidence']={'stage':'Series C','url':'https://sample.example/round','announced_on':'2026-10-01','analyst_checked':True}
        r=screen_company(row(),p)
        self.assertTrue(r['ready_for_relevance_review'])
        self.assertEqual(r['funding']['eligibility'],'outside_preferred_stage')

    def test_profile_discovered_prior_domain_blocks_selection(self):
        data={'registry':{'records':[{'identity_keys':[['description_host','sample.example']]}]},
              'f1':{'records':[]},'u5':{'records':[]},'frame':{'reconciled_candidates':[row()]},
              'profiles':{'profiles':[profile()],'merges':[]}}
        with self.assertRaisesRegex(ValueError,'overlaps prior'):prepare(data)

    def test_source_records_are_not_mutated(self):
        r=row();before=copy.deepcopy(r);screen_company(r,profile());self.assertEqual(r,before)


if __name__=='__main__':unittest.main()
