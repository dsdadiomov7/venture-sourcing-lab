import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from venture_sourcing.unum_ranking import assess_capability, rank_public, attach_reviews


class RankingBoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = json.loads((ROOT/'config/unum_ranking_v0_4_1.json').read_text())

    def record(self, text, **extra):
        return {'review_id': 'synthetic-1', 'company': 'Synthetic fixture',
                'description': text, 'description_source_url': 'https://example.org/product', **extra}

    def test_human_fields_and_headlines_cannot_change_public_score(self):
        row = self.record('Software automates insurance claims document processing.')
        poisoned = {**row, 'grade': 0, 'reason_verbatim': 'Reject because internal vendor overlap',
                    'relevance': 'Low', 'potential_use_case_question': 'Life benefits insurance AI',
                    'features': {'title': 'Raises Series B life insurance AI'}}
        self.assertEqual(rank_public([row],self.config), rank_public([poisoned],self.config))

    def test_no_description_abstains_even_with_funding_headline(self):
        row={'review_id':'missing','company':'Missing','description_sourced':False,
             'features':{'title':'Insurance claims AI raises Series A'},'description_url':'https://example.org'}
        result=rank_public([row],self.config,{'missing':2.9})[0]
        self.assertEqual(result['capability']['status'],'Insufficient evidence')
        self.assertIsNone(result['legacy_model_score'])

    def test_adjacent_market_and_benefits_distinction(self):
        cases=[('AI tools for employee benefits enrollment and navigation.','Direct workflow evidence'),
               ('AI handles patient scheduling and billing for healthcare providers.','Adjacent market'),
               ('Software automates motor insurance policy verification.','Adjacent market'),
               ('AI manages contracts and onboarding for external workers.','Potential transfer'),
               ('AI insurance underwriting covers life, health and property.','Potential transfer')]
        for text,status in cases:
            with self.subTest(text=text):self.assertEqual(assess_capability(self.record(text),self.config)['status'],status)

    def test_manual_low_is_visible_without_rewriting_model_result(self):
        ranked=rank_public([self.record('AI tools automate employee benefits enrollment.')],self.config,{'synthetic-1':2.4})
        result=attach_reviews(ranked,[{'original_review_id':'synthetic-1','review_id':'U4-X','relevance':'Low','reason_verbatim':'Prior internal review.'}])
        self.assertEqual(result[0]['public_rank'],ranked[0]['public_rank'])
        self.assertEqual(result[0]['capability'],ranked[0]['capability'])
        self.assertEqual(result[0]['unum_review']['status'],'Low')
        self.assertNotIn('unum_review',ranked[0])

    def test_evidence_offsets_are_from_description(self):
        row=self.record('Software automates insurance policy documents.')
        result=assess_capability(row,self.config)
        for matches in result['evidence'].values():
            for m in matches:self.assertEqual(row['description'][m['start']:m['end']],m['term'])

    def test_negation_duplicate_and_invalid_scores(self):
        self.assertNotEqual(assess_capability(self.record('Software does not automate insurance claims.'),self.config)['status'],'Direct workflow evidence')
        row=self.record('Insurance software automates claims.')
        with self.assertRaises(ValueError):rank_public([row,row],self.config)
        with self.assertRaises(ValueError):rank_public([row],self.config,{'synthetic-1':float('nan')})
        with self.assertRaises(ValueError):attach_reviews(rank_public([row],self.config),[{'original_review_id':'absent','review_id':'U4-X','relevance':'High'}])


if __name__=='__main__':unittest.main()
