import json
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from venture_sourcing.expanded_discovery import windows, query_plan, audit, financing_signal
from venture_sourcing.expanded_review import select_sample, prepare_expanded
from venture_sourcing.focused_study import eligibility

THESIS={'recency_days':90,'preferred_stages':['pre-seed','seed','series a','series b'],'version':'fixture'}

def row(rid,name='Example',scope='insurance_focus',stage='series a'):
    return {'id':rid,'title':f'{name} raises $10 million in {stage}', 'publisher':'Fixture',
        'company_name':name,'source_url':'https://fixture.test/'+rid,'published_date':'2026-09-10',
        'stage':stage,'kind':'announcement','discovery_queries':[scope]}

class ExpandedDiscoveryTests(unittest.TestCase):
    def test_disjoint_windows_cover_exact_scope(self):
        dates=[]
        for start,end in windows('2026-09-27',90,15):
            dates.extend(start+timedelta(days=i) for i in range((end-start).days+1))
        self.assertEqual(len(dates),90)
        self.assertEqual(len(set(dates)),90)
        self.assertEqual(dates[0],date(2026,6,30))
        self.assertEqual(dates[-1],date(2026,9,27))
        plan=query_plan('2026-09-27')
        self.assertEqual(len({p['query_id'] for p in plan}),len(plan))
        with self.assertRaises(ValueError):list(windows('2026-09-27',90,0))
    def test_funding_screen_rejects_premium_and_budget_noise(self):
        for title in ['Example raises $4.5 million','Example secures Series B','Example lands pre-seed investment']:
            self.assertTrue(financing_signal(title))
        for title in ['Employer raises health insurance premiums','Health insurance funding gap grows']:
            self.assertFalse(financing_signal(title))
        ipo=row('ipo','Example',stage='unknown');ipo['title']='Example raises $50 million in IPO'
        self.assertEqual(eligibility(ipo,THESIS,'2026-09-27')['status'],'excluded')
    def test_duplicate_articles_are_not_independent_company_samples(self):
        rows=[row('a'),row('b'),row('c','Different','broad_controls')]
        rows[0]['publisher']='One';rows[0]['title']+=' - One'
        rows[1]['publisher']='Two';rows[1]['title']+=' - Two'
        report=audit(rows,THESIS,'2026-09-27')
        self.assertEqual(report['normalized_headline_groups'],2)
        self.assertEqual(report['provisional_round_groups'],2)
        chosen,summary=select_sample(rows,[],target=5,control_fraction=.2)
        self.assertEqual(len(chosen),2)
        self.assertEqual(summary['shortfall'],3)
        self.assertEqual(summary['human_labels'],0)
    def test_pilot_exclusion_stage_gates_and_control_limit(self):
        rows=[row('p','Pilot'),row('c','Control','broad_controls'),row('d','Later',stage='series c'),row('f','Focus'),row('u','Unknown','broad_controls',stage='unknown')]
        audit(rows,THESIS,'2026-09-27')
        chosen,_=select_sample(rows,[{'company_name':'Pilot'}],target=5)
        self.assertEqual({r['id'] for r in chosen},{'c','f'})
        controls=[row(str(i),str(i),'broad_controls') for i in range(20)]
        audit(controls,THESIS,'2026-09-27')
        chosen,summary=select_sample(controls,[],10)
        self.assertEqual(len(chosen),2)
        self.assertEqual(summary['shortfall'],8)
    def test_blinded_batches_reproducible_and_preserve_outputs(self):
        data={'dataset_id':'synthetic','as_of':'2026-09-27','records':[row(str(i),f'Example{i}') for i in range(10)]}
        with tempfile.TemporaryDirectory() as tmp:
            dest=Path(tmp)/'review'
            summary=prepare_expanded(data,THESIS,[],dest,target=6,batch_size=2)
            self.assertEqual(summary['selected'],6)
            all_ids=[]
            for batch in summary['batches']:
                a=json.loads((dest/batch['batch']/'reviewer_R1.json').read_text())
                b=json.loads((dest/batch['batch']/'reviewer_R2.json').read_text())
                self.assertEqual({r['id'] for r in a['records']},{r['id'] for r in b['records']})
                for r in a['records']:
                    self.assertNotIn('sampling_scope',r)
                    self.assertNotIn('eligibility',r)
                    self.assertIsNone(r['relevance_label'])
                    self.assertTrue(all(isinstance(link,str) for link in r['related_sources']))
                all_ids.extend(r['id'] for r in a['records'])
            self.assertEqual(len(set(all_ids)),6)
            again=prepare_expanded(data,THESIS,[],Path(tmp)/'again',target=6,batch_size=2)
            self.assertEqual(summary,again)
            with self.assertRaises(FileExistsError):prepare_expanded(data,THESIS,[],dest)
