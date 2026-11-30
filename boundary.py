import gzip
import hashlib
import json
from pathlib import Path

from formal import invoke, script_for

ROOT = Path(__file__).resolve().parent


def counter(module, threshold):
    return (f'module {module}(input clk,output y);\nreg [5:0] state;\n'
            "always @(posedge clk) state <= state + 1'b1;\n"
            f"assign y = state == 6'd{threshold};\nendmodule\n")


def main():
    freeze = json.loads((ROOT / 'results/freeze-part3.json').read_text())
    for name, expected in freeze['files'].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected
    output = ROOT / 'results/boundary.json'
    if output.exists():
        raise RuntimeError('First boundary result already exists')
    path = ROOT / 'results/boundary-logs'
    path.mkdir(exist_ok=False)
    rows = []
    for horizon in (50, 96):
        receipt = invoke(ROOT / '.venv/bin/yowasp-yosys', script_for('reference', 'candidate', horizon),
                         counter('reference', 31), counter('candidate', 32))
        raw = json.dumps(receipt, sort_keys=True).encode()
        name = f'{horizon}.json.gz'
        (path / name).write_bytes(gzip.compress(raw, mtime=0))
        rows.append({'horizon': horizon, 'status': receipt['status'], 'returncode': receipt['returncode'],
                     'log': name, 'log_sha256': hashlib.sha256(raw).hexdigest(),
                     'seconds': receipt['seconds']})
    output.write_text(json.dumps({'authored_diagnostic': True, 'benchmark_example': False,
                                 'width': 6, 'thresholds': [31, 32], 'initialization': 'zero', 'rows': rows}, indent=2) + '\n')


if __name__ == '__main__':
    main()
