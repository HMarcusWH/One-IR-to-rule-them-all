# Reconstruction experiments

[All guides](README.md) · [Run the studio demo](PLANNER.md) · [Result files](../benchmarks/README.md) · [Proposed extensions](../Roadmap/README.md)

Jump to [transfer](#ten-take-transfer), [nine takes](#nine-take-multiscale-fit), [query selection](#adaptive-query-control), [geometry](#microphone-geometry), [dictionary](#tone-dictionary), [phase exports](#frozen-stereo-trials), [detail](#detail-refinement) or [integrated replay](#integrated-replay).

The Marshall and Peavey recordings were known during development. Treat all choices here as exploratory. The classic planner and its original frozen replay are still the default. The experiments below are implemented. The [software roadmap](../Roadmap/README.md) describes proposed extensions.

## What you need

| Task | Inputs |
| --- | --- |
| Try a policy, render, build a dictionary or seal a trial | Python 3.12 and `python -m pip install -r capture/requirements.txt`. Demos use public profiles. Real sessions require your own WAVs. |
| Check saved fits and numerical searches | See the [runner table](REPRODUCE.md#which-replay-should-i-run). Add Node.js 24 for the bundled JavaScript verifier. |
| Run a command with `--re2` | Use the [pinned native build](#native-re2-replay). A separate checkout is unnecessary for ordinary capture. |
| Run a capture module with `--pack` | The flag selects the [bundled Soundwoofer ZIP](../data/soundwoofer/README.md). Add a path to use an identical copy. Import, planning and scoring can use other libraries. |
| Check formal handoffs | Add the Lean 4.37.1 executable. See [integrated replay](#integrated-replay). |

Run from the root, using fresh output paths. `--bands` selects analysis resolution. It does not set the WAV sample rate.

## Ten-take transfer

The first two commands use the [capture package](CLI.md). The last command also requires Node.js and writes the layout ledger to `work/layouts.jsonl`.

```sh
python -m capture demo --policy ten --bands 100 --out work/ten
python -m capture render work/ten/model.json --mic E906 --position 0.5 --out work/e906.wav
python -m capture.audit --ledger work/layouts.jsonl
```

The same policy works with [plan and simulate](PLANNER.md) and a complete matching calibration. Use the four study microphone labels and start, middle, end. Sheet order can differ. The required layout includes everything except Beta58 start and E906 middle. It accepts extra observations. The default correction is 0.25. Use `--alpha 0` for the same-layout additive control. The risk field reports correction magnitude only. A fixed stop can fail. Score withheld captures separately.

For target Y, reference R and least-squares extension W from observed slots S, predict W Y[S] + α(R − W R[S]). Keep measurements unchanged. This costs 12 + 10 = 22 recordings for a reference and one target. At 100 bands the two hidden positions per cabinet gave worst errors of 1.868 and 1.873 dB. The [report](../benchmarks/transfer_bounds.json) separates measured export errors from model errors.

## Exact scope

The search includes every connected layout with 6–11 takes. Fewer than six cannot identify the six additive coefficients. A full grid has no holdout. One layout and one α in [0,1] must satisfy both cabinets. The combined row additionally requires both resolutions. For 100 bands only one ten-take layout and no smaller layout passes. At 25 bands seven suffice for a hindsight layout. These minima concern this estimator, the published quantized grids and a worst-position threshold of 2 dB.

Each ledger line contains the measured zero-based indices, a positive inverse denominator and the inequalities by resolution. For each missing index in order, Marshall then Peavey, [a,b,c] means aα² − 2bα + c ≤ 0. The sign of each pairwise interval overlap is checked by integer squaring with sign guards. Closed intervals on a line intersect iff they pairwise intersect. Decimal labels are for display. Replaying reconstructs all constraints and checks the ledger digest. RE2 verifies the positive definite matrices and all 250 corrected band fits. The interval decision runs in [Python](../capture/bounds.py).

## Native RE2 replay

The adapter loads the Python MCP handler and the matching release-mode Rust worker from a clean Git checkout. Use Git, Cargo, Node.js 24 and the Python dependencies above. The six historical JavaScript modules must match the bundled copies byte for byte. The [planning preview](../Roadmap/replay/planning/README.md#pinned-re2-preview) is a separate build. The command below remeasures the [bundled WAVs](../data/soundwoofer/README.md). Omit `--pack` to use the saved profiles.

```sh
mkdir -p work
git clone https://github.com/HMarcusWH/Riemann-Encabulator-2.git work/re2
git -C work/re2 checkout a699fe0810e45447ef43ecaf43ae1c18bb50af14
(cd work/re2 && cargo build --locked --release --manifest-path companions/mcp/native/Cargo.toml)
python -m pip install -r capture/requirements.txt 'pydantic>=2.11,<3'
python -m capture.audit --re2 work/re2 --pack
```

The MCP handler calls Rust and independently replays the evidence in Python. Its [four diagnostics](../benchmarks/normal_blocks.json) use the measured normal matrix and the first corrected band RHS of each fold. A unit pivot cancels one pair in the two-term integral complex. Other output rows receive grade one. The translated copies have step four. Condition discovery checks the chain bound before and after cancellation. None of these RHS vectors belongs to the integer image in the chosen units. The audio fits use rational coefficients. Boardman theorem 8.2 remains an obligation for this translated construction. These diagnostics make no claim of acoustic convergence, perceptual identity or a Lean proof of the capture algorithm.

## Nine-take multiscale fit

```sh
python -m capture demo --policy split --bands 100 --out work/nine
python -m capture.frontier
```

For the fixed split policy leave out Beta58 start, E906 middle and SM7B start. Cost with one reference is 21 of 24. With the same four microphones the live planner accepts the same CSV as the ten-take experiment. All three fixed policies require a reference. Use the classic policy to reproduce the original paper.

Let W predict by the additive model and B predict by the same-mic mean. For each layer form L = w W + (1 − w) B and predict L Y[S] + α(R − L R[S]). For the broad component use (w, α) = (0.9, 0.5). For detail use (0.6, 0.2). The projection averages groups of four normalized dB values at 100 bands. This differs from recomputing power at 25 bands. At 25 bands all energy is in the broad component. Preserve actual measurements.

The [frontier](../benchmarks/frontier.json) evaluates weights 0 to 1.3 and corrections 0 to 0.6 in tenths independently on each layer. It combines squared residuals by orthogonality. Of 456 eight-take and 216 nine-take layouts, only one nine-take layout passed on both cabinets at 100 bands. The best eight-take error was 2.153 dB. The search uses floating point. The selected nine-take margins use separate integer arithmetic. These results apply to the tested grid of coefficients. Neither a continuous optimum nor a prospective error bound follows.

| Worst hidden error across the two cabinets | 25 bands | 100 bands |
|---|---:|---:|
| Nine, split | 1.488 | 1.940 |
| Ten, scalar | 1.208 | 1.873 |

The [Schur implementation](../capture/scales.py) eliminates the diagonal microphone block by centering position columns within microphones. Four mics and three positions leave a 2 × 2 solve instead of 6 × 6. The search checks every extension against the full integer inverse and caches recent layouts.

## Adaptive query control

```sh
python -m capture demo --policy ambiguity --out work/active
python -m capture demo --policy ambiguity --cold --out work/active-cold
```

After [native setup](#native-re2-replay) compare the verified route.

```sh
python -m capture demo --policy ambiguity --re2 work/re2 --out work/active-checked
python -m capture.frontier --re2 work/re2
```

For each candidate slot, the active policy compares additive, same-mic, quarter transfer and split predictions. It bins the distance from the additive curve in half-dB increments. Measured slots have zero disagreement. A query minimizes the largest bin population, preferring higher estimated risk and then lower slot index. If the menu cannot separate the models, use the highest risk. The stop checks the maximum risk over **all** slots and a prospective guard. The models are refit from the observed prefix. The `queries` trace can retain a proposed candidate even when `next_slot` is null. Follow `next_slot` for the actual acquisition decision. In [frontier.json](../benchmarks/frontier.json), `active` and `active_cold` refer to `--policy ambiguity` with and without a reference.

With `--re2`, the exact finite-menu solver replays shift registers encoding those integer bins and independently checks the choice. This certifies the menu objective only. The standalone planner uses the same deterministic rule. [Replay](../capture/frontier.py) includes the alternatives on each policy's actual mask. At 25 bands reference-assisted active runs still used nine measurements. The cold Marshall run falsely stopped at eight (2.461 dB). All four active runs at 100 bands needed twelve. Keep the failed results when evaluating this policy.

## Microphone geometry

Use `work/nine` from the [split demo](#nine-take-multiscale-fit). Only the second command needs native RE2.

```sh
python -m capture render work/nine/model.json --mic E906 --position 0.375 --interpolation quadratic --out work/jet.wav
python -m capture.library_study --re2 work/re2
```

The optional quadratic renderer uses exactly three increasing coordinates. It solves in a Taylor basis at the requested position. This interpolates model points, some of which may be predictions. The default stays piecewise linear. Real intermediate positions have yet to be captured. Curvature can amplify noise.

The [geometry experiment](../capture/geometry.py) constructs exact RE2 jet panels at 0, ½ and 1. After any one site loss the common recoverable dimension is two for an affine path and zero for a quadratic. This is the intersection across all losses. A particular surviving pair still gives two evaluations. The [joint flags](../benchmarks/geometry_dictionary.json) compare constant, slope and curvature directions on four tracks against slot axes graded by fine-detail RMS below 1, from 1 to below 2, and at least 2 dB. The fine detail is the residual from projecting 100 dB values onto 25 equal groups. This diagnostic uses complete grids after scoring. It provides no missing-position prediction by itself.

## Tone dictionary

The first three commands import the pack, build a dictionary and blend two rows. If you already created `work/bank` from this ZIP, start at the dictionary command. To use your own library, replace the ZIP path with a folder or archive containing at least two WAVs. The last command always checks the bundled Soundwoofer study. Add `--re2 work/re2` after the [native build](#native-re2-replay) to include geometry and jet checks.

```sh
python -m capture import data/soundwoofer/early-access.zip work/bank
python -m capture dictionary work/bank/profiles.npz --bands 100 --tolerance 2 --out work/tones.npz
python -m capture blend work/tones.npz --indices 0 1 --weights 0.3 0.7 --out work/blend.wav
python -m capture.library_study --pack
```

Keep the original `inventory.csv` with the dictionary. Use zero-based indices from that import, in sorted relative-path order. Historical pack IDs in [virt/inventory.csv](../virt/inventory.csv) start at 1 and use a separate ordering. Use the [digest lookup example](HANDOVER.md#match-the-right-recording) to relate the two. The dictionary stores level-normalized tone curves only. The error limit compares decoded curves to the quantized input at the requested resolution. It does not bound individual bands, synthesis, timing, stereo or waveform error. Convex blends of corresponding profiles retain the RMS bound by the triangle inequality.

With `--method basis` the encoder learns shared principal components, quantizes coefficients to signed bytes and stores exceptional curves losslessly. It chooses the smallest uncompressed array payload over ranks unless a rank is supplied. Auto also compares raw profiles and scalar codebooks, measures every decoded row and chooses the smallest tested NPZ meeting the tolerance.

The next table comes from the study runner in **historical inventory order**. File sizes describe one compressed profile table at one resolution. The imported `profiles.npz` contains both resolutions. Changing row order can change compression sizes.

| 368 profiles, 2 dB | Lossless NPZ | Basis NPZ | Auto NPZ | Auto worst RMS |
|---|---:|---:|---:|---:|
| 25 bands | 28,169 B | 6,588 B | 3,409 B | 1.979 dB |
| 100 bands | 111,485 B | 20,284 B | 9,904 B | 1.817 dB |

Both auto runs chose a 5.5 dB scalar step. A finer byte-scale control had lower errors at more bytes. The table excludes filenames for all methods. Sizes refer to these toolchain runs. No physical capture savings follow from profile compression.

For comparison, importing the same ZIP in sorted order produced 3,413 B and 9,904 B in auto mode at 25 and 100 bands in the reference environment. The worst errors were unchanged.

The 25-band and [100-band](../benchmarks/dictionary100.json) runs also hold out each of 31 cabinet name families, merging known session prefixes. Train the basis and choose rank on the other families, project each held-out curve using its own coefficients and disable exceptions. At 25 bands 53 of 368 exceeded 2 dB. At 100 bands 91 did. This tests basis transfer to known measurements. It is separate from reconstructing a missing measurement.

## Frozen stereo trials

### Record a new trial

Follow the [studio workflow](PLANNER.md#record-a-new-cabinet). At `provisional_stop` save your own model, for example `work/stopped/model.json`. The measured WAVs must reproduce the measured profiles in that exact model. A public demo model will not match a newly recorded cabinet.

The full target sheet works for both steps. It can also be split into measured and withheld rows. Keep the labels `start`, `middle` and `end` and the original relative filenames. Use the actual recording order to decide which WAVs belong in each folder. The measured flags in the model determine what `freeze` reads.

```sh
python -m capture freeze work/stopped/model.json work/target.csv --source work/target --out work/sealed
```

Save the printed seal, Git commit, policy, reference and recording day outside the trial folder **before** collecting the missing positions. The seal detects changes against the recorded digest. It does not authenticate when or by whom a session was recorded. Put the withheld WAVs under `work/validation` and replace `SEAL` below with the saved digest.

```sh
python -m capture validate work/sealed work/target.csv --source work/validation --seal SEAL --out work/scores.json
```

Freeze checks the measured profiles against the model, then makes two 24-bit exports per hidden slot. The mono minimum-phase filter is at 44.1 kHz. The alternate phase template uses the nearest measured position from the same microphone, or two delay-aligned bracketing positions. The three labels correspond to 0, ½ and 1. A causal minimum-phase equalizer applies the same correction to both channels and allows 16,384 extra frames of decay. The output retains the anchor sample rate and channel count. Record one common rate and channel layout. Freeze needs a same-mic anchor at every missing position. Timing and phase follow the template and may differ from the actual withheld impulse.

Validate verifies the seal, model and WAV hashes before opening held-out audio. It rejects exact copies of measured WAVs. It reports model, minimum-phase and template errors separately along with waveform deviation and the absolute correlation lag within a ±5 ms window. Re-encoding a duplicate defeats a byte comparison. Keep acquisition records.

### Replay a known trial

For a repeatable example with the original pack, run the following from the root. `simulate` has already scored the hidden rows here. This checks software behavior on known inputs. Use the preceding workflow for an independent test.

```sh
PACK="data/soundwoofer/early-access.zip"
python -m capture simulate benchmarks/slots/Marshall.csv --source "$PACK" --reference benchmarks/slots/Peavey.csv --reference-source "$PACK" --policy detail --bands 100 --out work/stereo-demo
python -m capture freeze work/stereo-demo/model.json benchmarks/slots/Marshall.csv --source "$PACK" --out work/stereo-frozen
```

Replace `SEAL` below with the digest printed by `freeze`. The second command replays all 12 studio runs across both cabinets, both resolutions and all three fixed policies.

```sh
python -m capture validate work/stereo-frozen benchmarks/slots/Marshall.csv --source "$PACK" --seal SEAL --out work/stereo-validation.json
python -m capture.validation --pack "$PACK"
```

Read `worst` in `work/stereo-validation.json`. These are three different comparisons against the same three withheld Marshall measurements.

| Field | What was scored | Expected maximum at 100 bands |
| --- | --- | ---: |
| `model_db` | Predicted normalized curve | 1.916168 dB |
| `minimum_db` | Actual mono synthesized WAV | 1.916046 dB |
| `phase_db` | Decoded phase-template WAV | 1.915714 dB |

Each has its own verdict in `passed`. The `phase_db` score is still a magnitude error. Inspect `errors[].phase.relative_wave` and `errors[].phase.abs_lag_samples` for waveform and timing differences.

On the [Soundwoofer replay](../benchmarks/phase_validation.json), the earlier nine-take **split** template exports peaked at 1.940 dB over six 100-band omissions. Cropping a zero-phase correction at the template boundaries peaked at 4.295 dB. Median relative waveform deviation went from 0.887 for the anchor to 0.794 after correction. The two outside-grid paths used a different, two-endpoint interpolation task. Both phase-template exports missed the 2 dB threshold at 100 bands. The Warwick measured 2.420 dB and the Gallien Krueger 3.589 dB. The split model also missed at 200 and 400 bands. Those resolutions are research diagnostics only.

For a real listening study, use the [ABX protocol](LISTENING.md) with a frozen WAV and its measured counterpart. Preselect comparisons and preserve every completed log. Run `python -m capture abx logs/*.json --out work/listening.json` to validate votes and compute one-sided guessing probabilities with Bonferroni adjustments across the supplied logs. The command cannot establish that a log came from a human or that all planned comparisons are present. No independent full cabinet session or human listening result is included in this replay.

## Detail refinement

```sh
python -m capture demo --policy detail --bands 100 --out work/detail-demo
python -m capture.detail
```

A further exploratory search kept the nine-take mask and varied the gains on two orthogonal detail layers. Use `--policy detail` with demo, plan or simulate. It applies (w, α) = (0.9, 0.6) at 25 bands, then (0.7, 0.2) on detail with unit gain up to 50 bands and 0.75 above. Measured values are preserved. The [search record](../benchmarks/detail.json) covers a grid of 240,100 possible settings per layout with gains in {0.25, 0.5, 0.75, 1, 1.25}. Nonnegative layer energy allows early pruning. The eight-take minimum in this grid was 2.145 dB. Exact integer squared margins are recorded for the selected nine-take predictions at both supported resolutions. The search itself is numerical.

| Phase-template WAV, worst hidden RMS | Takes | 25 bands | 100 bands |
|---|---:|---:|---:|
| Scalar | 10 | 1.206 | 1.873 |
| Split | 9 | 1.486 | 1.940 |
| Detail | 9 | 1.542 | 1.916 |

The detail variant improved the 100-band maximum slightly and worsened the 25-band result. All three are retrospective. The [resolution sweep](../benchmarks/phase_validation.json) reports worst detail **model** errors of 2.350 dB at 200 bands and 2.452 dB at 400 bands across the two cabinets. These are diagnostics on the same nine-slot mask. A different resolution partitions the same passband into different power averages.

## Integrated replay

Run the capture experiments from the repository root with Node.js 24 and the [capture requirements](../capture/requirements.txt). The first command uses the saved profiles. The second remeasures the bundled ZIP, verifies the 100-band dictionary and adds 12 frozen trials.

```sh
python -m capture.study
python -m capture.study --pack
```

After building the [native adapter dependencies](#native-re2-replay), add `--re2` to verify the normal blocks, queries, geometry and jets. The second command also requires Lean 4.37.1.

```sh
python -m capture.study --pack --re2 work/re2
python -m capture.study --pack --re2 work/re2 --lean /path/to/lean
```

The runner names omitted checks. The [full reproduction command](REPRODUCE.md#run-from-a-clean-checkout) also covers the original pilot, virtual library, studio simulation, roadmap experiments and certificate rebuild.

The [formal run](../capture/formal.py) sends eight actual first-band normal systems through RE2. For each of two cabinets it uses the ten-take coefficient and the three distinct nine-take corrections on the 100-band grid. These are the additive parts before blending with microphone means. RE2 rebuilds the condition and integral Schur requests from the source. It solves and checks every distinct request with Lean enabled. Identical requests share a replay within this run. [Request hashes and image decisions](../benchmarks/formal_blocks.json) are recorded for comparison. The proof scope is the finite chain bounds, contraction and image tests. RE2 does not certify the acoustic estimator, reconstruction thresholds or a general Boardman convergence result.

## Check the cost of the reduced solve

Run `OPENBLAS_NUM_THREADS=1 python -m benchmarks.time_schur` for seven-repeat medians on synthetic 100-band inputs. Time a new solve and reuse of the extension matrix separately. Both routes reuse the fixed slot design. On the development CPU a 4 × 3 fresh reduced solve took about 26 μs against 18 μs for the direct fit. At 48 × 9 it took about 502 μs against 579 μs. Reusing the matrix dominated both methods for repeated inputs. Timings depend on hardware and BLAS.
