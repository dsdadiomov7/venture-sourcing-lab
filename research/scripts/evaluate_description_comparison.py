"""Paired, descriptive comparison with frozen keywords and unchanged R1 labels."""
import hashlib
import json
from pathlib import Path
from evaluate_r1_calibration import evaluate
from sklearn.metrics import average_precision_score, roc_auc_score, precision_recall_curve

ROOT = Path(__file__).resolve().parents[1]


def compare(labels, thesis, snapshot):
    by_id = {r['review_id']: r for r in snapshot['records']}
    if len(by_id) != len(snapshot['records']):
        raise ValueError('Duplicate enrichment ID')
    if set(by_id) != {r['review_id'] for r in labels['records']}:
        raise ValueError('Enrichment IDs must exactly match submitted review set')
    usable = {key: r['description'] for key, r in by_id.items() if r['status']=='sourced' and r.get('description')}
    covered = dict(labels, records=[r for r in labels['records'] if r['review_id'] in usable])
    before, after = evaluate(labels, thesis), evaluate(labels, thesis, usable)
    paired_before, paired_after = evaluate(covered, thesis), evaluate(covered, thesis, usable)
    for metrics in [before,after,paired_before,paired_after]:
        rows=metrics['ranked_evaluated_records']
        truth=[r['human_grade']>0 for r in rows]
        scores=[r['score'] for r in rows]
        precision,recall,thresholds=precision_recall_curve(truth,scores)
        metrics['broad_score_metrics']={
            'roc_auc':float(roc_auc_score(truth,scores)) if len(set(truth))==2 else None,
            'average_precision':float(average_precision_score(truth,scores)),
            'positive_prevalence':sum(truth)/len(truth),
            'precision_recall_points':[{'threshold':float(t),'precision':float(p),'recall':float(r)}
                for t,p,r in zip(thresholds,precision[:-1],recall[:-1])],
            'curve_endpoint':{'precision':float(precision[-1]),'recall':float(recall[-1])}}
    old = {r['review_id']: r for r in before['ranked_evaluated_records']}
    changes = [{k:r[k] for k in ['review_id','company','human_label','score','predicted_label','keyword_evidence']} |
               {'previous_score':old[r['review_id']]['score'], 'previous_label':old[r['review_id']]['predicted_label']}
               for r in after['ranked_evaluated_records'] if r['score'] != old[r['review_id']]['score']]
    coverage = {'attempted':len(by_id), 'sourced':len(usable), 'missing':len(by_id)-len(usable),
                'scorable_sourced':paired_after['evaluated'], 'scorable_all':after['evaluated'],
                'by_human_grade':{}, 'by_source_group':{}}
    for label, predicate in [('low',lambda r:r['relevance_grade']==0),('medium',lambda r:r['relevance_grade']==1),
                            ('high',lambda r:r['relevance_grade']==2),('unknown',lambda r:r['relevance_grade'] is None)]:
        rows=[r for r in labels['records'] if predicate(r)]
        coverage['by_human_grade'][label]={'total':len(rows),'sourced':sum(r['review_id'] in usable for r in rows)}
    for group in ['sec','news']:
        rows=[r for r in labels['records'] if any('sec' in e['values_as_supplied']['Source type'].lower() for e in r['evidence']) == (group=='sec')]
        coverage['by_source_group'][group]={'total':len(rows),'sourced':sum(r['review_id'] in usable for r in rows)}
    return {'coverage':coverage, 'all_scorable':{'before':before,'after':after},
            'covered_only_paired':{'before':paired_before,'after':paired_after}, 'score_changes':changes,
            'missing_records':[r for r in snapshot['records'] if r['review_id'] not in usable]}


def main():
    paths={
      'labels':ROOT/'data/labels/r1_2026-10-04.json',
      'descriptions':ROOT/'data/enrichment/r1_company_descriptions_2026-10-05.json',
      'thesis':ROOT/'config/life_health_thesis.json',
      'baseline':ROOT/'src/venture_sourcing/baseline.py'}
    result=compare(*[json.loads(paths[key].read_text()) for key in ['labels','thesis','descriptions']])
    result['provenance']={'status':'exploratory_calibration_not_held_out_test',
      'reviewer_count':1, 'model':'unchanged deterministic keyword baseline life-health-0.3',
      'thresholds':{'medium':3,'high':7}, 'trained':False, 'parameters_tuned':False,
      'input_sha256':{k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in paths.items()},
      'known_limits':['Small nonrepresentative sample; descriptive comparison only.',
       'Company descriptions manually selected after labels were available; not blind.',
       'Current descriptions can postdate the frozen funding window.',
       'Eight missing descriptions retain original features in all-scorable comparison.',
       'Single-reviewer judgments, incomplete rationale and provisional identity matches.',
       'Short excerpts can omit relevant business details; this measures this input snapshot only.',
       'Relevance metrics do not measure verified stage, funding recency or currently open raises.',
       'All 50 calibration companies must remain outside future held-out evaluation.'],
      'ranking':'Expected metrics under random order within tied score groups; gains 2^grade-1.',
      'undefined_metric_policy':'Report zero when no predicted positives; show support and counts. ROC-AUC and average precision use raw scores, not probability estimates. Average precision is the non-interpolated sklearn definition, not trapezoidal PR-AUC.'}
    out=ROOT/'outputs/r1_descriptions_2026-10-05/comparison.json'
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({'coverage':result['coverage'], 'changes':result['score_changes'],
                     'before':result['all_scorable']['before']['broad_relevance'],
                     'after':result['all_scorable']['after']['broad_relevance']},indent=2))


if __name__=='__main__':
    main()
