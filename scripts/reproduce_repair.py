import datetime
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
frozen = json.loads((ROOT / 'results/freeze-part2.json').read_text())
original_raw = (ROOT / 'results/repair.json').read_bytes()
original = json.loads(original_raw)
stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
saved = ROOT / 'analysis' / f'repair-reproduction-{stamp}'
saved.mkdir(exist_ok=False)


def scientific(row):
    copy = json.loads(json.dumps(row))
    copy.pop('seconds')
    for attempt in copy['attempts']:
        attempt.pop('log')
        attempt.pop('log_sha256')
    return copy


with tempfile.TemporaryDirectory(prefix='circuit-repair-reproduction-') as directory:
    dest = Path(directory)
    for name in [*frozen['files'], 'results/freeze-part2.json']:
        target = dest / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    (dest / '.venv').symlink_to(ROOT / '.venv', target_is_directory=True)
    with (saved / 'execution.log').open('w') as output:
        subprocess.run([sys.executable, '-u', 'repair.py'], cwd=dest, check=True, stdout=output, stderr=subprocess.STDOUT)
        subprocess.run([sys.executable, 'validate_repair.py'], cwd=dest, check=True, stdout=output, stderr=subprocess.STDOUT)
    fresh = json.loads((dest / 'results/repair.json').read_text())
    differences = []
    for a, b in zip(original['rows'], fresh['rows'], strict=True):
        if scientific(a) != scientific(b):
            differences.append({'task': a['task'], 'method': a['method']})
    shutil.copytree(dest / 'results', saved / 'results')
    assert hashlib.sha256((ROOT / 'results/repair.json').read_bytes()).hexdigest() == hashlib.sha256(original_raw).hexdigest()
    report = {'passed': not differences and original['tasks'] == fresh['tasks'],
              'fresh_tasks': 24, 'fresh_comparisons': 96, 'differences': differences,
              'first_result_preserved': True, 'first_repair_sha256': hashlib.sha256(original_raw).hexdigest(),
              'excluded_comparison_fields': ['recorded', 'seconds', 'log', 'log_sha256'],
              'scope': 'Fresh actual finite-library repair solver runs and independent exhaustive validation. This is not a fresh run of the 291-pair census or model generations.'}
    (ROOT / 'results/repair-reproduction.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    if not report['passed']:
        raise RuntimeError('Scientific reproduction differences preserved for review')
