"""Independent checks of saved U5 predictions; never retrain or rescore companies."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import numpy as np
from sklearn.metrics import f1_score, ndcg_score

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/unum_fresh_results_2026-10-14'


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def close(a,b):
    assert (a is None and b is None) or (a is not None and b is not None and abs(a-b)<1e-10),(a,b)


def precision_at(y,s,k):
    cutoff=sorted(s,reverse=True)[k-1]
    ahead=[i for i,v in enumerate(s) if v>cutoff]
    tied=[i for i,v in enumerate(s) if v==cutoff]
    return (sum(y[i]>0 for i in ahead)+(k-len(ahead))*sum(y[i]>0 for i in tied)/len(tied))/k


def main():
    pred=json.loads((OUT/'predictions.json').read_text())
    metric=json.loads((OUT/'metrics.json').read_text())
    manifest=json.loads((OUT/'manifest.json').read_text())
    labelpath=ROOT/'outputs/unum_fresh_labels_2026-10-14/labels.json'
    packetpath=ROOT/'outputs/unum_fresh_review_2026-10-13/review-packet.json'
    protocolpath=ROOT/'outputs/unum_test_setup_2026-10-13/protocol.json'
    labels=json.loads(labelpath.read_text());lm={r['review_id']:r for r in labels['records']}
    packet=json.loads(packetpath.read_text());pm={r['review_id']:r for r in packet['records']}
    protocol=json.loads(protocolpath.read_text())
    for name,path in [('packet_sha256',packetpath),('labels_sha256',labelpath),('protocol_sha256',protocolpath)]:assert manifest[name]==sha(path)
    for name,digest in protocol['frozen_files_sha256'].items():assert sha(ROOT/name)==digest,name
    assert labels['labels_frozen'] is True
    assert len(pred)==len({r['review_id'] for r in pred})==50
    assert {r['review_id'] for r in pred}==set(lm)==set(pm)
    for r in pred:
        assert ('notes_verbatim' not in r and 'unum_priority' not in r and 'public_fit' not in r)
        for m in protocol['methods']:
            assert (r['methods'][m]['grade']==-1)==(not pm[r['review_id']]['description_sourced'])
    known=[r for r in pred if lm[r['review_id']]['public_fit']!='Unknown']
    y=[{'Low':0,'Medium':1,'High':2}[lm[r['review_id']]['public_fit']] for r in known]
    details={}
    for m in protocol['methods']:
        p=[r['methods'][m]['grade'] for r in known];s=[r['methods'][m]['score'] for r in known]
        c=metric['models'][m]['classification'];b=c['broad']
        tp=sum(a>0 and v>0 for a,v in zip(y,p));fp=sum(a==0 and v>0 for a,v in zip(y,p));fn=sum(a>0 and v<=0 for a,v in zip(y,p))
        assert (tp,fp,fn)==(b['tp'],b['fp'],b['fn'])
        close(b['precision'],tp/(tp+fp) if tp+fp else None);close(b['recall'],tp/(tp+fn) if tp+fn else None)
        close(b['f1'],2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None)
        close(c['macro_f1'],float(f1_score(y,p,labels=[0,1,2],average='macro',zero_division=0)))
        for rank in metric['models'][m]['ranking_known_labels']:
            k=rank['k'];close(rank['precision'],precision_at(y,s,k));close(rank['recall'],precision_at(y,s,k)*k/sum(v>0 for v in y))
            close(rank['ndcg_exponential_gain'],float(ndcg_score([2**np.array(y)-1],[s],k=k,ignore_ties=False)))
        details[m]={'tp':tp,'fp':fp,'fn':fn,'missed_with_sourced_description':sum(a>0 and v==0 for a,v in zip(y,p)),'missed_without_description':sum(a>0 and v==-1 for a,v in zip(y,p))}
    rng=np.random.default_rng(protocol['bootstrap']['seed']);diff=[]
    groups=[[i for i,r in enumerate(known) if r['source_group']==s] for s in protocol['strata']]
    for _ in range(protocol['bootstrap']['iterations']):
        ids=[int(i) for g in groups if g for i in rng.choice(g,len(g),replace=True)]
        by=[y[i] for i in ids]
        diff.append(precision_at(by,[known[i]['methods']['unum_v041']['score'] for i in ids],10)-precision_at(by,[known[i]['methods']['legacy_description_first']['score'] for i in ids],10))
    for a,b in zip(np.quantile(diff,[.025,.975]),metric['primary_p10_difference']['paired_stratified_bootstrap_percentile_95']):close(a,b)
    result={'status':'verified','checks':['original frozen file hashes','packet, labels and protocol hashes','50 unique matched IDs','abstentions match missing descriptions','binary confusion counts and precision/recall/F1','three-class macro-F1 using scikit-learn','tie-averaged Precision@K and Recall@K using independent cutoff calculation','NDCG using scikit-learn','paired stratified bootstrap from saved predictions'],
            'model_scoring_rerun':False,'training_or_tuning_performed':False,
            'label_freeze_commit_before_scoring':'a5c93447b7b73a22fbe06942e063b98642ebb0c0',
            'public_fit_counts':dict(Counter(r['public_fit'] for r in lm.values())),
            'source_counts':dict(Counter(r['source_group'] for r in pred)),
            'positive_counts_by_source':{s:sum(lm[r['review_id']]['public_fit'] in ['Medium','High'] for r in pred if r['source_group']==s) for s in protocol['strata']},
            'descriptions_sourced':sum(r['description_sourced'] for r in pm.values()),
            'known_labels_without_description':sum(not pm[r['review_id']]['description_sourced'] for r in known),
            'error_counts':details,
            'output_sha256':{name:sha(OUT/name) for name in ['predictions.json','metrics.json','manifest.json']}}
    (OUT/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
