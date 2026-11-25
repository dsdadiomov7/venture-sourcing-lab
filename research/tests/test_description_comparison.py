import copy
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from evaluate_description_comparison import compare


class DescriptionComparisonChecks(unittest.TestCase):
    def setUp(self):
        self.labels=json.loads((ROOT/'data/labels/r1_2026-10-04.json').read_text())
        self.snapshot=json.loads((ROOT/'data/enrichment/r1_company_descriptions_2026-10-05.json').read_text())
        self.thesis=json.loads((ROOT/'config/life_health_thesis.json').read_text())

    def test_coverage_and_paired_denominators(self):
        r=compare(self.labels,self.thesis,self.snapshot)
        self.assertEqual(r['coverage']['sourced'],42)
        self.assertEqual(r['all_scorable']['after']['evaluated'],47)
        self.assertEqual(r['covered_only_paired']['after']['evaluated'],40)
        for row in self.snapshot['records']:
            if row['status']=='sourced':
                self.assertTrue(row['source_url'].startswith('https://'))
                self.assertLessEqual(len(row['description'].removesuffix(' …').split()),25)

    def test_missing_descriptions_and_notes_never_leak(self):
        base=compare(self.labels,self.thesis,self.snapshot)
        altered=copy.deepcopy(self.snapshot)
        for r in altered['records']:
            r['identity_note']='life insurance health insurance payer underwriting'
            if r['status']!='sourced':
                r['description']='life insurance health insurance payer underwriting'
        test=compare(self.labels,self.thesis,altered)
        self.assertEqual(base['all_scorable'],test['all_scorable'])

    def test_description_is_actually_scored(self):
        altered=copy.deepcopy(self.snapshot)
        target=altered['records'][0]
        target['description']='life insurance health insurance'
        r=compare(self.labels,self.thesis,altered)
        scored=next(x for x in r['all_scorable']['after']['ranked_evaluated_records'] if x['review_id']==target['review_id'])
        self.assertGreaterEqual(scored['score'],10)

    def test_unknown_id_fails_closed(self):
        altered=copy.deepcopy(self.snapshot)
        altered['records'][0]['review_id']='unmatched'
        with self.assertRaises(ValueError):
            compare(self.labels,self.thesis,altered)


if __name__=='__main__':unittest.main()
