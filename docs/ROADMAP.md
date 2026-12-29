# Next experiment for Soundwoofer

[All guides](README.md) · [Recording sheet](NEXT-SESSION.md) · [Scoring commands](CLI.md#choose-a-command)

This is the **independent recording protocol**. A new cabinet session and human listening results are still pending. For proposed software, build order and acceptance tests, use the [Roadmap folder](../Roadmap/README.md).

## 1. Lock the comparison

Choose independent guitar and bass cabinets before inspecting any evaluation WAVs. Include different speakers and a second recording day. Reserve the existing Marshall and Peavey grids for development. Pick the calibration cabinet and document its cost in advance. Use one fixed Git commit for the entire evaluation.

| Arm | Planned measurements on a 12-slot target | Purpose |
|---|---:|---|
| Common layout | 7 | Test the historical shared optimum outside its selection data |
| Reference-only prefix | 8 | Test the smaller schedule suggested by the exploratory control |
| Guarded transfer | Variable | Find out how often new observations change the order or prevent a bad stop |
| Cold | Variable | Establish the cost and failure rate without a full reference |
| Nearest and same-mic interpolation | Equal budgets where identifiable | Evaluate simpler predictions on the same missing cells |
| Complete grid | 12 | Establish ground truth and repeatability |

For the reference-only schedule, use the same calibration cabinet in every comparison within a block. Freeze the output of [schedule](../capture/control.py) before touching the target and use its first eight requests. If the planned path is shorter than eight, record that case separately. Do not select among references after scoring.

### Save the reference schedule

The [control runner](../capture/control.py) reproduces the published Soundwoofer tables. For a different cabinet, call its `schedule` function with only the complete reference. The following example uses [the studio paths](PLANNER.md#record-a-new-cabinet). It reads the unfilled target sheet for slot order and never opens a target WAV.

```sh
python - <<'PY'
from pathlib import Path
import numpy as np
from capture.audio import Pack
from capture.control import schedule
from capture.session import reading, sheet

slots, _ = sheet(Path("work/target.csv"))
labels, rows = sheet(Path("work/reference.csv"))
if set(labels) != set(slots):
    raise ValueError("Reference and target slots differ")
lookup = dict(zip(labels, rows))
with Pack(Path("work/reference")) as bank:
    curves = np.array([reading(bank, lookup[slot], 25) for slot in slots])
order = schedule(slots, curves, tolerance=2.0)
for take, index in enumerate(order, 1):
    print(take, *slots[index])
PY
```

Record the complete printed order, then mark the first eight entries for that arm. Keep a separate sheet for the guarded run. The fixed prefix is a research control. Running `plan` on that prefix can legitimately request another take.

### Evaluate the newer estimators separately

For the twelve-slot study template and a complete calibration, prespecify any additional [fixed policies](CLI.md#choose-a-capture-policy) and the [ambiguity policy](EXPERIMENTS.md#adaptive-query-control). Include the 100-band comparison in the analysis plan. Report changes in the withheld set. Use [sealed trials](EXPERIMENTS.md#frozen-stereo-trials) to test phase and minimum-phase exports on identical hidden slots. These additional comparisons leave the original classic protocol intact.

## 2. Capture and score

1. Use the [recording sheet](NEXT-SESSION.md), including chain, millimetres, angles, gain, timing, level and room. Preserve unprocessed originals. Count microphone-position responses, sweeps and minutes separately.
2. Plan to collect all twelve ground-truth responses, repeat a subset after repositioning, and include 25% and 75% points for every mic. In a live trial save and seal predictions before recording the remaining positions. In a masked replay keep the withheld files inaccessible to the planner. Keep repeat and intermediate measurements out of fitting. Store independent references separately.
3. Mask the target through the [planner](PLANNER.md). Freeze every provisional stop, order and prediction before scoring. Include complete grids in the cost and report them separately from predictions. Log the fraction of cases where the order differs from the reference-only schedule.
4. Use worst omitted-slot 25-band RMS error at 2 dB as the primary engineering criterion. Report the 100-band result, exported WAV error, absolute arrival error, stereo waveform deviation and matched-level listening outcomes separately. Compare the same hidden cells when comparing estimators. Report distinct missing sets when comparing policies.
5. The unit of replication is a cabinet session. Publish the denominator, failed stops and per-cabinet outcomes. Report uncertainty at cabinet level and separate bass from guitar. Run the [blind protocol](LISTENING.md) on preselected dry performances and agreed controls before making perceptual claims.

## 3. Decide on adoption

Track a false stop whenever a policy stops with any unmeasured slot over the limit. The classic cold policy had one such failure in two 25-band development runs. Establish the acceptable failure rate, listening criterion and sample size before enrollment. An excess of false stops calls for more recording or a revised risk model validated on a fresh set. If a fixed schedule consistently matches the adaptive schedule, use the simpler plan.

Subsequent work should test frequency-dependent timing, independent level sweeps and real microphone geometry one change at a time. Enumerating room settings, replacing all original measurements and claiming perceptual identity remain outside the evidence.
