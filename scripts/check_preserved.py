import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for part in (1, 2, 3):
    seal = json.loads((ROOT / f'results/freeze-part{part}.json').read_text())
    for name, expected in seal['files'].items():
        actual = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        if actual != expected:
            raise RuntimeError(f'Scientific input changed: {name}')
amendment = json.loads((ROOT / 'results/freeze-vcd-amendment.json').read_text())
for name, expected in amendment['files'].items():
    assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected
for name in ('benchmark', 'repair', 'boundary'):
    path = ROOT / f'results/{name}.json'
    validation = ROOT / f'results/{name}-validation.json'
    if not path.exists() or not validation.exists():
        raise RuntimeError(f'Actual result and independent validation required: {name}')
    checked = json.loads(validation.read_text())
    assert checked['passed'] and checked[f'{name}_sha256'] == hashlib.sha256(path.read_bytes()).hexdigest()
assert json.loads((ROOT / 'results/boundary-validation.json').read_text())['original_strict_validation_passed'] is False
print('All three scientific seals and actual result/validation identities match; this is a preservation check')
