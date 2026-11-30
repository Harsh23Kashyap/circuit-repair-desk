# Delayed-divergence diagnostic — fixed protocol, part 3

Written before running this diagnostic. It is separately authored and is not a selected failure from the released291-pair census.

Use two six-bit unsigned counters with identical posedge-clock updates and zero-initialized formal state. The reference output compares its state with31; the candidate compares with32. Keep identical code except module identity and threshold. Execute the same documented command pipeline at horizons50and96, with the same inputs, zero-init assumption, ten-second timeout and witness export. No model output is generated.

Prospective expectation: the50-step check has no witness while the96-step check finds a distinction. This expectation follows from the number of rising edges required to reach a distinguishing counter value; it is not an observed result. If a different tool result, timeout or unsupported waveform occurs, preserve it and do not tune thresholds or horizons until this example works.

Retain exact scripts, stdout/stderr, return codes and compressed WaveJSON/VCD receipts. The independent validator imports no generator/wrapper. It reconstructs solver status from receipts, decodes all waveform signals, checks reference/candidate state equality and their output predicates at every retained step, and enumerates all64coupled abstract counter states to identify31and32as distinguishing states. It does not independently reimplement Yosys clk2fflogic transition internals or prove that every abstract transition maps to exactly one BMC time step.

Report actual differing BMC steps from the saved waveform without confusing them with physical clock cycles. A bounded pass and a later witness on this authored example illustrate proof scope; they do not establish failures in the paper's benchmark, invalidity of all bounded checking, or a new model accuracy number. The strong evidence control and inspector both keep the bounded label. This diagnostic is a practical explanatory application, not a novel verification theorem.

Seal the protocol, counter generator, independent validator and unchanged formal wrapper before execution. Refuse overwrite of the first result. Run after the census and repair jobs so their measurements do not overlap our own extra solver workload. Preserve all outcomes and missing proof states.
