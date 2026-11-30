import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def values(signal):
    result, previous = [], None
    data = iter(signal.get('data', []))
    for char in signal['wave']:
        if char == '=':
            previous = int(next(data), 2)
        elif char in '01':
            previous = int(char)
        elif char != '.':
            raise ValueError(f'Unexpected waveform code {char}')
        result.append(previous)
    return result


def main():
    raw = (ROOT / 'results/boundary.json').read_bytes()
    report = json.loads(raw)
    assert report['authored_diagnostic'] is True and report['benchmark_example'] is False
    assert [row['horizon'] for row in report['rows']] == [50, 96]
    statuses, traces = [], []
    for row in report['rows']:
        receipt_raw = gzip.decompress((ROOT / 'results/boundary-logs' / row['log']).read_bytes())
        assert hashlib.sha256(receipt_raw).hexdigest() == row['log_sha256']
        receipt = json.loads(receipt_raw)
        assert f'sat -seq {row["horizon"]} -verify ' in receipt['script']
        assert '-set-init-zero ' in receipt['script']
        assert 'state == 6\'d31' not in receipt['script']
        if receipt['returncode'] == 0 and 'no model found: SUCCESS!' in receipt['stdout']:
            status = 'bounded_pass'
        elif receipt['returncode'] != 0 and 'model found: FAIL!' in receipt['stdout'] and receipt['witness']:
            status = 'counterexample'
            decoded = {signal['name']: values(signal) for signal in receipt['witness']['signal']}
            assert 'gold.state' in decoded and 'gate.state' in decoded
            assert decoded['gold.state'] == decoded['gate.state']
            gold, gate = decoded['gold.state'], decoded['gate.state']
            for state, expected in zip(gold, decoded['gold_y'], strict=True):
                assert int(state == 31) == expected
            for state, actual in zip(gate, decoded['gate_y'], strict=True):
                assert int(state == 32) == actual
            differences = [i + 1 for i, pair in enumerate(zip(decoded['gold_y'], decoded['gate_y'], strict=True)) if pair[0] != pair[1]]
            assert differences
            traces.append({'horizon': row['horizon'], 'signals': decoded, 'differing_steps': differences})
        else:
            status = 'inconclusive'
        assert row['status'] == status
        statuses.append(status)
    # Enumerate the coupled physical-counter state independently of Yosys internals.
    reachable = [(count, int(count == 31), int(count == 32)) for count in range(64)]
    assert [row[0] for row in reachable if row[1] != row[2]] == [31, 32]
    assert all(count < 31 or (count == 31 and expected != actual) for count, expected, actual in reachable[:32])
    result = {'passed': True, 'statuses': statuses, 'observed_boundary_demonstrated': statuses == ['bounded_pass', 'counterexample'],
              'independent_counter_states': 64, 'distinguishing_counter_states': [31, 32],
              'traces': traces,
              'scope': 'Actual solver evidence and per-step counter/output replay plus complete abstract counter-state enumeration. Does not independently reproduce clk2fflogic internal transition semantics or establish a benchmark failure rate.',
              'boundary_sha256': hashlib.sha256(raw).hexdigest()}
    (ROOT / 'results/boundary-validation.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({key: value for key, value in result.items() if key != 'traces'}, indent=2))


if __name__ == '__main__':
    main()
