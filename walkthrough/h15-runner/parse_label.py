import math
from run_local_llm import strict_json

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
