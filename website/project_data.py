import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from repair import OPERATIONS, evaluate


def measured_data():
    records = {}
    for name in ('benchmark', 'repair', 'boundary'):
        raw = (ROOT / f'results/{name}.json').read_bytes()
        checked = json.loads((ROOT / f'results/{name}-validation.json').read_text())
        assert checked['passed'] and checked[f'{name}_sha256'] == hashlib.sha256(raw).hexdigest()
        records[name] = json.loads(raw), checked
    benchmark, benchmark_check = records['benchmark']
    repair, repair_check = records['repair']
    boundary, boundary_check = records['boundary']
    assert boundary_check['original_strict_validation_passed'] is False
    result = {'schema': 'circuit-repair-desk-web-v1',
              'identities': {name: records[name][1][f'{name}_sha256'] for name in records},
              'census': {'counts': benchmark_check['statuses'], 'jobs': benchmark_check['solver_jobs'],
                         'native_acceptances': benchmark_check['native_exit_acceptances'],
                         'seconds': benchmark['seconds'], 'timeout_seconds': benchmark['per_module_timeout_seconds'],
                         'tool_version': benchmark['tool_version'], 'cases': benchmark['cases']},
              'repair': {'tasks': repair['tasks'], 'rows': repair['rows'],
                         'held_out': repair_check['held_out'],
                         'primary_target_met': repair_check['primary_target_met'],
                         'attempt_reduction_vs_raw': repair_check['minimized_formal_attempt_reduction_vs_raw']},
              'boundary': {'original': boundary,
                           'original_strict_validation_passed': False,
                           'original_statuses': boundary_check['original_statuses_preserved'],
                           'supplementary_statuses': boundary_check['supplementary_statuses'],
                           'observed_boundary_demonstrated': boundary_check['observed_boundary_demonstrated'],
                           'traces': boundary_check['traces'], 'amendment': boundary_check['amendment']}}
    tasks = {task['id']: task for task in repair['tasks']}
    witness_views = []
    for row in repair['rows']:
        task = tasks[row['task']]
        for index, attempt in enumerate(row['attempts']):
            for field in ('raw_counterexample', 'minimized_counterexample'):
                if field not in attempt:
                    continue
                witness = attempt[field]
                witness_views.append({'task': row['task'], 'method': row['method'], 'attempt': index,
                                      'kind': field, 'inputs': witness['inputs'], 'expected': witness['expected'],
                                      'candidate_outputs': {name: evaluate(name, task['width'], witness['inputs']) for name in OPERATIONS}})
    result['repair']['witness_views'] = witness_views
    reproduction = ROOT / 'results/repair-reproduction.json'
    if reproduction.exists():
        result['repair_reproduction'] = json.loads(reproduction.read_text())
    return result


if __name__ == '__main__':
    out = ROOT / 'website/dist'
    out.mkdir(exist_ok=True)
    (out / 'data.json').write_text(json.dumps(measured_data(), separators=(',', ':')) + '\n')
    print('Projected actual census, repairs and amended VCD evidence; no frontend execution claimed')
