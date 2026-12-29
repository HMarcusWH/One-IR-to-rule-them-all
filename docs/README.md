# Guide to One-IR

[Home](../README.md) · [All 12 commands](CLI.md) · [Roadmap](../Roadmap/README.md) · [Results](../benchmarks/README.md) · [Contributing](../CONTRIBUTING.md)

A **slot** is one mic at one position. Four mics at three sites give a **grid** of twelve slots. A **reference** is a separate, fully recorded grid. A **guard** is a real take requested to challenge a tentative stop. A **held-out** take stays hidden until the prediction is frozen.

## Choose a workflow

| Goal | Start | Finish |
| --- | --- | --- |
| Play a filter | [Offline tools](../lab/README.md) or [derived WAVs](../audio/README.md) | Load the exported IR in a convolver after the amp stage. |
| Use an existing library | [Try the public recipe](CLI.md#quick-run-with-public-data) | [Import](PLANNER.md#bring-another-ir-library) your own bank. Compress and [blend indexed profiles](EXPERIMENTS.md#tone-dictionary). |
| Plan a real session | [Studio guide](PLANNER.md) and [slot sheet](../benchmarks/slots/template.csv) | Save the result, record the omitted positions separately and [score the frozen model](PLANNER.md#score-a-frozen-model). |
| Test a fixed layout | [Recording sheet](NEXT-SESSION.md) | Follow the [independent session protocol](ROADMAP.md). |
| Try a newer estimator | [Transfer and multiscale experiments](EXPERIMENTS.md) | [Freeze and validate phase-template WAVs](EXPERIMENTS.md#frozen-stereo-trials). |
| Compare by ear | [Blind listening protocol](LISTENING.md) | Retain private ABX logs. An ABX score measures discrimination. Preference is a [separate proposed experiment](../Roadmap/specs/audition.md). |
| Reproduce a number | [Research handover](HANDOVER.md) and [runner table](REPRODUCE.md#which-replay-should-i-run) | Inspect [benchmark tables](../benchmarks/README.md) or run [the integrated replay](EXPERIMENTS.md#integrated-replay). |

## Which kind of result do I have?

| Artifact | Question it answers | Important limitation |
| --- | --- | --- |
| [Predicted grid](CLI.md#read-the-output) | What would the spectral shape at a missing slot look like? | A low risk estimate can still precede a bad stop. |
| [Rendered WAV](PLANNER.md#render-any-point-along-a-measured-track) | How closely can a playable filter reproduce a requested curve? | Synthesis error alone says nothing about a physical microphone. |
| [Sealed trial](EXPERIMENTS.md#frozen-stereo-trials) | How did the saved prediction and both exports compare with a later take? | The seal binds files. Keep separate recording and timing records. |
| [Tone dictionary](EXPERIMENTS.md#tone-dictionary) | How compactly can existing profiles be stored? | Each dictionary row represents a known input. |
| [ABX log](LISTENING.md) | Could the listener distinguish A and B on this material? | The log contains no preference judgment. |
| [RE2 checks](HANDOVER.md#what-the-encabulator-checked) | Do the stated finite equations, witnesses or bounds check out? | Listening and independent validation use separate evidence. |

## Reading the numbers

Soundwoofer supplied 368 files, of which 24 formed two matching development grids. A response is reduced to a curve of band levels, with overall gain removed. Compute the RMS difference in dB across bands **for each missing position** and take the largest. A pass at one resolution does not guarantee a pass at another. A complete grid has no held-out score.

| Takes per target | How the slots were chosen | Worst result |
| ---: | --- | --- |
| 7 | Best common layout after inspecting both cabinets, 25 bands | 1.709 dB. Only 5 of 612 identifiable seven-slot designs passed. |
| 8 | First eight requests of the reference-derived schedule, 25 bands | 1.936 dB on exported filters. Both passed in hindsight. |
| 8 | Classic cold planner without a reference, 25 bands | 2.420 dB. Marshall failed despite a successful guard. |
| 9 | Classic planner using the other complete grid, 25 bands | 1.648 dB on Marshall and 1.461 dB on Peavey. |
| 12 | Classic cold and transfer runs at 100 bands | Every position recorded. No withheld test remained. |
| 10 | Fixed `ten` transfer policy, 100 bands | 1.873 dB on four phase-template WAVs. |
| 9 | Fixed `split` policy, 100 bands | 1.940 dB on six phase-template WAVs. |
| 9 | Fixed `detail` policy, 100 bands | 1.916 dB on six phase-template WAVs. The same policy missed at 200 and 400 bands. |

The fixed runs above used a complete reference and preselected slots. The [active query experiment](EXPERIMENTS.md#adaptive-query-control) used the same counts as classic on the two grids and also had a cold false stop. The [reference-only control](../benchmarks/reference_control.csv) reproduced the live order and stopping count in all four classic transfer runs. The current data show no extra savings from adapting during those sessions. A full reference and a nine-take target cost 21 recordings. Distinguish take count from simultaneous sweeps, setup time and cost.

The [new loss study](../Roadmap/research/measurements.md) also tests eight surviving takes, using different layouts, estimators and a combined 25- and 100-band threshold. Its failure is compatible with the eight-take result above. [See the original frozen protocol](../benchmarks/PROTOCOL.md).

## Library compression

Here all 368 originals are already available and the experiment learns a recipe for each one. The question is how few source files support the specified family of mixtures. It cannot determine the cost of measuring a new cabinet.

| Target family under the tested rules | Required originals |
| --- | --- |
| Convex blends of normalized 25-band tone profiles | 80 at 2 dB RMS or 35 at 3 dB RMS |
| Convex mixtures of padded waveforms with fixed timing and substitution recipes | 354 at 20% relative error, 366 at 10%, 368 for exact recovery |

The [initial pilot](../pilot/data/minimum_sets.csv) needed 348 originals at 20% for **individual** waveform targets. The 354 figure covers **mixtures** with fixed substitution recipes. A mixture can amplify an error through cancellation. [See the numerical example](HANDOVER.md#what-follows-from-the-evidence).

[Method and bounds](../virt/audit/METHOD.md) · [Later dictionary study](EXPERIMENTS.md#tone-dictionary)

## Repository map

| Location | Role |
| --- | --- |
| [capture/](../capture/README.md) | Python CLI, audio, estimators, session handling, scoring and native RE2 adapter |
| [lab/](../lab/README.md) | Offline pages, templates and browser signal processing |
| [data/soundwoofer/](../data/soundwoofer/README.md) | The exact measured ZIP, its digest and a runnable example |
| [audio/](../audio/README.md) | Six archives of 1,808 derived WAVs |
| [benchmarks/](../benchmarks/README.md) | Protocol, input sheets, CSV decisions, JSON results and certificates |
| [research/](../research/README.md) | Paper, brief, numerical search and certificate regeneration |
| [pilot/](../pilot/) and [virt/](../virt/) | Preserved research snapshots. Follow [the handover](HANDOVER.md#what-to-preserve) before editing. |
| [tools/](../tools/README.md) and [tests/](../tests/README.md) | Integrity checks, reproduction helpers, numerical tests and browser checks |
| [Roadmap/](../Roadmap/README.md) | Proposed build sequence, player requests and evidence for future work |
| [docs/ROADMAP.md](ROADMAP.md) | Physical recording protocol for the next independent trial |

## What has already landed?

The following changes are merged. The classic planner is still the default. The [IR11–IR21 specifications](../Roadmap/README.md#build-order) describe proposed extensions.

| Milestone | What you can run | Pull request |
| --- | --- | --- |
| IR00–03 | [Ten-take transfer with a full reference and layout certificates](EXPERIMENTS.md#ten-take-transfer) | [#1](https://github.com/HMarcusWH/One-IR-to-rule-them-all/pull/1) |
| IR04–06 | [Active queries, a reduced solve and nine-take multiscale capture](EXPERIMENTS.md#nine-take-multiscale-fit) | [#2](https://github.com/HMarcusWH/One-IR-to-rule-them-all/pull/2) |
| IR07–08 | [Quadratic microphone paths](EXPERIMENTS.md#microphone-geometry) and [tone dictionaries](EXPERIMENTS.md#tone-dictionary) | [#3](https://github.com/HMarcusWH/One-IR-to-rule-them-all/pull/3) |
| IR09–10 | [Sealed phase-template exports, later validation and ABX log checks](EXPERIMENTS.md#frozen-stereo-trials) | [#4](https://github.com/HMarcusWH/One-IR-to-rule-them-all/pull/4) |
| Refinement | [Detail model, integrated replay and optional Lean checks](EXPERIMENTS.md#detail-refinement) | [#5](https://github.com/HMarcusWH/One-IR-to-rule-them-all/pull/5) |

## Which dependencies do I need?

The [browser pages](../lab/README.md) open directly. For the CLI use Python 3.12 and [capture requirements](../capture/requirements.txt). [Historical numerical replay](REPRODUCE.md#2-check-the-search-over-positions-and-the-generator) and [report regeneration](../research/README.md#rebuild-the-reports) have separate dependency lists. For saved JavaScript proofs also install Node.js 24. Only the [native experiments](EXPERIMENTS.md#native-re2-replay) require a separate RE2 build. Formal replay additionally uses Lean. The [roadmap preview](../Roadmap/replay/README.md) has its own pinned setup. Run [the source replay](REPRODUCE.md#run-from-a-clean-checkout) against the bundled ZIP. Keep your own recordings outside Git.
