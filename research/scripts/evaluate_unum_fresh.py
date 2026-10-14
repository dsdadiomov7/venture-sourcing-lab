"""Frozen v0.4.1 fresh-study scoring; run only after independent labels are saved."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from compare_development import portable_predict
from evaluate_r2_holdout import rank_metrics

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from venture_sourcing.unum_ranking import public_input, rank_public
from venture_sourcing.baseline import score_record

SETUP = ROOT/'outputs/unum_test_setup_2026-10-13/protocol.json'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_setup():
    protocol = json.loads(SETUP.read_text())
    for name, expected in protocol['frozen_files_sha256'].items():
        if sha(ROOT/name) != expected:
            raise ValueError(f'Frozen input changed: {name}')
    return protocol


def score(rows):
    config=json.loads((ROOT/'config/unum_ranking_v0_4_1.json').read_text())
    model=json.loads((ROOT/'outputs/description_first_2026-10-09/revision-model.json').read_text())
    thesis=json.loads((ROOT/'config/life_health_thesis.json').read_text())
    valid=[(r,public_input(r)) for r in rows if public_input(r)]
    texts=['\n'.join(x for x in [p['industry'],p['description']] if x.strip()) for _,p in valid]
    probs=portable_predict(model,texts) if texts else []
    learned={r['review_id']:float(p[1]+3*p[2]) for (r,_),p in zip(valid,probs)}
    grades={r['review_id']:int(np.argmax(p)) for (r,_),p in zip(valid,probs)}
    public={r['review_id']:r for r in rank_public(rows,config,learned)}
    mapping={'Direct workflow evidence':2,'Potential transfer':1,'Adjacent market':0,'No supported match':0,'Insufficient evidence':-1}
    output=[]
    for row in rows:
        identity=row['review_id'];p=public_input(row);new=public[identity]
        if p:
            baseline=score_record({'product_description':p['description'],'industry':p['industry']},thesis)
            keyword_grade={'low':0,'medium':1,'high':2}[baseline['baseline_label']]
            keyword_score=baseline['baseline_score']
        else:
            keyword_grade=-1;keyword_score=-1000000.0
        tier=new['capability']['status']
        new_score=(4-config['ranking_order'].index(tier))*4+(learned.get(identity,0))
        output.append({'review_id':identity,'source_group':row['source_group'],'company':row['company'],
                       'methods':{'unum_v041':{'grade':mapping[tier],'score':new_score},
                                  'legacy_description_first':{'grade':grades.get(identity,-1),'score':learned.get(identity,-1.0)},
                                  'keywords_common_input':{'grade':keyword_grade,'score':keyword_score}},
                       'capability':new['capability']})
    return output


def classification(grades,predicted):
    matrix=[[0]*4 for _ in range(3)]
    for a,p in zip(grades,predicted):matrix[a][p if p>=0 else 3]+=1
    per={}
    for i,name in enumerate(['Low','Medium','High']):
        tp=sum(a==i and p==i for a,p in zip(grades,predicted));fp=sum(a!=i and p==i for a,p in zip(grades,predicted));fn=sum(a==i and p!=i for a,p in zip(grades,predicted))
        per[name]={'precision':tp/(tp+fp) if tp+fp else None,'recall':tp/(tp+fn) if tp+fn else None,'f1':2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0.0,'support':sum(a==i for a in grades)}
    tp=sum(a>0 and p>0 for a,p in zip(grades,predicted));fp=sum(a==0 and p>0 for a,p in zip(grades,predicted));fn=sum(a>0 and p<=0 for a,p in zip(grades,predicted))
    return {'n':len(grades),'accuracy':sum(a==p for a,p in zip(grades,predicted))/len(grades) if grades else None,
            'macro_f1':sum(v['f1'] for v in per.values())/3 if grades else None,'per_class':per,
            'broad':{'tp':tp,'fp':fp,'fn':fn,'precision':tp/(tp+fp) if tp+fp else None,'recall':tp/(tp+fn) if tp+fn else None,'f1':2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None},
            'prediction_coverage':sum(p>=0 for p in predicted)/len(predicted) if predicted else None,
            'confusion_rows_low_medium_high_columns_low_medium_high_abstain':matrix}


def evaluate(predictions,labels,protocol):
    labelmap={r['review_id']:r for r in labels['records']}
    if len(labelmap)!=len(labels['records']) or set(labelmap)!={r['review_id'] for r in predictions}:
        raise ValueError('Labels must match every selected company exactly')
    categories={'Low':0,'Medium':1,'High':2,'Unknown':None}
    if any(r.get('public_fit') not in categories for r in labelmap.values()):raise ValueError('Invalid or missing public fit')
    known=[r for r in predictions if categories[labelmap[r['review_id']]['public_fit']] is not None]
    y=[categories[labelmap[r['review_id']]['public_fit']] for r in known]
    result={'known':len(known),'unknown':len(predictions)-len(known),'models':{}}
    for method in protocol['methods']:
        scores=[r['methods'][method]['score'] for r in known]
        rank=[rank_metrics(y,scores,k) for k in [10,20]]
        fullscores=[r['methods'][method]['score'] for r in predictions]
        bounds=[]
        for k in [10,20]:
            values=[]
            for fill in [0,2]:
                all_y=[categories[labelmap[r['review_id']]['public_fit']] for r in predictions]
                values.append(rank_metrics([fill if v is None else v for v in all_y],fullscores,k).get('precision'))
            bounds.append({'k':k,'precision_lower_upper':values})
        result['models'][method]={'classification':classification(y,[r['methods'][method]['grade'] for r in known]),'ranking_known_labels':rank,'full_pool_unknown_precision_bounds':bounds,
            'by_source':{s:{'n':sum(r['source_group']==s for r in known), 'classification':classification([categories[labelmap[r['review_id']]['public_fit']] for r in known if r['source_group']==s],[r['methods'][method]['grade'] for r in known if r['source_group']==s])} for s in protocol['strata']}}
    # Paired, stratified company bootstrap. No private-priority labels enter metrics.
    if len(known)>=10:
        rng=np.random.default_rng(protocol['bootstrap']['seed']);groups=[[i for i,r in enumerate(known) if r['source_group']==s] for s in protocol['strata']];diffs=[]
        for _ in range(protocol['bootstrap']['iterations']):
            idx=[int(i) for group in groups if group for i in rng.choice(group,len(group),replace=True)]
            by=[y[i] for i in idx]
            vals=[rank_metrics(by,[known[i]['methods'][m]['score'] for i in idx],10)['precision'] for m in ['unum_v041','legacy_description_first']]
            diffs.append(vals[0]-vals[1])
        result['primary_p10_difference']={'value':result['models']['unum_v041']['ranking_known_labels'][0]['precision']-result['models']['legacy_description_first']['ranking_known_labels'][0]['precision'],
            'paired_stratified_bootstrap_percentile_95':np.quantile(diffs,[.025,.975]).tolist(),'iterations':len(diffs)}
    else:result['primary_p10_difference']={'value':None,'reason':'Fewer than ten known labels'}
    result['strategic_priority_policy']='Optional internal priority is retained with labels, never used as model input or substituted for public-fit ground truth.'
    return result


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--packet',type=Path,required=True);parser.add_argument('--labels',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    if args.output.exists():raise ValueError('Use a new output directory; preserve first results')
    protocol=load_setup();packet=json.loads(args.packet.read_text());labels=json.loads(args.labels.read_text())
    if packet['protocol_version']!=protocol['version'] or labels.get('packet_sha256')!=sha(args.packet):raise ValueError('Packet or label provenance mismatch')
    if labels.get('labels_frozen') is not True:raise ValueError('Freeze returned labels before scoring')
    predictions=score(packet['records']);metrics=evaluate(predictions,labels,protocol)
    args.output.mkdir(parents=True)
    for name,value in [('predictions.json',predictions),('metrics.json',metrics),('manifest.json',{'packet_sha256':sha(args.packet),'labels_sha256':sha(args.labels),'protocol_sha256':sha(SETUP)})]:
        (args.output/name).write_text(json.dumps(value,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
    print('Saved predictions and evaluation. Keep the first result; do not tune on this test.')


if __name__=='__main__':main()
