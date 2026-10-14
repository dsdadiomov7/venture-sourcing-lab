import sys
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from evaluate_unum_fresh import classification,evaluate

class MetricsTests(unittest.TestCase):
    def test_abstention_is_retained(self):
        c=classification([0,1,2],[0,-1,2])
        self.assertEqual(c['confusion_rows_low_medium_high_columns_low_medium_high_abstain'],[[1,0,0,0],[0,0,0,1],[0,0,1,0]])
        self.assertEqual(c['broad']['recall'],.5)
        self.assertEqual(c['prediction_coverage'],2/3)
    def test_known_hand_calculation(self):
        c=classification([0,0,1,2],[0,2,1,1])
        self.assertEqual(c['broad']['tp'],2);self.assertEqual(c['broad']['fp'],1)
        self.assertAlmostEqual(c['broad']['precision'],2/3)
    def test_unknown_bounds_ties_and_private_isolation(self):
        protocol={'methods':['unum_v041','legacy_description_first','keywords_common_input'],'strata':{'SEC-containing':5,'news-only':5},'bootstrap':{'seed':4,'iterations':2}}
        p=[{'review_id':str(i),'source_group':'SEC-containing' if i<5 else 'news-only','methods':{m:{'score':0,'grade':-1} for m in protocol['methods']}} for i in range(10)]
        labels={'records':[{'review_id':str(i),'public_fit':'High' if i==0 else 'Unknown' if i==1 else 'Low','unum_priority':'Low'} for i in range(10)]}
        result=evaluate(p,labels,protocol)
        self.assertEqual(result['known'],9)
        self.assertEqual(result['models']['unum_v041']['full_pool_unknown_precision_bounds'][0]['precision_lower_upper'],[.1,.2])
        labels['records'][0]['unum_priority']='High';self.assertEqual(result,evaluate(p,labels,protocol))

if __name__=='__main__':unittest.main()
