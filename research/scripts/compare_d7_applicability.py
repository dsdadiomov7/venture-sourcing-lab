"""Fixed D7 development comparison. No network, deployment, tuning, or old-test scoring.
Run from repository root: python research/scripts/compare_d7_applicability.py
Requires existing research/requirements-development.txt; refuses output overwrite.
"""
import collections
import hashlib
import html
import json
import platform
import re
import sys
from pathlib import Path
import numpy as np
import scipy
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_score, recall_score, f1_score, balanced_accuracy_score, confusion_matrix, ndcg_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from compare_development import identity_keys, legal_name
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from venture_sourcing.baseline import score_record
CONFIG='config/unum_applicability_d7_v0_5.json'
OUT=ROOT/'outputs/d7_applicability_comparison_2026-10-14'
PROTOCOL_COMMIT='8cfe637abc611cd9d0a603548bc58846ee75d245'
METHODS=['always_relevant','legacy_keyword_v0.3','scope_aligned_keyword_v0.5','tfidf_logistic']
NAMES={'always_relevant':'Always review','legacy_keyword_v0.3':'Original keywords','scope_aligned_keyword_v0.5':'Updated keywords','tfidf_logistic':'TF-IDF + logistic regression'}
def read(p):return json.loads((ROOT/p).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def description(row):
    # Deliberate single-field allowlist. No notes, names-as-fields, industry or funding.
    text=row['features']['product_description']
    if not isinstance(text,str) or not text.strip():raise ValueError('Missing description')
    return text

def keys(row):
    k=set(identity_keys(row));k.update(('name',legal_name(a)) for a in row.get('aliases',[]))
    return k

def expected_hits(y,s,k):
    """Expected positive count in top k under uniform tie permutations."""
    k=min(k,len(y));remaining=k;hits=0.
    for score in sorted(set(np.round(s,12)),reverse=True):
        mask=np.round(s,12)==score;n=int(mask.sum());take=min(n,remaining)
        hits+=take*float(y[mask].mean());remaining-=take
        if remaining==0:break
    return hits

def ranking(y,g,s,k):
    k=min(k,len(y));hits=expected_hits(y,s,k)
    return {f'precision_at_{k}':hits/k,f'recall_at_{k}':hits/float(y.sum()) if y.sum() else 0.,
            f'ndcg_at_{k}':float(ndcg_score([g],[s],k=k,ignore_ties=False)) if np.sum(g)>0 and len(g)>1 else 0.}

def metrics(y,g,s,p):
    out={'precision':float(precision_score(y,p,zero_division=0)),
         'recall':float(recall_score(y,p,zero_division=0)),
         'f1':float(f1_score(y,p,zero_division=0)),
         'balanced_accuracy':float(balanced_accuracy_score(y,p)) if len(set(y))==2 else None,
         'confusion_matrix':confusion_matrix(y,p,labels=[0,1]).tolist(),'n':len(y),'positive_count':int(sum(y)),
         'predicted_positive_count':int(sum(p))}
    for k in [5,10]:out.update(ranking(y,g,s,k))
    return out

def model(cfg):
    v=dict(cfg['experiment']['vectorizer']);v['ngram_range']=tuple(v['ngram_range'])
    return Pipeline([('tfidf',TfidfVectorizer(**v)),('classifier',LogisticRegression(**cfg['experiment']['classifier']))])

def keyword(text,cfg):
    text=' '+re.sub(r'[^a-z0-9]+',' ',text.lower()).strip()+' '
    hits=[]
    for terms in ['positive_terms','negative_terms']:
        for phrase,weight in cfg['keyword_v0_5'][terms].items():
            if ' '+phrase+' ' in text:hits.append({'phrase':phrase,'weight':weight})
    score=sum(h['weight'] for h in hits)
    return float(score),int(score>=cfg['keyword_v0_5']['threshold']),hits

def run():
    if OUT.exists():raise SystemExit('Preserve existing result. Create a new version for a new run.')
    cfg=read(CONFIG);packet=read(cfg['data']['packet']);labels=read(cfg['data']['labels'])
    assert labels['labels_frozen'] and labels['full_packet_complete']
    assert labels['packet_sha256']==sha(ROOT/cfg['data']['packet'])
    by={r['review_id']:r for r in labels['records']};rows=packet['records']
    assert len(by)==len(rows)==24 and set(by)=={r['review_id'] for r in rows}
    registry='outputs/final_test_boundary_2026-10-06/registry.json'
    boundary=['outputs/final_review_2026-10-09/review-packet.json','outputs/unum_fresh_review_2026-10-13/review-packet.json','outputs/screening_development_2026-10-14/development-packet.json']
    protected=set(tuple(k) for r in read(registry)['records'] for k in r['identity_keys'])
    for path in boundary:
        for r in read(path)['records']:protected.update(keys(r))
    seen=set()
    for r in rows:
        assert r['company']==by[r['review_id']]['company']
        assert by[r['review_id']]['public_fit'] in ['High','Medium','Low']
        kk=keys(r);assert not kk&protected,('Prior data overlap',r['review_id'])
        assert not kk&seen,('Duplicate company group',r['review_id']);seen.update(kk)
    # No shared identity keys remain, so each row is a distinct company group.
    groups=np.array([r['stable_company_id'] for r in rows]);assert len(set(groups))==24
    text=np.array([description(r) for r in rows]);grades=[by[r['review_id']]['public_fit'] for r in rows]
    y=np.array([int(v in cfg['label_policy']['positive']) for v in grades]);g=np.array([cfg['label_policy']['graded_ranking_gain'][v] for v in grades])
    assert sum(y)==13 and sum(g==3)==5
    # Independent arithmetic checks: tie handling and confusion orientation.
    assert expected_hits(np.array([1,0,1,0]),np.array([1.,1.,0.,0.]),1)==.5
    assert ranking(np.array([1,0]),np.array([3,0]),np.array([2.,1.]),1)['ndcg_at_1']==1.
    assert confusion_matrix([0,0,1,1],[0,1,0,1],labels=[0,1]).tolist()==[[1,1],[1,1]]
    legacy=read('config/life_health_thesis.json')
    old=[score_record({'product_description':t},legacy) for t in text]
    new=[keyword(t,cfg) for t in text]
    constants={'always_relevant':(np.ones(24),np.ones(24,dtype=int)),
      'legacy_keyword_v0.3':(np.array([r['baseline_score'] for r in old]),np.array([int(r['baseline_label']!='low') for r in old])),
      'scope_aligned_keyword_v0.5':(np.array([r[0] for r in new]),np.array([r[1] for r in new]))}
    repetitions=[];assignments=[];predictions=[]
    for seed in cfg['experiment']['seeds']:
        split=list(StratifiedGroupKFold(n_splits=4,shuffle=True,random_state=seed).split(text,y,groups))
        scores=np.full(24,np.nan);pred=np.full(24,-1);visits=np.zeros(24,dtype=int);fold_map={}
        within={name:[] for name in METHODS}
        for fold,(train,test) in enumerate(split,1):
            assert not set(groups[train])&set(groups[test]);assert len(set(y[train]))==2
            fit=model(cfg).fit(text[train],y[train]);s=fit.predict_proba(text[test])[:,1]
            scores[test]=s;pred[test]=(s>=.5).astype(int);visits[test]+=1
            for i in test:fold_map[int(i)]=fold
            assignments.append({'seed':seed,'fold':fold,'train_ids':[rows[i]['review_id'] for i in train], 'validation_ids':[rows[i]['review_id'] for i in test], 'train_positive_count':int(y[train].sum()),'validation_positive_count':int(y[test].sum()),'vocabulary_size':len(fit['tfidf'].vocabulary_)})
            for name in METHODS:
                fs=s if name=='tfidf_logistic' else constants[name][0][test]
                within[name].append(ranking(y[test],g[test],fs,3))
        assert np.all(visits==1) and np.isfinite(scores).all()
        methods={**constants,'tfidf_logistic':(scores,pred)}
        repetitions.append({'seed':seed,'metrics':{name:{**metrics(y,g,s,p),'within_fold_top3_mean':{key:float(np.mean([d[key] for d in within[name]])) for key in within[name][0]}} for name,(s,p) in methods.items()}})
        for i,r in enumerate(rows):
            predictions.append({'seed':seed,'fold':fold_map[i],'review_id':r['review_id'],'company':r['company'],'source_group':r['source_group'],'reviewer_applicability':grades[i],'binary_label':int(y[i]),'graded_gain':int(g[i]),'description_sha256':hashlib.sha256(text[i].encode()).hexdigest(),'methods':{name:{'score':float(s[i]),'predicted_relevant':bool(p[i])} for name,(s,p) in methods.items()}})
    keys_to_summarize=['precision','recall','f1','balanced_accuracy','precision_at_5','recall_at_5','ndcg_at_5','precision_at_10','recall_at_10','ndcg_at_10']
    summary={}
    for name in METHODS:
        summary[name]={}
        for key in keys_to_summarize:
            values=np.array([r['metrics'][name][key] for r in repetitions]);summary[name][key]={'mean':float(values.mean()),'sd':float(values.std(ddof=1)),'min':float(values.min()),'max':float(values.max())}
    primary=[p for p in predictions if p['seed']==cfg['experiment']['primary_seed']]
    source_results={}
    for lane in sorted({r['source_group'] for r in rows}):
        mask=np.array([r['source_group']==lane for r in rows]);source_results[lane]={}
        for name in METHODS:
            s=np.array([r['methods'][name]['score'] for r in primary]);p=np.array([int(r['methods'][name]['predicted_relevant']) for r in primary])
            source_results[lane][name]=metrics(y[mask],g[mask],s[mask],p[mask])
    # Fit final research model only AFTER out-of-fold evaluation. Export transparent parameters.
    final=model(cfg).fit(text,y);v=final['tfidf'];clf=final['classifier']
    artifact={'model_version':'d7-tfidf-logistic-v0.5','status':'research_only_not_deployed','training_n':24,'target':'Medium or High reviewer applicability versus Low','threshold':.5,'scope_version':cfg['version'],'vocabulary':v.vocabulary_,'idf':v.idf_.tolist(),'coef':clf.coef_.tolist(),'intercept':clf.intercept_.tolist(),'classes':clf.classes_.tolist(),'vectorizer_config':cfg['experiment']['vectorizer'],'classifier_config':cfg['experiment']['classifier'],'score_warning':'Uncalibrated development score; not an investment probability or confirmed funding eligibility.'}
    # Round-trip verifies the portable model is usable without pickled code.
    restored=TfidfVectorizer(**{**cfg['experiment']['vectorizer'],'ngram_range':tuple(cfg['experiment']['vectorizer']['ngram_range']),'vocabulary':artifact['vocabulary']});restored.idf_=np.array(artifact['idf'])
    z=np.asarray(restored.transform(text)@np.array(artifact['coef'])[0]).ravel()+artifact['intercept'][0]
    assert np.allclose(1/(1+np.exp(-z)),final.predict_proba(text)[:,1],atol=1e-12)
    features=v.get_feature_names_out();order=np.argsort(clf.coef_[0]);explanation={'interpretation':'Largest fitted associations on all 24 development examples; descriptive, not causal or independent evidence. Names may occur within public descriptions.','positive_terms':[{'term':str(features[i]),'weight':float(clf.coef_[0][i])} for i in order[-15:][::-1]],'negative_terms':[{'term':str(features[i]),'weight':float(clf.coef_[0][i])} for i in order[:15]]}
    input_paths=[CONFIG,cfg['data']['packet'],cfg['data']['labels'],'config/life_health_thesis.json',registry]+boundary
    provenance={'protocol_commit_before_run':PROTOCOL_COMMIT,'input_sha256':{p:sha(ROOT/p) for p in input_paths},'runtime':{'python':platform.python_version(),'numpy':np.__version__,'scipy':scipy.__version__,'sklearn':sklearn.__version__},'method':'All TF-IDF vocabulary and IDF are fitted only inside each training fold. No held-out company enters that fold training. Fixed hyperparameters; no tuning. Analyst scope/keyword design had prior access to D7 labels.','validation':{'identity_groups':24,'protected_overlap_count':0,'all_40_folds_company_disjoint':True,'one_prediction_per_company_per_seed':True,'model_parameter_roundtrip':'passed','tie_metric_checks':'passed','reviewer_notes_in_model_input':False,'old_tests_scored':False,'model_deployed':False}}
    result={'scope_version':cfg['version'],'n':24,'positive':13,'negative':11,'labels':dict(collections.Counter(grades)),'primary_seed':cfg['experiment']['primary_seed'],'summary':summary,'repetitions':repetitions,'primary_source_metrics':source_results,'caution':'Exploratory label-informed development CV, not an untouched test. Repeated splits are not independent additional examples. Rankings pool fold scores; within-fold top-3 provided separately.'}
    OUT.mkdir();save(OUT/'metrics.json',result);save(OUT/'predictions.json',{'records':predictions});save(OUT/'folds.json',{'assignments':assignments});save(OUT/'model.json',artifact);save(OUT/'model-terms.json',explanation);save(OUT/'provenance.json',provenance)
    save(OUT/'keyword-evidence.json',{'records':[{'review_id':r['review_id'],'original_evidence':old[i]['baseline_evidence'],'updated_evidence':new[i][2]} for i,r in enumerate(rows)]})
    report(result,primary,explanation)
    save(OUT/'manifest.json',{'files_sha256':{p.name:sha(p) for p in sorted(OUT.iterdir())},'script_sha256':sha(Path(__file__))})
    print(json.dumps({'output':str(OUT),'primary':repetitions[0]['metrics'],'summary':summary},indent=2))

def report(result,primary,explanation):
    summary=result['summary'];p=result['repetitions'][0]['metrics'];pct=lambda v:f'{100*v:.1f}%'
    lines=['# Venture Sourcing Lab: what the new labels teach us','', '**October 14, 2026 · Exploratory development comparison · 24 companies · One reviewer**','',
    'Research question: can a description-based classifier prioritize companies with relevant organizational uses better than keyword monitoring?', '',
    'The target now covers life/health insurance and employee benefits, with concrete transferable corporate workflows such as recruiting, technology and M&A. Labels are reviewer applicability judgments, not universal objective product facts. Funding eligibility is assessed separately.', '',
    '## Comparison','',
    'Ten repeated four-fold, company-grouped cross-validation partitions. TF-IDF and logistic regression were fitted on training folds only. Fixed C=1, balanced classes, word unigrams/bigrams and a 0.5 decision threshold; no parameter search. Positive means High or Medium (13 companies), negative means Low (11). The classifier is binary, not a three-grade predictor.', '',
    'Numbers below are mean percentages across the ten partitions. Keyword and always-review methods are deterministic and do not vary. The updated keyword rules were informed by these labels, so even cross-validation remains an exploratory comparison.', '',
    '| Method | Precision | Recall | F1 | P@5 | R@5 | NDCG@5 |', '|---|---:|---:|---:|---:|---:|---:|']
    for name in METHODS:lines.append('| '+NAMES[name]+' | '+' | '.join(pct(summary[name][k]['mean']) for k in ['precision','recall','f1','precision_at_5','recall_at_5','ndcg_at_5'])+' |')
    ml=summary['tfidf_logistic'];kw=summary['scope_aligned_keyword_v0.5'];delta=100*(ml['f1']['mean']-kw['f1']['mean'])
    lines+=['',f"The classifier's mean F1 differs from updated keywords by **{delta:+.1f} percentage points**. Its F1 ranges from **{pct(ml['f1']['min'])} to {pct(ml['f1']['max'])}** across the ten partitions (SD {100*ml['f1']['sd']:.1f} percentage points). This is split sensitivity, not a confidence interval or evidence of improvement on unseen companies.",'',
    f"The classifier also falls below the always-review baseline on F1 ({pct(summary['always_relevant']['f1']['mean'])}). Its ranking offers some prioritization over random ties, but this experiment does not show a reliable learned screening advantage.",'',
    '## What the metrics mean','',
    '- Precision: among companies flagged for review, the fraction you rated High or Medium.',
    '- Recall: among all companies you rated High or Medium, the fraction flagged for review.',
    '- F1: harmonic mean of precision and recall; 2PR/(P+R).',
    '- P@K: expected relevant fraction in the top K; R@K: expected fraction of all 13 relevant companies captured there. Tied scores receive fractional expected credit, not arbitrary ID ordering.',
    '- NDCG@K: discounted ranking quality relative to an ideal ranking, using gains High=3, Medium=1, Low=0 and tie averaging. High-rated companies near the top receive more credit.',
    '- Pooled out-of-fold rankings mix scores from separately trained folds. metrics.json also reports average top-3 performance within each validation fold, where all scores come from the same model.', '',
    '## Error analysis: the predetermined first partition','',
    '| Company | Your grade | Original keywords | Updated keywords | Classifier |', '|---|---|---|---|---|']
    for r in primary:
        if any(r['methods'][n]['predicted_relevant']!=bool(r['binary_label']) for n in METHODS[1:]):
            vals=['Review' if r['methods'][n]['predicted_relevant'] else 'Skip' for n in METHODS[1:]]
            lines.append('| '+r['company']+' | '+r['reviewer_applicability']+' | '+' | '.join(vals)+' |')
    lines+=['','These are discrepancies against the saved applicability judgments, not proof that a company lacks a capability. No reviewer notes or private relationships were included in the model or this report. Errors were inspected after the fixed experiment; settings were not adjusted in response.','',
    '## Source-specific results: first partition','', '| Source | Companies | Relevant | Classifier precision | Classifier recall |', '|---|---:|---:|---:|---:|']
    for lane,methods in result['primary_source_metrics'].items():
        m=methods['tfidf_logistic'];lines.append(f"| {lane} | {m['n']} | {m['positive_count']} | {pct(m['precision'])} | {pct(m['recall'])} |")
    cm=p['tfidf_logistic']['confusion_matrix'];lines+=['',f"First-partition classifier confusion counts: TN={cm[0][0]}, FP={cm[0][1]}, FN={cm[1][0]}, TP={cm[1][1]}. Rows in metrics.json are actual [Low, Relevant]; columns are predicted [Skip, Review].",'',
    '## What we can and cannot conclude','',
    '- This run demonstrates an end-to-end supervised-learning experiment on sourced descriptions with company-separated validation, transparent baselines and saved predictions.',
    '- It does not establish production improvement. Only 24 companies were purposefully selected; all five High labels come from targeted discovery. Repeating folds does not increase the number of independent companies.',
    '- The scope and new keyword rules were developed after seeing the labels. Automated fold isolation prevents direct training leakage but does not remove analyst-level adaptation or selection bias.',
    '- Medium combines several different corporate use cases. A small text classifier may over-rely on surface wording, while reviewer judgments may depend on context absent from public descriptions.',
    '- D6 is excluded because its label semantics remain mixed. Older-scope labels were not pooled, and completed F1/U5 tests were not retrained on, rescored or changed.',
    '- These results measure relevance, not extraction accuracy, SEC identity accuracy, recent funding or round-size correctness. Two filing-to-brand matches remain unresolved.',
    '- Embeddings and local-LLM results from earlier studies retain their original scope. They were not rerun here and must not be shown as a directly comparable new-target experiment.', '',
    '## Next research step','',
    'Freeze this target and candidate methods, obtain a genuinely new company sample with source and use-case diversity, and evaluate without changing the method after observing its labels. Expand underrepresented positive SEC/news and corporate-workflow examples in development separately. A later test should represent the actual sourcing population rather than hand-picked familiar companies. No further labeling is required to reproduce this run.', '',
    'A final logistic-regression model was fitted on all 24 examples after cross-validation and saved as transparent JSON parameters. It is a research artifact, not a deployed model or a calibrated investment probability. It must not be evaluated on the same 24 training examples as evidence of generalization.', '',
    '## Reproducibility','',
    f'- Settings were saved before the run in commit {PROTOCOL_COMMIT}; this is not preregistration before labels.',
    '- Run `python research/scripts/compare_d7_applicability.py` using existing research dependencies. Output directories are immutable; use a clean checkout or a versioned output path to reproduce.',
    '- metrics.json contains all ten repetitions and source slices; predictions.json contains all out-of-fold outputs; folds.json records membership; provenance.json records input hashes and runtime versions.',
    '- model.json and model-terms.json contain the final development model and its descriptive term associations. manifest.json hashes the outputs.',
    '- User-reported relationships and private review notes are excluded from report text, model inputs and model parameters.']
    md='\n'.join(lines)+'\n';(OUT/'report.md').write_text(md)
    # Self-contained, printable presentation page; exact numeric tables accompany the chart.
    esc=html.escape
    table=''.join('<tr><th>'+NAMES[n]+'</th>'+''.join('<td>'+pct(summary[n][k]['mean'])+'</td>' for k in ['precision','recall','f1','precision_at_5','recall_at_5','ndcg_at_5'])+'</tr>' for n in METHODS)
    bars=''
    for i,n in enumerate(METHODS):
        val=summary[n]['f1']['mean'];y=34+i*48
        bars+=f'<text x="0" y="{y+15}" font-size="13">{esc(NAMES[n])}</text><rect x="215" y="{y}" width="{val*320:.2f}" height="24" rx="4" fill="'+('#24715f' if n=='tfidf_logistic' else '#7b9ca2')+f'"/><text x="{225+val*320:.2f}" y="{y+17}" font-size="13">{pct(val)}</text>'
    errors=''.join('<tr><td>'+esc(r['company'])+'</td><td>'+r['reviewer_applicability']+'</td><td>'+('Review' if r['methods']['tfidf_logistic']['predicted_relevant'] else 'Skip')+'</td></tr>' for r in primary if r['methods']['tfidf_logistic']['predicted_relevant']!=bool(r['binary_label']))
    source=''.join(f"<tr><th>{esc(lane)}</th><td>{ms['tfidf_logistic']['positive_count']}/8</td><td>{pct(ms['tfidf_logistic']['precision'])}</td><td>{pct(ms['tfidf_logistic']['recall'])}</td></tr>" for lane,ms in result['primary_source_metrics'].items())
    doc=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Venture Sourcing Lab — Development Findings</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#eff3f2;color:#19302f;font:16px/1.6 system-ui,sans-serif}}main{{max-width:1040px;margin:auto;padding:40px 24px 70px}}header{{border-bottom:2px solid #1e6455;padding-bottom:25px}}h1{{font-size:clamp(32px,5vw,47px);line-height:1.12;letter-spacing:-1.3px}}h2{{font-size:23px;line-height:1.3}}.eyebrow{{font-size:12px;letter-spacing:1.6px;text-transform:uppercase;font-weight:700;color:#357466}}.cards{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:24px 0}}.card,section{{background:white;border:1px solid #d7e3de;border-radius:15px;padding:23px;margin-top:18px}}.card{{margin:0}}.number{{font-size:34px;font-weight:700;display:block}}.muted{{color:#536b67;font-size:14px}}.warning{{background:#fff4d7;border-left:4px solid #b48825;padding:18px}}table{{border-collapse:collapse;width:100%;font-size:14px}}td,th{{padding:11px 9px;border-bottom:1px solid #dce5e2;text-align:right}}td:first-child,th:first-child{{text-align:left}}thead th{{background:#edf3f0}}.scroll{{overflow:auto}}svg{{width:100%;max-width:670px;height:auto}}.columns{{display:grid;grid-template-columns:1fr 1fr;gap:20px}}li{{margin:8px 0}}footer{{font-size:13px;margin-top:24px;color:#536b67}}@media(max-width:650px){{.cards,.columns{{grid-template-columns:1fr}}main{{padding:25px 15px}}section{{padding:18px}}}}@media print{{body{{background:white;font-size:11px}}main{{padding:0;max-width:none}}section{{break-inside:avoid;margin-top:12px;padding:14px}}.cards{{margin:12px 0}}h1{{font-size:30px}}h2{{font-size:19px}}td,th{{padding:7px}}.warning{{background:white}}}}
</style></head><body><main><header><div class="eyebrow">Northeastern data science capstone · October 14, 2026</div><h1>Can public descriptions help prioritize venture opportunities?</h1><p>Venture Sourcing Lab · A transparent keyword-versus-machine-learning experiment using one domain expert’s company ratings.</p><div class="warning"><b>Development evidence—not a final test.</b> The scope and updated keywords were informed by these labels. Cross-validation does not make this an untouched evaluation.</div></header><div class="cards"><div class="card"><span class="number">24</span>reviewed companies<br><span class="muted">5 High · 8 Medium · 11 Low</span></div><div class="card"><span class="number">13</span>relevant examples<br><span class="muted">High + Medium; Low is negative</span></div><div class="card"><span class="number">40</span>training/validation folds<br><span class="muted">10 repeats × 4 folds; still only 24 companies</span></div></div><section><h2>The experiment</h2><p><b>Target:</b> organizational applicability to life/health insurance and benefits, plus concrete corporate workflows such as recruiting, technology and M&amp;A. Commercial insurance alone is insufficient.</p><p><b>Inputs:</b> company descriptions only. No funding data, strategic-interest ratings, private notes or relationships. TF-IDF vocabulary and IDF are learned inside each training fold; company groups do not cross that fold’s boundary.</p><p><b>Learning:</b> fixed word unigram/bigram TF-IDF and balanced logistic regression, C=1, threshold 0.5. No hyperparameter search. The binary model learns Review versus Skip, not separate High/Medium predictions.</p></section><section><h2>Model comparison</h2><p class="muted">Mean over ten predetermined partitions. Baselines are deterministic. Higher is better; none is a production accuracy estimate.</p><svg role="img" aria-label="Mean F1 by method" viewBox="0 0 660 240">{bars}</svg><div class="scroll"><table><thead><tr><th>Method</th><th>Precision</th><th>Recall</th><th>F1</th><th>P@5</th><th>R@5</th><th>NDCG@5</th></tr></thead><tbody>{table}</tbody></table></div><p>Classifier F1 ranges from <b>{pct(ml['f1']['min'])}–{pct(ml['f1']['max'])}</b> across partitions; standard deviation {100*ml['f1']['sd']:.1f} points. Its mean F1 differs from updated keywords by <b>{delta:+.1f} points</b>. This range measures split sensitivity, not a confidence interval.</p><p><b>The learned classifier does not beat the always-review baseline on F1.</b> It finds many relevant companies but flags too many irrelevant ones. The updated keywords need an untouched test before their high score can be treated as generalizable.</p></section><section><h2>How to read the results</h2><div class="columns"><div><p><b>Precision:</b> how often flagged companies are relevant.</p><p><b>Recall:</b> how many relevant companies are found.</p><p><b>F1:</b> the harmonic mean of precision and recall.</p></div><div><p><b>P@5:</b> relevant fraction among the first five.</p><p><b>R@5:</b> fraction of all 13 relevant companies in the first five.</p><p><b>NDCG@5:</b> ranking quality rewarding High above Medium; gains 3, 1 and 0.</p></div></div><p class="muted">Rank metrics average tied-score credit. Pooled out-of-fold scores mix different fitted models; within-fold top-3 results are also recorded in metrics.json.</p></section><section><h2>Where the classifier disagreed</h2><p class="muted">Predetermined first partition, not selected for its score. Reviewer judgments are the reference, not objective product truth.</p><div class="scroll"><table><thead><tr><th>Company</th><th>Your grade</th><th>Model decision</th></tr></thead><tbody>{errors}</tbody></table></div><p>Confusion counts: <b>{cm[1][1]} true positives</b>, {cm[0][1]} false positives, {cm[1][0]} false negatives and {cm[0][0]} true negatives. No rules or thresholds were changed after inspecting these errors.</p></section><section><h2>Results depend on the source</h2><div class="scroll"><table><thead><tr><th>Source</th><th>Relevant</th><th>Precision</th><th>Recall</th></tr></thead><tbody>{source}</tbody></table></div><p>All five High examples came from targeted discovery. The source mix is purposeful, not representative of live deal flow. This limits any claim about real-world performance.</p></section><section><h2>What this contributes—and what remains</h2><ul><li>A reproducible comparison with sourced descriptions, company-separated validation, baselines, saved predictions and inspectable model parameters.</li><li>Clear separation between organizational relevance, funding eligibility and private strategic interest.</li><li>A small, single-reviewer, label-informed development study—not proof that the model improves live sourcing.</li><li>Earlier F1/U5 tests remain unchanged. Older-scope labels and embeddings/LLM results are not presented as directly comparable here.</li></ul><p><b>Next:</b> freeze the target and methods, then evaluate on a genuinely new sample representing the sourcing population. Add diverse development positives separately. The final model is saved for research and has not been deployed.</p></section><footer>Source: D7 company descriptions and completed reviewer labels. Protocol commit {PROTOCOL_COMMIT[:12]}. Exact results, input hashes, split assignments and model parameters are saved beside this report. Private reviewer notes are excluded.</footer></main></body></html>'''
    (OUT/'report.html').write_text(doc)

if __name__=='__main__':run()
