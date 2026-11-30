import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
web = json.loads((ROOT / 'website/dist/data.json').read_text())
originals = {name: json.loads((ROOT / f'results/{name}.json').read_text()) for name in ('benchmark', 'repair', 'boundary')}
checks = {name: json.loads((ROOT / f'results/{name}-validation.json').read_text()) for name in originals}
for name in originals:
    assert web['identities'][name] == hashlib.sha256((ROOT / f'results/{name}.json').read_bytes()).hexdigest()
assert web['census']['cases'] == originals['benchmark']['cases']
assert len(web['census']['cases']) == 291
assert web['census']['counts'] == checks['benchmark']['statuses']
assert web['census']['jobs'] == checks['benchmark']['solver_jobs'] == 365
assert web['census']['native_acceptances'] == checks['benchmark']['native_exit_acceptances']
assert web['census']['seconds'] == originals['benchmark']['seconds']
assert web['census']['timeout_seconds'] == originals['benchmark']['per_module_timeout_seconds']
assert web['census']['tool_version'] == originals['benchmark']['tool_version']
assert web['repair']['tasks'] == originals['repair']['tasks'] and len(web['repair']['tasks']) == 24
assert web['repair']['rows'] == originals['repair']['rows'] and len(web['repair']['rows']) == 96
assert web['repair']['held_out'] == checks['repair']['held_out']
assert web['repair']['primary_target_met'] == checks['repair']['primary_target_met']
assert web['repair']['attempt_reduction_vs_raw'] == checks['repair']['minimized_formal_attempt_reduction_vs_raw']
tasks = {task['id']: task for task in originals['repair']['tasks']}
rows = {(row['task'], row['method']): row for row in originals['repair']['rows']}
expected_views = sum(field in attempt for row in originals['repair']['rows'] for attempt in row['attempts']
                     for field in ('raw_counterexample', 'minimized_counterexample'))
assert len(web['repair']['witness_views']) == expected_views
seen = set()
for view in web['repair']['witness_views']:
    identity = view['task'], view['method'], view['attempt'], view['kind']
    assert identity not in seen
    seen.add(identity)
    task = tasks[view['task']]
    witness = rows[view['task'], view['method']]['attempts'][view['attempt']][view['kind']]
    assert view['inputs'] == witness['inputs'] and view['expected'] == witness['expected']
    a, b, s = view['inputs']
    modulus = 2 ** task['width']
    expected = {'add': (a + b) % modulus, 'sub': (a - b) % modulus, 'xor': a ^ b,
                'and': a & b, 'or': a | b, 'equal': int(a == b), 'less': int(a < b), 'mux': a if s else b}
    assert view['candidate_outputs'] == expected
assert web['boundary']['original'] == originals['boundary']
assert web['boundary']['original_strict_validation_passed'] is False
assert web['boundary']['original_statuses'] == checks['boundary']['original_statuses_preserved']
assert web['boundary']['supplementary_statuses'] == checks['boundary']['supplementary_statuses']
assert web['boundary']['traces'] == checks['boundary']['traces']
assert web['boundary']['observed_boundary_demonstrated'] == checks['boundary']['observed_boundary_demonstrated']
assert web['boundary']['amendment'] == checks['boundary']['amendment']
if 'repair_reproduction' in web:
    assert web['repair_reproduction'] == json.loads((ROOT / 'results/repair-reproduction.json').read_text())
print('Every census row/job, repair attempt/metric and original/amended diagnostic field matches validated evidence')
