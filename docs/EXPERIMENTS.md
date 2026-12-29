# Reconstruction experiments

[All guides](README.md) · [Run the studio demo](PLANNER.md) · [Result files](../benchmarks/README.md) · [Proposed extensions](../Roadmap/README.md)

Jump to [transfer](#ten-take-transfer), [nine takes](#nine-take-multiscale-fit), [query selection](#adaptive-query-control), [geometry](#microphone-geometry), [dictionary](#tone-dictionary), [phase exports](#frozen-stereo-trials), [detail](#detail-refinement) or [integrated replay](#integrated-replay).

The Marshall and Peavey recordings were known during development. Treat all choices here as exploratory. The classic planner and its original frozen replay are still the default.

## Ten-take transfer

Run from the root with the usual [capture dependencies](REPRODUCE.md). Each output directory must be new.

```sh
python -m capture demo --policy ten --bands 100 --out work/ten
python -m capture render work/ten/model.json --mic E906 --position 0.5 --out work/e906.wav
python -m capture.audit --ledger work/layouts.jsonl
```

The same policy works with [plan and simulate](PLANNER.md) and a complete matching calibration. Use the four study microphone labels and start, middle, end. Sheet order can differ. The layout always asks for everything except Beta58 start and E906 middle. It accepts extra observations. The default correction is 0.25. Use `--alpha 0` for the same-layout additive control. The risk field reports correction magnitude only. A fixed stop can fail. Score withheld captures separately.

For target Y, reference R and least-squares extension W from observed slots S, predict W Y[S] + α(R − W R[S]). Keep measurements unchanged. This costs 12 + 10 = 22 recordings for a reference and one target. At 100 bands the two hidden positions per cabinet gave worst errors of 1.868 and 1.873 dB. The [report](../benchmarks/transfer_bounds.json) separates measured export errors from model errors.

## Exact scope

The search includes every connected layout with 6–11 takes. Fewer than six cannot identify the six additive coefficients. A full grid has no holdout. One layout and one α in [0,1] must satisfy both cabinets. The combined row additionally requires both resolutions. For 100 bands only one ten-take layout and no smaller layout passes. At 25 bands seven suffice for a hindsight layout. These minima concern this estimator, the published quantized grids and a worst-position threshold of 2 dB.

Each ledger line contains the measured zero-based indices, a positive inverse denominator and the inequalities by resolution. For each missing index in order, Marshall then Peavey, [a,b,c] means aα² − 2bα + c ≤ 0. The sign of each pairwise interval overlap is checked by integer squaring with sign guards. Closed intervals on a line intersect iff they pairwise intersect. Decimal labels are for display. Replaying reconstructs all constraints and checks the ledger digest. RE2 verifies the positive definite matrices and all 250 corrected band fits. The interval decision runs in [Python](../capture/bounds.py).

## Native RE2 replay

Use a separate trusted checkout. The six historical JavaScript modules must match the pinned revision byte for byte. The public run works without the original audio. Append `--pack /path/to/pack.zip` to remeasure the private archive.

```sh
git clone https://github.com/HMarcusWH/Riemann-Encabulator-2.git work/re2
git -C work/re2 checkout a699fe0810e45447ef43ecaf43ae1c18bb50af14
(cd work/re2 && cargo build --locked --release --manifest-path companions/mcp/native/Cargo.toml)
python -m pip install 'pydantic>=2.11,<3'
python -m capture.audit --re2 work/re2
```

The MCP handler calls Rust and independently replays the evidence in Python. Its [four diagnostics](../benchmarks/normal_blocks.json) use the measured normal matrix and the first corrected band RHS of each fold. A unit pivot cancels one pair in the two-term integral complex. Other output rows receive grade one. The translated copies have step four. Condition discovery checks the chain bound before and after cancellation. None of these RHS vectors belongs to the integer image in the chosen units. The audio fits use rational coefficients. Boardman theorem 8.2 remains an obligation for this translated construction. These diagnostics make no claim of acoustic convergence, perceptual identity or a Lean proof of the capture algorithm.

## Nine-take multiscale fit

```sh
python -m capture demo --policy split --bands 100 --out work/nine
python -m capture demo --policy ambiguity --re2 work/re2 --out work/active
python -m capture.frontier --re2 work/re2
```

For the fixed split policy leave out Beta58 start, E906 middle and SM7B start. Cost with one reference is 21 of 24. With the same four microphones the live planner accepts the same CSV as the ten-take experiment. Both fixed plans require a reference. Use the classic policy to reproduce the original paper.

Let W predict by the additive model and B predict by the same-mic mean. For each layer form L = w W + (1 − w) B and predict L Y[S] + α(R − L R[S]). For the broad component use (w, α) = (0.9, 0.5). For detail use (0.6, 0.2). The projection averages groups of four normalized dB values at 100 bands. This differs from recomputing power at 25 bands. At 25 bands all energy is in the broad component. Preserve actual measurements.

The [frontier](../benchmarks/frontier.json) evaluates weights 0 to 1.3 and corrections 0 to 0.6 in tenths independently on each layer. It combines squared residuals by orthogonality. Of 456 eight-take and 216 nine-take layouts, only one nine-take layout passed on both cabinets at 100 bands. The best eight-take error was 2.153 dB. The search uses floating point. The selected nine-take margins use separate integer arithmetic. These results apply to the tested grid of coefficients. Neither a continuous optimum nor a prospective error bound follows.

| Worst hidden error across the two cabinets | 25 bands | 100 bands |
|---|---:|---:|
| Nine, split | 1.488 | 1.940 |
| Ten, scalar | 1.208 | 1.873 |

The [Schur implementation](../capture/scales.py) eliminates the diagonal microphone block by centering position columns within microphones. Four mics and three positions leave a 2 × 2 solve instead of 6 × 6. The search checks every extension against the full integer inverse and caches recent layouts.

## Adaptive query control

For each candidate slot, the active policy compares additive, same-mic, quarter transfer and split predictions. It bins the distance from the additive curve in half-dB increments. Measured slots have zero disagreement. A query minimizes the largest bin population, preferring higher estimated risk and then lower slot index. If the menu cannot separate the models, use the highest risk. The stop checks the maximum risk over **all** slots and a prospective guard. The models are refit from the observed prefix. A query recommends what to measure next, even when a provisional stop means it need not be taken.

With `--re2`, the exact finite-menu solver replays shift registers encoding those integer bins and independently checks the choice. This certifies the menu objective only. The standalone planner uses the same deterministic rule. [Replay](../capture/frontier.py) includes the alternatives on each policy's actual mask. At 25 bands reference-assisted active runs still used nine measurements. The cold Marshall run falsely stopped at eight (2.461 dB). All four active runs at 100 bands needed twelve. Keep the failed results when evaluating this policy.

## Microphone geometry

```sh
python -m capture render work/nine/model.json --mic E906 --position 0.375 --interpolation quadratic --out work/jet.wav
python -m capture.library_study --re2 work/re2
```

The optional quadratic renderer uses exactly three increasing coordinates. It solves in a Taylor basis at the requested position. This interpolates model points, some of which may be predictions. The default stays piecewise linear. Real intermediate positions have yet to be captured. Curvature can amplify noise.

The [geometry experiment](../capture/geometry.py) constructs exact RE2 jet panels at 0, ½ and 1. After any one site loss the common recoverable dimension is two for an affine path and zero for a quadratic. This is the intersection across all losses. A particular surviving pair still gives two evaluations. The [joint flags](../benchmarks/geometry_dictionary.json) compare constant, slope and curvature directions on four tracks against slot axes graded by fine-detail RMS below 1, from 1 to below 2, and at least 2 dB. The fine detail is the residual from projecting 100 dB values onto 25 equal groups. This diagnostic uses complete grids after scoring. It provides no missing-position prediction by itself.

## Tone dictionary

```sh
python -m capture import /path/to/pack.zip work/bank
python -m capture dictionary work/bank/profiles.npz --bands 100 --tolerance 2 --out work/tones.npz
python -m capture blend work/tones.npz --indices 0 1 --weights 0.3 0.7 --out work/blend.wav
python -m capture.library_study --re2 work/re2 --pack /path/to/pack.zip
```

Keep inventory.csv beside the dictionary. Indices are zero-based in the import order. The dictionary stores level-normalized tone curves only. The error limit compares decoded curves to the quantized input at the requested resolution. It does not bound individual bands, synthesis, timing, stereo or waveform error. Convex blends of corresponding profiles retain the RMS bound by the triangle inequality.

With `--method basis` the encoder learns shared principal components, quantizes coefficients to signed bytes and stores exceptional curves losslessly. It chooses the smallest uncompressed array payload over ranks unless a rank is supplied. Auto also compares raw profiles and scalar codebooks, measures every decoded row and chooses the smallest tested NPZ meeting the tolerance.

| 368 profiles, 2 dB | Lossless NPZ | Basis NPZ | Auto NPZ | Auto worst RMS |
|---|---:|---:|---:|---:|
| 25 bands | 28,169 B | 6,588 B | 3,409 B | 1.979 dB |
| 100 bands | 111,485 B | 20,284 B | 9,904 B | 1.817 dB |

Both auto runs chose a 5.5 dB scalar step. A finer byte-scale control had lower errors at more bytes. The table excludes filenames for all methods. Sizes refer to these toolchain runs. No physical capture savings follow from profile compression.

The public 25-band and [pack-only 100-band](../benchmarks/dictionary100.json) runs also hold out each of 31 cabinet name families, merging known session prefixes. Train the basis and choose rank on the other families, project each held-out curve using its own coefficients and disable exceptions. At 25 bands 53 of 368 exceeded 2 dB. At 100 bands 91 did. This tests basis transfer to known measurements. It is separate from reconstructing a missing measurement.

## Frozen stereo trials

Use the [studio workflow](PLANNER.md) with `--policy split --bands 100`. Stop when the planner returns a provisional model. Put the measured WAVs in a separate directory. Keep the two sheets in the original mic, position, file format. In this example the first sheet contains nine rows and the second contains only the three held-out rows.

```sh
python -m capture freeze work/nine/model.json measured.csv --source captures/measured --out work/frozen
```

Record the printed seal, the Git commit, the reference, the recording day and the policy outside the trial folder **before** collecting the missing positions. Replace SEAL below with that original value. The seal detects changes against the recorded digest. It does not authenticate when or by whom a session was recorded.

```sh
python -m capture validate work/frozen later.csv --source captures/withheld --seal SEAL --out work/scores.json
python -m capture.validation --pack /path/to/pack.zip
```

Freeze checks the measured profiles against the model, then makes two 24-bit exports per hidden slot. The mono minimum-phase filter is at 44.1 kHz. The alternate phase template uses the nearest measured position from the same microphone, or two delay-aligned bracketing positions. The three labels correspond to 0, ½ and 1. A causal minimum-phase equalizer applies the same correction to both channels and allows 16,384 extra frames of decay. The output retains the anchor sample rate and channel count. Record one common rate and channel layout. Freeze needs a same-mic anchor at every missing position. Timing and phase follow the template and may differ from the actual withheld impulse.

Validate verifies the seal, model and WAV hashes before opening held-out audio. It rejects exact copies of measured WAVs. It reports model, minimum-phase and template errors separately along with waveform deviation and the absolute correlation lag within a ±5 ms window. Re-encoding a duplicate defeats a byte comparison. Keep acquisition records.

On the [private-pack replay](../benchmarks/phase_validation.json), nine-take template exports peaked at 1.940 dB over six 100-band omissions. Cropping a zero-phase correction at the template boundaries peaked at 4.295 dB. Median relative waveform deviation went from 0.887 for the anchor to 0.794 after correction. The two outside-grid paths used a different, two-endpoint interpolation task. Both missed 2 dB at 100 bands. The split model also missed at 200 and 400 bands. Those resolutions are research diagnostics only.

For a real listening study, use the [ABX protocol](LISTENING.md) with a frozen WAV and its measured counterpart. Preselect comparisons and preserve every completed log. Run `python -m capture abx logs/*.json --out work/listening.json` to validate votes and compute one-sided guessing probabilities with Bonferroni adjustments across the supplied logs. The command cannot establish that a log came from a human or that all planned comparisons are present. No independent full cabinet session or human listening result is included in this replay.

## Detail refinement

A further exploratory search kept the nine-take mask and varied the gains on two orthogonal detail layers. Use `--policy detail` with demo, plan or simulate. It applies (w, α) = (0.9, 0.6) at 25 bands, then (0.7, 0.2) on detail with unit gain up to 50 bands and 0.75 above. Measured values are preserved. The [search record](../benchmarks/detail.json) covers a grid of 240,100 possible settings per layout with gains in {0.25, 0.5, 0.75, 1, 1.25}. Nonnegative layer energy allows early pruning. The eight-take minimum in this grid was 2.145 dB. Exact integer squared margins are recorded for the selected nine-take predictions at both supported resolutions. The search itself is numerical.

| Phase-template WAV, worst hidden RMS | Takes | 25 bands | 100 bands |
|---|---:|---:|---:|
| Scalar | 10 | 1.206 | 1.873 |
| Split | 9 | 1.486 | 1.940 |
| Detail | 9 | 1.542 | 1.916 |

The detail variant improved the 100-band maximum slightly and worsened the 25-band result. All three are retrospective. At 200 and 400 bands even the detail model exceeded the 2 dB limit. A different resolution partitions the same passband into different power averages.

## Integrated replay

After building the [native adapter dependencies](#native-re2-replay), run the first command for all public experimental checks. The second includes private remeasurement and 12 frozen studio runs. The third is optional and requires a local Lean 4.37.1 installation.

```sh
python -m capture.study --re2 work/re2
python -m capture.study --re2 work/re2 --pack /path/to/pack.zip
python -m capture.formal --re2 work/re2 --lean /path/to/lean
```

You can combine all three with the two optional flags on `capture.study`. The [complete historical test instructions](REPRODUCE.md) also cover the pair enumeration, browser and archive checks.

The [formal run](../capture/formal.py) sends eight actual first-band normal systems through RE2. For each of two cabinets it uses the ten-take coefficient and the three distinct nine-take corrections on the 100-band grid. These are the additive parts before blending with microphone means. RE2 rebuilds the condition and integral Schur requests from the source. It solves and checks every distinct request with Lean enabled. Identical requests share a replay within this run. [Request hashes and image decisions](../benchmarks/formal_blocks.json) are recorded for comparison. The proof scope is the finite chain bounds, contraction and image tests. RE2 does not certify the acoustic estimator, reconstruction thresholds or a general Boardman convergence result.

## Check the cost of the reduced solve

Run `OPENBLAS_NUM_THREADS=1 python -m benchmarks.time_schur` for seven-repeat medians on synthetic 100-band inputs. Time a new solve and reuse of the extension matrix separately. Both routes reuse the fixed slot design. On the development CPU a 4 × 3 fresh reduced solve took about 26 μs against 18 μs for the direct fit. At 48 × 9 it took about 502 μs against 579 μs. Reusing the matrix dominated both methods for repeated inputs. Timings depend on hardware and BLAS.
