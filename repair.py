import datetime
import gzip
import hashlib
import itertools
import json
import time
from pathlib import Path

from formal import invoke, script_for

ROOT = Path(__file__).resolve().parent
OPERATIONS = ('add', 'sub', 'xor', 'and', 'or', 'equal', 'less', 'mux')
METHODS = ('fixed_order', 'raw_counterexample', 'min_counterexample', 'full_truth_control')
ATTEMPT_LIMIT = 4
EXPRESSIONS = {'add': 'a + b', 'sub': 'a - b', 'xor': 'a ^ b', 'and': 'a & b',
               'or': 'a | b', 'equal': 'a == b', 'less': 'a < b', 'mux': 's ? a : b'}


def evaluate(operation, width, inputs):
    a, b, s = inputs
    mask = (1 << width) - 1
    functions = {'add': lambda: a + b, 'sub': lambda: a - b, 'xor': lambda: a ^ b,
                 'and': lambda: a & b, 'or': lambda: a | b,
                 'equal': lambda: int(a == b), 'less': lambda: int(a < b),
                 'mux': lambda: a if s else b}
    return functions[operation]() & mask


def verilog(operation, width, module):
    return (f'module {module}(input [{width-1}:0] a,b,input s,output [{width-1}:0] y);\n'
            f'assign y = {EXPRESSIONS[operation]};\nendmodule\n')


def task_set():
    tasks = []
    for index, operation in enumerate(OPERATIONS):
        for width in (2, 3, 4):
            identity = f'{operation}-{width}'
            seed = int.from_bytes(hashlib.sha256(identity.encode()).digest()[:4], 'big')
            wrong = [name for name in OPERATIONS if name != operation]
            offset = seed % len(wrong)
            wrong = wrong[offset:] + wrong[:offset]
            order = wrong.copy()
            order.insert(1 + (seed // 7) % 7, operation)
            tasks.append({'id': identity, 'operation': operation, 'width': width, 'order': order,
                          'split': 'development' if index < 4 else 'held_out',
                          'constructed_initial_fault': order[0]})
    return tasks


def inputs_for(width):
    return itertools.product(range(1 << width), range(1 << width), (0, 1))


def decode_signal(witness, name, default=None):
    signal = next((entry for entry in witness['signal'] if entry['name'] == name), None)
    if signal is None:
        if default is not None:
            return default
        raise ValueError(f'Missing witness signal {name}')
    if signal['wave'][0] == '=':
        bits = signal['data'][0]
    else:
        bits = signal['wave'][0]
    if not bits or set(bits) - {'0', '1'}:
        raise ValueError(f'Undefined witness bits for {name}')
    return int(bits, 2)


def minimal_distinction(task, candidate):
    width, operation = task['width'], task['operation']
    domain = sorted(inputs_for(width), key=lambda values: (sum(v.bit_count() for v in values), values))
    queries = 0
    for values in domain:
        queries += 1
        if evaluate(operation, width, values) != evaluate(candidate, width, values):
            return values, queries
    raise ValueError('No distinction in complete finite domain')


def repair(task, method, tool):
    start = time.perf_counter()
    constraints, attempts, pruned = [], [], []
    oracle_queries, candidate_evaluations = 0, 0
    chosen = None
    for candidate in task['order']:
        width, operation = task['width'], task['operation']
        if method == 'full_truth_control':
            valid = True
            for values in inputs_for(width):
                oracle_queries += 1
                candidate_evaluations += 1
                if evaluate(operation, width, values) != evaluate(candidate, width, values):
                    valid = False
                    break
            if not valid:
                pruned.append(candidate)
                continue
        elif method in ('raw_counterexample', 'min_counterexample'):
            valid = True
            for constraint in constraints:
                candidate_evaluations += 1
                if evaluate(candidate, width, constraint['inputs']) != constraint['expected']:
                    valid = False
                    break
            if not valid:
                pruned.append(candidate)
                continue
        if len(attempts) == ATTEMPT_LIMIT:
            break
        result = invoke(tool, script_for('reference', 'candidate', 1),
                        verilog(operation, width, 'reference'), verilog(candidate, width, 'candidate'))
        log_raw = json.dumps(result, sort_keys=True).encode()
        log_name = f'{task["id"]}-{method}-{len(attempts)}.json.gz'
        with (ROOT / 'results/repair-logs' / log_name).open('xb') as stream:
            stream.write(gzip.compress(log_raw, mtime=0))
        attempt = {'candidate': candidate, 'status': result['status'], 'returncode': result['returncode'],
                   'log': log_name, 'log_sha256': hashlib.sha256(log_raw).hexdigest()}
        attempts.append(attempt)
        if result['status'] == 'bounded_pass':
            chosen = candidate
            break
        if result['status'] != 'counterexample':
            # An unsupported or timed-out invocation does not justify another guess.
            break
        witness = result['witness']
        values = (decode_signal(witness, 'in_a'), decode_signal(witness, 'in_b'), decode_signal(witness, 'in_s', 0))
        expected = decode_signal(witness, 'gold_y')
        actual = decode_signal(witness, 'gate_y')
        if expected != evaluate(operation, width, values) or actual != evaluate(candidate, width, values) or expected == actual:
            raise ValueError('SAT witness disagrees with independent task arithmetic')
        attempt['raw_counterexample'] = {'inputs': values, 'expected': expected, 'actual': actual}
        if method == 'min_counterexample':
            values, queries = minimal_distinction(task, candidate)
            oracle_queries += queries
            candidate_evaluations += queries
            expected = evaluate(operation, width, values)
            attempt['minimized_counterexample'] = {'inputs': values, 'expected': expected,
                                                   'ones': sum(v.bit_count() for v in values),
                                                   'oracle_queries': queries}
        if method in ('raw_counterexample', 'min_counterexample'):
            constraints.append({'inputs': values, 'expected': expected})
    domain_errors = []
    if chosen:
        for values in inputs_for(task['width']):
            if evaluate(task['operation'], task['width'], values) != evaluate(chosen, task['width'], values):
                domain_errors.append(values)
    return {'task': task['id'], 'split': task['split'], 'method': method, 'selected': chosen,
            'solved': chosen is not None and not domain_errors, 'attempts': attempts,
            'constraints': constraints, 'pruned': pruned, 'oracle_queries': oracle_queries,
            'candidate_evaluations': candidate_evaluations, 'exhaustive_selected_errors': domain_errors,
            'seconds': time.perf_counter() - start}


def main():
    freeze = json.loads((ROOT / 'results/freeze-part2.json').read_text())
    for name, expected in freeze['files'].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected, name
    if (ROOT / 'results/repair.json').exists() or (ROOT / 'results/repair-progress.jsonl').exists():
        raise RuntimeError('First repair run already exists')
    (ROOT / 'results/repair-logs').mkdir(exist_ok=False)
    tasks, rows = task_set(), []
    tool = ROOT / '.venv/bin/yowasp-yosys'
    start = time.perf_counter()
    with (ROOT / 'results/repair-progress.jsonl').open('x') as stream:
        for task in tasks:
            for method in METHODS:
                result = repair(task, method, tool)
                rows.append(result)
                stream.write(json.dumps(result) + '\n')
                stream.flush()
            print(f'Completed {task["id"]}', flush=True)
    result = {'schema': 'circuit-evidence/repair-part2-v1',
              'recorded': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'tasks': tasks, 'rows': rows, 'seconds': time.perf_counter() - start}
    (ROOT / 'results/repair.json').write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
