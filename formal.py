import hashlib
import json
import re
import subprocess
import tempfile
import time
from pathlib import Path


MODULE = re.compile(r'\bmodule\s+(\w+)\s*(?:#\s*\(.*?\))?\s*\(', re.DOTALL)
SUCCESS = 'SAT proof finished - no model found: SUCCESS!'
FAILURE = 'SAT proof finished - model found: FAIL!'
TIMEOUT_SECONDS = 10


def sha(value):
    return hashlib.sha256(value).hexdigest()


def strip_comments(code):
    return re.sub(r'//[^\n]*|/\*.*?\*/', '', code, flags=re.DOTALL)


def allowed_source(code):
    clean = strip_comments(code)
    if re.search(r'`(?!timescale\b)\w+', clean):
        return False
    calls = re.findall(r'\$(\w+)', clean)
    return all(call in {'clog2', 'signed', 'unsigned', 'bits', 'size', 'ceil', 'floor'} for call in calls)


def rename_reference(code):
    names = MODULE.findall(code)
    mapping = {name: name + '1' for name in names}
    code = MODULE.sub(lambda match: match.group(0).replace(match.group(1), mapping[match.group(1)], 1), code)
    # Match the released renaming behavior, including identifiers in comments.
    for before, after in mapping.items():
        code = re.sub(rf'\b{re.escape(before)}\b', after, code)
    return code, mapping


def script_for(reference_name, candidate_name, horizon=50):
    if not all(re.fullmatch(r'\w+', name) for name in (reference_name, candidate_name)):
        raise ValueError('Invalid module identifier')
    return (
        'read_verilog reference.v\nread_verilog candidate.v\n'
        'prep; proc; opt; memory;\nclk2fflogic;\n'
        f'miter -equiv -flatten {reference_name} {candidate_name} miter\n'
        f'sat -seq {horizon} -verify -prove trigger 0 -show-all -show-inputs '
        '-show-outputs -set-init-zero -dump_json witness.json -dump_vcd witness.vcd miter\n'
    )


def invoke(tool, script, reference, candidate, timeout=TIMEOUT_SECONDS):
    start = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix='circuit-evidence-') as directory:
        root = Path(directory)
        (root / 'reference.v').write_text(reference)
        (root / 'candidate.v').write_text(candidate)
        (root / 'check.ys').write_text(script)
        timed_out = False
        try:
            run = subprocess.run([str(tool), '-s', 'check.ys'], cwd=root, text=True,
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
            out, err, code = run.stdout, run.stderr, run.returncode
        except subprocess.TimeoutExpired as error:
            timed_out = True
            out = error.stdout or b''
            err = error.stderr or b''
            out = out.decode(errors='replace') if isinstance(out, bytes) else out
            err = err.decode(errors='replace') if isinstance(err, bytes) else err
            code = None
        witness_raw = (root / 'witness.json').read_text() if (root / 'witness.json').exists() else None
        witness_error = None
        try:
            witness = json.loads(witness_raw) if witness_raw is not None else None
        except json.JSONDecodeError as error:
            witness, witness_error = None, str(error)
        vcd = (root / 'witness.vcd').read_text() if (root / 'witness.vcd').exists() else None
    if timed_out:
        status = 'timeout'
    elif code == 0 and SUCCESS in out:
        status = 'bounded_pass'
    elif code != 0 and FAILURE in out and witness:
        status = 'counterexample'
    else:
        status = 'tool_error'
    return {'returncode': code, 'timed_out': timed_out, 'status': status,
            'seconds': time.perf_counter() - start, 'stdout': out, 'stderr': err,
            'witness': witness, 'witness_raw': witness_raw, 'witness_parse_error': witness_error,
            'vcd': vcd, 'script': script,
            'reference_sha256': sha(reference.encode()), 'candidate_sha256': sha(candidate.encode())}


def native_accept(codes):
    return sum(code == 0 for code in codes) == len(codes)


def evidence_status(jobs, expected_modules, guard_passed):
    if not guard_passed:
        return 'unsupported_source'
    if not expected_modules:
        return 'missing_obligations'
    if len(jobs) != len(expected_modules):
        return 'incomplete_obligations'
    if any(job['status'] == 'counterexample' for job in jobs):
        return 'counterexample'
    if any(job['status'] in {'timeout', 'tool_error'} for job in jobs):
        return 'inconclusive'
    if all(job['status'] == 'bounded_pass' for job in jobs):
        return 'bounded_pass'
    return 'inconclusive'
