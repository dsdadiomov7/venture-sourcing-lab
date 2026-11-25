#!/usr/bin/env python3
"""Restore captured review JSON inputs and verify their frozen manifest hashes."""
import base64
import gzip
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'outputs/final_review_2026-10-09'
NAMES = {'selection.json', 'initial-frame.json', 'collector-snapshot.json'}

def main():
    encoded = ''.join((OUT / f'captured-inputs.part{i}.b64').read_text().strip() for i in range(1, 4))
    inputs = json.loads(gzip.decompress(base64.b64decode(encoded, validate=True)))
    if set(inputs) != NAMES:
        raise ValueError('Unexpected captured input names')
    manifest = json.loads((OUT / 'manifest.json').read_text())['files_sha256']
    for name, content in inputs.items():
        data = content.encode('utf-8')
        if hashlib.sha256(data).hexdigest() != manifest[name]:
            raise ValueError(f'Captured input hash mismatch: {name}')
        target = OUT / name
        if target.exists() and target.read_bytes() != data:
            raise ValueError(f'Refusing to overwrite changed input: {name}')
    for name, content in inputs.items():
        target = OUT / name
        if not target.exists():
            target.write_bytes(content.encode('utf-8'))
    print('Verified all 3 captured review inputs against the frozen manifest.')

if __name__ == '__main__':
    main()
