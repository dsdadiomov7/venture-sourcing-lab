"""Score completed local LLM predictions against frozen human labels. No network calls."""
import argparse
import collections
import json
from pathlib import Path
import numpy as np
from sklearn.metrics import confusion_matrix
from compare_development import ROOT,load_dataset,import_llm,classification,rank_metrics,sha
from run_local_llm import load_requests,prediction,strict_json

def llm_metrics(rows,by_id):
    labels={'low':0,'medium':1,'high':2,'unknown':-1}
    truth=np.array([r['grade'] for r in rows]);pred=np.array([labels[by_id[r['review_id']]['label']] for r in rows])
    result=classification(truth,pred)
    # Include abstentions in denominators and in an explicit fourth confusion column.
    result.pop('confusion_rows_actual_columns_predicted')
    result['confusion_rows_low_medium_high_columns_low_medium_high_abstain']=confusion_matrix(truth,pred,labels=[0,1,2,-1])[:3,:].tolist()
    result['coverage']={'predicted':int(sum(pred!=-1)),'total':len(rows),'value':float(np.mean(pred!=-1))}
    result['model_abstentions']=sum(by_id[r['review_id']]['output_status']=='model_abstention' for r in rows)
    result['invalid_outputs']=sum(by_id[r['review_id']]['output_status']=='invalid_response' for r in rows)
    return result

def evaluate(path,reference):
    rows,thesis,hashes=load_dataset(ROOT)
    data,by_id=import_llm(path,rows,thesis)
    if data.get('status')!='complete' or data.get('provider')!='ollama-local':raise ValueError('Completed local-run file required')
    requests,request_hash=load_requests(ROOT/'outputs/development_2026-10-06/llm-requests.jsonl')
    manifest=strict_json((path.parent/'manifest.json').read_text())
    if data['requests_sha256']!=request_hash or data['contract']!=manifest['contract'] or data['model_version']!=manifest['contract']['model_digest']:
        raise ValueError('Run manifest or request hash mismatch')
    for i,req in enumerate(requests,1):
        entry=strict_json((path.parent/f'record-{i:03d}.json').read_text())
        if entry['request_sha256']!=sha(json.dumps(req,sort_keys=True)) or entry['prediction']!=prediction(req,entry['raw_response']) or entry['prediction']!=by_id[req['id']]:
            raise ValueError('Raw output/prediction mismatch for '+req['id'])
    baseline=json.loads(reference.read_text())
    if baseline['provenance']['inputs_sha256']!=hashes:raise ValueError('Reference comparison uses different inputs')
    known=[r for r in rows if r['grade'] is not None];known_ids={r['review_id'] for r in known}
    metrics=llm_metrics(known,by_id);folds=[];covered=[]
    for f in baseline['folds']:
        ids=f['evaluation_ids'];fold_rows=[r for r in known if r['review_id'] in ids]
        if len(ids)!=len(set(ids)) or len(ids)!=len(fold_rows):raise ValueError('Reference fold IDs invalid')
        covered+=ids
        # Fixed operational rule declared before inference: all abstentions sort last,
        # including invalid outputs. Do not drop them or optimize a threshold afterward.
        scores=[by_id[r['review_id']]['score'] if by_id[r['review_id']]['label']!='unknown' else -1. for r in fold_rows]
        folds.append({'fold':f['fold'],'evaluation_ids':ids,'classification':llm_metrics(fold_rows,by_id),
            'ranking':[rank_metrics([r['grade'] for r in fold_rows],scores,k) for k in [10,20]]})
    if len(covered)!=len(known_ids) or set(covered)!=known_ids:raise ValueError('Reference folds do not cover every known company once')
    subgroups={}
    for group in ['R1','R2','SEC-containing','news-only','description-sourced','description-missing']:
        subset=[r for r in known if r['batch']==group or r['source_group']==group or
            ('description-sourced' if r['description_sourced'] else 'description-missing')==group]
        subgroups[group]=llm_metrics(subset,by_id) if subset else {'n':0}
    # Preserve all reviewed candidates in an additional operational ranking diagnostic.
    all_scores=[by_id[r['review_id']]['score'] if by_id[r['review_id']]['label']!='unknown' else -1. for r in rows]
    bounds=[]
    for k in [10,20]:
        lo=[r['grade'] if r['grade'] is not None else 0 for r in rows]
        hi=[r['grade'] if r['grade'] is not None else 1 for r in rows]
        bounds.append({'k':k,'lower':rank_metrics(lo,all_scores,k)['precision'],'upper':rank_metrics(hi,all_scores,k)['precision']})
    return {'status':'exploratory_development_not_fresh_test','human_reviewer_count':1,'known_labels':len(known),
        'unknown_labels_excluded':len(rows)-len(known),'llm':{'classification':metrics,'folds':folds,'subgroups':subgroups,
            'all_reviewed_precision_bounds':bounds,'output_status_counts_all_rows':dict(collections.Counter(p['output_status'] for p in by_id.values()))},
        'reference_models':{n:m for n,m in baseline['models'].items() if 'classification' in m},
        'reference_folds':baseline['folds'],'provenance':{'input_sha256':hashes,'predictions_sha256':sha(path.read_bytes()),
            'reference_metrics_sha256':sha(reference.read_bytes()),'model':data['model'],'model_version':data['model_version'],
            'run_at':data['run_at'],'runtime_seconds':data['runtime_seconds'],'cost_usd':data['cost_usd'],'contract':data['contract']},
        'policy':'Model and invalid-output abstentions remain in full classification denominators and sort last for ranking. Human unknown labels are excluded, never relabeled Low. No post-hoc score threshold.',
        'limitations':['Previously inspected development labels; not an untouched test','Single reviewer and enriched nonrandom sample',
            'LLM scores are self-reported relevance, not calibrated probabilities','Quoted text validation checks provenance, not whether evidence entails the label',
            'Fixed-prompt LLM is not trained on these labels; encoding/classifier and LLM methods differ','Source factuality and financing eligibility require separate audits']}

def report(result):
    pct=lambda x:'undefined' if x is None else f'{100*x:.1f}%'
    llm=result['llm']['classification']
    lines=['# Local LLM development comparison','',
        'One reviewer; 95 known labels; five human unknown labels excluded. These are exploratory development scores, not final-test results.','',
        '| Method | Broad precision | Broad recall | Binary F1 | Three-class macro F1 | Accuracy |',
        '|---|---:|---:|---:|---:|---:|']
    chosen=[(n,m['classification']) for n,m in result['reference_models'].items() if n in ['frozen_keywords','inner_selected','semantic_embeddings']]+[('local_llm',llm)]
    for name,c in chosen:
        b=c['broad_relevance'];lines.append(f"| {name} | {pct(b['precision']['value'])} | {pct(b['recall']['value'])} | {pct(b['f1'])} | {pct(c['macro_f1'])} | {pct(c['accuracy']['value'])} |")
    lines+=['',f"Local LLM coverage: {llm['coverage']['predicted']}/{llm['coverage']['total']} known-label companies. Model abstentions: {llm['model_abstentions']}; invalid outputs: {llm['invalid_outputs']}. Abstentions count as errors for exact accuracy and as misses for class recall. Broad precision only counts explicit Medium/High recommendations.",'',
        '| Actual / predicted | Low | Medium | High | Abstain / invalid |','|---|---:|---:|---:|---:|']
    for label,counts in zip(['Low','Medium','High'],llm['confusion_rows_low_medium_high_columns_low_medium_high_abstain']):
        lines.append('| '+label+' | '+' | '.join(map(str,counts))+' |')
    lines+=['','## Ranking on matched evaluation folds','',
        'All model abstentions sort last under the declared operational policy. Equal scores are tie-averaged. The JSON includes @20 and full-100 precision bounds for unknown human labels.','',
        '| Fold | Method | Precision@10 | Recall@10 | NDCG@10 |','|---|---|---:|---:|---:|']
    for f,ref in zip(result['llm']['folds'],result['reference_folds']):
        for name in ['frozen_keywords','inner_selected','semantic_embeddings','local_llm']:
            rankings=f['ranking'] if name=='local_llm' else ref['models'].get(name,{}).get('ranking')
            if not rankings:continue
            r=rankings[0];lines.append(f"| {f['fold']} | {name} | {pct(r['precision'])} | {pct(r['recall'])} | {r['ndcg_exponential_gain']:.3f} |")
    lines+=['','## Provenance and limits','',
        f"Model: `{result['provenance']['model']}`; exact digest and runtime settings are recorded in metrics.json. Source and prompt hashes were checked against the frozen requests. Raw answers were checked against every normalized prediction. No API charges were incurred by this local inference workflow; electricity and hardware costs were not measured.",'',
        'Baseline results are reused from the frozen local MiniLM run, on the same labels and folds. LLM predictions use a fixed prompt; no human labels entered its requests. These previously inspected labels still make the comparison development evidence.','']
    lines += ['- '+s for s in result['limitations']]
    return '\n'.join(lines)+'\n'

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--predictions',type=Path,default=ROOT/'outputs/local-llm-run/predictions.json')
    p.add_argument('--reference',type=Path,default=ROOT/'outputs/local_minilm_2026-10-06/metrics.json')
    p.add_argument('--output',type=Path,default=ROOT/'outputs/local-llm-evaluation')
    a=p.parse_args();result=evaluate(a.predictions,a.reference);a.output.mkdir(parents=True,exist_ok=False)
    (a.output/'metrics.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    (a.output/'report.md').write_text(report(result));print('Evaluation saved:',a.output)

if __name__=='__main__':main()
