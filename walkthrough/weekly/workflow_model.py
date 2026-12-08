import re
import numpy as np
from scipy.special import softmax
from scipy.sparse import csr_matrix,hstack
from sklearn.feature_extraction.text import TfidfVectorizer
CL=["Low","Medium","High"]
def predict(model,rows):
 opts=dict(model['vectorizer']);opts['ngram_range']=tuple(opts['ngram_range']);v=TfidfVectorizer(vocabulary=model['vocabulary'],**opts);v.idf_=np.array(model['idf']);a=v.transform([r['evidence_description'] for r in rows])
 if model['indicator_weight']:
  extra=[]
  for r in rows:
   t=re.sub('[^a-z0-9\n:]+',' ',r['evidence_description'].lower());customer=t.split('product:')[0];market=t.split('market:')[-1]
   extra.append([int(bool(re.search(model['indicator_patterns'][k],customer if k.endswith('buyer') else market if k=='benefits_market' else t))) for k in model['indicator_order']])
  a=hstack([a,csr_matrix(model['indicator_weight']*np.array(extra))])
 q=softmax(a@np.array(model['coefficients']).T+np.array(model['intercept']),axis=1)
 return q[:,[model['classes'].index(k) for k in CL]]
