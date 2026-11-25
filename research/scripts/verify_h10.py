"""Verify frozen H10 inference and metrics without fitting any estimator."""
import collections,hashlib,json,math
from pathlib import Path
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
R=Path(__file__).resolve().parents[1];O=R/'outputs/h10_evaluation_2026-11-09'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def close(a,b):
    if a is None or b is None:assert a is b,(a,b)
    else:assert abs(a-b)<1e-10,(a,b)
def run():
    model=read(R/'outputs/h10_review_2026-11-09/model.json');packet=read(R/'outputs/h10_deep_review_2026-11-09/review-packet.json');pred=read(O/'predictions.json')['records'];metrics=read(O/'metrics.json');prov=read(O/'provenance.json')
    assert all(sha(R/p)==h for p,h in prov['input_sha256'].items())
    by={r['review_id']:r for r in packet['records']};v=TfidfVectorizer(**{**model['vectorizer'],'ngram_range':tuple(model['vectorizer']['ngram_range'])})
    analyze=v.build_analyzer();vocab=model['vocabulary'];co=np.array(model['coefficients']);inter=np.array(model['intercept']);count=0
    for p in pred:
        row=by[p['review_id']]
        if not p['scored']:
            assert not row['evidence_description'];assert p['predicted_label'] is None;continue
        # Independent term counts, sublinear TF, frozen IDF and L2 normalization.
        x=np.zeros(len(vocab));counts=collections.Counter(analyze(row['evidence_description']))
        for term,n in counts.items():
            if term in vocab:
                i=vocab[term];x[i]=(1+math.log(n))*model['idf'][i]
        norm=np.linalg.norm(x)
        if norm:x/=norm
        logits=co@x+inter;pr=np.exp(logits-logits.max());pr/=pr.sum()
        for c,val in zip(model['classes'],pr):close(float(val),p['probabilities'][c])
        assert model['classes'][int(pr.argmax())]==p['predicted_label'];count+=1
    judged=[p for p in pred if p['scored'] and p['human_label']!='Unknown'];checks=0
    for name,g in metrics['groups'].items():
        rows=judged if name=='all_scored_judged' else [p for p in judged if p['evidence_subset']==name or p['source_group']==name]
        assert len(rows)==g['n']
        classes=['Low','Medium','High'];cm=[[sum(p['human_label']==a and p['predicted_label']==b for p in rows) for b in classes] for a in classes];assert cm==g['classifier']['confusion_matrix']
        ps=[];rs=[];fs=[]
        for i,c in enumerate(classes):
            tp=cm[i][i];nc=sum(cm[j][i] for j in range(3));nr=sum(cm[i]);pr=tp/nc if nc else 0.;re=tp/nr if nr else 0.;f=2*pr*re/(pr+re) if pr+re else 0.;ps.append(pr);rs.append(re);fs.append(f)
        for key,vals in [('macro_precision',ps),('macro_recall',rs),('macro_f1',fs)]:close(sum(vals)/3,g['classifier'][key])
        for method,m in g['methods'].items():
            relevant=[r['human_label']!='Low' for r in rows];chosen=[r['predicted_label']!='Low' if method=='classifier' else r['keyword_relevant'] if method=='keywords' else True for r in rows]
            counts=collections.Counter(('t' if a else 'f')+('p' if b else 'n') for a,b in zip(relevant,chosen));tp=counts['tp'];fp=counts['fp'];fn=counts['tn'];tn=counts['fn']
            assert [tp,fp,fn,tn]==[m['binary'][k] for k in ['tp','fp','fn','tn']]
            close(tp/(tp+fp) if tp+fp else None,m['binary']['precision']);close(tp/(tp+fn) if tp+fn else None,m['binary']['recall'])
            close(2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else None,m['binary']['f1'])
            scores=[round(r[method+'_score'],12) if method!='always_review' else 1. for r in rows];grades=[{'Low':0,'Medium':1,'High':3}[r['human_label']] for r in rows]
            for cutoff,q in m['ranking'].items():
                k=int(cutoff);assert k<=len(rows);dcg=0.;hits=0.;pos=0
                for s in sorted(set(scores),reverse=True):
                    ix=[i for i,v in enumerate(scores) if v==s];end=min(k,pos+len(ix));slots=max(0,end-pos)
                    if slots:
                        mean_gain=sum(grades[i] for i in ix)/len(ix);mean_rel=sum(grades[i]>0 for i in ix)/len(ix)
                        dcg+=mean_gain*sum(1/math.log2(j+2) for j in range(pos,end));hits+=slots*mean_rel
                    pos+=len(ix)
                ideal=sum(v/math.log2(i+2) for i,v in enumerate(sorted(grades,reverse=True)[:k]));close(dcg/ideal if ideal else None,q['ndcg']);close(hits/k,q['precision']);close(hits/sum(relevant) if sum(relevant) else None,q['recall']);checks+=1
    result=dict(status='passed',portable_predictions_independently_reconstructed=count,groups_checked=len(metrics['groups']),ranking_cutoffs_checked=checks,classification_and_binary_metrics_verified=True,input_hashes_verified=True,fit_calls=0,reviewer_notes_used=False,verifier_sha256=sha(Path(__file__)))
    (O/'verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':run()
