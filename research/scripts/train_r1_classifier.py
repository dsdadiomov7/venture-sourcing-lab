"""Nested, grouped calibration experiment. Run from any directory; no network needed."""
import collections
import hashlib
import html
import json
from pathlib import Path
import re
import sys
import warnings

import numpy as np
import sklearn
from sklearn.exceptions import ConvergenceWarning
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support, make_scorer, f1_score
from sklearn.model_selection import GridSearchCV, StratifiedGroupKFold
from sklearn.pipeline import Pipeline

from evaluate_r1_calibration import evaluate, binary_metrics, ranking_metrics

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'outputs/r1_ml_2026-10-05'
NAMES = ['low', 'medium', 'high']


def normalized(value):
    return re.sub(r'[^a-z0-9]+', ' ', value.lower()).strip()


def prepare(labels, thesis, descriptions):
    by_id = {r['review_id']: r for r in descriptions['records']}
    assert len(by_id) == len(descriptions['records'])
    assert set(by_id) == {r['review_id'] for r in labels['records']}
    usable = {k: r['description'] for k, r in by_id.items() if r['status'] == 'sourced' and r.get('description')}
    frozen = evaluate(labels, thesis, usable)
    scored = {r['review_id']: r for r in frozen['ranked_evaluated_records'] + frozen['unknown_records']}
    # Group across the full 50, including unknowns, before excluding unknown labels.
    parent = {r['review_id']: r['review_id'] for r in labels['records']}
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    seen = {}
    for r in sorted(labels['records'], key=lambda x: x['review_id']):
        rid = r['review_id']
        keys = [('name', normalized(r['company_as_supplied']))]
        for e in r['evidence']:
            v = e['values_as_supplied']
            keys += [('url', v.get('Source URL', '').strip()), ('headline', normalized(v.get('Headline / SEC notice', '')))]
        if rid in usable:
            keys.append(('description', normalized(usable[rid])))
        for key in keys:
            if not key[1]:
                continue
            if key in seen:
                a, b = find(rid), find(seen[key])
                parent[max(a, b)] = min(a, b)
            seen[key] = rid
    rows = []
    for r in sorted(labels['records'], key=lambda x: x['review_id']):
        if r['relevance_grade'] is None:
            continue
        s = scored[r['review_id']]
        text = '\n'.join(s['features'].get(k, '') for k in ['title', 'industry', 'product_description'])
        rows.append({'review_id':r['review_id'], 'company':r['company_as_supplied'], 'group':find(r['review_id']),
                     'grade':r['relevance_grade'], 'text':text, 'keyword_score':s['score'],
                     'keyword_prediction':NAMES.index(s['predicted_label']), 'description_sourced':r['review_id'] in usable,
                     'source_group':'SEC-containing' if any('SEC' in e['values_as_supplied'].get('Source type','') for e in r['evidence']) else 'news-only',
                     'description_url':by_id[r['review_id']].get('source_url'),
                     'source_urls':sorted({e['values_as_supplied'].get('Source URL','') for e in r['evidence']})})
    assert all(r['text'].strip() for r in rows)
    return rows, frozen


def metrics(y, pred):
    p, r, f, s = precision_recall_fscore_support(y, pred, labels=[0,1,2], zero_division=0)
    return {'n':len(y), 'accuracy':float(accuracy_score(y,pred)), 'macro_f1':float(f.mean()),
            'macro_precision':float(p.mean()), 'macro_recall':float(r.mean()),
            'broad':binary_metrics(np.asarray(y)>0,np.asarray(pred)>0),
            'high':binary_metrics(np.asarray(y)==2,np.asarray(pred)==2),
            'per_class':{name:{'precision':float(p[i]),'recall':float(r[i]),'f1':float(f[i]),'support':int(s[i])} for i,name in enumerate(NAMES)},
            'confusion_rows_true_columns_predicted':confusion_matrix(y,pred,labels=[0,1,2]).tolist()}


def ranking(rows, scores, k):
    if len(rows) < k:
        return {'k':k, 'status':'unavailable_pool_smaller_than_k', 'n':len(rows)}
    data = sorted([{'review_id':r['review_id'],'human_grade':r['grade'],'score':float(s)} for r,s in zip(rows,scores)],key=lambda r:(-r['score'],r['review_id']))
    values=ranking_metrics(data,k)
    return {'k':k, 'n':len(rows), **{key:value for key,value in values.items() if key.startswith('tie_averaged')}}


def make_search(config, X, y, groups, seed):
    cv=list(StratifiedGroupKFold(n_splits=config['inner_folds'],shuffle=True,random_state=seed).split(X,y,groups))
    for a,b in cv:
        assert not set(groups[a]) & set(groups[b])
        assert set(y[a]) == {0,1,2}
    pipeline=Pipeline([('tfidf',TfidfVectorizer(**config['tfidf'])),
                       ('classifier',LogisticRegression(**config['classifier'],random_state=config['seed']))])
    grid={**config['grid'],'tfidf__ngram_range':[tuple(v) for v in config['grid']['tfidf__ngram_range']]}
    return GridSearchCV(pipeline,grid,cv=cv,scoring=make_scorer(f1_score,labels=[0,1,2],average='macro',zero_division=0),
                        refit=True,error_score='raise',n_jobs=1), cv


def export_model(model, config, ids):
    vec=model.named_steps['tfidf']; clf=model.named_steps['classifier']
    return {'status':'research_only_fit_on_all_calibration_labels_not_tested_on_fresh_holdout',
            'protocol':config['version'], 'sklearn_version':sklearn.__version__,
            'training_review_ids':ids, 'class_names':NAMES, 'classes':clf.classes_.tolist(),
            'tfidf_parameters':{**config['tfidf'],'ngram_range':list(vec.ngram_range)},
            'vocabulary':{k:int(v) for k,v in vec.vocabulary_.items()},'idf':vec.idf_.tolist(),
            'coefficients':clf.coef_.tolist(),'intercepts':clf.intercept_.tolist(),
            'C':clf.C, 'score_definition':'P(medium) + 3*P(high); class probabilities are not calibrated confidence estimates'}


def predict_export(model, texts):
    params={**model['tfidf_parameters'],'ngram_range':tuple(model['tfidf_parameters']['ngram_range'])}
    vec=TfidfVectorizer(**params,vocabulary=model['vocabulary'])
    vec.idf_=np.asarray(model['idf'])
    logits=vec.transform(texts) @ np.asarray(model['coefficients']).T + np.asarray(model['intercepts'])
    logits-=logits.max(axis=1,keepdims=True)
    exps=np.exp(logits)
    return exps/exps.sum(axis=1,keepdims=True)


def run(config, rows):
    X=np.asarray([r['text'] for r in rows]); y=np.asarray([r['grade'] for r in rows]); groups=np.asarray([r['group'] for r in rows])
    probs=np.full((len(rows),3),np.nan); majority=np.full(len(rows),-1); fold_for=np.full(len(rows),-1)
    folds=[]
    outer=StratifiedGroupKFold(n_splits=config['outer_folds'],shuffle=True,random_state=config['seed'])
    for fold,(train,test) in enumerate(outer.split(X,y,groups),1):
        assert not set(groups[train]) & set(groups[test])
        search,inner=make_search(config,X[train],y[train],groups[train],config['seed']+fold)
        search.fit(X[train],y[train])
        assert list(search.best_estimator_.named_steps['classifier'].classes_)==[0,1,2]
        probs[test]=search.predict_proba(X[test]); fold_for[test]=fold
        majority[test]=collections.Counter(y[train]).most_common(1)[0][0]
        test_rows=[rows[i] for i in test]
        scores=probs[test] @ np.asarray([0,1,3])
        folds.append({'fold':fold,'train_ids':[rows[i]['review_id'] for i in train], 'test_ids':[rows[i]['review_id'] for i in test],
            'train_n':len(train),'test_n':len(test),'train_class_counts':np.bincount(y[train],minlength=3).tolist(),
            'test_class_counts':np.bincount(y[test],minlength=3).tolist(),'best_parameters':search.best_params_,
            'inner_validation_macro_f1':float(search.best_score_),
            'inner_splits':[{'train_ids':[rows[train[i]]['review_id'] for i in a], 'validation_ids':[rows[train[i]]['review_id'] for i in b]} for a,b in inner],
            'classifier':metrics(y[test],probs[test].argmax(axis=1)),
            'keywords':metrics(y[test],[r['keyword_prediction'] for r in test_rows]),
            'ranking':{name:[ranking(test_rows,s,k) for k in [10,20]] for name,s in [('classifier',scores),('keywords',[r['keyword_score'] for r in test_rows])]}})
    assert np.isfinite(probs).all() and (fold_for>0).all()
    pred=probs.argmax(axis=1); score=probs @ np.asarray([0,1,3])
    comparisons={'keywords':metrics(y,[r['keyword_prediction'] for r in rows]),'classifier':metrics(y,pred),'majority':metrics(y,majority)}
    predictions=[{**r,'outer_fold':int(fold_for[i]),'predicted_grade':int(pred[i]),'probabilities':probs[i].tolist(),
                  'ranking_score':float(score[i]),'majority_prediction':int(majority[i])} for i,r in enumerate(rows)]
    subgroup={}
    for name,indices in [('SEC-containing',[i for i,r in enumerate(rows) if r['source_group']=='SEC-containing']),
                         ('news-only',[i for i,r in enumerate(rows) if r['source_group']=='news-only']),
                         ('description-sourced',[i for i,r in enumerate(rows) if r['description_sourced']]),
                         ('description-missing',[i for i,r in enumerate(rows) if not r['description_sourced']])]:
        subgroup[name]={m:metrics(y[indices],p[indices]) for m,p in [('classifier',pred),('keywords',np.asarray([r['keyword_prediction'] for r in rows]))]}
    final_search,_=make_search(config,X,y,groups,config['seed']+100)
    final_search.fit(X,y)
    model=export_model(final_search.best_estimator_,config,[r['review_id'] for r in rows])
    np.testing.assert_allclose(predict_export(model,X),final_search.predict_proba(X),atol=1e-12)
    result={'status':config['status'],'protocol':config, 'n':len(rows),'class_counts':np.bincount(y,minlength=3).tolist(),
            'group_count':len(set(groups)), 'multi_record_groups':{g:[r['company'] for r in rows if r['group']==g] for g in set(groups) if sum(groups==g)>1},
            'comparisons':comparisons,'folds':folds,'predictions':predictions,'subgroups':subgroup,
            'recommend_every_record_binary_reference':binary_metrics(y>0,np.ones(len(y),dtype=bool)),
            'pooled_oof_ranking_diagnostic':{m:[ranking(rows,s,k) for k in [10,20]] for m,s in [('classifier',score),('keywords',[r['keyword_score'] for r in rows])]},
            'final_fit':{'parameters':final_search.best_params_,'inner_cv_macro_f1':float(final_search.best_score_), 'export_roundtrip_verified':True},
            'uncertainty':'One small grouped nested-CV run. Fold ranges are descriptive variability, not confidence intervals or proof of significance.'}
    return result,model


def write_report(result):
    c=result['comparisons']; pct=lambda x:f'{100*x:.1f}%'
    lines=['# First trained relevance classifier','',
           '**Exploratory nested cross-validation · one reviewer · 47 labeled companies.**','',
           'This experiment trains a TF-IDF/logistic-regression classifier. Three outer folds keep each evaluation company and linked evidence outside its training fold. Three inner folds choose regularization and unigram/bigram features using macro F1. Vocabulary and IDF are fitted inside each training fold. No thresholds were adjusted after observing the outer results.','',
           '| Model | Precision (medium/high) | Recall (medium/high) | F1 (medium/high) | Macro F1 (3 classes) | Accuracy |',
           '|---|---:|---:|---:|---:|---:|']
    for m,title in [('keywords','Frozen keyword baseline'),('classifier','Trained classifier, out-of-fold'),('majority','Training-fold majority')]:
        v=c[m]; lines.append(f"| {title} | {pct(v['broad']['precision'])} | {pct(v['broad']['recall'])} | {pct(v['broad']['f1'])} | {pct(v['macro_f1'])} | {pct(v['accuracy'])} |")
    all_positive=result['recommend_every_record_binary_reference']
    lines += ['', f"A trivial policy recommending all 47 records has {pct(all_positive['precision'])} precision, 100% recall and {pct(all_positive['f1'])} binary F1. Its F1 exceeds the classifier's, but it eliminates no review work. Broad F1 alone cannot establish useful sourcing performance.",
              '', 'The classifier finds 15 of 26 medium/high records and selects 11 low-relevance records. Keywords find 2 of 26 and select 1 low-relevance record. Three-class macro F1 improves, while exact accuracy and broad precision decrease. The model is not ready to replace live search.']
    lines += ['', 'Broad relevance combines medium and high. Classifier decisions use the most likely of low/medium/high, then collapse medium/high for binary metrics. These are not metrics for confirmed early-stage funding eligibility.', '',
              '## Confusion matrix', '', 'Rows are your labels; columns are out-of-fold classifier predictions.', '',
              '| Actual / predicted | Low | Medium | High |','|---|---:|---:|---:|']
    for name,row in zip(NAMES,c['classifier']['confusion_rows_true_columns_predicted']): lines.append(f'| {name} | '+ ' | '.join(map(str,row))+' |')
    lines += ['', '## Fold results', '', '| Fold | Training | Evaluation | Selected C | N-grams | Outer macro F1 |','|---|---:|---:|---:|---|---:|']
    for f in result['folds']: lines.append(f"| {f['fold']} | {f['train_n']} | {f['test_n']} | {f['best_parameters']['classifier__C']} | {f['best_parameters']['tfidf__ngram_range']} | {pct(f['classifier']['macro_f1'])} |")
    lines += ['', '## Ranking quality', '', 'Rank by expected relevance gain: P(medium) + 3 × P(high). Scores are not calibrated investment probabilities. Ranking metrics average over tied scores.', '',
              '| Outer fold | Model | Pool | Broad Precision@10 | Broad Recall@10 | Graded NDCG@10 |','|---|---|---:|---:|---:|---:|']
    for f in result['folds']:
        for name in ['keywords','classifier']:
            v=f['ranking'][name][0]
            lines.append(f"| {f['fold']} | {name} | {v['n']} | {pct(v['tie_averaged_broad_precision'])} | {pct(v['tie_averaged_broad_recall'])} | {v['tie_averaged_ndcg_exponential_gain']:.3f} |")
    lines += ['', 'No outer fold has 20 records, so within-fold @20 is unavailable. JSON also provides pooled out-of-fold @10/@20 as secondary diagnostics: those combine scores from different fitted models and do not represent a single deployed model. Recall is relative to this reviewed pool, not the market.', '',
              '## Data and limits', '', f"- Human grades: 21 low, 13 medium, 13 high; three unknowns excluded from training and evaluation.",
              '- Descriptions: 42 of 50 sourced; 40 of 47 usable labels have descriptions. Seven labeled records retain only original source text.',
              f"- {result['group_count']} evidence groups. Shared source/headline/description and normalized-name matches stay together. This does not guarantee all aliases have been resolved.",
              '- The snapshot was researched after labels existed and can postdate the funding window; cross-validation cannot remove this collection bias.',
              '- One reviewer, a quota sample, sparse excerpts and missing rationales limit generalization. Fold differences are not confidence intervals; no statistical superiority is claimed.',
              '- Submitted strategic labels are preserved even when broader than the written insurance thesis. Stage, funding recency and amount accuracy need separate checks.',
              '- The final research model is fitted on all 47 labels after grouped parameter selection. Its training predictions are not reported as performance, and it is not connected to live search.',
              '- All 50 calibration identities must stay out of the future untouched test set. Add fresh labels without showing predictions, then evaluate the frozen model.', '',
              '## Reproduce', '', '```bash', 'python -m unittest discover -s research/tests -p "test_r1_classifier.py" -v', 'python research/scripts/train_r1_classifier.py', '```', '',
              'Dependencies: Python 3.12, NumPy and scikit-learn 1.8.0. The outputs include full input text, source links, predictions, fold memberships, input hashes and a portable JSON model. No network is used during training.', '',
              'Method references: [Nested CV](https://scikit-learn.org/1.8/auto_examples/model_selection/plot_nested_cross_validation_iris.html), [TF-IDF](https://scikit-learn.org/1.8/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html).', '']
    lines += ['## Error review', '', 'Examples from the saved out-of-fold predictions; original labels are unchanged.', '',
              '| Company | Your label | Model prediction |','|---|---|---|']
    for row in [r for r in result['predictions'] if r['grade']!=r['predicted_grade']][:10]:
        lines.append(f"| {row['company']} | {NAMES[row['grade']]} | {NAMES[row['predicted_grade']]} |")
    lines += ['', 'Review business context and missing text before changing labels or rules. Future labels should use a consistent definition of relevance. All predictions and source links are preserved in metrics.json.', '']
    report='\n'.join(lines)
    (OUT/'report.md').write_text(report)
    # Self-contained, presentation-friendly comparison with actual measured values.
    cards=''
    for key,title in [('precision','Precision'),('recall','Recall'),('f1','F1')]:
        cards+=f'<section><h2>{title}</h2>'
        for m,title2,color in [('keywords','Keywords','#68788f'),('classifier','Classifier','#245eea')]:
            value=c[m]['broad'][key]
            cards+=f'<p>{title2} <strong>{pct(value)}</strong></p><div class="track"><div style="width:{value*100}%;background:{color}"></div></div>'
        cards+='</section>'
    content=f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>First trained relevance classifier</title><style>body{{font:16px/1.6 system-ui;margin:0;background:#f6f8fc;color:#152038}}main{{max-width:1050px;margin:auto;padding:36px 20px}}h1{{font-size:36px;line-height:1.15}}.cards{{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}}section{{background:white;border:1px solid #dce3ee;border-radius:12px;padding:22px}}strong{{float:right}}.track{{height:12px;border-radius:6px;background:#e7edf6;overflow:hidden}}.track div{{height:100%}}pre{{white-space:pre-wrap;font:15px/1.65 system-ui}}.note{{background:#fff3d8;padding:18px;border-radius:10px}}@media(max-width:650px){{.cards{{grid-template-columns:1fr}}h1{{font-size:28px}}}}@media print{{body{{background:white}}main{{padding:0}}section{{break-inside:avoid}}}}</style><main><p>VENTURE SOURCING LAB · FIRST ML EXPERIMENT</p><h1>Can a trained model improve the shortlist?</h1><p class="note">Preliminary calibration results: 47 companies, one reviewer, grouped nested cross-validation. Not a final independent test.</p><div class="cards">{cards}</div><p>Broad relevant = medium or high. All displayed classifier predictions are out-of-fold.</p><section><pre>{html.escape(report)}</pre></section></main></html>'
    # Replace the Markdown transcript with semantic headings and tables.
    body=[]; in_table=False; in_code=False
    for line in lines[2:]:
        if not line.startswith('|') and in_table:
            body.append('</tbody></table></div>'); in_table=False
        if line.startswith('```'):
            body.append('</pre>' if in_code else '<pre>'); in_code=not in_code; continue
        if in_code: body.append(html.escape(line)+'\n'); continue
        if line.startswith('|'):
            cells=[html.escape(v.strip()) for v in line.strip('|').split('|')]
            if all(re.fullmatch(r'[-:]+',v) for v in cells): continue
            tag='td' if in_table else 'th'
            if not in_table: body.append('<div class="table"><table><tbody>'); in_table=True
            body.append('<tr>'+''.join(f'<{tag}>{v}</{tag}>' for v in cells)+'</tr>'); continue
        if line.startswith('## '): body.append('<h2>'+html.escape(line[3:])+'</h2>')
        elif line: body.append('<p>'+html.escape(line).replace('**','')+'</p>')
    content=content.replace('<pre>'+html.escape(report)+'</pre>',''.join(body))
    content=content.replace('strong{float:right}', '.cards strong{float:right}')
    content=content.replace('</style>','h2{margin-top:28px}.table{overflow-x:auto}table{width:100%;border-collapse:collapse;font-size:14px}td,th{padding:10px;border-bottom:1px solid #dce3ee;text-align:left}th{background:#edf2fb}</style>')
    (OUT/'report.html').write_text(content)


def main():
    paths={'labels':ROOT/'data/labels/r1_2026-10-04.json','descriptions':ROOT/'data/enrichment/r1_company_descriptions_2026-10-05.json',
           'thesis':ROOT/'config/life_health_thesis.json','protocol':ROOT/'config/r1_ml_protocol.json',
           'evaluator':Path(__file__),'baseline':ROOT/'src/venture_sourcing/baseline.py'}
    data={k:json.loads(p.read_text()) for k,p in paths.items() if p.suffix=='.json'}
    rows,frozen=prepare(data['labels'],data['thesis'],data['descriptions'])
    with warnings.catch_warnings():
        warnings.simplefilter('error',ConvergenceWarning)
        result,model=run(data['protocol'],rows)
    result['provenance']={'input_sha256':{k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in paths.items()},
                          'sklearn_version':sklearn.__version__,'numpy_version':np.__version__,
                          'baseline_reproduced':result['comparisons']['keywords']['broad']==frozen['broad_relevance'],
                          'source_workbook_sha256':data['labels']['source_sha256']}
    assert result['provenance']['baseline_reproduced']
    result['future_holdout_exclusions']=[{'review_id':r['review_id'],'company':r['company_as_supplied']} for r in data['labels']['records']]
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'metrics.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    (OUT/'model.json').write_text(json.dumps(model,ensure_ascii=False,separators=(',',':'))+'\n')
    write_report(result)
    print(json.dumps({'n':result['n'],'groups':result['group_count'],'comparisons':result['comparisons'],
                      'fold_parameters':[f['best_parameters'] for f in result['folds']], 'final_fit':result['final_fit']},indent=2))


if __name__=='__main__': main()
