# What happens if a recording is lost?

29 December 2026 · [Roadmap](../README.md) · [Capture specification](../specs/capture.md) · [Planning replay](../replay/planning/README.md) · [RE2 scope](re2.md)

The studio priority is to detect a bad take while the microphone is still in place. The tests below use the [frozen development grids](../../docs/EXPERIMENTS.md) and a [pinned RE2 preview](../replay/planning/README.md). A slot is a microphone paired with a position. A mask records which of the twelve slots were measured.

## One lost take breaks the current result

The screen enumerated all **4,096** masks of the 4 × 3 grid. For each connected incomplete layout it applied the existing quarter-transfer, split and detail formulas to just the surviving target rows. The other cabinet supplied all twelve reference curves. The score was the worst normalized RMS error over missing slots, both cabinet directions and both 25- and 100-band grids. All results are development measurements. Both cabinets were known when the models were chosen.

| Target takes | All layouts | Connected | Stay connected after any one loss | Detail passes 2 dB with no loss | Detail passes with zero or one loss |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0–5 | 1,586 | 0 | 0 | 0 | 0 |
| 6 | 924 | 432 | 0 | 0 | 0 |
| 7 | 792 | 612 | 0 | 0 | 0 |
| 8 | 495 | 456 | 54 | 0 | 0 |
| 9 | 220 | 216 | 96 | 1 | 0 |
| 10 | 66 | 66 | 54 | 3 | 0 |
| 11 | 12 | 12 | 12 | 3 | 0 |
| 12 | 1 | 1 | 1 | No holdout | 0 |

All 217 structurally resilient layouts failed the combined acoustic test, even allowing a hindsight choice among the three formulas per missing slot and surviving mask, shared across cabinets and resolutions. This result is limited to these formulas and grids.

The WAV replay verified the 368 Soundwoofer file hashes and remeasured the 24 files on the matching grids. The nine-take detail experiment omits Beta58 start, E906 middle and SM7B start. The clean phase-template WAV maximum was **1.915714 dB**. Removing each of the nine observed takes in turn left all nine systems solvable. The 144 loss-case renders used only surviving same-mic anchors. Each number below is a maximum over the two cabinets and the two resolutions.

| Recording lost | Worst phase-template WAV error | Worst over just the original three omissions |
| --- | ---: | ---: |
| Beta58 middle | 3.094 dB | 2.178 dB |
| Beta58 end | 3.110 dB | 2.760 dB |
| E906 start | 3.355 dB | 2.571 dB |
| E906 end | 3.308 dB | 2.571 dB |
| SM7B middle | 3.453 dB | 2.702 dB |
| SM7B end | 3.467 dB | 2.353 dB |
| X1A start | 3.469 dB | 2.763 dB |
| X1A middle | 3.072 dB | 2.218 dB |
| X1A end | 3.046 dB | 2.012 dB |

For **each** loss the screen tried all four ways to add one row back into the detail fit. Only restoring the lost row brought the clean model back under 2 dB. This restores the original archived reading. A physical retake can differ from the original. The app should flag the missing recording before the engineer moves the stand, preserve any usable predictions, and invalidate the previous stop.

## What the incoming planner actually buys

The small-menu test ran [recovery_design](https://github.com/HMarcusWH/Riemann-Encabulator-2/blob/4758712d73e201eaf2a4c0873d0b93f7176dea28/companions/solver/src/shtuka/integrated/observations.rs) on the real six-column microphone-plus-position design. The eight available measurements were Beta58 middle and end, E906 start and middle, SM7B start and end, X1A start and middle. Each cost one unit. It used a Euclidean input radius of one and a squared output bound of three per requested row. These are illustrative model units.

| Requested additive outputs | No loss | Any one loss |
| --- | ---: | ---: |
| Beta58 start alone | 3 takes, 3 tied optima | 6 takes, 2 tied optima |
| Beta58 start, E906 end, SM7B middle and X1A end | 6 takes, 12 tied optima | 8 takes, 1 optimum |

Each result covers the 256 subsets of that particular eight-option menu. Reducing the cap from 3 to 2.99 left no feasible one-loss plan for Beta58 start. The three cheapest clean decoders all had squared gain 3, yet measured worst additive errors were **2.284, 3.551 and 3.646 dB**. A noise limit alone cannot select a good acoustic model. A corrupted decoder failed independent review in all five probes.

The [full-grid X08 replay](../replay/planning/partial.py) adds a caution for partial recovery. Across 2,300 disconnected layouts, 4,200 hidden rows still had exact additive decoders. Only **62 of 4,200** passed the 2 dB test on both cabinets at both resolutions using those additive predictions. These are overlapping layout–target pairs. The [full count](../replay/planning/partial.json) separates 8,268 connected rows, 4,200 partially recoverable rows and 12,096 blind rows. A recovered equation earns a preview, while a recommendation to stop needs separate acoustic evidence.

**The integration constraint is real.** Nine- and twelve-option calls were refused. The preview design operation supports at most eight observations, eight target generators, twelve coordinates and zero or one loss. One-IR should own the twelve-slot search and call RE2's [X08 core](https://github.com/HMarcusWH/Riemann-Encabulator-2/blob/4758712d73e201eaf2a4c0873d0b93f7176dea28/src/recovery.rs) for individual panels. Use the small native search as an independent cross-check. Combining local winners can discard a global optimum.

## What eight takes can tell us

For the eight-take challenge, test a new estimator or change what gets measured. Even choosing among the three fixed formulas after seeing each slot's errors bottomed out at **2.427 dB** for eight takes under the combined screen. The repo's separate [larger parameter search](https://github.com/HMarcusWH/One-IR-to-rule-them-all/blob/28d72e7eb632a19e085c6cadceb7346d4d3cc2fd/benchmarks/detail.json) reached 2.145 dB at 100 bands. Neither is a general lower bound. Keep 200 and 400 bands as diagnostics. A twelve-take reference and nine-take target cost 21 of 24 recordings for one pair.

## Put a noise number on the actual detail model

For a hidden slot let $W$ be its additive row and $B$ its same-mic averaging row. Within each orthogonal frequency layer, write $L=wW+(1-w)B$, reference correction $a$, and layer gain $g$. The row acting on target observations and the entire reference is $g[L, a(e_j-L_S)]$, with $L_S$ embedded into the observed positions. Because $j$ is missing, its squared gain is

$$
g^2\left(\lVert L\rVert_2^2 + a^2(1+\lVert L\rVert_2^2)\right).
$$

Take the largest gain over orthogonal layers. The replay computes exact squared gains and checks directions attaining them. With 100 bands, the largest gain was 1.4200. Holding hidden truth fixed, a **joint** input perturbation radius of 0.0590 dB suffices to keep the nine-take model within 2 dB on these grids by the triangle inequality. The radius is the square root of the sum of squared per-curve RMS changes across all nine target and twelve reference curves. It applies before phase rendering, with the layout and parameters fixed. It is conservative and says nothing about typical studio noise. Actual error margins on a new cabinet are unknown until measured.

## Place the mic according to what must survive

The [geometry probe](../replay/planning/rail.py) passed checked jet rows directly into the new recovery designer. On a single normalized path, offer positions 0, ¼, ½, ¾ and 1 and request virtual positions ⅛, ⅜, ⅝ and ⅞. Charge one per observation, allow any one loss, and cap squared noise gain at 3 for each output.

| Assumed spatial law | Smallest qualifying set | Worst squared gain |
| --- | --- | ---: |
| Affine | 0, ¼, ¾, 1 | 75/56 |
| Quadratic | 0, ¼, ½, ¾, 1 | 941/320 |

The current three-site path remains identifiable under one loss for an affine law. Its worst squared gain is 29/8. The quadratic loses identifiability. These are geometric predictions. The next physical trial should record the full five sites and reserve the four requested intermediate points for scoring, with actual distances and angles logged.
