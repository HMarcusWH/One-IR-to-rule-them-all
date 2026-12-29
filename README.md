![Sansa asks “What can the Encabulator do with impulse responses, anyway?” Daenerys replies “Whatever the fuck it wants.”](docs/encabulator-ir.svg)

# One-IR-to-rule-them-all

**Record a guitar or bass cabinet, predict missing microphone positions and export filters you can play through.**

[![Verification](https://github.com/HMarcusWH/One-IR-to-rule-them-all/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/HMarcusWH/One-IR-to-rule-them-all/actions/workflows/verify.yml)
[Guides](docs/README.md) · [Command reference](docs/CLI.md) · [Results](benchmarks/README.md) · [Roadmap](Roadmap/README.md) · [Contribute](CONTRIBUTING.md) · [Apache-2.0](LICENSE) · [Data terms](DATA_LICENSE.md)

A cabinet impulse response (IR) is a short audio file that captures how a speaker and microphone color a signal. Load it in a convolution effect after an amp model to hear that sound. One-IR asks how many real recordings you need and what you lose when you estimate the rest.

| I want to… | Start here |
| --- | --- |
| Hear it on my rig | [Try the offline tools](#try-it-in-a-browser) or [pick a ready-made WAV](audio/README.md) |
| Capture my own cabinet | [Studio guide](docs/PLANNER.md) and [blank recording sheet](benchmarks/slots/template.csv) |
| Work with my own IR folder or ZIP | [Import your WAVs](docs/PLANNER.md#bring-another-ir-library) and [compress or blend profiles](docs/EXPERIMENTS.md#tone-dictionary) |
| Compare predictions with real takes | [Score a saved model](docs/PLANNER.md#score-a-frozen-model) or [verify sealed WAVs](docs/EXPERIMENTS.md#frozen-stereo-trials) |
| Reproduce the results | [368 measured Soundwoofer IRs](data/soundwoofer/README.md) and [one-command replay](#reproduce-and-inspect) |
| Understand the evidence | [Four-page brief](research/Soundwoofer-Capture-Study.pdf), [paper](research/PAPER.md) and [current experiments](docs/EXPERIMENTS.md) |
| Work on the software | [Code map](docs/README.md#repository-map), [test guide](tests/README.md) and [build specifications](Roadmap/README.md#build-order) |

## Try it in a browser

[Download the repository ZIP](https://github.com/HMarcusWH/One-IR-to-rule-them-all/archive/refs/heads/main.zip), extract it and open one of these HTML files locally. You can also use GitHub’s **Download raw file** button for a single page. Each runs offline without Python or the source pack.

| Open | First thing to try |
| --- | --- |
| [Virtual IR lab](virt/Soundwoofer-IR-Lab.html) | Move the mic along the speaker. Try **Tone blend** with two of 368 profiles and export a WAV. |
| [Capture replay](lab/Capture-Replay.html) | Step back one take on Marshall. Switch to **Cold** to find the missed SM7B slot. Click an unrecorded position to export its prediction. |
| [Blind listening test](lab/abx.html) | Load a dry recording with two IRs, or two finished clips. Run 16 trials and save a private log. [How to listen](docs/LISTENING.md) |

The first two pages generate mono 24-bit / 44.1 kHz filters. Load a WAV into a convolver to hear it with your instrument. The blind test plays audio and exports a trial log. For stereo exports using a recorded phase template, see [frozen trials](docs/EXPERIMENTS.md#frozen-stereo-trials).

## How many takes did the classic planner need?

**Nine of twelve target recordings** were enough on both Soundwoofer development grids at 25 bands. Each run also used a complete 12-recording reference, so the first pair cost **21 of 24 recordings**. Only 24 of the 368 source files formed matching four-mic grids.

![Marshall and Peavey capture orders with seven initial recordings and two additional takes per cabinet. The six errors range from 1.20 to 1.65 dB.](docs/capture-map.svg)

Numbers show the recording order. Errors were measured after stopping. Each missing position had to stay within 2 dB RMS across frequency bands after removing overall level. This measures spectral shape. Independent cabinet sessions and human listening tests are pending.

## Why seven, eight, nine or twelve?

The answer depends on the reference, the layout and the frequency resolution. At 25 bands the classic planner with a reference peaked at **1.648 dB on Marshall and 1.461 dB on Peavey**. Without a reference it stopped too soon on Marshall at 2.420 dB. At 100 bands it requested all twelve takes.

A separate [nine-take detail model](docs/EXPERIMENTS.md#detail-refinement) peaked at **1.916 dB on six stereo exports at 100 bands**. Both cabinets informed its design. It missed the threshold at 200 and 400 bands. [Compare layouts and controls](docs/README.md#reading-the-numbers) · [Inspect individual errors](benchmarks/held_out.csv)

## Run a session

Use Python 3.12 from the repository root and a fresh output directory. The demo uses saved profiles. To repeat the experiment with the recordings, follow the [Marshall and Peavey walkthrough](docs/PLANNER.md#replay-the-two-soundwoofer-cabinets).

```sh
python -m pip install -r capture/requirements.txt
python -m capture demo --out work/demo
python -m capture render work/demo/model.json --mic E906 --position 0.375 --out work/mic375.wav
```

Expect a provisional stop at nine, three predicted WAVs and a separate E906 filter at 37.5% along the track. For your own measurements, [choose a workflow](docs/PLANNER.md#pick-a-workflow). For the experimental model run `python -m capture demo --policy detail --bands 100 --out work/detail`.

## What the library can reproduce

A separate study compressed a known library of 368 responses. The tested 25-band blend model needed 80 originals at 2 dB. Reproducing waveform mixtures imposed stricter limits. [Compare the two tasks](docs/README.md#library-compression) · [See the method](virt/audit/METHOD.md)

## Reproduce and inspect

The [Soundwoofer Early Access Pack](data/soundwoofer/README.md) is included in the repository. Leave `data/soundwoofer/early-access.zip` intact. Run these commands from the repository root with Python 3.12 and Node.js 24.

```sh
python tools/reproduce.py --verify-only
python -m pip install -r capture/requirements.txt
python tools/reproduce.py
```

The first command checks the ZIP and every WAV with Python alone. The full replay takes several minutes. It remeasures both grids, repeats 90 studio decisions, regenerates 1,808 derived WAVs, verifies 24,715,248 pair fits across 368 targets and reruns the [roadmap simulations](Roadmap/replay/README.md). For just the capture experiments, use `python tools/reproduce.py --only capture`.

The [reproduction guide](docs/REPRODUCE.md#run-from-a-clean-checkout) explains how to add real browser tests, the pinned [Riemann Encabulator 2](https://github.com/HMarcusWH/Riemann-Encabulator-2) (RE2) build and Lean checks. Lean checks finite mathematical claims. The sound is evaluated separately.

[RE2 checks](docs/HANDOVER.md#what-the-encabulator-checked) · [Automated verification](.github/workflows/verify.yml) · [Prior work](PRIOR_ART.md) · [Citation](CITATION.cff)

## What comes next

The [Roadmap](Roadmap/README.md) proposes two starting points. Let a player choose a sound by ear in eight comparisons, or tell an engineer which recording to repeat before moving the mic. The [research replays](Roadmap/replay/README.md) run today. The adaptive listening interface and automatic retake guidance are planned.

## License and data

Original project code is licensed under [Apache-2.0](LICENSE). [Separate terms](DATA_LICENSE.md) cover the measurements, derived audio, reports and models. This is independent research using the Soundwoofer Early Access Pack.
