# Chinmay Hegde — verification evidence before repair

## Read scope

VeriThoughts (arXiv2505.20302v3) is fully read through all 16 pages and all 910 extracted physical lines, with all nine numbered figures visually inspected. The author-linked repository is pinned to f44c2af999de62bd27e90e73ce9cbd4f97fbe55c. README.md and all 179 lines of evaluation_verithoughts/evaluation_script.py are read. Training/generation and other modules are excluded and unexecuted.

## What the released evaluator actually checks

Its Yosys pipeline reads a renamed reference and generated design, runs preparation/optimization/memory passes, applies clk2fflogic, constructs an equivalence miter and checks trigger=0 for 50 sequential steps with zero initialization. This is bounded evidence under a specific initial-state assumption. It is not an unbounded sequential-equivalence theorem or a proof that natural-language question Q is correct.

The evaluator retains subprocess return codes and treats every module check returning zero as success. An empty set of discovered module names makes the success count and obligation count both zero. Timeout, missing obligation, syntax/tool failure, bounded pass and actual counterexample need separate evidence states. These are source observations, not measured error rates or a claim about the paper's published benchmark results.

The paper itself treats self-consistency as a proxy for question quality and discusses question/code mismatches. The introduction mentions a 250-question validation set while Table1 and Section4.1 describe291held-out questions. Use the pinned released benchmark's actual inventory for any later dataset analysis; do not silently resolve textual discrepancies by choosing a favorable denominator.

## Feasible extension and application

Before implementing counterexample-guided repair, test whether the verifier evidence is sufficient to permit a repair or acceptance decision. Build an obligation-aware verification report that preserves module coverage, initialization, proof horizon, actual solver outcome and a replayable distinguishing waveform. A repair must satisfy the same explicitly declared obligations after the change; compile success is insufficient. Compare with the native exit-code aggregation, a strong manifest/obligation control and an equally informed evidence control. Do not claim novelty for basic status checks or hide a strong-control tie.

Use actual Yosys executions and independent finite-state or truth-table checks for a fixed, held-out set of small Verilog tasks. Controlled diagnostic cases can test missing modules, delayed divergence beyond the horizon and initial-state assumptions. They must be labelled authored diagnostics, not natural benchmark examples or measured paper-model performance. Prefer licensed released circuits where provenance and semantics are adequate. No model generation, dataset scoring or protocol is implemented yet.

The application can show proof obligations beside signal waveforms, let a reader move the horizon, inspect the first divergence and compare the evidence before/after a bounded repair. This provides a practical verification/repair intake tool rather than presenting a binary pass as an unrestricted correctness claim. Saved execution and hypothetical scenario inputs must be distinct.

## License and resource boundaries

No LICENSE/COPYING path is present in the pinned author repository and GitHub metadata reports no license. Keep its source clone private; do not vendor its Python code publicly. Independent invocation of documented Yosys commands will retain attribution and state whether it is a same-command reproduction rather than an unchanged-function reproduction. The author-linked291-row benchmark has MIT card metadata and is pinned to83179e5d881234f47fd783d03af22510cd9c6c35. All rows carry verified=True metadata; these labels have not been revalidated locally. Individual dataset examples have not yet been read or scored; preserve publisher provenance and any individual notices before redistribution.

Yosys/iverilog were absent from PATH. Pinned PyPI YoWASP-Yosys0.71.0.0.post1285 is installed in a project-local virtual environment; -V exits0 and reportsYosys0.71gitb4c586fd3. It is an ISC-licensed WebAssembly distribution; verify actual tool version and supported formal commands before sealing. No paid service, Docker, GPU, Ollama request or model training is needed for this feasibility stage. The separate upgrade chat retains its model resources.

Status: primary-paper reading complete; selected evaluator inspected. Toolchain, licensing, diagnostics and a prospective experimental seal remain to implement. No research result or hosted website is claimed.

## Tool preflight completed

The authored XOR/equivalent-XOR pair completes the documented miter/SAT pipeline with exit0 and an actual solver success message. A separate authored XOR/AND mismatch returns expected exit1 and writes WaveJSON plus VCD. Its witness has a=1,b=0,reference=1,candidate=0, consistent with independent Boolean arithmetic. Both inputs, scripts and logs remain in separate private preflight directories. These checks establish basic tool and witness-export feasibility; they are not benchmark scores, model repairs or a test of sequential completeness.

Next: select and read a prospective released-example scope, define the formal evidence and repair controls, implement validation/fixtures, then seal before scoring.
