import hashlib
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
manifest = json.loads((ROOT / 'data/benchmark-manifest.json').read_text())
target = ROOT / 'sources/benchmark-hf_benchmark.jsonl'
target.parent.mkdir(exist_ok=True)
if target.exists():
    raw = target.read_bytes()
else:
    raw = urllib.request.urlopen(manifest['url'], timeout=60).read()
    if hashlib.sha256(raw).hexdigest() != manifest['sha256']:
        raise RuntimeError('Pinned released input identity differs')
    with target.open('xb') as stream:
        stream.write(raw)
assert hashlib.sha256(raw).hexdigest() == manifest['sha256']
print('Pinned released benchmark identity matches; no model, login or provider call')
