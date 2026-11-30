import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def validate():
    report = json.loads((ROOT / 'results/benchmark.json').read_text())
    manifest = json.loads((ROOT / 'data/benchmark-manifest.json').read_text())
    assert report['manifest_sha256'] == hashlib.sha256((ROOT / 'data/benchmark-manifest.json').read_bytes()).hexdigest()
    assert len(report['cases']) == len(manifest['rows']) == 291
    assert [row['index'] for row in report['cases']] == list(range(291))
    assert report['workers'] == 2 and report['per_module_timeout_seconds'] == 10
    statuses, job_count, accepted = {}, 0, 0
    for case in report['cases']:
        assert case['scope'] == {'horizon': 50, 'initialization': 'zero', 'unbounded_proof': False}
        assert case['released_verified'] is manifest['rows'][case['index']]['released_verified']
        seen = []
        for job in case['jobs']:
            path = ROOT / 'results/benchmark-logs' / job['log']
            assert path.parent.resolve() == (ROOT / 'results/benchmark-logs').resolve()
            payload = gzip.decompress(path.read_bytes())
            assert hashlib.sha256(payload).hexdigest() == job['log_sha256']
            log = json.loads(payload)
            assert hashlib.sha256(log['script'].encode()).hexdigest() == job['script_sha256']
            assert f'miter -equiv -flatten {job["renamed"]} {job["module"]} miter\n' in log['script']
            assert 'sat -seq 50 -verify -prove trigger 0 ' in log['script']
            assert '-set-init-zero -dump_json witness.json -dump_vcd witness.vcd miter\n' in log['script']
            assert log['candidate_sha256'] == manifest['rows'][case['index']]['generated_sha256']
            assert log['returncode'] == job['returncode'] and log['timed_out'] == job['timed_out']
            if log['timed_out']:
                status = 'timeout'
            elif log['returncode'] == 0 and 'SAT proof finished - no model found: SUCCESS!' in log['stdout']:
                status = 'bounded_pass'
            elif log['returncode'] != 0 and 'SAT proof finished - model found: FAIL!' in log['stdout'] and log['witness']:
                status = 'counterexample'
            else:
                status = 'tool_error'
            assert job['status'] == log['status'] == status
            assert job['has_witness'] == (log['witness'] is not None)
            seen.append(status)
            job_count += 1
        if not case['source_guard']:
            status = 'unsupported_source'
            assert case['native_exit_aggregation'] is None and not case['jobs']
        else:
            raw_accept = all(job['returncode'] == 0 and not job['timed_out'] for job in case['jobs'])
            assert case['native_exit_aggregation'] == raw_accept
            accepted += raw_accept
            if not case['modules']:
                status = 'missing_obligations'
            elif len(case['jobs']) != len(case['modules']):
                status = 'incomplete_obligations'
            elif 'counterexample' in seen:
                status = 'counterexample'
            elif any(value in {'timeout', 'tool_error'} for value in seen):
                status = 'inconclusive'
            elif all(value == 'bounded_pass' for value in seen):
                status = 'bounded_pass'
            else:
                status = 'inconclusive'
        assert case['strong_obligation_control'] == case['inspector_status'] == status
        statuses[status] = statuses.get(status, 0) + 1
    result = {'passed': True, 'benchmark_cases': 291, 'solver_jobs': job_count,
              'statuses': statuses, 'native_exit_acceptances': accepted,
              'imports_producer': False,
              'scope': 'Reconstructs every outcome from retained solver logs and verifies scripts, evidence scope and strong-control equality. Does not independently prove general RTL semantics or reproduce paper-model sampling.',
              'benchmark_sha256': hashlib.sha256((ROOT / 'results/benchmark.json').read_bytes()).hexdigest()}
    (ROOT / 'results/benchmark-validation.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    validate()
