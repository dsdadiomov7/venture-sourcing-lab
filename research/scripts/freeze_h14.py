"""Freeze H14 without reading new labels or generating test predictions."""
import json, hashlib, re, platform
from pathlib import Path
from urllib.parse import urlsplit,urlunsplit
import numpy as np
import scipy, sklearn
from scipy.sparse import csr_matrix,hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from compare_operating68 import features,PATTERNS
R=Path(__file__).resolve().parents[1]
O=R/'outputs/h14_review_2026-11-16'
def read(p): return json.loads((R/p).read_text())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,x): (O/n).write_text(json.dumps(x,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def norm(value):
    return re.sub('[^a-z0-9]+', ' ', value.lower()).strip()

def legal_name(value):
    words = norm(value).split()
    while words and words[-1] in {'inc', 'incorporated', 'llc', 'ltd', 'limited', 'corp', 'corporation', 'co'}:
        words.pop()
    return ' '.join(words)

def canonical_url(value):
    u = urlsplit(value.strip())
    if not u.hostname or u.scheme not in {'http', 'https'}:
        return ''
    return urlunsplit(('https', u.netloc.lower(), u.path.rstrip('/'), u.query, ''))

def identity_keys(row):
    keys = [('name', legal_name(row['company']))]
    for url in row['source_urls'] + ([row['description_url']] if row.get('description_url') else []):
        keys.append(('url', canonical_url(url)))
        cik = re.search('/edgar/data/(\\d+)/', url, flags=re.I)
        if cik:
            keys.append(('sec_cik', str(int(cik[1]))))
    url = row.get('description_url') or ''
    u = urlsplit(url)
    host = (u.hostname or '').removeprefix('www.')
    if host.endswith('linkedin.com'):
        match = re.match('/company/([^/]+)', u.path)
        if match:
            keys.append(('linkedin_company', match[1].lower()))
    elif row.get('description_sourced') and host and (host not in {'news.google.com', 'sec.gov', 'prnewswire.com', 'globenewswire.com', 'crunchbase.com'}):
        keys.append(('description_host', host))
    for field in ['title', 'product_description']:
        value = norm(row['features'].get(field, ''))
        if len(value) >= 30:
            keys.append((field, value))
    return sorted(set((k for k in keys if k[1])))

def keys(row):
    result = set(identity_keys({**row, 'source_urls': row.get('source_urls', []), 'features': row.get('features', {})}))
    result.update((('name', legal_name(a)) for a in row.get('aliases', [])))
    for u in row.get('additional_source_urls', []):
        host = (urlsplit(u).hostname or '').removeprefix('www.')
        if host.endswith('linkedin.com'):
            parts = urlsplit(u).path.strip('/').split('/')
            if len(parts) > 1 and parts[0] == 'company':
                result.add(('linkedin_company', parts[1].lower()))
        elif host not in {'prnewswire.com', 'sec.gov', 'news.google.com', 'git.enquanta.com'}:
            result.add(('description_host', host))
    return result

def main():
 if O.exists(): raise RuntimeError('Preserve first frozen selection')
 prior=read('outputs/h12_review_2026-11-09/protocol.json'); protected=set(map(tuple,prior['protected_keys'])); ids=set(prior['prior_ids'])
 paths=['outputs/h12_review_2026-11-09/review-packet.json','outputs/d13_workflow_review_2026-11-11/review-packet.json']
 for p in paths:
  packet=read(p)
  for x in packet['records']+packet.get('exclusions',[]):
   if 'company' not in x: continue
   protected.update(keys({**x,'features':x.get('features',{})}));protected.update(map(tuple,x.get('identity_keys',[])))
   ids.update(x[k] for k in ['stable_company_id','company_id','group_id'] if x.get(k))
 training=read('outputs/evidence80_v4_2026-11-16/model-inputs.json')['records'];ids.update(x['group_id'] for x in training)
 frame=read('outputs/final_review_2026-10-09/selection.json');eligible=[]
 for x in frame['reconciled_candidates']:
  if x['stable_company_id'] in ids or keys({**x,'features':x.get('features',{})})&protected:continue
  eligible.append(dict(x,selection_order=hashlib.sha256(('h14-20261116-v1|'+x['stable_company_id']).encode()).hexdigest()))
 chosen=[];counts={}
 for lane in ['SEC-containing','news-only']:
  pool=sorted([x for x in eligible if x['source_group']==lane],key=lambda x:x['selection_order']); counts[lane]=len(pool);chosen+=pool[:15]
 chosen.sort(key=lambda x:x['selection_order']);assert len(chosen)==30
 for i,x in enumerate(chosen,1):x['review_id']=f'H14-{i:03}'
 O.mkdir()
 save('selection.json',dict(snapshot_generated_at=frame['snapshot_generated_at'],window=frame['window'],eligible_counts=counts,records=chosen))
 cfg=read('outputs/corrected80_comparison_2026-11-16/protocol.json');targets={x['review_id']:x['capability_fit'] for x in read('outputs/evidence80_v3_2026-11-16/targets-revised.json')['records']}
 for version,weight,name in [('v4',.25,'candidate'),('v3',.25,'before-corrections'),('v4',0,'tfidf-baseline')]:
  p='outputs/evidence80_'+version+'_2026-11-16/model-inputs.json'; rows=sorted(read(p)['records'],key=lambda x:x['review_id']);texts=[x['text'] for x in rows];assert len(rows)==80 and set(targets)=={x['review_id'] for x in rows}
  opts=dict(cfg['vectorizer']);opts['ngram_range']=tuple(opts['ngram_range']);v=TfidfVectorizer(**opts);a=v.fit_transform(texts)
  if weight:a=hstack([a,csr_matrix(weight*np.array([features(t) for t in texts]))])
  c=LogisticRegression(**cfg['classifier']).fit(a,[targets[x['review_id']] for x in rows])
  model=dict(training_n=80,input_sha256=sha(R/p),targets_sha256=sha(R/'outputs/evidence80_v3_2026-11-16/targets-revised.json'),vectorizer=cfg['vectorizer'],vocabulary={k:int(i) for k,i in v.vocabulary_.items()},idf=v.idf_.tolist(),classes=c.classes_.tolist(),coefficients=c.coef_.tolist(),intercept=c.intercept_.tolist(),indicator_patterns=PATTERNS if weight else {},indicator_order=list(PATTERNS) if weight else [],indicator_weight=weight,classifier=cfg['classifier'])
  assert np.allclose(a@c.coef_.T+c.intercept_,c.decision_function(a));save(name+'-model.json',model)
 protocol=dict(version='h14-v1',created_on='2026-11-16',source_commit='00203fdb6aaf9f8ef9a33a325fa7fd6840323b20',purpose='Unseen-company archive test, not prospective recent-funding validation',selection='Lowest salted SHA256 per source after cumulative identity exclusions; 15 SEC-containing plus 15 news-only. No score/relevance selection; no replacements. Alias overlap discovered in research is excluded without replacement.',salt='h14-20261116-v1',eligible_counts=counts,primary='Corrected v4 quarter-indicator LR versus v3 quarter-indicator LR; both fit on all 80 fixed development labels',secondary='v4 TFIDF-only LR',rubric=prior['rubric'],fund_policy=prior['fund_policy'],evaluation=prior['evaluation'],prediction_policy='No test predictions until evidence and human labels frozen. No tuning or label-driven enrichment. Preserve first evaluation; unknown excluded from label metrics and counted separately.',limitations=prior['limitations']+['The balanced October archive does not estimate November deal flow or market prevalence. No guaranteed class balance or statistical power.'],protected_keys=sorted(protected),prior_ids=sorted(ids),labels_changed=False,test_predictions_generated=False,deployed=False,versions=dict(python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,sklearn=sklearn.__version__),input_sha256={p:sha(R/p) for p in paths+['outputs/final_review_2026-10-09/selection.json','outputs/h12_review_2026-11-09/protocol.json']},frozen_hashes={p.name:sha(p) for p in O.glob('*model.json')})
 save('protocol.json',protocol)
 for x in chosen:print(x['review_id'],x['company'],x['source_group'])
if __name__=='__main__':main()
