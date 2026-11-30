import concurrent.futures
import datetime
import gzip
import hashlib
import json
import platform
import time
from pathlib import Path

from formal import allowed_source, evidence_status, invoke, native_accept, rename_reference, script_for

ROOT = Path(__file__).resolve().parent


def run_case(index, row, tool):
    reference, mapping = rename_reference(row['ground_truth'])
    allowed = allowed_source(row['ground_truth']) and allowed_source(row['generated_verilog'])
    jobs = []
    if allowed:
        for module, renamed in mapping.items():
            record = invoke(tool, script_for(renamed, module), reference, row['generated_verilog'])
            log = json.dumps(record, sort_keys=True).encode()
            name = f'{index:03d}-{len(jobs):02d}.json.gz'
            target = ROOT / 'results/benchmark-logs' / name
            with target.open('xb') as stream:
                stream.write(gzip.compress(log, mtime=0))
            jobs.append({key: record[key] for key in ['returncode', 'timed_out', 'status', 'seconds', 'reference_sha256', 'candidate_sha256']} | {
                'module': module, 'renamed': renamed, 'log': name, 'log_sha256': hashlib.sha256(log).hexdigest(),
                'script_sha256': hashlib.sha256(record['script'].encode()).hexdigest(),
                'has_witness': record['witness'] is not None})
    status = evidence_status(jobs, list(mapping), allowed)
    return {'index': index, 'released_verified': row['verified'], 'modules': list(mapping),
            'source_guard': allowed, 'jobs': jobs,
            'native_exit_aggregation': native_accept([j['returncode'] if not j['timed_out'] else -1 for j in jobs]) if allowed else None,
            'strong_obligation_control': status, 'inspector_status': status,
            'scope': {'horizon': 50, 'initialization': 'zero', 'unbounded_proof': False}}


def main():
    frozen = json.loads((ROOT / 'results/freeze-part1.json').read_text())
    for name, expected in frozen['files'].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected, name
    manifest = json.loads((ROOT / 'data/benchmark-manifest.json').read_text())
    raw = (ROOT / 'sources/benchmark-hf_benchmark.jsonl').read_bytes()
    assert hashlib.sha256(raw).hexdigest() == manifest['sha256']
    rows = [json.loads(line) for line in raw.decode().splitlines()]
    assert len(rows) == 291
    output = ROOT / 'results/benchmark-progress.jsonl'
    if output.exists() or (ROOT / 'results/benchmark.json').exists():
        raise RuntimeError('First run already exists; do not overwrite or resume implicitly')
    (ROOT / 'results/benchmark-logs').mkdir(exist_ok=False)
    tool = ROOT / '.venv/bin/yowasp-yosys'
    start = time.perf_counter()
    results = []
    with output.open('x') as stream, concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futures = {pool.submit(run_case, i, row, tool): i for i, row in enumerate(rows)}
        for future in concurrent.futures.as_completed(futures):
            record = future.result()
            results.append(record)
            stream.write(json.dumps(record) + '\n')
            stream.flush()
            if len(results) % 25 == 0:
                print(f'Completed {len(results)}/291 released pairs', flush=True)
    report = {'schema': 'circuit-evidence/benchmark-part1-v1',
              'recorded': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'seconds': time.perf_counter() - start, 'platform': platform.platform(),
              'python': platform.python_version(), 'workers': 2, 'per_module_timeout_seconds': 10,
              'tool_version': (ROOT / 'analysis/yosys-version.txt').read_text().strip(),
              'manifest_sha256': hashlib.sha256((ROOT / 'data/benchmark-manifest.json').read_bytes()).hexdigest(),
              'cases': sorted(results, key=lambda row: row['index'])}
    (ROOT / 'results/benchmark.json').write_text(json.dumps(report, indent=2) + '\n')
    print('Saved all291released pairs; no paper-model accuracy claim', flush=True)


if __name__ == '__main__':
    main()
