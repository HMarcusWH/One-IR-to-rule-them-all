![Sansa asks “What can the Encabulator do with impulse responses, anyway?” Daenerys replies “Whatever the fuck it wants.”](docs/encabulator-ir.svg)

# One-IR-to-rule-them-all

**How many real cabinet impulse responses do you need to record?**

[![Verification](https://github.com/HMarcusWH/One-IR-to-rule-them-all/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/HMarcusWH/One-IR-to-rule-them-all/actions/workflows/verify.yml)
[Apache-2.0 code](LICENSE) · [Data terms](DATA_LICENSE.md)

[Four-page Soundwoofer brief](research/Soundwoofer-Capture-Study.pdf) · [Interactive replay](lab/Capture-Replay.html) · [Studio guide](docs/PLANNER.md) · [Paper](research/PAPER.md) · [Benchmarks](benchmarks/README.md)

**New experiment** · [Nine-take multiscale capture, phase-aware export and RE2 checks](docs/EXPERIMENTS.md) passed a 2 dB threshold at 100 bands on the two known grids. The three-scale variant peaked at 1.916 dB on six stereo exports. We chose the layout and parameters using both cabinets. Independent recording and listening tests are pending.

Try the experimental layout with `python -m capture demo --policy detail --bands 100 --out work/detail`. For the complete workflow see the [replay instructions](docs/EXPERIMENTS.md#integrated-replay).

## Original pilot

The planner stopped at **9 of 12 recordings** on both guitar cabinets in the Soundwoofer pilot. Each run used the other cabinet as a complete reference. That costs **21 recordings for a reference and one target**, saving three of 24. All six predicted positions passed the 2 dB test.

![The Marshall and Peavey capture orders. Each cabinet used seven initial recordings and two additional takes. The three withheld errors per cabinet ranged from 1.20 to 1.65 dB.](docs/capture-map.svg)

The numbers show recording order. The dB values show errors measured after the planner stopped. [Inspect the six predictions and the cold-start failure](benchmarks/held_out.csv).

## Try it in a browser

[Download the repository ZIP](https://github.com/HMarcusWH/One-IR-to-rule-them-all/archive/refs/heads/main.zip), extract it and open any of these HTML files locally. You can also download a single file with GitHub’s **Download raw file** button. They work offline in a modern browser. No installation or source pack is needed.

| Open | Try this |
|---|---|
| [Capture replay](lab/Capture-Replay.html) | Start on Marshall. Go back one take to see why eight looked promising. Select **Cold** to find the missed SM7B position. Click an unrecorded slot to export its predicted WAV. |
| [Virtual IR lab](virt/Soundwoofer-IR-Lab.html) | Move the mic along the speaker. Compare the fixed seven- and eleven-recording plans. Switch to **Tone blend** to mix two of 368 source profiles. |
| [Blind listening test](lab/abx.html) | Load a dry guitar or bass take and two IRs, or two rendered clips. Complete 16 trials and save a private log. [Listening protocol](docs/LISTENING.md) |

Use the exported mono 24-bit / 44.1 kHz WAVs in a convolution effect. These filters model spectral shape. Original phase, gain, timing and stereo detail are outside that model.

## Why seven, eight, nine or twelve?

The study used a **2 dB RMS limit for every omitted position** after removing overall level. The score is the largest of the individual errors. The choice of recordings matters as much as the count.

| Recordings per target | How the slots were selected | Worst result |
|---:|---|---|
| 7 | Best common layout after inspecting both cabinets | 1.71 dB. Only 5 of 612 seven-slot layouts passed. |
| 8 | First eight requests of the reference-derived schedule | 1.94 dB. Both passed in hindsight. |
| 8 | Planner without a reference | 2.42 dB. Marshall failed despite a successful guard. |
| 9 | Planner with a complete reference and a final check | 1.65 dB on Marshall and 1.46 dB on Peavey. |
| 12 | Both policies at finer, 100-band resolution | All positions recorded. No withheld test remained. |

**The next experiment is a fixed eight-slot schedule.** A [reference-only control](benchmarks/reference_control.csv) reproduced the live order and stopping count in all four transfer runs. The current evidence shows no additional savings from adapting during the session.

Only 24 of the 368 files formed the matching four-mic grids used here. Both cabinets were known before this retrospective study. These numbers need independent guitar and bass sessions and listening tests. The [validation plan](docs/ROADMAP.md) includes additional positions between the measured labels.

## Run a session

Use Python 3.12 from the repository root. Start with a new output directory.

```sh
python -m pip install -r capture/requirements.txt
python -m capture demo --out work/demo
python -m capture render work/demo/model.json --mic E906 --position 0.375 --out work/mic375.wav
```

The demo uses public profiles. Expect nine recorded slots, three predicted WAVs and a worst error of about 1.648 dB. Try `python -m capture demo --cold --out work/cold` to reproduce a false stop. For a real session, [start with a blank sheet](docs/PLANNER.md), record the suggested slots, freeze the model and score it against later recordings.

## What the library can reproduce

A separate experiment learned a recipe for **each of the 368 originals**. Its counts answer a library compression question. They cannot tell an engineer how few new measurements to take.

| Target family | Required originals under the tested rules |
|---|---|
| Any convex blend of normalized 25-band tone profiles | **80** at 2 dB RMS or **35** at 3 dB RMS |
| Any convex mixture of the padded waveforms, using fixed timing and substitution recipes | **354** at 20% relative error, **366** at 10%, **368** for exact recovery |

[Method and bounds](virt/audit/METHOD.md) · [Why individual targets differ from mixtures](docs/HANDOVER.md) · [1,808 derived WAVs in six archives](audio/README.md) · [Related work](PRIOR_ART.md)

## Reproduce and inspect

With Python 3.12 and Node.js 24 on PATH, these commands verify the archived evidence, replay the planner and compare the reference-only schedule. Install the dependencies above for the last two commands.

```sh
python tools/check.py
python -m capture.replay
python -m capture.control
```

[Riemann Encabulator 2](docs/HANDOVER.md#what-the-encabulator-checked) checks exact arithmetic for the fits and score maxima. Those checks cannot establish whether a new cabinet will pass. [GitHub Actions](.github/workflows/verify.yml) also runs the exhaustive pair checks, browser downloads and automated listening-app tests.

[Full reproduction guide](docs/REPRODUCE.md) · [Code and data map](docs/HANDOVER.md) · [Contributing a replication](CONTRIBUTING.md) · [Citation](CITATION.cff)

## License and data

Original project code is licensed under [Apache-2.0](LICENSE). The measured Soundwoofer pack is excluded. [Separate terms](DATA_LICENSE.md) cover the measurements, derived audio, reports and models. This is independent research using the Soundwoofer Early Access Pack.
