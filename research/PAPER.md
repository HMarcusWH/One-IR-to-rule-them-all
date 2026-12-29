# How many microphone positions can a cabinet session skip?

**Marcus Hermansson · 29 December 2026 · Research note · Soundwoofer Early Access Pack**

[Printable brief](Soundwoofer-Capture-Study.pdf) · [Data and code](../benchmarks/) · [Related work](../PRIOR_ART.md) · [Protocol](../benchmarks/PROTOCOL.md)

## Abstract

We replay a sequential capture policy on two twelve-position guitar cabinet grids from a 368-response library. The policy fits an additive microphone and position model, ranks missing cells and requests an extra measurement before stopping. With one complete reference cabinet, the policy acquired nine target responses in each direction. All six held-out responses met a 2 dB root mean square (RMS) criterion on 25 level-normalized bands. Without calibration the policy stopped at eight on each cabinet and missed one Marshall response by 0.42 dB beyond the threshold. At 100 bands both policies acquired every slot. A subsequent control produced identical orders using the reference alone. The eight-recording prefixes of these schedules passed on both cabinets in hindsight. These data support a prospective test of a specific eight-slot strategy. They do not establish an adaptive advantage or perceptual equivalence.

## 1. Question and data

Virtual mic positioning has commercial and scientific precedents. The relevant experiment is whether a recording session can leave specific cells unmeasured, predict their spectral shape and know when to stop. [Related work](../PRIOR_ART.md) distinguishes cabinet generation, spatial sampling and nonlinear modeling.

The [source inventory](../virt/inventory.csv) contains 368 distinct mono or stereo responses, 24-bit PCM at 44.1 kHz, in 37 filename groups. Only two groups contained the complete matched design used here. The Marshall MF280B, speaker B, and Peavey EX412 (Slant), speaker D, have Beta 58, E906, SM7B and X1A responses at three comparable labels. We excluded the additional angled capture on each. The two track coordinates are (0,0), (5,5) and (10,10). A third label depends on the mic. Their physical units were not calibrated.

A recording is a single microphone-position response. Recording several microphones in one sweep changes the time cost. The pack includes bass IRs, but the paired transfer experiment cannot establish the same savings on bass cabinets.

## 2. Outcomes and estimator

We use a 65,536-point FFT on these measurements. Average squared magnitudes over channels and frequency bins in each band, convert the means to decibels and subtract the mean across bands. The 25 third-octave bands have centers from 31.25 Hz to 8 kHz. A second analysis splits every band logarithmically into four. Curves are rounded to 0.0001 dB for repeatability.

For B bands the per-slot loss is

$$
e_i = \sqrt{\frac{1}{B}\sum_{b=1}^{B}(\hat y_{ib}-y_{ib})^2}.
$$

A stop passes only when every remaining slot scores at most 2 dB. A complete grid has no evaluation observations. This criterion ignores overall gain, phase, arrival time, channel differences and within-band detail. A particular band can exceed 2 dB. The threshold is an engineering choice, without a listening calibration.

Within a cabinet, each band has one coefficient per microphone and a common position effect with the start fixed to zero. The design has six independent coefficients. A connected mic-position graph identifies the coefficients. Seven readings supply one residual degree of freedom. If M is the measured design, X the full design and Y the measured curves, predictions for missing slots use

$$
W = X(M^\mathsf{T}M)^{-1}M^\mathsf{T}, \qquad \widehat Y = W Y.
$$

Measured slots retain their actual curves. The target fit never pools calibration values with the target recordings. A cepstral minimum-phase prototype, truncation and iterative spectral correction produce synthetic mono WAVs. We remeasure decoded 24-bit outputs against the target curves. Numerical agreement with a requested curve only tests the renderer.

## 3. Design and verification

The [historical search](../virt/design.py) enumerated 1,795 connected layouts at each resolution. The [fixed comparison](../benchmarks/compare_capture_plans.py) separately optimized nearest, same-mic interpolation and additive regression. A joint optimum used evaluation responses when selecting a layout. In the fixed transfer control each budget was optimized from scratch on the other cabinet.

The [online policy](../capture/planner.py) and [protocol](https://github.com/HMarcusWH/One-IR-to-rule-them-all/commit/346cbd0d68cd084db7b11c5e373aba4e85ee84dc) were frozen before the sequential replay. The full grids and earlier optimization results were already known. The replay masks unrequested responses and repeats each decision from its observed-only log. It is retrospective.

For the cold start, choose seven slots minimizing maximum squared prediction weight norm on the missing cells. For transfer, minimize maximum error on the complete calibration cabinet. With target residuals r, hat diagonal h and n measured cells, let v equal the sum of per-cell residual mean squares divided by (n − 6). For microphone m, shrink its estimate with two pooled degrees of freedom,

$$
v_m=\frac{2v+\sum_{i\,\in\,m}\|r_i\|^2/B}{2+\sum_{i\,\in\,m}(1-h_i)}.
$$

For missing slot j, rank by the greater of its calibration prediction error (zero for cold) and the square root of the product of its local variance and one plus the squared norm of row j of W. Round scores to nine decimal places. Ties use slot order. While the largest score exceeds the target, acquire that cell and refit. Otherwise measure the highest-scored cell as a guard. Stop provisionally only when that prospective prediction and the updated scores all pass. The score is a heuristic. A single guard can miss a localized failure.

The [RE2 runtime](../virt/audit/re2.mjs) verifies 2,250 exact least-squares minima at 30 decision points, positive definiteness of their normal matrices and the maximum supplied score at each step as a linear program over a simplex. Mutated witnesses are rejected. The checks cover the rational fits on quantized inputs and the ranking of supplied numbers. FFT measurements, score calibration, acoustic validity and audibility are separate questions. The earlier [mixture certificates](../virt/audit/METHOD.md) concern different approximation problems.

## 4. Results

| Method at 25 bands | Marshall readings | Marshall worst | Peavey readings | Peavey worst |
|---|---:|---:|---:|---:|
| Shared seven, chosen jointly | 7 | 1.573 dB | 7 | 1.709 dB |
| Fixed eight optimized on the other cabinet | 8 | 2.174 dB | 8 | 1.848 dB |
| Fixed nine optimized on the other cabinet | 9 | 1.975 dB | 9 | 2.106 dB |
| Online cold | 8 | 2.420 dB | 8 | 1.905 dB |
| Online transfer | 9 | 1.648 dB | 9 | 1.461 dB |
| First eight of the reference-only schedule, exploratory | 8 | 1.936 dB | 8 | 1.545 dB |

Each row reports the maximum of the per-position RMS errors. Different layouts leave different cells for evaluation. This table compares recording plans. It cannot rank estimators on identical hidden material. See [the full 50-row benchmark](../benchmarks/capture_plan_comparison.csv) for a matched seven-slot comparison.

The best shared 25-band layout needed seven measurements for the additive model and eleven for same-mic interpolation. Nearest required all twelve. Five of 612 connected seven-slot layouts passed. At 100 bands only one eleven-slot additive layout passed jointly. All four online 100-band runs ended at twelve. Empty test sets have no score.

**Guard and failure.** On Marshall, the transfer path moved from 2.522 dB at seven to 1.936 dB at eight and 1.648 dB at nine. On Peavey it moved from 1.709 to 1.545 to 1.461 dB. The guard checks themselves were 1.936 and 1.525 dB. After writing WAVs, worst errors were 1.648 and 1.461 dB. Cold Marshall passed its guard at 1.467 dB but left the SM7B end, ID 339, with a 2.420 dB error. [Trajectories](../benchmarks/trajectory.csv) and [individual omissions](../benchmarks/held_out.csv) preserve this failure.

**Did the new observations change the order?** In a post hoc [control](../capture/control.py) we made every scheduling decision using only the complete reference, then fitted target profiles using each prefix. All four transfer orders and stopping counts matched. The first eight slots passed on both cabinets at 25 bands. Their exported maxima were 1.936 and 1.545 dB. Selecting eight after evaluation makes this a candidate for new data. The live rule itself stopped at nine. This control also explains how an independently optimized eight-slot design could fail while a different eight-slot prefix passes.

**Cost.** Each direction used a complete twelve-slot reference. Under the observed behavior the first two cabinets require 12 + 9 = 21 measurements, saving 3 of 24. The marginal reduction is 3 of 12 for a target with an existing reference. Adding the two nine-slot target counts would omit calibration. No population minimum or confidence interval follows from two related grids.

## 5. Separate timing experiment

On the ten endpoint/interior triples identified from collinear filename coordinates, a fractional-delay method estimates a common lag by maximum absolute cross-correlation across channels within ±5 ms. It refines the peak parabolically and shifts both endpoints toward the predicted arrival with zero-padded Fourier delays before blending. Neither endpoint model uses the interior waveform. Both retain gain and channel layout.

| Median over ten paths | Raw waveform blend | Aligned blend | Aligned wins |
|---|---:|---:|---:|
| 25-band RMS | 2.268 dB | 1.986 dB | 8/10 |
| 100-band RMS | 3.077 dB | 2.543 dB | 7/10 |
| Relative waveform error | 57.7% | 51.5% | 4/10 |

Five of ten aligned paths passed the 25-band threshold. A lower median waveform loss coexists with six individual regressions. [This method](../capture/phase.py) is optional and requires both endpoints. It was never used to award the nine-slot result. Eight of these ten triples reuse the primary grids.

## 6. Interpretation and reproducibility

These are finite-grid results. Interpolation between measured and predicted cells generates a continuum of filters, without independent ground truth between those labels. The evidence cannot establish recovery of arbitrary cabinets, microphones, nonlinear behavior or rooms. The earlier 80-profile palette uses recipes derived from the entire library and has no implication for a future capture budget.

From a checkout with Python 3.12 and Node 24, install `capture/requirements.txt` and run `python -m capture.replay` and `python -m capture.control`. Add `--pack` to the first command to repeat the phase study with the [bundled recordings](../data/soundwoofer/README.md). [Full instructions](../docs/REPRODUCE.md) include all certificate checks. [Data terms](../DATA_LICENSE.md) describe distribution.

An independent session should freeze the eight-slot reference schedule, guarded policy and fixed alternatives before recording, preserve every omitted position for scoring and include genuinely intermediate locations. Evaluate guitar and bass separately. [Blind listening](../docs/LISTENING.md) is available as a protocol and has not been performed. See the [prospective plan](../docs/ROADMAP.md).
