"""Post-test explanation audit. Frozen H14 predictions are not changed."""
import json,re,hashlib
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix,hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from compare_operating68 import features
R=Path(__file__).resolve().parents[1];P=R/'outputs/h14_review_2026-11-16';O=R/'outputs/h14_error_audit_2026-11-16'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 if O.exists():raise ValueError('Preserve first audit')
 model=read(P/'candidate-model.json');opts=dict(model['vectorizer']);opts['ngram_range']=tuple(opts['ngram_range']);v=TfidfVectorizer(vocabulary=model['vocabulary'],**opts);v.idf_=np.array(model['idf']);coef=np.array(model['coefficients']);inter=np.array(model['intercept']);classes=model['classes'];names=list(v.get_feature_names_out())+model['indicator_order']
 rows=read(P/'review-packet.json')['records'];train=read(R/'outputs/evidence80_v4_2026-11-16/model-inputs.json')['records'];targets={r['review_id']:r['capability_fit'] for r in read(R/'outputs/evidence80_v3_2026-11-16/targets-revised.json')['records']};T=v.transform([r['text'] for r in train]);stored={r['review_id']:r for r in read(R/'outputs/h14_evaluation_2026-11-16/predictions.json')['records'] if r['model']=='candidate'};out=[]
 for r in rows:
  if r['review_id'] not in ['H14-003','H14-006','H14-025','H14-029']:continue
  a=v.transform([r['evidence_description']]);f=np.array(features(r['evidence_description']));x=hstack([a,csr_matrix([.25*f])]).toarray()[0];logits=x@coef.T+inter
  scores={}
  for c in ['Medium','High']:
   w=coef[classes.index(c)]-coef[classes.index('Low')];con=x*w;idx=np.where(x!=0)[0]
   scores[c+'_vs_Low']=dict(margin=float(logits[classes.index(c)]-logits[classes.index('Low')]),intercept=float(inter[classes.index(c)]-inter[classes.index('Low')]),strongest_positive=[dict(feature=names[i],contribution=float(con[i])) for i in sorted(idx,key=lambda i:-con[i])[:8]],strongest_negative=[dict(feature=names[i],contribution=float(con[i])) for i in sorted(idx,key=lambda i:con[i])[:8]],indicator_contributions={k:float(con[len(v.vocabulary_)+j]) for j,k in enumerate(model['indicator_order'])})
  sims=cosine_similarity(a,T)[0];ii=np.argsort(-sims)[:5];tokens=v.build_analyzer()(r['evidence_description']);oov=sorted(set(tokens)-set(v.vocabulary_))
  out.append(dict(review_id=r['review_id'],company=r['company'],official_website=r['source_urls'][0],actual=stored[r['review_id']]['actual'],predicted=stored[r['review_id']]['predicted'],probabilities=stored[r['review_id']]['probabilities'],indicator_values=dict(zip(model['indicator_order'],f.tolist())),feature_attributions=scores,out_of_vocabulary=oov,nearest_development=[dict(review_id=train[i]['review_id'],label=targets[train[i]['review_id']],cosine=float(sims[i]),text=train[i]['text']) for i in ii],text=r['evidence_description']))
 O.mkdir();(O/'audit.json').write_text(json.dumps(dict(scope='Post-H14 diagnostic only, not causal proof; no new website enrichment or scoring; no model changes',model_sha256=sha(P/'candidate-model.json'),packet_sha256=sha(P/'review-packet.json'),records=out),indent=2)+'\n')
 for r in out:
  print(r['company'],r['probabilities'],r['indicator_values'])
  for k,s in r['feature_attributions'].items():print(k,round(s['margin'],3),'positive',s['strongest_positive'][:5],'negative',s['strongest_negative'][:5],'indicators',s['indicator_contributions'])
  print('neighbors',[(a['review_id'],a['label'],round(a['cosine'],2)) for a in r['nearest_development']])
if __name__=='__main__':main()
