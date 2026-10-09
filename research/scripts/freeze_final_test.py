"""Fit the final MiniLM head on development data and freeze pre-sampling artifacts."""
import json
import platform
from pathlib import Path
import warnings
import numpy as np
import sklearn
from sklearn.exceptions import ConvergenceWarning
from compare_development import ROOT, split_indices, search_model
from compare_thesis_similarity import load_inputs
from verify_thesis_similarity import verify
from fresh_test import linear_probabilities, sha, save, BUNDLE


def main():
    if BUNDLE.exists():raise ValueError('Frozen setup already exists; do not overwrite it')
    verify(ROOT/'outputs/thesis_similarity_2026-10-09')
    rows,_,_,_=load_inputs()
    vectors=json.loads((ROOT/'outputs/thesis_similarity_2026-10-09/embeddings.compact.json').read_text())
    assert vectors['ids']==[r['review_id'] for r in rows]
    indices=[i for i,r in enumerate(rows) if r['grade'] is not None]
    known=[rows[i] for i in indices]
    x=np.asarray(vectors['company_vectors'],dtype=float)[indices]
    x=x/np.linalg.norm(x,axis=1,keepdims=True)
    y=np.asarray([r['grade'] for r in known]);groups=np.asarray([r['group'] for r in known])
    config=json.loads((ROOT/'config/development_2026-10-06.json').read_text())
    folds=split_indices(x,y,groups,3,20261106)
    search=search_model('semantic_embeddings',config,folds)
    with warnings.catch_warnings():
        warnings.simplefilter('error',ConvergenceWarning);search.fit(x,y)
    clf=search.best_estimator_
    head={'dimension':384,'classes':clf.classes_.tolist(),'coefficients':clf.coef_.tolist(),'intercepts':clf.intercept_.tolist(),
          'selected_C':float(clf.C),'training_ids':[r['review_id'] for r in known],
          'inner_development_macro_f1':float(search.best_score_),'status':'full_development_fit_not_test_performance',
          'input_normalization':'L2 normalize float64 vectors before classifier',
          'embedding_run_sha256':sha(ROOT/'outputs/thesis_similarity_2026-10-09/embeddings.compact.json'),
          'cv_splits':[{'train_ids':[known[i]['review_id'] for i in a],'validation_ids':[known[i]['review_id'] for i in b]} for a,b in folds],
          'python':platform.python_version(),'sklearn':sklearn.__version__}
    np.testing.assert_allclose(linear_probabilities(head,x),clf.predict_proba(x),atol=1e-12,rtol=0)
    protocol=json.loads((ROOT/'config/final_test_2026-10-08.json').read_text())
    runtime=json.loads((ROOT/'outputs/thesis_similarity_2026-10-09/metrics.json').read_text())['provenance']
    protocol.update(version='fresh-company-test-2026-10-09-v2',status='artifacts_frozen_before_company_selection',freeze_date_user_timezone='2026-10-09',
        methods=['keywords','tfidf','minilm_classifier','direct_similarity','description_first','qwen_labels','qwen_evidence_checked'],
        protocol_changes=['Add ranking-only direct thesis similarity.','Retain description-first classifier as a secondary development revision; original TF-IDF remains operational reference.',
                          'Fit final MiniLM head using the verified October 9 vectors; original encoder-file hashes unchanged.','Freeze the October 9 encoder package versions and CPU settings.',
                          'Sampling frame is the private collector GET /api/funding snapshot if truncated=false. It holds the latest visible non-amendment event per companyKey; source-stratum linkage is then reconciled across duplicate companies. Stored pending/unprocessed filings are outside this frame and reported.'],
        encoder_runtime={'packages':runtime['packages'],'device':'cpu','batch_size':8,'max_sequence_length':256},
        minilm_final_fit={**protocol['minilm_final_fit'],'status':'fitted_and_exported','selected_C':float(clf.C)},
        source_text_policy='Exact headline, SEC industry, sourced business description joined by newline. No reviewer notes or funding judgments. Description-first uses the frozen fallback policy; similarity uses original text.',
        enrichment_policy='Retrieve company website or LinkedIn descriptions before scoring/review. Preserve URL/date and verbatim excerpts (up to 600 characters at sentence boundary); omit unavailable descriptions. No inferred descriptions. Identity decisions may use announcement/filing evidence.',
        readiness_gates=['Verify adapter on synthetic fixtures without new company labels','Persist artifacts and code before selecting companies','Freeze snapshot, exclusions, identities and source text before blind review'])
    protocol['qwen_contract'].pop('request_count',None)
    protocol['qwen_contract'].pop('requests_sha256',None)
    protocol['frozen_files_sha256']={k:v for k,v in protocol['frozen_files_sha256'].items() if k!='docs/final_test_protocol_2026-10-08.md'}
    BUNDLE.mkdir(parents=True)
    save(BUNDLE/'minilm-head.json',head);save(BUNDLE/'protocol.json',protocol)
    paths=list(protocol['frozen_files_sha256'])+[
        'scripts/fresh_test.py','scripts/freeze_final_test.py','scripts/evaluate_description_first.py','scripts/compare_thesis_similarity.py',
        'scripts/verify_thesis_similarity.py','outputs/description_first_2026-10-09/revision-model.json',
        'outputs/final_test_setup_2026-10-09/minilm-head.json','outputs/final_test_setup_2026-10-09/protocol.json']
    save(BUNDLE/'readiness.json',{'status':'model_and_adapter_frozen_before_selection_tests_required','files_sha256':{p:sha(ROOT/p) for p in sorted(set(paths))},
                                'source_snapshot_or_test_labels_used_for_training':False})
    print(json.dumps({'selected_C':float(clf.C),'training_n':len(known),'portable_head_verified':True,'sampling_started':False}))

if __name__=='__main__':main()
