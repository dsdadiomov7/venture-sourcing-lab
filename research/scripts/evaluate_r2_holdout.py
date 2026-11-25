"""Evaluate frozen R1 models on the submitted R2 labels; never fit or tune.

Usage: python research/scripts/evaluate_r2_holdout.py --workbook PATH
Without --workbook, reuse research/data/labels/r2_2026-10-06.json.
"""
import argparse
import collections
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import sys

import numpy as np
import openpyxl
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import confusion_matrix, f1_score, ndcg_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from venture_sourcing.baseline import score_record

OUT = ROOT / 'outputs/r2_holdout_2026-10-06'
PACKET = ROOT / 'outputs/r2_review_2026-10-06/review-packet.json'
PROTOCOL = PACKET.with_name('protocol.json')
LABELS = ROOT / 'data/labels/r2_2026-10-06.json'
NAMES = ['Low', 'Medium', 'High']
GRADES = {'Low': 0, 'Medium': 1, 'High': 2, 'Insufficient information': None}
# Visible workbook issues identified before prediction. These are flags, not corrections.
ISSUES = {
 'R2-001': ['Source text starts mid-URL (ticles/...) and is not a usable complete link.'],
 'R2-012': ['Packet identifies Numerant, Inc.; submitted link names Numeral. Entity match needs confirmation.'],
 'R2-018': ['mutex row repeats the Precision Neuroscience link from R2-017; likely copied source.'],
 'R2-027': ['Submitted funding stage is Series A; submitted URL names a seed round. Stage needs confirmation.'],
 'R2-033': ['Recent financing is Yes while financing evidence is Unclear; event/date needs confirmation.'],
 'R2-049': ['Acuitive Technologies row links to an automotive article naming Active Technology. Entity match needs confirmation.'],
}

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def git_blob(path):
    b = path.read_bytes()
    return hashlib.sha1(b'blob ' + str(len(b)).encode() + b'\0' + b).hexdigest()

def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False) + '\n')

def import_labels(path, packet, protocol):
    book = openpyxl.load_workbook(path, data_only=True)
    rows = [r for r in book['Review'].iter_rows(values_only=True) if str(r[0]).startswith('R2-')]
    expected = {r['review_id']: r for r in packet['records']}
    assert len(rows) == len({r[0] for r in rows}) == 50
    assert {r[0] for r in rows} == set(expected)
    records = []
    for row in rows:
        rid, name, description, _, rel, stage, event, recent, reason = row[:9]
        frozen = expected[rid]
        assert name == frozen['company'], f'Company changed: {rid}'
        assert description == (frozen['description'] or 'No verified website/LinkedIn description. See evidence and missing-information note.'), f'Description changed: {rid}'
        assert rel in GRADES and stage in protocol['stage_categories']
        assert event in protocol['financing_categories'] and recent in ['Yes', 'No', 'Unknown']
        assert isinstance(reason, str) and reason.strip(), f'Missing reason: {rid}'
        url_only = bool(re.fullmatch(r'https?://\S+', reason.strip()))
        flags = list(ISSUES.get(rid, []))
        if url_only:
            flags.append('Reason cell supplies a URL only; no written product/buyer rationale.')
        records.append({'review_id': rid, 'company': name,
            'labels_original': {'relevance': rel, 'funding_stage': stage, 'financing_evidence': event, 'recent_financing': recent, 'reason_or_link': reason},
            'relevance_grade': GRADES[rel], 'reviewer_id': 'David', 'review_batch': 'R2',
            'reason_is_url_only': url_only, 'quality_flags': flags,
            'factual_verification': 'submitted_judgment_not_independently_verified'})
    return {'dataset_role': 'held_out_test_as_submitted', 'reviewer_count': 1,
        'submitted_date_pacific': '2026-10-06', 'review_date': None,
        'source_workbook': path.name, 'source_workbook_sha256': digest(path),
        'source_library_file_id': 'libfile_893f402858388191b3b0b323b21782dc',
        'packet_sha256': digest(PACKET), 'records': records,
        'policy': 'Original labels preserved; unknown relevance excluded, never negative. R2 means batch two, not a second reviewer. Quality flags are not label adjudications.'}

def fraction(successes, trials):
    if not trials:
        return {'value': None, 'numerator': int(successes), 'denominator': int(trials), 'wilson_95': None, 'status': 'undefined_zero_denominator'}
    z = 1.959963984540054
    p = successes / trials
    d = 1 + z*z/trials
    center = (p + z*z/(2*trials))/d
    half = z*math.sqrt(p*(1-p)/trials + z*z/(4*trials*trials))/d
    return {'value': p, 'numerator': int(successes), 'denominator': int(trials), 'wilson_95': [center-half, center+half]}

def binary(y, pred):
    tp = int(np.sum(y & pred)); fp = int(np.sum(~y & pred))
    fn = int(np.sum(y & ~pred)); tn = int(np.sum(~y & ~pred))
    return {'precision': fraction(tp, tp+fp), 'recall': fraction(tp, tp+fn),
            'f1': 2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None,
            'confusion': {'tn': tn, 'fp': fp, 'fn': fn, 'tp': tp}}

def classify(y, pred):
    classes = {}
    for i, name in enumerate(NAMES):
        classes[name] = {**binary(y == i, pred == i), 'support': int(sum(y == i)), 'predicted': int(sum(pred == i))}
    return {'n': len(y), 'accuracy': fraction(int(sum(y == pred)), len(y)),
        'macro_f1': float(f1_score(y, pred, labels=[0,1,2], average='macro', zero_division=0)),
        'per_class': classes, 'broad_relevance': binary(y > 0, pred > 0),
        'confusion_rows_actual_columns_predicted': confusion_matrix(y, pred, labels=[0,1,2]).tolist()}

def rank_metrics(grades, scores, k):
    if len(grades) < k:
        return {'k': k, 'status': 'unavailable_pool_smaller_than_k'}
    relevant, dcg, pos = 0.0, 0.0, 0
    for score in sorted(set(scores), reverse=True):
        group = [g for g,s in zip(grades,scores) if s == score]
        occupied = range(pos, min(pos+len(group), k))
        relevant += len(occupied)*sum(g > 0 for g in group)/len(group)
        dcg += sum(1/math.log2(i+2) for i in occupied)*sum(2**g-1 for g in group)/len(group)
        pos += len(group)
    positives = sum(g > 0 for g in grades)
    ideal = sum((2**g-1)/math.log2(i+2) for i,g in enumerate(sorted(grades,reverse=True)[:k]))
    ndcg = dcg/ideal if ideal else None
    if ideal:
        check = ndcg_score([np.power(2., grades)-1], [scores], k=k, ignore_ties=False)
        assert abs(ndcg-check) < 1e-10
    return {'k': k, 'pool': len(grades), 'tie_averaged_relevant_slots': relevant,
        'precision': relevant/k, 'recall': relevant/positives if positives else None,
        'ndcg_exponential_gain': ndcg}

def exported_predict(model, texts):
    assert model['classes'] == [0,1,2]
    params = {**model['tfidf_parameters'], 'ngram_range': tuple(model['tfidf_parameters']['ngram_range'])}
    vec = TfidfVectorizer(**params, vocabulary=model['vocabulary'])
    vec.idf_ = np.asarray(model['idf'])
    logits = vec.transform(texts) @ np.asarray(model['coefficients']).T + np.asarray(model['intercepts'])
    logits -= logits.max(axis=1, keepdims=True)
    p = np.exp(logits)
    return p/p.sum(axis=1, keepdims=True)

def pct(v):
    return 'Undefined' if v is None else f'{v*100:.1f}%'

def write_report(result, predictions, labels):
    lines = ['# Venture Sourcing Lab: second-batch held-out evaluation', '',
        'October 6, 2026 · 50 reviewed companies · one reviewer · 48 usable relevance labels', '',
        'The frozen TF-IDF/logistic-regression classifier and keyword baseline were evaluated on the same newly returned labels. Neither method was trained, tuned or given new descriptions from this workbook. Medium and High count as relevant; two Insufficient information labels remain unknown.', '',
        'This is an as-submitted test, with source-link and rationale issues still open. It measures agreement with the reviewer, not independently verified investment eligibility.', '',
        '## Interpretation', '',
        'The classifier finds 14 of your 16 Medium/High companies, versus 4 for keywords. Its top 10 contain 9 Medium/High companies, versus 5.64 expected for keywords after averaging score ties. However, across all model-positive decisions, 15 of 29 recommendations are Low. The classifier also confuses Medium with High: all eight Medium cases are predicted High. Its primary three-class macro F1 (32.9%) is slightly below the keyword baseline (33.6%).', '',
        'The evidence therefore favors testing the classifier as a shortlist-ranking aid, not claiming an overall classification win. Top-10 graded NDCG is lower for the classifier (0.545 versus 0.606), even though binary Precision@10 is higher, because NDCG rewards putting High matches above Medium matches. These findings need replication on a larger, consistently labeled test set.', '',
        '## Classification results', '',
        '| Method | Precision | Recall | Binary F1 | Three-class macro F1 | Accuracy |',
        '|---|---:|---:|---:|---:|---:|']
    for name,m in result['models'].items():
        b=m['classification']['broad_relevance']; c=m['classification']
        lines.append(f"| {name} | {pct(b['precision']['value'])} | {pct(b['recall']['value'])} | {pct(b['f1'])} | {pct(c['macro_f1'])} | {pct(c['accuracy']['value'])} |")
    b=result['always_relevant_binary']
    lines += ['', f"Recommending all 48 known-label companies yields {pct(b['precision']['value'])} precision, {pct(b['recall']['value'])} recall and {pct(b['f1'])} F1. This reference removes no review work.", '',
        'Precision is the share of recommendations you labeled Medium/High. Recall is the share of your Medium/High companies found in this reviewed sample. Macro F1 gives Low, Medium and High equal weight.', '',
        '## Counts and uncertainty', '', '| Method | True positives | False positives | False negatives | Precision (95% Wilson interval) | Recall (95% Wilson interval) |', '|---|---:|---:|---:|---|---|']
    for name,m in result['models'].items():
        b=m['classification']['broad_relevance']; c=b['confusion']
        def interval(x):
            return f"{x['numerator']}/{x['denominator']} ({'–'.join(pct(v) for v in x['wilson_95'])})" if x['wilson_95'] else 'Undefined (no predicted positives)'
        lines.append(f"| {name} | {c['tp']} | {c['fp']} | {c['fn']} | {interval(b['precision'])} | {interval(b['recall'])} |")
    lines += ['', 'Intervals describe this small sample under a binomial approximation. The sample is enriched and nonrandom; these are not market-wide performance guarantees or significance tests.', '',
        '## Ranking quality', '', 'Tie-averaged metrics on the 48 companies with known relevance. Classifier score = P(Medium) + 3 × P(High). Keyword score is the frozen raw score.', '',
        '| Method | K | Precision@K | Recall@K | NDCG@K |', '|---|---:|---:|---:|---:|']
    for name,m in result['models'].items():
        if not m.get('ranking'): continue
        for v in m['ranking']:
            lines.append(f"| {name} | {v['k']} | {pct(v['precision'])} | {pct(v['recall'])} | {v['ndcg_exponential_gain']:.3f} |")
    lines += ['', 'The operational all-50 ranking keeps unknown rows in place. Precision bounds below treat unknowns as irrelevant versus relevant without changing ranks.', '', '| Method | K | Lower precision | Upper precision |', '|---|---:|---:|---:|']
    for name,m in result['models'].items():
        for v in m.get('all_50_precision_bounds',[]): lines.append(f"| {name} | {v['k']} | {pct(v['lower'])} | {pct(v['upper'])} |")
    lines += ['', '## Classifier confusion matrix', '', 'Rows are your submitted labels; columns are classifier predictions.', '', '| Actual / predicted | Low | Medium | High |', '|---|---:|---:|---:|']
    for n,r in zip(NAMES,result['models']['Trained classifier']['classification']['confusion_rows_actual_columns_predicted']): lines.append('| '+n+' | '+' | '.join(map(str,r))+' |')
    lines += ['', '## Per-class measures', '', '| Method | Class | Support | Precision | Recall | F1 |', '|---|---|---:|---:|---:|---:|']
    for name,m in result['models'].items():
        for n,v in m['classification']['per_class'].items(): lines.append(f"| {name} | {n} | {v['support']} | {pct(v['precision']['value'])} | {pct(v['recall']['value'])} | {pct(v['f1'])} |")
    lines += ['', '## Coverage and subgroup results', '', '| Subgroup | Total | Known labels | High/Medium | Classifier macro F1 | Keyword macro F1 |', '|---|---:|---:|---:|---:|---:|']
    for name,s in result['subgroups'].items(): lines.append(f"| {name} | {s['total']} | {s['known']} | {s['relevant']} | {pct(s['Trained classifier']['macro_f1'])} | {pct(s['Keyword baseline']['macro_f1'])} |")
    lines += ['', '## Review quality notes', '',
        f"All 50 unique IDs have valid choices and a nonempty reason/link cell. {result['validation']['url_only_reasons']} rows provide only a URL rather than the requested written product/buyer rationale. Source URLs have not been independently verified in this evaluation. These issues do not overwrite your labels.", '', '| Review ID | Company | Issue to check |', '|---|---|---|']
    by={r['review_id']:r for r in labels['records']}
    for rid,issues in ISSUES.items(): lines.append(f"| {rid} | {by[rid]['company']} | {' '.join(issues)} |")
    lines += ['', 'Other relevance judgments may also need rubric clarification. This list is a workbook consistency check, not a complete factual audit. Future corrections must be recorded separately and analyzed as sensitivity results; the initial as-submitted result must remain available.', '',
        '## Scope and limitations', '',
        '- 32 Low, 8 Medium, 8 High, and 2 unknown labels. Unknowns are excluded from primary classification, not relabeled Low.',
        '- One reviewer completed both batches. No independent-reviewer agreement can be calculated.',
        '- R1 trained the model; R2 is an untouched-company test of that frozen model. Do not train on R2 and then present its training scores as held-out performance.',
        '- R2 remains a deliberately mixed, small sample. Its 16 relevant cases do not establish venture-market prevalence or recall.',
        '- The rubric was clarified after R1, so R1-to-R2 score changes cannot be attributed solely to model improvement.',
        '- Company descriptions and v2 model inputs were frozen before these labels. Reviewer links, funding decisions and reasons never enter model features.',
        '- The original sampling frame was lost; the packet was recovered from the prior workbook. Exact sample selection cannot be replayed. Frozen v2 features and input hashes support reproduction of this test.',
        '- This model scores strategic relevance only. Stage, actual financing, recency, entity identity and source accuracy are separate checks. SEC securities sold do not establish a venture round size or a currently open raise.',
        '- No production ranking change is made by this experiment.', '',
        '## Reproduce', '', 'Run `python research/scripts/evaluate_r2_holdout.py` from a checkout of the saved research branch. It uses the normalized submitted labels. To reimport the original workbook, add `--workbook /path/to/Venture-Review-R2-50-Companies(1).xlsx`. Dependencies: Python, NumPy, scikit-learn 1.8.0, openpyxl. No network or model fitting is used.', '',
        'Outputs: metrics.json (full counts, intervals and provenance), predictions.csv (every company), label-audit.csv (review issues), and the original-label JSON in research/data/labels/r2_2026-10-06.json.', '']
    (OUT/'report.md').write_text('\n'.join(lines))

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--workbook',type=Path); args=parser.parse_args()
    protocol=json.loads(PROTOCOL.read_text()); packet=json.loads(PACKET.read_text())
    assert digest(PACKET)==protocol['review_packet_sha256']
    for name,sha in protocol['git_blob_shas'].items():
        path=ROOT/name.removeprefix('research/')
        if path.exists(): assert git_blob(path)==sha, f'Frozen artifact changed: {name}'
    if args.workbook:
        labels=import_labels(args.workbook,packet,protocol); save(LABELS,labels)
    else: labels=json.loads(LABELS.read_text())
    assert labels['packet_sha256']==digest(PACKET)
    by={r['review_id']:r for r in labels['records']}
    assert set(by)=={r['review_id'] for r in packet['records']} and len(by)==50
    model_path=ROOT/'outputs/r1_ml_2026-10-05/model.json'; thesis_path=ROOT/'config/life_health_thesis.json'
    model=json.loads(model_path.read_text()); thesis=json.loads(thesis_path.read_text())
    assert model['sklearn_version']==sklearn.__version__
    rows=packet['records']; probabilities=exported_predict(model,[r['model_text'] for r in rows])
    assert probabilities.shape==(50,3) and np.isfinite(probabilities).all()
    assert np.allclose(probabilities.sum(axis=1),1)
    key=[score_record(r['features'],thesis) for r in rows]
    known=np.asarray([by[r['review_id']]['relevance_grade'] is not None for r in rows])
    all_grades=[by[r['review_id']]['relevance_grade'] for r in rows]
    y=np.asarray([g for g in all_grades if g is not None])
    preds={'Trained classifier':probabilities.argmax(axis=1),'Keyword baseline':np.asarray([['low','medium','high'].index(r['baseline_label']) for r in key]),'Always Low':np.zeros(50,dtype=int)}
    scores={'Trained classifier':probabilities @ np.asarray([0,1,3]),'Keyword baseline':np.asarray([r['baseline_score'] for r in key])}
    result={'status':'initial_held_out_as_submitted_with_open_label_quality_flags','reviewer_count':1,
        'total':50,'known':int(known.sum()),'unknown':int((~known).sum()),'models':{},'subgroups':{},
        'validation':{'complete_unique_ids':True,'valid_choices':True,'nonempty_reason_cells':50,'url_only_reasons':sum(r['reason_is_url_only'] for r in labels['records']),'specific_issue_rows':list(ISSUES)},
        'always_relevant_binary':binary(y>0,np.ones(len(y),dtype=bool))}
    for name,p in preds.items():
        v={'classification':classify(y,p[known])}
        if name in scores:
            s=scores[name]; v['ranking']=[rank_metrics(y.tolist(),s[known].tolist(),k) for k in [10,20]]
            v['all_50_precision_bounds']=[{'k':k,'lower':rank_metrics([g if g is not None else 0 for g in all_grades],s.tolist(),k)['precision'],'upper':rank_metrics([g if g is not None else 1 for g in all_grades],s.tolist(),k)['precision']} for k in [10,20]]
        result['models'][name]=v
    for group,mask in [('SEC-containing',[any(e['type']=='SEC filing' for e in r['evidence']) for r in rows]),('News-only',[all(e['type']!='SEC filing' for e in r['evidence']) for r in rows]),('Description sourced',[r['description_status']=='sourced' for r in rows]),('Description missing',[r['description_status']!='sourced' for r in rows])]:
        mask=np.asarray(mask); keep=mask & known; truth=np.asarray([g for g,k in zip(all_grades,keep) if k])
        result['subgroups'][group]={'total':int(mask.sum()),'known':int(keep.sum()),'unknown':int((mask&~known).sum()),'relevant':int(sum(truth>0)),**{n:classify(truth,p[keep]) for n,p in preds.items() if n in scores}}
    predictions=[]
    for i,r in enumerate(rows):
        predictions.append({'review_id':r['review_id'],'company':r['company'],'submitted_label':by[r['review_id']]['labels_original']['relevance'],
            'classifier_label':NAMES[preds['Trained classifier'][i]],'keyword_label':NAMES[preds['Keyword baseline'][i]],
            'classifier_score':float(scores['Trained classifier'][i]),'keyword_score':float(scores['Keyword baseline'][i]),
            'p_low':float(probabilities[i,0]),'p_medium':float(probabilities[i,1]),'p_high':float(probabilities[i,2]),
            'description_status':r['description_status'],'source_group':'SEC-containing' if any(e['type']=='SEC filing' for e in r['evidence']) else 'News-only',
            'keyword_matches':key[i]['baseline_evidence']})
    result['provenance']={'calibration_commit':protocol['calibration_commit'],'packet_version':packet['version'],
        'input_sha256':{str(p.relative_to(ROOT)):digest(p) for p in [PACKET,PROTOCOL,LABELS,model_path,thesis_path,ROOT/'src/venture_sourcing/baseline.py',Path(__file__)]},
        'source_workbook_sha256':labels['source_workbook_sha256'],'sklearn':sklearn.__version__,'numpy':np.__version__,
        'trained_or_tuned_on_r2':False,'features_modified_using_labels':False,'independent_factual_adjudication':False}
    OUT.mkdir(parents=True,exist_ok=True);save(OUT/'metrics.json',result)
    for name,data in [('predictions.csv',predictions),('label-audit.csv',[{'review_id':r['review_id'],'company':r['company'],'flags':' | '.join(r['quality_flags']),'submitted_reason':r['labels_original']['reason_or_link']} for r in labels['records']])]:
        with (OUT/name).open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(data[0]));writer.writeheader();writer.writerows(data)
    write_report(result,predictions,labels)
    print(json.dumps({'total':50,'known':result['known'],'unknown':result['unknown'],'models':result['models'],'validation':result['validation']},indent=2))

if __name__=='__main__': main()
