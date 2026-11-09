"""One frozen H10 test. No fitting, search, threshold selection or label changes."""
import collections, hashlib, json, platform, re, time
from pathlib import Path
import numpy as np
import sklearn
from scipy.special import softmax
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import precision_recall_fscore_support,confusion_matrix,ndcg_score
R=Path(__file__).resolve().parents[1]
BASE=R/'outputs/h10_review_2026-11-09';PACK=R/'outputs/h10_deep_review_2026-11-09';LABEL=R/'outputs/h10_labels_2026-11-09';OUT=R/'outputs/h10_evaluation_2026-11-09'
LABEL_COMMIT='d22e79d7ce5fc6ecf30fc1354e1e1d6353346123'
CLASSES=['Low','Medium','High'];GAIN={'Low':0,'Medium':1,'High':3}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def save(n,x):(OUT/n).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def ranking(g,s,k):
    assert len(g)>=k
    g=np.array(g);s=np.round(s,12);left=k;hits=0.
    for val in sorted(set(s),reverse=True):
        mask=s==val;take=min(left,int(mask.sum()));hits+=take*float((g[mask]>0).mean());left-=take
        if not left:break
    return dict(k=k,expected_relevant_slots=hits,precision=hits/k,recall=hits/int((g>0).sum()) if (g>0).sum() else None,ndcg=float(ndcg_score([g],[s],k=k)) if g.sum() else None)
def binary(y,p):
    tp=sum(a and b for a,b in zip(y,p));fp=sum(not a and b for a,b in zip(y,p));fn=sum(a and not b for a,b in zip(y,p));tn=sum(not a and not b for a,b in zip(y,p))
    return dict(tp=tp,fp=fp,fn=fn,tn=tn,precision=tp/(tp+fp) if tp+fp else None,recall=tp/(tp+fn) if tp+fn else None,f1=2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None)
def group(rows):
    y=[r['human_label'] for r in rows];p=[r['predicted_label'] for r in rows];n=len(rows)
    assert n and all(v in CLASSES for v in y+p)
    pr,rc,f1,support=precision_recall_fscore_support(y,p,labels=CLASSES,zero_division=0)
    ans=dict(n=n,labels=dict(collections.Counter(y)),classifier=dict(macro_precision=float(pr.mean()),macro_recall=float(rc.mean()),macro_f1=float(f1.mean()),accuracy=sum(a==b for a,b in zip(y,p))/n,confusion_order=CLASSES,confusion_matrix=confusion_matrix(y,p,labels=CLASSES).tolist(),per_class={c:dict(precision=float(pr[i]),recall=float(rc[i]),f1=float(f1[i]),support=int(support[i])) for i,c in enumerate(CLASSES)}),methods={})
    for method in ['classifier','keywords','always_review']:
        scores=[r[method+'_score'] if method!='always_review' else 1. for r in rows]
        pred=[r['predicted_label']!='Low' if method=='classifier' else (r['keyword_relevant'] if method=='keywords' else True) for r in rows]
        ans['methods'][method]=dict(binary=binary([v!='Low' for v in y],pred),ranking={str(k):ranking([GAIN[v] for v in y],scores,k) for k in [10,20] if k<=n})
    return ans
def run():
    if OUT.exists():raise ValueError('First result already exists; preserve it.')
    start=time.perf_counter();protocol=read(BASE/'protocol.json');amendment=read(PACK/'protocol-amendment.json');model=read(BASE/'model.json');kw=read(BASE/'keyword-baseline.json');packet=read(PACK/'review-packet.json');labels=read(LABEL/'frozen-labels.json')
    assert labels['labels_frozen'] and labels['complete']
    assert labels['packet_sha256']==sha(PACK/'review-packet.json')
    assert sha(BASE/'model.json')==protocol['frozen_model_sha256']
    assert sha(BASE/'keyword-baseline.json')==protocol['frozen_keyword_sha256']
    assert all(sha(BASE/n)==h for n,h in amendment['original_sha256'].items())
    labelby={r['review_id']:r['public_fit'] for r in labels['records']}
    assert len(labelby)==30 and set(labelby)=={r['review_id'] for r in packet['records']}
    # Restore training vocabulary and IDF. Calling fit/fit_transform is prohibited.
    v=TfidfVectorizer(**{**model['vectorizer'],'ngram_range':tuple(model['vectorizer']['ngram_range'])},vocabulary=model['vocabulary'])
    v.idf_=np.array(model['idf'])
    scored=[r for r in packet['records'] if r['evaluation_eligible'] and r['description_sourced'] and r['evidence_description'].strip()]
    X=v.transform([r['evidence_description'] for r in scored]);prob=softmax(X@np.array(model['coefficients']).T+np.array(model['intercept']),axis=1)
    assert np.allclose(prob.sum(axis=1),1) and np.isfinite(prob).all()
    probs={r['review_id']:dict(zip(model['classes'],map(float,q))) for r,q in zip(scored,prob)}
    nnz={r['review_id']:int(X[i].nnz) for i,r in enumerate(scored)}
    results=[]
    for r in packet['records']:
        rid=r['review_id'];t=r['evidence_description'];row=dict(review_id=rid,company=r['company'],source_group=r['source_group'],evidence_subset='original17' if r['original_model_input'] else ('added8' if t else 'abstention5'),human_label=labelby[rid],input_sha256=hashlib.sha256(t.encode()).hexdigest(),scored=rid in probs)
        if rid in probs:
            pp=probs[rid];normalized=' '+re.sub('[^a-z0-9]+',' ',t.lower()).strip()+' '
            matches={term:weight for g in ['positive_terms','negative_terms'] for term,weight in kw[g].items() if ' '+term+' ' in normalized};ks=sum(matches.values())
            row.update(probabilities=pp,predicted_label=max(model['classes'],key=lambda c:pp[c]),classifier_score=pp['Medium']+3*pp['High'],keywords_score=ks,keyword_relevant=ks>=kw['threshold'],keyword_matches=matches,nonzero_features=nnz[rid])
        else:row.update(predicted_label=None,probabilities=None,classifier_score=None,keywords_score=None,keyword_relevant=None,abstention_reason='Insufficient verified entity/capability input')
        results.append(row)
    judged=[r for r in results if r['scored'] and r['human_label'] in CLASSES]
    groups={'all_scored_judged':judged}
    for name in ['original17','added8']:groups[name]=[r for r in judged if r['evidence_subset']==name]
    for source in ['SEC-containing','news-only']:groups[source]=[r for r in judged if r['source_group']==source]
    metrics={name:group(rows) for name,rows in groups.items()}
    coverage={}
    for name,rows in [('all',results)]+[(s,[r for r in results if r['source_group']==s]) for s in ['SEC-containing','news-only']]:
        known=[r for r in rows if r['human_label'] in CLASSES];rel=[r for r in known if r['human_label']!='Low'];captured=[r for r in rel if r['scored'] and r['predicted_label']!='Low']
        coverage[name]=dict(n=len(rows),scored=sum(r['scored'] for r in rows),coverage=sum(r['scored'] for r in rows)/len(rows),known_labels=len(known),unknown_labels=len(rows)-len(known),relevant_labels=len(rel),relevant_with_input=sum(r['scored'] for r in rel),relevant_selected=len(captured),end_to_end_relevant_capture=len(captured)/len(rel) if rel else None,always_review_all_known=binary([r['human_label']!='Low' for r in known],[True]*len(known)))
    OUT.mkdir()
    save('predictions.json',dict(class_order=model['classes'],rank_policy=model['predict'],records=results))
    save('metrics.json',dict(groups=metrics,coverage=coverage,conventions=dict(classification='Fixed three-class macro with undefined per-class precision/recall set to zero. Absent class support is shown; do not compare subgroup macros uncritically.',binary='Medium/High relevant. Precision is null when no positives predicted, not an observed zero precision.',ranking='Expected credit for ties; scores rounded to 12 decimals; linear gains Low=0 Medium=1 High=3; only k <= scored judged pool size.',no_population_weighting=True)))
    save('provenance.json',dict(labels_frozen_commit=LABEL_COMMIT,script_sha256=sha(Path(__file__)),input_sha256={str(p.relative_to(R)):sha(p) for p in [BASE/'model.json',BASE/'keyword-baseline.json',BASE/'protocol.json',PACK/'review-packet.json',PACK/'protocol-amendment.json',LABEL/'frozen-labels.json']},reviewer_notes_used=False,company_names_used=False,fit_calls=0,training_labels_reused=False,parameter_search=False,deployed=False,python=platform.python_version(),sklearn=sklearn.__version__,seconds=time.perf_counter()-start))
    print(json.dumps(dict(primary=metrics['all_scored_judged'],coverage=coverage),indent=2))
if __name__=='__main__':run()
