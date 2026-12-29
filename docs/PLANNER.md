# A capture session with the planner

Use Python 3.12 from the repository root. Start a new folder for each run. Keep source audio, logs and private takes under the ignored `work/` folder or outside the checkout.

```sh
python -m pip install -r capture/requirements.txt
mkdir -p work/target
cp benchmarks/slots/template.csv work/target.csv
python -m capture plan work/target.csv
```

## In the studio

1. Prepare one row per intended mic and position. The example uses four mics and three positions. Change those labels to match the real setup. A slot identifies one response, even if several mics share a sweep. Preserve the row order throughout a session.
2. With a previous complete, comparable cabinet, use the reference flags below **on every invocation, including the first**. Its sheet needs the same microphone and position pairs. Keep that reference separate from the target. Without it, the first command above starts a cold session.
3. Record the suggested `next_slot`. Put its WAV in `work/target` and enter 1 in the `order` column on the matching row of `work/target.csv`. Repeat with 2, 3 and so on. Only WAVs with recorded order numbers are opened. Keep unrecorded orders blank. Use each WAV once. A CSV can point to nested paths with forward slashes.
4. Save the decision and render any missing tone profiles with `--out` and a fresh destination. The output names use **one-based CSV row numbers**, excluding the header. See `predictions.json` for the exact labels and scores. The renderer makes mono 24-bit / 44.1 kHz filters, regardless of the input format. It fits spectral shape and does not restore measured gain or timing.

```sh
# Transfer, with a complete case in work/reference and its own sheet
python -m capture plan work/target.csv --source work/target \
  --reference work/reference.csv --reference-source work/reference

# Cold, for example after entering the eighth recording
python -m capture plan work/target.csv --source work/target --out work/cold-step8
```

Use `--bands 100` for finer features. The default is 25. Set the tolerance with `--tolerance 2` in dB RMS. Hold both settings fixed. A score estimates risk for one missing position. It has no coverage guarantee. The `synthesis_error_db` field measures the difference between the requested curve and the exported filter. Only a separate physical measurement can establish reconstruction error.

| Decision | Session action |
|---|---|
| seed | Capture the requested slot to identify the additive model and estimate residuals. |
| measure | Record the highest-scored missing slot. |
| guard | Record this slot to challenge the tentative stopping decision. |
| provisional_stop | Save predictions before touching the missing slots. In validation, still record and score every remaining position. |
| complete | All slots are measured. No held-out error exists. |

The seed search is exhaustive up to 5,000 candidate subsets. Larger graphs use a greedy geometry-based seed. The grid must connect all microphone and position labels. With one mic alone the categorical design cannot infer an unobserved position. The [frozen policy](../benchmarks/PROTOCOL.md) describes the model and the holdback rule. Do not use a target as its own calibration source.

## Replay the two Soundwoofer cabinets

Replace the ZIP path. The file names in the supplied sheets are exact names inside this archive. Simulation ignores the order column. It requests individual target recordings until a final decision, then reads the remaining target WAVs to score the predictions.

```sh
PACK="/path/to/Soundwoofer.zip"
python -m capture simulate benchmarks/slots/Marshall.csv --source "$PACK" \
  --reference benchmarks/slots/Peavey.csv --reference-source "$PACK" --out work/marshall
python -m capture simulate benchmarks/slots/Peavey.csv --source "$PACK" \
  --reference benchmarks/slots/Marshall.csv --reference-source "$PACK" --out work/peavey
python -m capture.replay --pack "$PACK"
```

The last command checks all 368 source hashes, both measured grids, both policies and resolutions, all four CSVs and the RE2 certificates. Without `--pack` the saved features suffice for every adaptive row. Node.js 24 is required for verification only. Use `--out work/new-replay` to write fresh CSVs.

## Render any point along a measured track

When the planner has a fitted grid, `--out` saves `model.json`. Its profiles mark which slots were measured. The model excludes the withheld responses even in simulation. Move the model to another computer with this repository and NumPy to render new positions without opening the pack.

```sh
python -m capture render work/marshall/model.json --mic E906 \
  --position 0.375 --out work/mic375.wav
```

By default, start, middle and end are mapped to 0, 0.5 and 1. Supply another path explicitly with `--path inner centre rim --coordinates 0 30 80 --position 42` when you have documented those positions in millimetres. Use at least two slots for the same mic. The tool linearly interpolates the neighboring dB profiles and rejects extrapolation. Intermediate values are virtual tones. A grid error does not establish accuracy between its positions.

## Bring another IR library

```sh
python -m capture import path/to/pack.zip work/my-index
```

Give a single WAV, directory or ZIP with unique entries. Supported inputs include mono or stereo PCM and IEEE float WAVs. The sample rate must cover the upper band edge near 9 kHz. Zero-power bands, silent audio and nonfinite numbers are rejected. The output inventory records filenames, hashes and channel counts. Its zero-based row indices address the arrays `db25` and `db100` in `profiles.npz`.

Copy the inventory, select a single comparable grid, and fill in mic and position labels yourself. Match positions by physical setup. A filename alone cannot identify geometry. Use `simulate` with that sheet and the same original ZIP or directory. Import supports arbitrary libraries. Sparse capture requires repeated positions across mics.

## Test arrival time separately

```sh
python -m capture phase start.wav end.wav work/half.wav --weight 0.5
```

Supply matched sample rates and channel counts. The default correlation window is ±5 ms. A common fractional delay preserves each input’s interchannel timing while shifting both endpoints toward the requested arrival. The output is cropped to the longer input and quantized to 24-bit. Use `--max-lag-ms 0` for the raw control or `--gain 0.8` for headroom. Multiple correlation peaks, reflections and opposite polarity can mislead this estimator. This is a separate two-endpoint experiment and requires both endpoints on the same mic.
