"""First frozen H12 evaluation. No training, tuning, enrichment or note inputs."""
import json,hashlib,re
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.sparse import hstack,csr_matrix
from scipy.special import softmax
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import precision_recall_fscore_support,confusion_matrix
from evaluate_h10 import ranking,binary
R=Path(__file__).resolve().parents[1];B=R/'outputs/h12_review_2026-11-09';L=R/'outputs/h12_labels_2026-11-11';O=R/'outputs/h12_evaluation_2026-11-11'
COMMIT='8e927306be2ceae73b3a641c3ae2de91837fb0f0';CL=['Low','Medium','High'];G={'Low':0,'Medium':1,'High':3}
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x):(O/n).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def features(t,m):
 t=re.sub('[^a-z0-9\n:]+',' ',t.lower());customer=t.split('product:')[0];market=t.split('market:')[-1]
 return [int(bool(re.search(m['indicator_patterns'][k],customer if k.endswith('buyer') else market if k=='benefits_market' else t))) for k in m['indicator_order']]
def measure(rows,method):
 y=[r['human_label'] for r in rows];z=[r['methods'][method] for r in rows];out={'n':len(rows),'labels':dict(Counter(y)),'binary':binary([a!='Low' for a in y],[a['relevant'] for a in z]),'ranking':{str(k):ranking([G[a] for a in y],[a['score'] for a in z],k) for k in [10,20] if k<=len(rows)}}
 if method in ['candidate','baseline']:
  pred=[a['predicted_label'] for a in z];pr,rc,f,sup=precision_recall_fscore_support(y,pred,labels=CL,zero_division=0);out.update(macro_f1=float(f.mean()),accuracy=sum(a==b for a,b in zip(y,pred))/len(y),confusion_order=CL,confusion_matrix=confusion_matrix(y,pred,labels=CL).tolist(),per_class={c:dict(precision=float(pr[i]),recall=float(rc[i]),f1=float(f[i]),support=int(sup[i])) for i,c in enumerate(CL)})
 return out

def main():
 if O.exists():raise ValueError('Preserve first result')
 p=read(B/'review-packet.json');l=read(L/'frozen-labels.json');proto=read(B/'protocol.json');assert l['labels_frozen'] and l['complete'] and l['packet_file_sha256']==sha(B/'review-packet.json')
 for n,h in proto['frozen_hashes'].items():assert sha(B/n)==h
 labels={x['review_id']:x for x in l['records']};rows=[r for r in p['records'] if r['entity_type']=='operating' and r['description_sourced'] and r['evidence_description']];assert len(rows)==22
 scores={r['review_id']:{} for r in rows};kw=read(B/'keyword-baseline.json')
 for method in ['candidate','baseline']:
  m=read(B/(method+'-model.json'));v=TfidfVectorizer(**{**m['vectorizer'],'ngram_range':tuple(m['vectorizer']['ngram_range'])},vocabulary=m['vocabulary']);v.idf_=np.array(m['idf']);X=v.transform([r['evidence_description'] for r in rows]);
  if m['indicator_weight']:X=hstack([X,csr_matrix(np.array([features(r['evidence_description'],m) for r in rows])*m['indicator_weight'])])
  probs=softmax(X@np.array(m['coefficients']).T+np.array(m['intercept']),axis=1);assert np.isfinite(probs).all() and np.allclose(probs.sum(axis=1),1)
  for r,pp in zip(rows,probs):
   q=dict(zip(m['classes'],map(float,pp)));pred=max(m['classes'],key=lambda c:q[c]);scores[r['review_id']][method]=dict(probabilities=q,predicted_label=pred,relevant=pred!='Low',score=q['Medium']+3*q['High'])
 for r in rows:
  t=' '+re.sub('[^a-z0-9]+',' ',r['evidence_description'].lower()).strip()+' ';matches={term:w for g in ['positive_terms','negative_terms'] for term,w in kw[g].items() if ' '+term+' ' in t};s=sum(matches.values());scores[r['review_id']].update(keywords=dict(score=s,relevant=s>=kw['threshold'],matches=matches),unranked=dict(score=1.,relevant=True))
 results=[]
 for r in p['records']:
  a=labels[r['review_id']];results.append(dict(review_id=r['review_id'],company=r['company'],source_group=r['source_group'],entity_type=r['entity_type'],human_label=a['public_fit'],fund_interest=a['fund_interest'],scored=r['review_id'] in scores,methods=scores.get(r['review_id'],{}),input_sha256=hashlib.sha256(r['evidence_description'].encode()).hexdigest(),abstention_reason=None if r['review_id'] in scores else ('Separate fund-interest track' if r['entity_type']=='fund' else 'Frozen unresolved evidence; no model input')))
 judged=[r for r in results if r['scored'] and r['human_label'] in CL];groups={'all':judged,**{s:[r for r in judged if r['source_group']==s] for s in ['SEC-containing','news-only']}};metrics={k:{m:measure(rr,m) for m in ['candidate','baseline','keywords','unranked']} for k,rr in groups.items()}
 O.mkdir();save('predictions.json',dict(records=results));save('metrics.json',dict(groups=metrics,coverage=dict(total=28,scored=22,operating_review_track=27,unresolved=5,unknown_human_labels=2,separate_fund=1,judged_scored=22),conventions=dict(macro='Fixed Low/Medium/High macro; absent High support contributes zero. Cannot assess ability to find High companies.',ranking='Linear gains 0/1/3, expected tie credit, K omitted when pool<K.',population='Source-balanced archive sample; not population precision or current funding eligibility.')))
 save('provenance.json',dict(labels_commit=COMMIT,input_sha256={str(x.relative_to(R)):sha(x) for x in [B/'candidate-model.json',B/'baseline-model.json',B/'keyword-baseline.json',B/'protocol.json',B/'review-packet.json',L/'frozen-labels.json',Path(__file__)]},fit_calls=0,notes_used=False,labels_modified=False,deployed=False))
 print(json.dumps(metrics['all'],indent=2))
if __name__=='__main__':main()
