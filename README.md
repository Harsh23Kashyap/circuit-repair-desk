# Circuit Repair Desk

[Study website](https://harsh23kashyap.github.io/circuit-repair-desk/)

This repository contains a finite circuit-repair study and a browser workbench for inspecting its evidence. It includes a census of 291 released circuit pairs, an authored finite-library repair experiment, and a separate bounded diagnostic of proof scope.

On the 12 held-out tasks, minimized witnesses took 34 formal checks and solved 11 tasks. Raw witnesses took 30 checks and solved 12. The extra minimization work remains in the results. This study does not reproduce the paper's training or leaderboard evaluation.

The browser replays saved evidence. It does not execute Yosys or synthesize new repairs.

## Reproduce and inspect

Python 3.14 and a recent Node are used in validation. Create a virtual environment and install the pinned toolchain:

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.lock.txt
python3 scripts/fetch_inputs.py
python3 scripts/check_preserved.py
python3 -m unittest discover -s tests -v
python3 validate_benchmark.py
python3 validate_repair.py
python3 validate_boundary_vcd.py
python3 website/build.py
python3 website/check_projection.py
python3 -m http.server 4400 --directory website/dist
```

`python3 scripts/reproduce_repair.py` runs fresh Yosys repair checks into a separate directory and compares scientific records with the first run. The retained reproduction matched all 24 tasks and 96 comparisons. It does not rerun the 291-pair census.

Read the scripts before executing them. Dataset downloads use the exact pinned public revision and checksum. The three original evaluation protocols, their frozen input hashes, raw compressed solver receipts, independent checkers, first outcomes, and fresh repair comparison are in this repository.

## Evidence boundaries

- The census produced 272 bounded passes, 18 inconclusive pairs and one source-guard exclusion. It used a ten-second module limit, unlike the released driver's 150 seconds. These are not model accuracy numbers.
- The 24 repair tasks are authored finite-library problems. Width variants share operation families. Extra oracle cost and the exhaustive control are shown.
- The separate six-bit counter diagnostic passed at 50 steps. Its 96-step run produced a failing solver result but invalid WaveJSON. The original wrapper reported `tool_error`; the original strict checker failed.
- The additive VCD validator checks the already captured 96-frame trace and output disagreement. It does not replace the original result or independently reproduce Yosys clock internals. Read [VCD-AMENDMENT.md](VCD-AMENDMENT.md).

See [FINDINGS.md](FINDINGS.md) for results and limits, the three `PROTOCOL-PART*.md` files for fixed designs, and [QUALITY.md](QUALITY.md) for the interface audit and publication state.

Built by Harsh Kashyap. Source and benchmark credits are in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
