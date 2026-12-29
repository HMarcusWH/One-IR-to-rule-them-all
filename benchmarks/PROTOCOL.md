# Sequential replay plan

The first study already revealed the two grids and their fixed-layout scores. This policy is frozen before the sequential replay. Results are retrospective even when the evaluator masks target cells. A genuinely independent cabinet is needed to test transfer.

- Run two policies at 25 and 100 bands. The cold policy starts with geometry alone. The transfer policy starts with the other cabinet as the only full reference. It needs that calibration grid in addition to the stated per-target count.
- Use the same four microphones and three positions. At rank six, acquire one extra measurement for residual estimation. Choose seven connected seed slots to minimize maximum unsampled leverage (cold) or maximum calibration error (transfer). Break ties by slot index.
- Fit microphone plus position in each band. For each missing slot, take the larger of its reference reconstruction error, when available, and the estimated residual scale multiplied by the square root of one plus prediction leverage. Shrink the same-mic residual variance toward the pooled variance with two degrees of freedom. This score ranks decisions and has no confidence interpretation.
- Acquire the largest score. Once every score is at most 2 dB, measure the highest-scored remaining slot as a guard. Stop provisionally only if its earlier prediction passes and all updated scores pass. Otherwise continue. A full grid has no unmeasured test cases.
- Preserve the ordered requests and observed-only decisions. Reveal all missing labels for evaluation only after the policy ends. Report actual stopping counts, maximum remaining error, earlier passing prefixes along the same path and any false stops. Never select a stopping time by consulting its evaluation labels.
- Evaluate the same-mic phase-aware method separately on all ten already identified triples. Use only endpoints and the fractional label for prediction. Preserve absolute levels and channel layout for waveform error. Score both the raw blend and the delay-aligned blend.
- Count one microphone-position response per recording. Do not equate this with the number of sweeps or minutes of session time.
