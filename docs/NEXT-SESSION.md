# Recording sheet for a new cabinet

[All guides](README.md) · [Adaptive session](PLANNER.md) · [Sealed WAV trial](EXPERIMENTS.md#frozen-stereo-trials)

Use this page for the original **fixed seven- and eleven-take** study. The archived [session tool](../virt/session.py) looks up specific filenames. The [capture CLI](CLI.md) reads a CSV and implements the classic, ten, split, detail and ambiguity policies. These two interfaces have different input rules.

The pilot used the Marshall MF280B speaker B and the Peavey EX412 (Slant) speaker D. Run a prospective test on an independent cabinet before adopting the reduced plan. A recording here means one microphone and position, even when multiple microphones use the same sweep.

## Freeze the layout

Choose a single speaker. Mark a repeatable straight path and record the coordinates in millimetres. Log the cabinet, speaker, room, amp chain, level, sweep, mic orientation, distance, timing reference and processing. The Soundwoofer filename coordinates were labels and their physical scale is unknown. The third label was 0 on Beta 58 and SM7B and 1 on E906 and X1A. The pilot excluded the 45-degree alternatives.

| Mic | Start · 0% | Middle · 50% | End · 100% |
|---|---|---|---|
| Beta 58 | **Beta58_000.wav** | Beta58_050.wav | **Beta58_100.wav** |
| E906 | **E906_000.wav** | E906_050.wav | E906_100.wav |
| SM7B | SM7B_000.wav | **SM7B_050.wav** | **SM7B_100.wav** |
| X1A | **X1A_000.wav** | **X1A_050.wav** | X1A_100.wav |

Seven inputs are in **bold**. The eleven-input plan uses every slot except Beta58_000.wav. These layouts are not nested. Capture all twelve during validation and let the software withhold the appropriate files.

Record additional points such as SM7B_025.wav and SM7B_075.wav, preferably for all four mics. The scorer accepts intermediate points every five percentage points. Keep repeated captures in separate folders to quantify measurement variation independently. Preserve raw originals outside Git.

## Run the two fixed plans

Place WAVs in an untracked folder named `captures` in the repository root. Supply 24-bit PCM at 44.1 kHz with one or two channels and no more than 65,536 frames per file. Use new paths for the output folders.

```sh
python -m pip install -r requirements.txt
python virt/session.py captures trial7 --plan 7
python virt/session.py captures trial11 --plan 11
```

Each command writes 84 mono demonstration filters, fitted curves and a scores.csv file. The 25-band plan renders 8,192 samples. The 100-band plan renders 16,384. The additional input files are read only after the fit. All selected input files are mandatory. With those present, any missing validation file produces an `unmeasured` row with empty comparison fields. The name `E906_050.wav` inside a trial directory denotes a synthesized filter. Keep it separate from the input file with the same name.

## Decide what the results support

1. Examine the worst **withheld** export25_db value in trial7 and the worst withheld export100_db value in trial11. The pilot target was 2 dB RMS per curve, after removing overall gain. Report both the maximum and the number of tested positions.
2. Report **intermediate** errors separately. They test physical movement between the measured labels. A blank entry has no reference. The synthesis error only checks how accurately the filter realizes the requested model curve.
3. Compare predicted, original and nearest measured responses at matched playback levels using the same dry guitar and bass takes. Randomize the labels and include repeat measurements. Log listener judgments independently of the numerical score.
4. Save the outcome even if a plan fails. If the layout changes after seeing these data, mark this cabinet as development data and use a different cabinet for the next evaluation.

## Test adaptive stopping independently

The [CSV template](../benchmarks/slots/template.csv) already matches the twelve filenames above. Use the [adaptive planner](PLANNER.md) with the same twelve slots and a separate, complete reference. Save the provisional stop and predictions before unlocking additional measurements. The cold policy stopped too early on one of the two historical cabinets. Keep the final validation captures separate from the planner.

Validate the saved decision using [the frozen-model scorer](PLANNER.md#score-a-frozen-model). It matches the held-out recordings by mic and position and leaves the original fit unchanged.

[Back to the project](../README.md) · [Prospective comparison](ROADMAP.md)
