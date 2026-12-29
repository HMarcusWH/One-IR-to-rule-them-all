# One-IR-to-rule-them-all

**Research handover for Soundwoofer · Guitar and bass cabinet impulse responses**

How few real recordings can give a player continuous control over mic placement and cabinet tone? This repository includes the experiments, the offline WAV generator and the evidence behind the limits. The starting library contained 368 measured responses.

[Soundwoofer brief](research/Soundwoofer-Capture-Study.pdf) · [Research paper](research/PAPER.md) · [Prior work](PRIOR_ART.md) · [Recording protocol](docs/ROADMAP.md) · [Reproduction guide](docs/REPRODUCE.md)

## How many recordings on the next cabinet?

**Nine of twelve in both transfer tests** at a 2 dB limit over 25 frequency bands. The [adaptive planner](docs/PLANNER.md) used the other cabinet as a complete reference. That costs **21 measurements for the first two cabinets**. The worst hidden errors were 1.65 dB on Marshall and 1.46 dB on Peavey. With no reference, stopping at eight failed on Marshall. At 100 bands the planner requested all twelve in every run.

**Eight is worth testing next.** In a [follow-up control](benchmarks/reference_control.csv), the reference alone produced the same sequence of requests. The first eight recordings sufficed on both grids in hindsight. These results do not establish that adapting to new measurements saved recordings.

[See all decisions](benchmarks/adaptive.csv) · [Inspect each hidden recording](benchmarks/held_out.csv) · [Replay the study](benchmarks/README.md) · [Import another library](docs/PLANNER.md#bring-another-ir-library)

Only 24 of the 368 files formed these two matching grids. The planner saw target WAVs one at a time in a retrospective replay. Test a new cabinet before relying on this stopping rule.

## Run it yourself

```sh
python -m pip install -r capture/requirements.txt
python -m capture plan benchmarks/slots/template.csv
python -m capture.replay
python -m capture.control
```

The last two commands require Node.js 24 and run on public features. The [studio guide](docs/PLANNER.md) covers ZIP import, live decisions, continuous WAV export and delay-aware blending. Download [abx.html](lab/abx.html) for a [blind comparison](docs/LISTENING.md) of any two IRs using your own dry take.

## Try the instrument

Open [Soundwoofer-IR-Lab.html](virt/Soundwoofer-IR-Lab.html) **locally after downloading**. No server, npm install or audio upload is required.

1. Choose **Mic position**, Marshall MF280B, SM7B. Move from 0% to 100%. Compare the seven- and eleven-recording plans.
2. Choose **Tone blend**. Try source 033, an Ashdown bass cabinet, and 167, a Marshall guitar cabinet. The default palette uses 80 original profiles.
3. Export a mono 24-bit / 44.1 kHz WAV. Load it in a convolution effect. Compare at matched output levels and check the loader's IR length limit.

The slider follows a mathematical model. Unmeasured positions have no physical ground truth in this pack. The virtual filters preserve a chosen spectral shape and discard original phase, timing and stereo detail.

## What the experiment found

| Question | Result | Scope |
|---|---|---|
| How small was the best layout after seeing both grids? | **7 of 12** at 25 bands, **11 of 12** at 100 bands | Smallest shared layouts meeting 2 dB RMS on two four-mic grids under an additive model |
| How many original tone profiles cover any blend? | **80** at 2 dB, **35** at 3 dB | Mean-centered 25-band dB profiles. Recipes were learned from all 368 measurements |
| How many original waveforms cover any mix? | **354** at 20% relative error, **366** at 10%, **368** for exact recovery | Fixed timing, nonnegative gains totaling one, a fixed substitution per omitted file |

We evaluated 1,795 connected layouts at each resolution. Only five of the 612 seven-slot layouts met the 25-band target on both cabinets. The winning layout reached 1.71 dB across ten withheld slots. Choosing on Peavey alone and transferring the selection to Marshall gave 2.52 dB. The layouts were selected retrospectively. Neither the 2 dB tolerance nor perceptual similarity has been validated by a listening panel.

The earlier **348** result was for individual waveform targets at 20% error. Cancellation can make mixtures harder. The example in [finite_results.txt](virt/audit/finite_results.txt) shows a replacement that passes alone and fails in a mix. [The stronger certificate](virt/audit/results.txt) covers all convex mixtures.

### Comparison with conventional placement rules

[The benchmark](benchmarks/README.md) gives every method its own best common layout. At a 2 dB limit in 25 bands, same-mic interpolation needed 11 recordings and the additive model needed seven. At 100 bands they needed 12 and 11. Run `python benchmarks/compare_capture_plans.py` from the root. Both layouts were selected retrospectively.

## Where to start

| Audience | Files |
|---|---|
| Recording engineer | [Capture sheet](docs/NEXT-SESSION.md), [adaptive planner](capture/planner.py), [fixed session tool](virt/session.py), [per-position errors](virt/grid_errors.csv) |
| Audio developer | [DSP source](lab/dsp.js), [HTML template](lab/form.html), [Python renderer](virt/generate.py), [saved models](virt/models) |
| Researcher | [Method and proof](virt/audit/METHOD.md), [candidate search](research/README.md), [layout enumeration](virt/design.py), [100-band sensitivity](virt/resolution.csv) |
| Reviewer | [Original proposal](docs/Soundwoofer-RE2.pdf), [first experiment](pilot/Soundwoofer-RE2-results.pdf), [virtual library report](virt/Soundwoofer-Virtual-IRs.pdf), [scope and provenance](docs/HANDOVER.md) |

The two preserved studies contain **1,808 derived WAVs**. [The first experiment](pilot/index.html) links to 736 stereo mixes. [The virtual study](audio) includes 736 synthesized palette responses and 336 mic-position exports. The measured source archive is excluded.

### Download the WAVs

The [six ZIPs](audio) preserve the relative paths of every example. To use the first study’s offline index, run `python tools/unpack.py` from the repository root or extract the two pilot ZIPs into the root. The virtual lab is ready without unpacking any audio.

| Study | Downloads | Contents |
|---|---|---|
| Original blends | [Waveform](audio/pilot-wave.zip) · [Tone](audio/pilot-tone.zip) | 368 stereo mixes each |
| Virtual library | [80 profiles](audio/palette-80.zip) · [35 profiles](audio/palette-35.zip) | 368 synthesized IRs each |
| Mic movement | [Seven inputs](audio/positions-7.zip) · [Eleven inputs](audio/positions-11.zip) | 168 positions each |

## Verify from a clean checkout

Use Python 3.12 and Node.js 24. The default check unpacks and verifies the six audio archives. It needs no Python or npm packages and no measured source ZIP.

```sh
python tools/check.py
```

For the numerical layout search and simulated browser exports, install NumPy from [requirements.txt](requirements.txt). Use [capture/requirements.txt](capture/requirements.txt) for live WAV import. The [reproduction guide](docs/REPRODUCE.md) explains the optional full replay and how to rebuild the certificates.

[GitHub Actions](https://github.com/HMarcusWH/One-IR-to-rule-them-all/actions/workflows/verify.yml) runs the numerical checks, exhaustive source-pair replay, listening app tests and benchmark comparisons on public inputs.

## License and attribution

The original source code is available under [Apache-2.0](LICENSE). See [data terms](DATA_LICENSE.md) for the separate status of the Soundwoofer archive, derived audio and models, and [CITATION.cff](CITATION.cff) for software citation details.

## Next experiment

[Freeze the comparison](docs/ROADMAP.md) between the eight-slot reference schedule, guarded planner and fixed alternatives. Capture all 12 slots and additional intermediate positions on independent guitar and bass cabinets, then compare predictions with the withheld recordings. [The session sheet](docs/NEXT-SESSION.md) includes filenames, commands and scoring instructions.
