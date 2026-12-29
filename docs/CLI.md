# Capture command reference

[Guides](README.md) · [Recording walkthrough](PLANNER.md) · [Source map](../capture/README.md) · [Research runners](REPRODUCE.md#which-replay-should-i-run)

Use Python 3.12 from the repository root. Install with `python -m pip install -r capture/requirements.txt`. Run `python -m capture --help` for the installed commands or `python -m capture plan --help` for one command. The examples below use a POSIX shell and new output paths under the ignored `work/` directory. The CLI refuses an existing output file or directory.

## Quick run with public data

The three filters used for the dictionary are **predictions from the demo**. This example checks the file formats and processing steps. To measure reconstruction error, [repeat the experiment with the bundled recordings](PLANNER.md#replay-the-two-soundwoofer-cabinets).

```sh
python -m capture demo --out work/example
python -m capture render work/example/model.json --mic E906 --position 0.375 --out work/example-375.wav
python -m capture import work/example work/example-bank
python -m capture dictionary work/example-bank/profiles.npz --bands 100 --tolerance 2 --out work/example-tones.npz
python -m capture blend work/example-tones.npz --indices 0 1 --weights 0.3 0.7 --out work/example-blend.wav
python -m capture phase work/example-375.wav work/example/predicted_006.wav work/example-phase.wav --weight 0.5 --gain 0.8
```

You should get three WAVs in `work/example`, three rows in `work/example-bank/inventory.csv` and three standalone WAVs. The last two use different kinds of mixing. `blend` averages tone curves and synthesizes a new filter. `phase` aligns and mixes the samples of two existing files.

## Choose a command

Each row starts after `python -m capture`. Uppercase inputs are placeholders. Brackets mean an optional argument.

| Command | Required inputs and output | What it does |
| --- | --- | --- |
| `demo` | `--out DIR` | Run the public grids and evaluate the hidden slots. `--cab Marshall` is the default. Use `--cab Peavey` to reverse direction or `--cold` to omit calibration. |
| `plan` | `SHEET [--source DIR_OR_ZIP] [--out DIR]` | Read only ordered target rows. The source becomes required once the sheet contains observations. Print a next take or stop. |
| `simulate` | `SHEET --source DIR_OR_ZIP [--out DIR]` | Ignore the order column. Request from a complete target bank and score the remainder after the last decision. |
| `score` | `MODEL SHEET --source DIR_OR_ZIP [--out JSON]` | Score a saved grid against later measurements. With `--tolerance DB` report a separate analysis. |
| `render` | `MODEL --mic MIC --position X --out WAV` | Export a point on one path. Optional `--path`, `--coordinates` and `--interpolation` select its geometry. |
| `import` | `WAV_OR_DIR_OR_ZIP DIR` | Index a local bank into `inventory.csv` and `profiles.npz`. The destination is positional. |
| `dictionary` | `PROFILES --out NPZ` | Encode one resolution. Choose `--bands`, `--tolerance`, `--method` and optionally `--rank`. |
| `blend` | `DICTIONARY --indices I J --weights A B --out WAV` | Mix one or more dictionary rows. Use one nonnegative weight per index with total one. |
| `phase` | `FIRST_WAV SECOND_WAV OUT_WAV` | Shift and mix two responses. Optional `--weight`, `--max-lag-ms` and `--gain` control the mix. All paths are positional. |
| `freeze` | `MODEL SHEET --source DIR_OR_ZIP --out DIR` | Read measured WAVs at a provisional stop, write two exports per missing slot and print a manifest seal. |
| `validate` | `TRIAL_DIR SHEET --source DIR_OR_ZIP --seal DIGEST [--out JSON]` | Verify a sealed trial before opening withheld WAVs. Report model and both export scores separately. |
| `abx` | `LOG [MORE_LOGS] [--out JSON]` | Recompute completed listening sessions. Supply all planned logs in the same comparison family. |

## Choose a capture policy

`demo`, `plan` and `simulate` accept `--policy` and `--bands 25` or `--bands 100`. The default is `classic` at 25 bands. For a live or simulated grid, supply **both** `--reference SHEET` and `--reference-source DIR_OR_ZIP` to use a complete matching calibration. Omit both for cold capture. These two commands also take `--tolerance` in dB, default 2.

| Policy | Input requirements | Selection and stopping |
| --- | --- | --- |
| `classic` | Connected mic–position grid. Reference optional. | Request a seed, rank remaining positions by estimated risk and challenge a prospective stop with a guard. Reports `cold` or `transfer` in the decision. |
| `ambiguity` | Connected grid of at most 64 slots. Reference optional. | Choose measurements that distinguish a finite menu of candidate models. Uses the split prediction, maximum risk and a guard. Only this policy takes `--re2 PATH` for optional [native verification](EXPERIMENTS.md#native-re2-replay). |
| `ten` | Study grid and complete reference. | Omit Beta58 start and E906 middle. Add a fraction of the reference residual. Only this policy takes `--alpha`, from 0 to 1, default 0.25. |
| `split` | Study grid and complete reference. | Omit the same two slots plus SM7B start. Blend additive and same-mic estimates at two frequency scales. |
| `detail` | Study grid and complete reference. | Same nine observed slots as `split`. Change the transfer weights and attenuate the finest detail at 100 bands. |

The study grid uses the exact names in [template.csv](../benchmarks/slots/template.csv). The three fixed policies accept extra observations. Once the specified slots are present, they return a provisional stop if any slots remain. They do **not** use a guard or the risk threshold to earn that stop. Changing tolerance changes the evaluation criterion. A complete grid has no prediction score.

## Read the output

| File or field | Meaning |
| --- | --- |
| `decision.json` | Acquisition order, policy, stop status, tolerance and requested slot if any. `plan` can also return `next_file` and `next_order`. Only `demo` and `simulate` evaluate hidden targets during the session. |
| `model.json` | `one-ir/grid-v1`. Per-slot normalized curves and measured flags, resolution, status and tolerance. Save the decision, sheet, reference identity, options and Git revision alongside it. The model alone omits those details. |
| `predictions.json` | Requested profiles, risk and synthesis error, with one WAV per unmeasured slot. `predicted_006.wav` means the sixth data row of the sheet. |
| `evaluation.worst_db` | Maximum of the per-slot RMS errors against held-out measurements. `null` and `full_grid` mean zero held-out slots. The normal session score does not compare the measured phase. |
| `evaluation.worst_exported_db` | `score` regenerates and decodes mono filters from the saved model. Editing a previously exported WAV does not change this score. |
| `manifest.json` | `one-ir/trial-v1`. Digests of the model, measured inputs and frozen exports, sample rate, phase anchors and fit metadata. Keep the printed seal separately. |
| `worst` and `passed` | `validate` reports `model_db`, `minimum_db` and `phase_db` against the saved tolerance. Per-slot phase details also include relative waveform error and absolute lag in samples. |

During seeding only the decision is available. When all slots are measured, `predictions.json` is empty. See [sealed trials](EXPERIMENTS.md#frozen-stereo-trials) for a worked example and [the listening protocol](LISTENING.md) for private logs.

## Input and export constraints

- **Sheets.** Supply unique `mic`, `position` and `file` headers. Each row represents a unique pair. Use distinct filenames relative to the source root, including the folder prefix inside a ZIP. Live `order` values must be consecutive from 1. Leave future takes blank.
- **Analysis.** [The reader](../capture/audio.py) accepts non-silent mono or stereo WAVs with finite data. Nyquist must exceed approximately 8,980 Hz. Band power is averaged across channels and FFT bins. Each curve is centered in dB and rounded to 0.0001 dB. The 50-, 200- and 400-band calculations belong to research code.
- **Interpolation.** The default `--path start middle end` spans 0 to 1. Supply two or more unique labels for linear interpolation, exactly three for `--interpolation quadratic`. Coordinates must increase and contain the requested position. A model point may itself be predicted.
- **Dictionary.** Use the zero-based `index` from the same import. [Match historical IDs by hash](HANDOVER.md#match-the-right-recording). `--method auto` compares compressed sizes. `--method basis` permits `--rank` between 1 and the number of bands. The default is 25 bands, auto selection and a tolerance of 2 dB on decoded profile RMS. The allowed dictionary tolerance range is 0–1,000 dB. See [the dictionary experiment](EXPERIMENTS.md#tone-dictionary).
- **WAVs.** `render`, `blend` and predicted filters are mono 24-bit / 44.1 kHz, with 8,192 frames at 25 bands or 16,384 at 100. `phase` requires matching rate and channel count and writes 24-bit at that rate. The second input share defaults to 0.5, the delay search to ±5 ms and gain to 1. Use `--max-lag-ms 0` for a raw blend. Reduce positive gain if clipping is refused.
