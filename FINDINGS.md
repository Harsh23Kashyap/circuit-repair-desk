# Circuit Repair Desk — measured findings

This project extends a selected VeriThoughts verification pipeline with explicit evidence reporting, a controlled counterexample-guided repair comparison and a proof-boundary application. It does not reproduce the paper's model training or model leaderboard.

## Released-pair census

All 291 released pairs at the pinned input revision were processed. The run executed365 module-level Yosys jobs:344 bounded passes and21 ten-second timeouts. At pair level there are272 complete bounded passes,18 inconclusive pairs and1 source-guard exclusion. Released verified=True labels remain metadata, not our result. No actual counterexample-classified job appeared in this census.

The native exit aggregation accepts272 pairs. The engineering inspector ties the strong obligation/status control for every pair. Its contribution is a readable evidence record, not a measured acceptance-algorithm improvement. The current Yosys 0.71 WebAssembly binary, narrow source guard and 10-second limit differ from the original evaluator environment and 150-second timeout. Inconclusive pairs are not failed model predictions or proof that original labels are wrong. Successful checks carry their 50-step/zero-initialization boundary.

Every exact script, stdout/stderr, return code, witness export, timing and hash is preserved in 365 compressed receipts. The independently written checker reconstructs all outcomes, identities and commands without importing the producer. It does not independently prove unrestricted RTL semantics. See PROTOCOL-PART1.md, results/benchmark-validation.json and FINDINGS-PART1.md.

## Counterexample-guided finite-library repair

The separate prospective experiment contains 24 authored combinational tasks from 8 operation families and 3 widths, four methods and 96 retained comparisons. Each task starts with a constructed fault and has the same eight-expression candidate library; the correct expression is present after the first candidate. This is enumerative finite-library repair, not LLM output or a natural developer-error benchmark. All methods have a four-formal-attempt cap and the same available oracle, while choosing different amounts of oracle work.

The primary criterion required at least 10% fewer formal attempts than raw counterexamples without losing solved held-out tasks. It was not met:

| Held-out method | Solved of 12 | Actual formal attempts | Additional oracle queries |
|---|---:|---:|---:|
| Fixed order |6|41|0|
| Raw counterexample |12|30|0|
| Minimum-one-bit counterexample |11|34|97|
| Complete finite-domain control |12|12|2817|

Minimization used 13.33% more formal attempts than raw witnesses and lost one solved task. The complete finite-domain control is stronger on these small domains. Additional oracle-query counts cover filtering and minimization work; shared witness replay and final validation are separate checks included in elapsed time. Timings are descriptive shared-machine observations, with fixed method order and wrapper startup included, not isolated causal speedups.

An independently implemented validator reconstructs every candidate order, pruning constraint, witness, exact query count and minimum-one-bit choice, checks every accepted repair over the entire finite input domain and derives the primary criterion. The first experiment executed 233 actual solver calls. A separate fresh execution reproduces all 24 tasks and 96 scientific comparison records exactly, excluding timing and raw-log identities. The first result is preserved. This does not claim a fresh run of the 291-pair census.

Illustrative retained case: three-bit OR fails under minimized-witness search within the four-attempt cap, while raw witnesses find the correct repair in three attempts. This illustration was selected after the run and is not a new held-out result. In two-bit OR, a raw input with two set bits becomes an input with one set bit while formal attempts increase from 3 to 4. Smaller is not necessarily more selective against this candidate library; the application exposes the actual candidate outputs for each input rather than asserting a general explanation.

## Delayed-divergence diagnostic and preserved checker failure

A separately fixed authored six-bit counter pair compares identical state updates with output thresholds 31 and 32. The 50-step run has a bounded pass. The 96-step run reports a solver FAIL and exports a distinguishing waveform. However, its WaveJSON contains an invalid escape in an internal signal name. The strict wrapper preserves a parse error and classifies the original 96-step result as tool_error; the original strict checker fails. Neither result nor checker was changed.

A post-run additive validator reads the already captured VCD. It verifies all 96 frames' equal counter values, output predicates, trigger agreement and hold/increment changes, plus all 64 coupled abstract counter states. The saved witness differs at BMC step 96, with counter 31, reference output 1 and candidate 0. This is the first distinction in that saved trace, not a proven earliest possible distinction or a physical clock-cycle number. The supplemental status is counterexample_vcd_verified, with original_strict_validation_passed=false. There is no solver rerun or favorable replacement data. The parser does not independently reimplement clk2fflogic internal clock-transition semantics.

This authored example demonstrates why a bounded check needs its assumptions displayed. It does not establish a failure rate in the released benchmark or invalidate bounded checking in general. VCD-AMENDMENT.md, the original strict checker/seal, raw malformed export and all original receipts remain available.

## Application and remaining work

The measured browser projection includes all 291 census rows / 365 jobs,24 repair tasks / 96 comparisons, each witness's candidate-output comparison and the original/amended diagnostic evidence. An independent comparison checks every copied field and recomputes the derived candidate outputs. This is an input projection, not a claim that the interactive frontend is already implemented or tested.

Circuit Repair Desk will let a reader explore proof scope, replay saved signal values, compare repair attempts and inspect which candidates a witness rules out. A replay does not execute a new solver, generate a model response or certify arbitrary uploaded code. UI/native audit, publication, hosted performance and the private outreach draft remain completion gates.

The entire 16-page paper, nine figures and selected 179-line evaluator were read. Unrelated training/generation code is excluded. The source clone and paper remain private; an independently written wrapper, pinned input manifest, own task definitions and retained outputs are the reproducible research artifacts. Codex assisted implementation and documentation.
