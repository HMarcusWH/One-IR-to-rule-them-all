# From the first take to a scored prediction

[Command reference](CLI.md) · [Public demo](#try-the-public-demo) · [Studio session](#record-a-new-cabinet) · [Score later recordings](#score-a-frozen-model) · [Import a pack](#bring-another-ir-library) · [Render a WAV](#render-any-point-along-a-measured-track)

Use Python 3.12 from the repository root. Choose an unused path whenever a command writes a file or directory. The software creates it. Store local recordings, models, manifests and listening logs in the ignored `work/` directory or outside the checkout.

```sh
python -m pip install -r capture/requirements.txt
python -m capture --help
```

## Try the public demo

```sh
python -m capture demo --out work/demo
```

This replays a Marshall MF280B session from public tone curves with a complete Peavey reference. It requires no source ZIP or Node installation. The software requests each target curve in turn and scores the omitted positions after it stops.

| Output | How to use it |
|---|---|
| `decision.json` | Read the ordered takes, stop status, risk estimate and evaluation where available. |
| `model.json` | Keep the fitted grid unchanged for scoring. Every slot records whether it was measured. |
| `predictions.json` | Map each predicted slot to its WAV and requested curve. The filename suffix is the one-based data row of the original sheet. |
| `predicted_002.wav`, `predicted_006.wav`, `predicted_010.wav` | Load the Beta 58 middle, E906 end and X1A start predictions in a convolver. |

The expected outcome is `provisional_stop` at nine, with three hidden slots and a maximum error of 1.648 dB. The ninth measurement checks a prediction. A small `synthesis_error_db` only tells you how closely the WAV realizes the model. The real measurement determines whether the prediction itself was good.

```sh
python -m capture demo --cab Peavey --out work/peavey-demo
python -m capture demo --cold --out work/no-reference
python -m capture demo --bands 100 --out work/fine
```

The cold Marshall stop fails at 2.420 dB. The 100-band session requests all twelve. Its evaluation is `full_grid` with `worst_db` set to `null`. The [interactive replay](../lab/Capture-Replay.html) lets you compare the results one measurement at a time.

## Pick a workflow

| Available inputs | Use | When are hidden WAVs read? |
| --- | --- | --- |
| Public tone curves | `demo` | The evaluator uses hidden curves after the simulated stop. No WAVs are needed. |
| A session in progress | `plan` | Only rows with an `order` are read. Save the decision, then collect withheld takes. |
| An existing complete grid | `simulate` | The planner requests one take at a time. The evaluator opens the rest after stopping. |
| A saved model and later measurements | `score` | Compares the predictions and freshly synthesized mono filters to the withheld WAVs. |
| A stopped model and measured phase anchors | `freeze` then `validate` | The first step seals the actual exports. The second verifies them before reading withheld WAVs. |

These are separate paths through the [same CLI](CLI.md). The classic workflow below works on connected grids. For the study layout you can also try [fixed estimators and active queries](EXPERIMENTS.md).

## Record a new cabinet

### 1. Make a slot sheet

Copy [template.csv](../benchmarks/slots/template.csv) to `work/target.csv`. Create an empty `work/target` directory. On macOS or Linux you can use the following commands.

```sh
mkdir -p work/target
cp benchmarks/slots/template.csv work/target.csv
```

Keep one row per intended mic and position. Change labels and filenames to match the real setup. A slot identifies one response, even if several mics share a sweep. Keep row order fixed to preserve tie breaking and prediction filenames. Use a UTF-8 comma-separated CSV and forward slashes for nested paths.

| Column | Meaning |
|---|---|
| `mic` | Stable microphone name shared across positions |
| `position` | Comparable placement label shared across mics |
| `file` | Relative path under the source folder or inside the ZIP |
| `order` | Actual take number, starting at 1. Leave unrecorded orders blank. |

### 2. Choose one policy

These two commands use the default `--policy classic`. Its report calls the run `transfer` with calibration and `cold` without it. Those names describe the run. They are not values of `--policy`. The [policy table](CLI.md#choose-a-capture-policy) explains how `ten`, `split`, `detail` and `ambiguity` differ.

**Transfer.** Start with a separate, complete reference cabinet using the same mic-position pairs. Keep its sheet and WAVs in `work/reference.csv` and `work/reference`. Repeat this exact command after each take.

```sh
python -m capture plan work/target.csv --source work/target --reference work/reference.csv --reference-source work/reference
```

**Cold.** If there is no reference, use the following command throughout the session. A cold stop proved unreliable on one pilot grid.

```sh
python -m capture plan work/target.csv --source work/target
```

Record `next_slot`, place its WAV at `next_file` under the target directory and set the matching row’s `order` to `next_order`. For example, the first cold request on the template is `Beta58_000.wav` with order 1. Only target files with a recorded order are opened. Numbers must be consecutive and each file should identify a distinct recording. Never use a copy of the target as its own calibration source.

For `plan` and `simulate` the default settings are `--bands 25 --tolerance 2`. Use `--bands 100` for finer features. Keep the settings and reference fixed. The score estimates risk in dB RMS for a missing position. It has no coverage guarantee.

| Status | What to do |
|---|---|
| `seed` | Take the requested measurement to identify the model and estimate residuals. |
| `measure` | Record the requested slot. Classic picks the highest risk. The ambiguity policy can choose another slot to distinguish models. |
| `guard` | Record this slot to challenge the tentative stopping decision. |
| `provisional_stop` | Save the predictions before recording any remaining positions. |
| `complete` | All slots are measured. No held-out error exists. |

### 3. Freeze the session

At `provisional_stop` save the model by rerunning the same command with `--out` and a fresh path. Keep the exact settings and sheet from the session. For the transfer case use

```sh
python -m capture plan work/target.csv --source work/target --reference work/reference.csv --reference-source work/reference --out work/stopped
```

Save `decision.json`, `model.json`, the slot sheet, reference identity and command together. For a profile-only evaluation, proceed to [score](#score-a-frozen-model). To compare the exact rendered files, run [freeze](EXPERIMENTS.md#frozen-stereo-trials) now, before collecting any missing take. A saved model by itself has no manifest seal.

During seeding, only the decision is available. Once the model is identifiable, the export includes a model and predictions. A model saved while more recordings were still requested is an intermediate fit. Keep it separate from the final stop.

For classic and ambiguity policies the seed search is exhaustive up to 5,000 candidate subsets. Larger graphs use a greedy geometry-based seed. The grid must connect all microphone and position labels. With one mic alone the categorical design cannot infer an unobserved position. Read the [frozen protocol](../benchmarks/PROTOCOL.md) for the selection rule.

## Score a frozen model

After saving the stop, record the missing positions for validation into a separate directory, here `work/validation`. Keep the original sheet and its `order` column unchanged. Preserve the filenames from the sheet. No training WAVs or reference cabinet are needed.

```sh
python -m capture score work/stopped/model.json work/target.csv --source work/validation --out work/validation.json
```

The scorer matches by microphone and position. It accepts a full grid sheet or just the missing rows and ignores the order column. Every omitted position must have a validation WAV. The command only reads those WAVs. It never fits the grid again. The report includes the frozen model’s SHA-256, per-position errors, worst profile error and worst error after independently rendering and decoding the predictions. It leaves the original session unchanged.

The outcome uses the worst **model** error at the saved tolerance. The mono score is regenerated from the model. To verify the exact bytes you played, use [sealed validation](EXPERIMENTS.md#frozen-stereo-trials). Older models without that field default to 2 dB. Treat a different `--tolerance` as a separate analysis. A complete grid has no missing slots and cannot be scored this way. For truly intermediate locations use [the fixed-session scorer](NEXT-SESSION.md) or an independent measurement protocol.

## Replay the two Soundwoofer cabinets

Start with the [bundled Soundwoofer ZIP](../data/soundwoofer/README.md) and the [capture dependencies](../capture/requirements.txt). The slot sheets use exact paths inside the ZIP. Each simulation gives the planner one requested target recording at a time, then scores the remaining WAVs after the stop. Each reference grid supplies twelve recordings.

If you already created `work/marshall` in the pack walkthrough, set `PACK` and skip the first simulation.

```sh
PACK="data/soundwoofer/early-access.zip"
python -m capture simulate benchmarks/slots/Marshall.csv --source "$PACK" --reference benchmarks/slots/Peavey.csv --reference-source "$PACK" --out work/marshall
python -m capture simulate benchmarks/slots/Peavey.csv --source "$PACK" --reference benchmarks/slots/Marshall.csv --reference-source "$PACK" --out work/peavey
python -m capture score work/marshall/model.json benchmarks/slots/Marshall.csv --source "$PACK"
```

Check `evaluation.worst_db` in each `decision.json`. Both runs should stop after nine target recordings at 25 bands. The maximum held-out errors are **1.648 dB** for Marshall and **1.461 dB** for Peavey. The final command scores the saved Marshall model and regenerates its mono predictions for comparison with the three withheld WAVs.

To verify all eight classic runs, install Node.js 24 and run

```sh
python -m capture.replay --pack
```

This checks all 368 source hashes, both grids, both classic policies and resolutions, all four replay CSVs and the RE2 certificates. Omit `--pack` to check the adaptive tables from saved profiles. Use `--out work/new-replay` to write fresh CSVs.

## Render any point along a measured track

```sh
python -m capture render work/demo/model.json --mic E906 --position 0.375 --out work/mic375.wav
```

The model alone suffices for rendering with NumPy. By default, start, middle and end map to 0, 0.5 and 1. For a path documented in millimetres, supply labels and coordinates explicitly, for example `--path inner centre rim --coordinates 0 30 80 --position 42`. Use at least two slots for the same mic. By default the tool linearly interpolates neighboring dB profiles and rejects extrapolation. For exactly three positions try [quadratic interpolation](EXPERIMENTS.md#microphone-geometry) with `--interpolation quadratic`. A grid error does not establish accuracy between its positions. The renderer makes mono 24-bit / 44.1 kHz filters and discards measured gain, phase and stereo detail.

## Bring another IR library

```sh
python -m capture import path/to/pack.zip work/my-index
```

Give a single WAV, directory or ZIP with unique entries. Supported inputs include mono or stereo PCM and IEEE float WAVs. The sample rate must cover the upper band edge near 9 kHz. Zero-power bands, silent audio and nonfinite numbers are rejected. The output inventory records filenames, hashes and channel counts. Its zero-based row indices address the arrays `db25` and `db100` in `profiles.npz`.

Copy the inventory, select a single comparable grid, and fill in mic and position labels yourself. Match positions by physical setup. A filename alone cannot identify geometry. Use `simulate` with that sheet and the same original ZIP or directory. Import supports arbitrary libraries. Sparse capture requires repeated positions across mics. For a library without a common grid, [build a dictionary and blend indexed profiles](EXPERIMENTS.md#tone-dictionary).

## Test arrival time separately

```sh
python -m capture phase start.wav end.wav work/half.wav --weight 0.5
```

Supply matched sample rates and channel counts. The default correlation window is ±5 ms. A common fractional delay preserves each input’s interchannel timing while shifting both endpoints toward the requested arrival. The output is cropped to the longer input and quantized to 24-bit. Use `--max-lag-ms 0` for the raw control or `--gain 0.8` for headroom. Multiple correlation peaks, reflections and opposite polarity can mislead this estimator. For an interpolation experiment, use two measured endpoints on the same mic. The command accepts any two compatible WAVs and cannot infer which mic they came from.

[Back to the project](../README.md) · [Run the blind test](LISTENING.md) · [Prepare an independent trial](ROADMAP.md)
