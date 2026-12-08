import hashlib, json, math
from pathlib import Path
import numpy as np
from run_local_llm import strict_json
ROOT=Path(__file__).resolve().parent

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()

def checkpoint_matches(path, expected):
    return path.is_dir() and all((path / name).is_file() and digest(path / name) == value
                                 for name, value in expected.items())

def find_model(explicit, expected):
    if explicit is not None:
        path = explicit.expanduser().resolve()
        if not checkpoint_matches(path, expected):
            raise ValueError('Checkpoint differs from the October 6 run. Use the original model directory, including download-revision.txt.')
        return path
    # Local discovery only; never downloads or searches unrelated documents.
    roots = [ROOT.parent, Path.cwd()]
    for desktop in [Path.home() / 'Desktop', Path.home() / 'Downloads']:
        roots.extend(p for p in desktop.glob('venture-sourcing-lab*') if p.is_dir())
    candidates = [Path.home() / '.cache/venture-sourcing-models/minilm']
    for root in dict.fromkeys(roots):
        for base in [root / 'models', root / 'research' / 'models', root / '.models']:
            if base.is_dir():
                candidates.extend(p.parent for p in base.rglob('modules.json'))
    hub = Path.home() / '.cache/huggingface/hub/models--sentence-transformers--all-MiniLM-L6-v2/snapshots'
    if hub.is_dir():
        candidates.extend(p for p in hub.iterdir() if p.is_dir())
    for path in dict.fromkeys(p.resolve() for p in candidates):
        if checkpoint_matches(path, expected):
            return path
    raise ValueError('Original MiniLM checkpoint not found locally. Add --model /absolute/path/to/your/original/MiniLM/folder. No download was attempted.')

def cosine_scores(vectors, query):
    vectors = np.asarray(vectors, dtype=float)
    query = np.asarray(query, dtype=float)
    if vectors.ndim != 2 or query.shape != (vectors.shape[1],):
        raise ValueError('Embedding shape mismatch')
    norms = np.linalg.norm(vectors, axis=1)
    qnorm = np.linalg.norm(query)
    if not np.isfinite(vectors).all() or not np.isfinite(query).all() or np.any(norms == 0) or qnorm == 0:
        raise ValueError('Embedding is zero or non-finite')
    return np.clip((vectors / norms[:, None]) @ (query / qnorm), -1, 1)

def linear_probabilities(head, vectors):
    vectors = np.asarray(vectors, dtype=float)
    norms = np.linalg.norm(vectors, axis=1)
    if vectors.ndim != 2 or vectors.shape[1] != head['dimension'] or not np.isfinite(vectors).all() or np.any(norms == 0):
        raise ValueError('Invalid classifier embeddings')
    logits = (vectors / norms[:, None]) @ np.asarray(head['coefficients']).T + np.asarray(head['intercepts'])
    logits -= logits.max(axis=1, keepdims=True)
    probs = np.exp(logits)
    return probs / probs.sum(axis=1, keepdims=True)

def qwen_label(response):
    # Primary label scoring excludes only the evidence compliance gate.
    try:
        if response.get('model') != 'qwen3:1.7b' or response.get('done') is not True or response.get('done_reason') != 'stop':
            raise ValueError('Incomplete generation')
        msg = response['message']
        if msg.get('role') != 'assistant' or msg.get('tool_calls'):
            raise ValueError('Wrong response type')
        value = strict_json(msg['content'])
        if set(value) != {'label', 'score', 'evidence'} or not isinstance(value['evidence'], str):
            raise ValueError('Schema mismatch')
        if value['label'] not in ['low', 'medium', 'high', 'unknown']:
            raise ValueError('Unknown class')
        if value['label'] == 'unknown':
            if value['score'] is not None:
                raise ValueError('Unknown must have null score')
            return {'grade': -1, 'score': None, 'status': 'model_abstention'}
        if type(value['score']) not in [int, float] or not math.isfinite(value['score']) or not 0 <= value['score'] <= 1:
            raise ValueError('Score invalid')
        return {'grade': ['low', 'medium', 'high'].index(value['label']), 'score': value['score'], 'status': 'valid'}
    except (ValueError, KeyError, TypeError):
        return {'grade': -1, 'score': None, 'status': 'invalid_response'}
