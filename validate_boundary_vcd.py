import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REQUIRED = {'gold.state': 6, 'gate.state': 6, 'gold_y': 1, 'gate_y': 1, 'in_clk': 1, 'trigger': 1}


def decode_vcd(text):
    names, current, frames = {}, {}, []
    timestamp, touched = None, False
    for line in text.splitlines():
        line = line.strip()
        if line.startswith('$var '):
            parts = line.split()
            name = parts[4].lstrip('\\')
            if name in REQUIRED:
                assert int(parts[2]) == REQUIRED[name]
                assert name not in names.values()
                names[parts[3]] = name
        elif line.startswith('#'):
            if timestamp is not None and touched:
                assert set(current) == set(REQUIRED)
                frames.append({'vcd_timestamp': timestamp, **current})
            timestamp, touched = int(line[1:]), False
        elif line and not line.startswith('$'):
            if line[0] == 'b':
                bits, identity = line[1:].split()
            elif line[0] in '01xz':
                bits, identity = line[0], line[1:]
            else:
                continue
            if identity in names:
                assert bits and not (set(bits) - {'0', '1'})
                current[names[identity]] = int(bits, 2)
                touched = True
    if touched:
        assert set(current) == set(REQUIRED)
        frames.append({'vcd_timestamp': timestamp, **current})
    assert set(names.values()) == set(REQUIRED)
    return frames


def main():
    amendment = json.loads((ROOT / 'results/freeze-vcd-amendment.json').read_text())
    for name, expected in amendment['files'].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected
    raw = (ROOT / 'results/boundary.json').read_bytes()
    report = json.loads(raw)
    assert hashlib.sha256(raw).hexdigest() == amendment['unchanged_boundary_sha256']
    statuses, original, traces = [], [], []
    for row in report['rows']:
        receipt_raw = gzip.decompress((ROOT / 'results/boundary-logs' / row['log']).read_bytes())
        assert hashlib.sha256(receipt_raw).hexdigest() == row['log_sha256']
        receipt = json.loads(receipt_raw)
        assert f'sat -seq {row["horizon"]} -verify ' in receipt['script']
        assert '-set-init-zero ' in receipt['script']
        assert receipt['returncode'] == row['returncode']
        original.append(row['status'])
        if receipt['returncode'] == 0 and 'no model found: SUCCESS!' in receipt['stdout']:
            status = 'bounded_pass'
        elif receipt['returncode'] != 0 and 'model found: FAIL!' in receipt['stdout'] and receipt['vcd']:
            assert receipt['witness_parse_error'] and receipt['witness'] is None
            frames = decode_vcd(receipt['vcd'])
            assert len(frames) == row['horizon']
            differences = []
            for index, frame in enumerate(frames, 1):
                assert frame['gold.state'] == frame['gate.state']
                assert int(frame['gold.state'] == 31) == frame['gold_y']
                assert int(frame['gate.state'] == 32) == frame['gate_y']
                differs = int(frame['gold_y'] != frame['gate_y'])
                assert frame['trigger'] == differs
                if differs:
                    differences.append(index)
                if index > 1:
                    delta = (frame['gold.state'] - frames[index - 2]['gold.state']) % 64
                    assert delta in (0, 1)
            assert differences and min(differences) > 50
            status = 'counterexample_vcd_verified'
            traces.append({'horizon': row['horizon'], 'frames': frames, 'differing_steps': differences})
        else:
            status = 'inconclusive'
        statuses.append(status)
    distinguishing = [state for state in range(64) if (state == 31) != (state == 32)]
    assert distinguishing == [31, 32]
    result = {'passed': True, 'original_strict_validation_passed': False,
              'original_statuses_preserved': original, 'supplementary_statuses': statuses,
              'observed_boundary_demonstrated': statuses == ['bounded_pass', 'counterexample_vcd_verified'],
              'amendment': 'VCD-AMENDMENT.md', 'solver_rerun': False,
              'traces': traces, 'independent_counter_states': 64,
              'distinguishing_counter_states': distinguishing,
              'scope': 'Post-run additive VCD validation after an invalid WaveJSON escape. Replays required state/output/trigger values and allowed counter changes; does not independently reproduce clk2fflogic clock-transition internals. Original circuits, runs, statuses and strict checker remain unchanged.',
              'boundary_sha256': hashlib.sha256(raw).hexdigest()}
    (ROOT / 'results/boundary-validation.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({key: value for key, value in result.items() if key != 'traces'}, indent=2))


if __name__ == '__main__':
    main()
