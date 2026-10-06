"""Verify an uploaded run's arithmetic and provenance without rerunning embeddings."""
import argparse
import json
from pathlib import Path
import numpy as np
from compare_development import ROOT,classification,rank_metrics,sha

def verify(folder):
    read=lambda n:json.loads((folder/n).read_text())
    metrics=read('metrics.json');predictions=read('predictions.json');dataset=read('development-dataset.json')
    by={r['review_id']:r for r in dataset['records']};known={rid for rid,r in by.items() if r['grade'] is not None}
    assert len(by)==len(dataset['records'])==100
    assert len(predictions)==len({r['review_id'] for r in predictions})==95
    assert {r['review_id'] for r in predictions}==known
    assert by['R2-012']['grade']==1
    assert dataset==json.loads((ROOT/'outputs/development_2026-10-06/development-dataset.json').read_text())
    for path,digest in metrics['provenance']['inputs_sha256'].items():
        assert sha((ROOT/path).read_bytes())==digest,path
    assert sha((ROOT/'scripts/compare_development.py').read_bytes())==metrics['provenance']['script_sha256']
    assert sha((ROOT/'config/development_2026-10-06.json').read_bytes())==metrics['provenance']['protocol_sha256']
    assert read('protocol.json')==metrics['protocol']==json.loads((ROOT/'config/development_2026-10-06.json').read_text())
    for filename in ['final-test-exclusions.json','llm-requests.jsonl']:
        assert (folder/filename).read_bytes()==(ROOT/'outputs/development_2026-10-06'/filename).read_bytes()
    y=np.asarray([r['grade'] for r in predictions]);names=list(predictions[0]['models'])
    for r in predictions:
        assert r['grade']==by[r['review_id']]['grade'] and r['group']==by[r['review_id']]['group']
        assert set(r['models'])==set(names)
        for model in r['models'].values():
            if model['probabilities'] is not None:
                p=np.asarray(model['probabilities'])
                assert p.shape==(3,) and np.isfinite(p).all() and (p>=0).all()
                assert abs(p.sum()-1)<1e-10 and int(p.argmax())==model['predicted_grade']
                assert abs(float(p@np.array([0,1,3]))-model['score'])<1e-10
    for name in names:
        pred=np.asarray([r['models'][name]['predicted_grade'] for r in predictions])
        assert classification(y,pred)==metrics['models'][name]['classification'],name
        for group in ['R1','R2','SEC-containing','news-only','description-sourced','description-missing']:
            ix=[i for i,r in enumerate(predictions) if by[r['review_id']]['batch']==group or by[r['review_id']]['source_group']==group or
                ('description-sourced' if by[r['review_id']]['description_sourced'] else 'description-missing')==group]
            assert classification(y[ix],pred[ix])==metrics['models'][name]['subgroups'][group],(name,group)
    covered=[]
    for fold in metrics['folds']:
        train=set(fold['train_ids']);test=set(fold['evaluation_ids'])
        assert not train&test and train|test==known
        assert not {by[k]['group'] for k in train}&{by[k]['group'] for k in test}
        covered.extend(test)
        for inner in fold['inner_splits']:
            a=set(inner['train_ids']);b=set(inner['validation_ids'])
            assert not a&b and a|b==train
            assert not {by[k]['group'] for k in a}&{by[k]['group'] for k in b}
        rows=[r for r in predictions if r['review_id'] in test]
        assert all(r['outer_fold']==fold['fold'] for r in rows)
        truth=np.asarray([r['grade'] for r in rows])
        for name in names:
            pred=np.asarray([r['models'][name]['predicted_grade'] for r in rows])
            assert classification(truth,pred)==fold['models'][name]['classification']
            if name!='majority':
                scores=[r['models'][name]['score'] for r in rows]
                assert len(fold['models'][name]['ranking'])==2
                for k,stored in zip([10,20],fold['models'][name]['ranking']):
                    for key,value in rank_metrics(truth.tolist(),scores,k).items():
                        if isinstance(value,float):assert abs(value-stored[key])<1e-10
                        else:assert value==stored[key]
    assert len(covered)==len(set(covered))==95
    model=read('model.json')
    assert set(model['training_ids'])==known and len(model['training_ids'])==95
    assert model['selected']==metrics['final_fit']['selected']
    assert model['selected']['family']=='word_tfidf'
    return {'status':'passed','scope':'Artifact provenance, split separation, probability consistency and metric arithmetic; embeddings were not independently rerun.',
        'reviewed_rows':100,'known_labels':95,'unknown_labels':5,'numerant_grade':'Medium',
        'classification_models_verified':names,'folds_verified':len(metrics['folds']),
        'ranking_k_verified':[10,20],'checks':['Frozen dataset and input/script/protocol hashes match',
        'Labels and unknown exclusions preserved','Every known row evaluated once outside its training group',
        'Inner splits stay inside outer training folds','Probabilities normalize and reproduce decisions/ranking scores',
        'Aggregate, fold and subgroup classification metrics recompute','Within-fold ranking metrics recompute',
        'Blind LLM requests and reviewed-company exclusions unchanged','Exported model remains TF-IDF, not an embeddings deployment artifact'],
        'uploaded_files_sha256':{p.name:sha(p.read_bytes()) for p in sorted(folder.iterdir()) if p.is_file() and p.name in
            ['development-dataset.json','final-test-exclusions.json','llm-requests.jsonl','metrics.json','model.json','predictions.json','protocol.json','report.md']},
        'reproduction_gaps':['Sentence-transformers, torch and other runtime versions were not included in the upload.',
            'Checkpoint file hashes are recorded, but the download revision text and model weights were not uploaded.',
            'Elapsed runtime, peak memory and inference device were not recorded.'],
        'live_ranking_changed':False,'fresh_test_completed':False,'llm_evaluated':False}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();result=verify(args.folder)
    with args.output.open('x') as f:f.write(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k] for k in ['status','reviewed_rows','known_labels','folds_verified']}))

if __name__=='__main__':main()
