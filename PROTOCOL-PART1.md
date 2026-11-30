# Circuit evidence census — fixed protocol, part 1

Recorded before solver evaluation of the released benchmark. This part is a descriptive census of a fixed release, not an estimate of new model generation accuracy. The following repair experiment is separate and not yet sealed or scored.

## Anchor and scope

VeriThoughts, arXiv2505.20302v3, all 16 pages and nine figures read. The author repository is pinned to f44c2af999de62bd27e90e73ce9cbd4f97fbe55c; README and all 179 lines of its selected evaluator are read. Its Python source has no discovered license and remains private. formal.py is an independently written wrapper reproducing the selected module-renaming behavior and documented Yosys command sequence; it is not an unchanged-function reproduction. The selected native renamer was executed in isolation only for a source-transformation fixture, matching four authored inputs and all 291 reference strings. No upstream driver, interactive shell, training or provider code executes.

Use every one of the 291 rows from wilyub/VeriThoughtsBenchmark at revision83179e5d881234f47fd783d03af22510cd9c6c35. The input SHA-256 is7090ba304cb5bc07c797ffc94b01ae6006324baa1ea472d472ce0338d81584ca; per-row reference/generated hashes and released labels are fixed in data/benchmark-manifest.json. All released labels are True. These are released code pairs, not 291 freshly sampled model responses. No pass@k estimate or reproduction of the paper's model leaderboard is claimed. No cases are selected or removed based on solver outcomes.

## Actual tool and commands

Pin yowasp-yosys0.71.0.0.post1285 and the project requirements lock. The actual CLI reports Yosys0.71,b4c586fd3. The author README links older0.41installation documentation; do not infer the original paper's exact executed binary. Our tool version is a declared difference.

For every source-eligible pair, apply the released-style module-name extraction and two-stage renaming to the reference. For every discovered reference module, execute a new isolated Yosys process. Read reference and candidate; run prep/proc/opt/memory, clk2fflogic, a flattened equivalence miter and sat with seq50, verify, prove trigger0, show-all/inputs/outputs and set-init-zero. Add WaveJSON/VCD export for evidence; do not change the proof predicate or initialization. Each invocation has its own directory. No bash profile, external environment script or shell interpolation is used.

Fix two workers and a 10-second wall-clock limit per module. The released evaluator uses150seconds; our shorter limit and WebAssembly runtime mean timeout outcomes are infrastructure-limited and not directly comparable with its published accuracy. Keep timeouts inconclusive. Warm package/version preflight is complete; timings include the wrapper process, tool startup, synthesis and SAT. They are descriptive of this machine and workload, not a broad performance claim.

A pre-execution source guard rejects preprocessor directives other than timescale and system tasks outside a small arithmetic/type-query allowlist. This avoids filesystem/process access from untrusted code. Guard-rejected rows remain in the census as unsupported_source, with native aggregation null, not failed model predictions. Preserve all row identities and reasons. The wrapper's source support is therefore narrower than an unrestricted original run.

## Comparisons and evidence states

1. Native exit aggregation: accept only when every collected return code is zero, preserving its vacuous empty-list acceptance. For timed-out jobs use a nonzero sentinel. This is the aggregation rule applied to our executions; do not present it as a rerun under the original environment.
2. Strong obligation/status control: require a nonempty complete expected-module set; distinguish actual counterexample, timeout/tool error, missing/incomplete obligations and bounded pass. It has all the inspector's information.
3. Inspector report: use exactly the same decision rules as that strong control, with explicit horizon/initialization, captured logs and replayable counterexamples. A tie is expected and will be reported. This is an engineering evidence/application extension, not a novel acceptance algorithm.

A counterexample requires a solver FAIL marker and parsed witness, not just nonzero exit. A bounded pass requires zero exit plus the actual solver SUCCESS marker. Unknown errors remain inconclusive. If one module has a real counterexample while another errors, retain the counterexample; an error does not erase a witnessed distinction. Do not label a seq50 zero-initialized pass as unbounded sequential equivalence or as a proof that a natural-language question is correct.

## Retention and independent validation

Save each exact script, stdout/stderr, witness JSON/VCD, timing and code hashes in compressed per-module receipts, including timeouts and tool errors. Save the progress JSONL as records finish and never overwrite the first census. Preserve original result and all receipts if the run stops. Do not restart merely because an observation window expires.

The separate validator imports neither benchmark.py nor formal.py. It checks all 291 case identities, manifest identity and generated-code hashes; decompresses every receipt; verifies hashes, commands, horizon/initialization; reconstructs solver states and native aggregation; checks exact strong-control equality; and computes counts. It does not independently prove general Verilog semantics or establish an unrestricted theorem. Independently specified small tasks and counterexample replay belong to the separate repair/diagnostic study.

This census reports exact cohort counts with no sampling interval and no hidden held-out split. It does not score questions, generate code, retrain models, measure data contamination or attribute differences to a single cause. Released metadata and current measured outcomes stay separate. Static parsing, tool version, allowed sources, time limit and proof scope remain visible.

## Completion boundary

Part 1 alone is not the complete professor package. A separate prospective diagnostic/repair protocol, implementation and actual results must establish the application extension. Then build the waveform/obligation/repair inspector from retained outputs, independently compare every browser record, complete native UI/recovery/accessibility/performance checks, publish reviewed GitHub/Pages artifacts with exact-byte proof, and prepare a private evidence-based email. No contact, application, SOP or recruiting claim is established by this experiment.
