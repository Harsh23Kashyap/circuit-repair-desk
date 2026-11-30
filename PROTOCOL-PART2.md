# Counterexample-guided finite-library repair — fixed protocol, part 2

Written after the part-1 census was sealed and started, before this repair experiment is scored. It uses separately authored circuits and task definitions, not a post-hoc selection of released benchmark failures. The part-1 source files and seal remain unchanged.

## Question and fixed tasks

Does minimizing a distinguishing input reduce expensive formal-repair attempts compared with using the solver's raw counterexample, without reducing solved tasks? Minimization here means minimum total one-bits followed by lexicographic input order. It is not a shorter waveform string or a claim of a new synthesis algorithm.

Use eight unsigned combinational operations: modular add/subtract, xor/and/or, equality, less-than and a one-bit-selector mux. Widths are2,3,4, producing24distinct authored tasks. Each has two width-sized inputs and one selector, so the complete finite input space has at most512assignments. The first four operations are development; the last four are held-out, giving12tasks per split. Width variants share operation families and are not independent natural samples. Report exact counts, not sampling confidence intervals.

Every task has the same eight-operation repair library. The candidate order is derived from a fixed SHA-256 of operation/width; the correct operation is deliberately placed after the first candidate. Thus every starting program has a constructed fault. This is finite-library enumerative repair, not LLM generation, real developer mistakes, or a reproduction of the paper's model repair performance. All code and task arithmetic are authored independently; the released291-pair census remains a separate study.

## Four methods and costs

All methods have the same candidate order, reference task, input domain and access to its arithmetic oracle. All have a four-attempt limit for actual Yosys formal checks. They differ in how much oracle work they choose to do; retain that cost explicitly.

- Fixed order: formally check candidates in order; do not use prior counterexamples for pruning.
- Raw counterexample: check each not-yet-pruned candidate and use the actual SAT witness as a constraint on later candidates.
- Minimized counterexample: after a failed candidate, search the full finite domain in ascending one-bit count then lexicographic order to find the smallest distinguishing assignment; use that assignment as the later pruning constraint. Count every searched oracle assignment and candidate evaluation. This is extra oracle work, not a free solver feature.
- Full-truth control: compare candidates with the complete reference truth table, stopping a candidate comparison at its first mismatch; formally check the first fully agreeing candidate. It is a strong, equally informed small-domain control. Count all of its oracle queries and candidate evaluations. Do not compare only formal-call counts while hiding its additional computation.

No syntax-only acceptance is used as the main comparator: every candidate is syntactically valid by construction, and compiling alone would not establish a repair. Report weak baselines only if actually executed and clearly separated; none is required for the primary comparison.

## Actual formal checks and witnesses

Use the pinned local YoWASP-Yosys binary and the unchanged formal.py wrapper from part1. Execute a one-step equivalence miter for each combinational reference/candidate pair. One step covers its combinational input relation; this is not an unbounded sequential claim. Capture exact scripts, return codes, stdout/stderr and WaveJSON/VCD in compressed receipts. Every candidate accepted by a solver pass must also agree with independently specified arithmetic on every finite-domain input. The actual SAT witness is replayed against both candidate and reference arithmetic, including decoded bus widths. Unknown bits, invalid witnesses or inconsistent arithmetic are failures, not silently repaired observations.

On a tool error or timeout, stop that method/task and keep it unsolved. Do not turn a nonzero exit into a counterexample. Candidate pruning uses only accumulated input/output constraints. A failed candidate remains in the log even when the next candidate succeeds.

## Prospective target and reporting

Primary criterion on the12held-out tasks: minimized counterexamples must retain at least the raw method's solved count and reduce total actual formal attempts by at least10percent. If it misses either condition, report the primary as unsuccessful. The fixed-order and exhaustive controls stay visible regardless of outcome. Secondary measures: solved tasks, actual formal attempts, oracle queries, candidate arithmetic evaluations, pruned candidates and elapsed time. Development outcomes do not replace the held-out criterion.

Run methods in the declared order, one task at a time, after the part1 job finishes. The local tool package is already warm. Method order is not randomized; timings include wrapper/process startup, SAT, pruning and validation, so no causal speedup or isolated performance claim is made. No parallel model or GPU work is requested by this lane. Shared-machine activity may affect timing.

## Independent validation and preservation

validate_repair.py imports neither repair.py nor formal.py. It reconstructs the finite input domain and arithmetic separately, replays each retained SAT witness, checks every accepted candidate over the whole domain, independently finds minimum witnesses, reconstructs candidate order/pruning/constraint sequences and exact query counts, checks each compressed log hash and fixed formal predicate, and computes the held-out criterion. Fixtures check modular/unsigned/mux semantics, actual bus decoding, minimum one-bit objective and task/split identities.

Freeze this protocol, repair implementation, independent validator and fixtures together with the unchanged formal wrapper before evaluation. Refuse overwrite of the first result or progress file. Preserve failures and all negative outcomes. Fresh reproduction must be a separate directory and compare scientific fields while allowing runtime/tool-log variation to be identified; never replace the first run.

## Application and claims

The website will combine the released-pair census with a waveform/repair workbench. A reader can choose a task and method, follow actual candidate attempts, inspect raw versus minimized witnesses, compare oracle cost and formal calls, and see exactly what an accepted repair establishes. Saved outputs remain distinct from hypothetical scenarios. The inspector evidence rules tie their strong status control by design; no novel theorem or broadly superior verifier is claimed. The professor package remains incomplete until actual results, validation, interactive application, native QA, GitHub/hosting, first performance report, exact delivery and private outreach draft are complete.
