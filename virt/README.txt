SOUNDWOOFER   /   VIRTUAL CABINET IRs
Early Access Pack   ·   RE2 experiment   ·   29 December 2026

START HERE

Open Soundwoofer-IR-Lab.html locally in a modern browser. It works offline.
Choose a cabinet, mic and recording plan, move the slider and export a WAV.
In Tone blend mode choose any two source labels and a profile budget. The
default uses 80 profiles. Each export is a new mono, 24-bit / 44.1 kHz filter.
Try the WAV in a convolution loader and compare at matched playback levels.
A loader that resamples or truncates the file can change the measured result.

The four-page PDF gives the recording plan and the results. The 2 dB threshold
is an engineering target chosen for this experiment. No listening test has
established perceptual equivalence. There are two separate ways to use the work.

1   PLAN A RECORDING SESSION

For each cabinet choose one speaker. Use the same mic geometry, distance,
angle and measurement chain for each specified slot. The original filenames
indicate the track coordinates (0,0), (5,5) and (10,10). Treat them as labels.
Their physical scale is unknown. The third label is 0 for Beta 58 and SM7B,
1 for E906 and X1A. Exclude the 45-degree alternatives.

Create a folder such as "captures". For the seven-capture plan, supply
these filenames, matching case, as mono or stereo 24-bit 44.1 kHz PCM WAVs.

                      Start          Middle          End
Beta 58               Beta58_000.wav                 Beta58_100.wav
E906                  E906_000.wav
SM7B                                 SM7B_050.wav    SM7B_100.wav
X1A                   X1A_000.wav    X1A_050.wav

For the eleven-capture plan, supply every combination of those four mic
names and 000, 050 and 100 except Beta58_000.wav. This plan uses a different
subset. No seven-slot layout passing the two-cabinet test is nested in it.

For a new cabinet, first measure all 12 and a few extra positions. Include
extra measurements as e.g. SM7B_025.wav or SM7B_075.wav, on the 5% grid.
Use separate new output folders for the two commands below.

    python session.py captures trial7 --plan 7
    python session.py captures trial11 --plan 11

Both runs use only the fixed slots for the fit. Other input files serve
exclusively for scoring. Each run produces 84 new WAVs, a profiles.json file
and scores.csv. Filenames use percentage points. Plan 7 renders 25 bands in
8,192 samples. Plan 11 renders 100 bands in 16,384 samples. Both measure the
export against available references on both scales. A blank score means
there was no measured reference. Keep original files in a separate folder.

Examine the 'withheld' and 'intermediate' rows. For plan 7 inspect export25_db
and for plan 11 inspect export100_db. Look at the largest error first. The
fitted grid is a pilot on two cabinets. Do not infer the result for a third
cabinet, different mic, room or angle. Retain the originals for phase,
timing, stereo and reflection detail. The pack supplies no repeatability data.

2   BUILD A CONTINUOUS TONE CONTROL

The profiles in models/tone_*.json are original 25-band shapes plus fitted
recipes for all 368 labels. All 368 measured shapes were used to determine
the recipes. The model extends to any nonnegative blend of labels with
weights totaling one. The number in each filename is the tolerance in
hundredths of a dB. The following commands need NumPy and new output paths.

    python generate.py --mix 33:0.6,167:0.4 --limit 2 --out blend.wav
    python generate.py --cab Marshall --mic SM7B --position 0.35 --out mic.wav

The first command works with generate.py and models/tone_200.json alone.
The second uses models/grid.json, the seven-capture model. Positions range
from 0 to 1. The HTML also includes the eleven-capture model and all palettes.

WHAT IS INCLUDED

1,072 synthesized WAVs are in examples. Original source recordings are
excluded. All examples use the same normalized peak, 90% of full scale.

  palette_200         368 synthesized targets using 80 retained profiles
  palette_300         368 synthesized targets using 35 retained profiles
  positions           168 exports from the seven-capture models
  positions_100bands  168 exports from the eleven-capture models

inventory.csv maps one-based archive IDs to original WAVs. anchor_list.csv
identifies retained profiles. palette_counts.csv gives optimal counts.
designs.csv and resolution.csv summarize the layout search. Slots are
zero-based, ordered by row in the table above and then left to right.
grid_errors.csv covers both layout transfer directions. position_tests.csv
checks simple two-endpoint interpolation. session_checks.csv compares plans
and render_checks.csv includes 80 additional sampled blends. wave_recipes.csv
gives the separate, phase-sensitive waveform substitutions.
audit/METHOD.md explains the mathematical claims and scope.

REPLAY

Tested with Python 3.12.16, NumPy 2.3.5 and Node.js 24.24.0. Use normal
Python with assertions enabled. Start from the extracted directory. The
first command needs only standard Python and Node. It checks the supplied
certificates using the included RE2 runtime. It does not rerun the exploratory
numerical search. The other commands require NumPy.

    python audit/check.py
    python audit/finite.py
    python design.py
    python resolution.py
    python audit/test_render.py

The last command checks the HTML export logic in Node using a simulated DOM
and remeasures the exported samples with NumPy. Browser download permissions
and visual layout are outside this test.

For a full replay use a working copy. These programs rewrite generated CSVs,
model data and examples. Replace PACK.zip with the unchanged original archive.

    python measure.py "PACK.zip"
    python design.py
    python resolution.py "PACK.zip"
    python compile_lists.py
    python audit/check.py
    python audit/finite.py
    python validate.py "PACK.zip"
    python check_sessions.py "PACK.zip"

Original archive SHA-256
8c674f057d0b25db90bb71682a90366ef5947c851d36472810c2c65980e4486a

The replay must use the exact uploaded ZIP, including file ordering. The
new-session tool accepts other captures independently of the ZIP.
RE2/LICENSE and RE2/NOTICE accompany the unmodified runtime subset.
This private research package does not confer redistribution rights to
Soundwoofer material.
