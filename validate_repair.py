import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def truth(name, width, values):
    a, b, selector = values
    modulus = 2 ** width
    if name == 'add':
        return (a + b) % modulus
    if name == 'sub':
        return (a - b) % modulus
    if name == 'xor':
        return a ^ b
    if name == 'and':
        return a & b
    if name == 'or':
        return a | b
    if name == 'equal':
        return 1 if a == b else 0
    if name == 'less':
        return 1 if a < b else 0
    if name == 'mux':
        return [b, a][selector]
    raise ValueError(name)


def domain(width):
    mask = 2 ** width - 1
    return [(n >> (width + 1), (n >> 1) & mask, n & 1) for n in range(2 ** (2 * width + 1))]


def validate():
    raw = (ROOT / 'results/repair.json').read_bytes()
    report = json.loads(raw)
    tasks = {task['id']: task for task in report['tasks']}
    assert len(tasks) == 24 and len(report['rows']) == 96
    seen, counts = set(), {}
    for row in report['rows']:
        task = tasks[row['task']]
        key = row['task'], row['method']
        assert key not in seen
        seen.add(key)
        width, operation = task['width'], task['operation']
        values = domain(width)
        assert len(row['attempts']) <= 4
        constraints, attempts, queries, candidate_evaluations = [], [], 0, 0
        selected = None
        pruned = []
        for candidate in task['order']:
            if row['method'] == 'full_truth_control':
                valid = True
                for assignment in values:
                    queries += 1
                    candidate_evaluations += 1
                    if truth(operation, width, assignment) != truth(candidate, width, assignment):
                        valid = False
                        break
                if not valid:
                    pruned.append(candidate)
                    continue
            elif row['method'] in ('raw_counterexample', 'min_counterexample'):
                valid = True
                for constraint in constraints:
                    candidate_evaluations += 1
                    if truth(candidate, width, constraint['inputs']) != constraint['expected']:
                        valid = False
                        break
                if not valid:
                    pruned.append(candidate)
                    continue
            if len(attempts) == 4:
                break
            attempt = row['attempts'][len(attempts)]
            assert attempt['candidate'] == candidate
            attempts.append(attempt)
            path = ROOT / 'results/repair-logs' / attempt['log']
            assert path.parent.resolve() == (ROOT / 'results/repair-logs').resolve()
            payload = gzip.decompress(path.read_bytes())
            assert hashlib.sha256(payload).hexdigest() == attempt['log_sha256']
            receipt = json.loads(payload)
            assert receipt['returncode'] == attempt['returncode']
            assert 'sat -seq 1 -verify -prove trigger 0 ' in receipt['script']
            if attempt['status'] == 'bounded_pass':
                assert receipt['returncode'] == 0 and 'no model found: SUCCESS!' in receipt['stdout']
                assert all(truth(operation, width, v) == truth(candidate, width, v) for v in values)
                selected = candidate
                break
            if attempt['status'] != 'counterexample':
                assert receipt['status'] in ('timeout', 'tool_error')
                break
            assert receipt['returncode'] != 0 and 'model found: FAIL!' in receipt['stdout']
            evidence = attempt['raw_counterexample']
            assignment = tuple(evidence['inputs'])
            assert assignment in values
            assert evidence['expected'] == truth(operation, width, assignment)
            assert evidence['actual'] == truth(candidate, width, assignment)
            assert evidence['expected'] != evidence['actual']
            signals = {signal['name']: signal for signal in receipt['witness']['signal']}
            for signal, expected in [('in_a', assignment[0]), ('in_b', assignment[1]), ('gold_y', evidence['expected']), ('gate_y', evidence['actual'])]:
                entry = signals[signal]
                bits = entry['data'][0] if entry['wave'][0] == '=' else entry['wave'][0]
                assert int(bits, 2) == expected
            if row['method'] == 'min_counterexample':
                ordered = sorted(values, key=lambda v: (sum(x.bit_count() for x in v), v))
                for n, assignment in enumerate(ordered, 1):
                    if truth(operation, width, assignment) != truth(candidate, width, assignment):
                        break
                minimized = attempt['minimized_counterexample']
                assert tuple(minimized['inputs']) == assignment
                assert minimized['ones'] == sum(x.bit_count() for x in assignment)
                assert minimized['oracle_queries'] == n
                assert minimized['expected'] == truth(operation, width, assignment)
                queries += n
                candidate_evaluations += n
                expected = minimized['expected']
            else:
                expected = evidence['expected']
            if row['method'] in ('raw_counterexample', 'min_counterexample'):
                constraints.append({'inputs': list(assignment), 'expected': expected})
        assert len(attempts) == len(row['attempts'])
        assert row['selected'] == selected
        assert row['solved'] == (selected is not None)
        assert row['constraints'] == constraints and row['pruned'] == pruned
        assert row['oracle_queries'] == queries and row['candidate_evaluations'] == candidate_evaluations
        assert row['exhaustive_selected_errors'] == []
        if row['split'] == 'held_out':
            count = counts.setdefault(row['method'], {'solved': 0, 'formal_attempts': 0, 'oracle_queries': 0})
            count['solved'] += row['solved']
            count['formal_attempts'] += len(attempts)
            count['oracle_queries'] += queries
    raw, minimum = counts['raw_counterexample'], counts['min_counterexample']
    improvement = 1 - minimum['formal_attempts'] / raw['formal_attempts']
    result = {'passed': True, 'tasks': 24, 'comparison_rows': 96, 'held_out': counts,
              'minimized_formal_attempt_reduction_vs_raw': improvement,
              'primary_target_met': minimum['solved'] >= raw['solved'] and improvement >= .1,
              'imports_producer': False,
              'scope': 'Independent complete finite-domain checks, candidate/constraint sequence reconstruction, witness replay and minimization optimality. Authored finite-library repairs, not model generations.',
              'repair_sha256': hashlib.sha256((ROOT / 'results/repair.json').read_bytes()).hexdigest()}
    (ROOT / 'results/repair-validation.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    validate()
