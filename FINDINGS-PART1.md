# Released-pair census — actual results

The fixed291-row VeriThoughtsBenchmark release was processed under the sealed part1 protocol. This is a current-tool evidence census of released pairs, not new model generations, a pass@k estimate or reproduction of the paper's leaderboard.

## Executed outcomes

The run finished in515.410seconds with two workers. It executed365module-level Yosys jobs. Of those jobs,344have a bounded solver pass and21hit the fixed ten-second timeout. Across the291code pairs,272have complete bounded passes,18are inconclusive and one is unsupported by the source guard. There were no counterexample-classified jobs in this run. The released verified=True metadata remains separate from these measured outcomes.

The native exit-code aggregation accepts272pairs in this environment. The strong obligation/status control and inspector return exactly the same detailed evidence states for every pair. The inspector has no measured acceptance-algorithm advantage over that control. It adds explicit proof scope, complete receipts and an inspection application.

Every supported successful check uses seq50 and zero initialization. These observations are not unrestricted sequential equivalence claims, proof that a natural-language question is correct, or evidence that the original published benchmark labels are wrong. Our Yosys0.71WebAssembly runtime, narrower source guard and ten-second limit differ from the released driver's setup and150-second timeout. All18inconclusive pairs include timed-out jobs; they are not labelled model errors.

## Evidence and validation

Input commit b38b580sealed the protocol, wrapper, manifest, requirements, fixtures and independent validator before evaluation. The reference renaming behavior matched the selected native function on four authored fixtures and all291reference strings without solver scoring. The upstream driver's source remains private because no repository license was found; the wrapper is independently written.

All365exact solver receipts are retained as compressed JSON, with scripts, return codes, stdout/stderr, initialization/horizon, code hashes and timing. Progress completion order is preserved separately. The independent validator imports no producer or wrapper and reconstructed every case/status/native aggregation from those receipts, checked identity and command hashes, and confirmed the strong-control tie. Its scope is evidence reconstruction, not a separate unrestricted Verilog proof engine.

First census digest:b2931bf16c81b83407816182056c323b62129c47ed8fd3c9eea93388f2efd1a2. The original run and timeout receipts are unchanged. No favorable subset replaces the complete census.

## Extension still being evaluated

The separate finite-library repair study is sealed at63698e2and running; the independently fixed delayed-divergence diagnostic is sealed atabe1faband not yet executed. Their outcomes are not asserted here. A complete website, publication and outreach package remain to deliver after actual results and validation.
