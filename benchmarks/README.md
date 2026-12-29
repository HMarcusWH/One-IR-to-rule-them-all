# Benchmark index

[Project](../README.md) · [Reading the numbers](../docs/README.md#reading-the-numbers) · [Reproduction guide](../docs/REPRODUCE.md) · [Experimental methods](../docs/EXPERIMENTS.md)

Find the protocol first, then compare the same withheld positions, frequency resolution and error measure. Both cabinets were known during development. A complete grid has no withheld score.

| Question | Results | Method |
| --- | --- | --- |
| What did the original planner request? | [Stops](adaptive.csv), [trajectory](trajectory.csv), [omissions](held_out.csv), [phase](phase.csv) | [Adaptive replay](#adaptive-replay) and [frozen protocol](PROTOCOL.md) |
| Could we use a fixed schedule? | [Reference-only control](reference_control.csv) and [layout comparison](capture_plan_comparison.csv) | [Fixed layout comparisons](#fixed-layout-comparisons) |
| What does transfer buy? | [Bounds](transfer_bounds.json) and [frontier](frontier.json) | [Transfer](../docs/EXPERIMENTS.md#ten-take-transfer) and [multiscale fit](../docs/EXPERIMENTS.md#nine-take-multiscale-fit) |
| What happened after writing actual WAVs? | [Phase validation](phase_validation.json) and [detail model](detail.json) | [Frozen stereo trials](../docs/EXPERIMENTS.md#frozen-stereo-trials) and [detail search](../docs/EXPERIMENTS.md#detail-refinement) |
| How do geometry and compression transfer? | [Geometry and dictionary](geometry_dictionary.json) and [100-band dictionary](dictionary100.json) | [Geometry](../docs/EXPERIMENTS.md#microphone-geometry) and [dictionary](../docs/EXPERIMENTS.md#tone-dictionary) |
| What did RE2 check? | [Normal blocks](normal_blocks.json) and [formal blocks](formal_blocks.json) | [Native adapter](../docs/EXPERIMENTS.md#native-re2-replay) and [formal replay](../docs/EXPERIMENTS.md#integrated-replay) |

[Slot sheets](slots/) supply the grid inputs. The [roadmap studies](../Roadmap/replay/README.md) add separate loss cases, sensitivity and simulated choices. The [library snapshots](../docs/HANDOVER.md#what-to-preserve) retain the original waveform and tone results.

## Adaptive replay

[Step through all eight runs offline](../lab/Capture-Replay.html) or run `python -m capture demo --out work/demo` after installing [the dependencies](../capture/requirements.txt). The demo exports the three omitted Marshall filters from public measurements. [Score them against the original WAVs](../docs/PLANNER.md#replay-the-two-soundwoofer-cabinets) if you have the pack.

[Protocol frozen before replay](https://github.com/HMarcusWH/One-IR-to-rule-them-all/commit/346cbd0d68cd084db7b11c5e373aba4e85ee84dc) · [Session guide](../docs/PLANNER.md) · [Source](../capture/replay.py)

| 25 bands, 2 dB per omitted slot | Marshall | Peavey |
|---|---:|---:|
| Cold, no reference | 8 recordings, **2.420 dB, fail** | 8 recordings, 1.905 dB |
| Transfer using the other full grid | 9 recordings, 1.648 dB | 9 recordings, 1.461 dB |
| Fixed nine selected on the other grid | 1.975 dB | **2.106 dB, fail** |

The table shows maximum RMS error over the positions each method left unmeasured. Sets differ between methods. Both transfer runs passed after eight target recordings and a ninth guard. Only hindsight reveals that the first seven Peavey and first eight Marshall readings were already sufficient along those particular paths. A complete reference plus one new cabinet cost 12 + 9 = 21 recordings. Both policies at 100 bands took all 12. There is no held-out score in those four runs.

- [Stopping decisions](adaptive.csv) give the recording order and original IDs. [Trajectories](trajectory.csv) separate observed scores from evaluation-only errors. [Hidden positions](held_out.csv) include remeasured WAV errors. [Phase controls](phase.csv) show raw and delay-aligned blends on ten separate paths.
- Run `python -m capture.replay` to reconstruct the adaptive tables from public features. Add `--pack /path/to/pack.zip` to verify the audio and phase table. The replay repeats decisions using only recorded responses. RE2 checks 2,250 exact normal-equation fits, 30 positive definite matrices and 30 maxima of supplied, rounded scores. Those checks do not certify the risk estimates or perceptual quality.

The [live CLI check](../tools/check_live.py) also repeated all 90 decisions with the unrequested WAVs absent from the capture folder. The resulting models and all 14 predicted WAVs matched the full-archive simulations byte for byte.

## Did adapting to the new recordings help?

We added a [reference-only control](reference_control.csv) after the sequential replay. Run `python -m capture.control`. It supplies only the complete reference cabinet when [planning the whole order](../capture/control.py). It then fits the target using exactly the scheduled recordings. All four orders and stop counts matched the live transfer runs. The scores did respond to measurements, but these data show no extra savings from adapting during capture.

At eight recordings, 8/8 hidden positions across the two reference-derived paths passed, including after writing and decoding the filters. The worst exported errors were 1.936 and 1.545 dB. Choosing that budget after inspecting the errors makes it exploratory. It is also a different selection rule from optimizing a new eight-slot layout from scratch. The latter missed at 2.174 dB on Marshall. Keep both controls for an independent session.

## Fixed layout comparisons

Run from the root with Python 3.12. This comparison uses only the saved grid features.

```sh
python benchmarks/compare_capture_plans.py --csv comparison.csv
```

[The reference table](capture_plan_comparison.csv) contains all 50 method, budget and resolution combinations with identifiable predictions. Each method independently chooses the shared layout with the smallest worst omitted-position error over both cabinets. Nearest takes the closest position on the same mic, breaking ties towards the start. Interpolation holds the endpoint outside a bracket. The additive method estimates a common position effect after subtracting each microphone mean. Integer arithmetic and rational comparisons reproduce all 14 published additive optima.

| Method | Minimum at 25 bands | Best seven, worst 25-band error | Minimum at 100 bands |
|---|---:|---:|---:|
| Nearest | 12 | 3.622 dB | 12 |
| Same-mic interpolation | 11 | 3.622 dB | 12 |
| Additive | 7 | 1.709 dB | 11 |

All minima use a 2 dB RMS limit for every omitted position. Twelve means no omissions met the goal. The `fixed7_` columns score all methods on the same seven measured slots and the same ten withheld targets across both cabinets. The transfer columns choose the layout on one cabinet, then fit and score it on the other. The shared optima have access to the evaluation data during layout selection and provide retrospective comparisons only.

Slot indices start at zero in mic-major order. Within Beta 58, E906, SM7B and X1A the order is start, middle, end. See the [recording sheet](../docs/NEXT-SESSION.md).
