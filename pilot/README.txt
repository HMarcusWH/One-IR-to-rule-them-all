SOUNDWOOFER EARLY ACCESS PACK  /  RE2 RUN
29 December 2026  ·  Marcus Hermansson

START HERE
Extract this entire ZIP, then open index.html in your browser. The index is local.
Choose a reference by its file name or three-digit ID. To audition a result,
load the corresponding IRs/Wave or IRs/Tone WAV in a stereo convolution loader.
These are impulse responses, not performances. Use the same dry performance and
match playback levels. Preserve timing, both channels and the full tail. Disable
per-input normalization when rebuilding a recipe. The supplied export is already
mixed. Do not mix it with the original target when testing reconstruction.

The report and index show one run on the user-supplied Early Access Pack.
The source archive is not included. No files have been uploaded to Soundwoofer
or GitHub. Check redistribution permissions before sharing derived audio.
The included RE2 license and notice apply to the code, not to the audio.

TRY THESE
  Bass    033  Ashdown MAG 410 T Deep, SM57 A 0 0 1
          Compare Wave/033_A034_B321.wav and Tone/033_A034_B157.wav.
  Guitar  167  Marshall 1960VB, SM57 A 0 0 0
          Compare Wave/167_A243_B258.wav and Tone/167_A243_B341.wav.
  Stress  241  Rocksta Reactions Marshall 1960VB, SE4400a C 0 0 3
          The Wave and Tone blends differ by about 3.91 dB in 25-band error.
  QA      262  Rocksta Reactions Mesa Powerhouse, B5 Left A 230 200 320
          L/R correlation 0.969350. All 333 other stereo files exceed 0.99999.
          Check whether that channel difference is intentional before folding to mono.
          Separate files named Left and Right remain separate source IDs.

WHAT WAS RUN
Each original was the target once. It was excluded from its own candidate set.
This is a dictionary reconstruction test. The target samples are used for fitting.
It is not a prediction of an unseen sound from a cabinet name, mic coordinates or
a guitar recording. No dry performance or listening panel was provided.
All catalog groups are filename prefixes. Cross-group blends were allowed.
IDs are 1-based archive order. 368 unique padded stereo PCM vectors, 37 labels.
All WAVs are signed 24-bit PCM at 44,100 Hz. The 334 stereo files have 6,302 frames.
32 mono files have 3,840 frames, two mono files have 5,514. Mono was copied to
both channels and shorter files were zero-padded. All original samples were
preserved, with no delay compensation, polarity change, resampling, EQ or
amplitude normalization. The 736 output WAVs have 6,302 stereo frames.
Levels are linear. For each pair, the mix is (1 - w) A + w B, with 0 <= w <= 1.
The common weight applies to both channels. All renders round the exact rational
mix to the nearest 24-bit sample, halfway towards positive infinity, without dither.

WAVE  /  CONTINUOUS BLENDS AND EXACT CHECKS
Metric = ||mix - target||_2 / ||target||_2 over all stereo samples, including tails.
A value of 0.10 is a 10% relative error in vector length, not 10% energy error
or a measure of audibility. Single, 50/50 and variable-weight pair searches each
use their best sources. Every target has 367 eligible singles and 67,161 pairs.
The two-source fit was strictly better than its best single in all 368 cases.
The median per-target reduction was 16.64% vs the best single and 1.46% vs the
best equal pair. Medians of the errors themselves are in the report.

The adapter (replay/) reads PCM and builds the exact integer Gram matrix G.
12,604 * 2^46 is below the signed 64-bit limit. All subsequent exact objective
comparisons use BigInt or Python integers. Put D_ij = G_ii + G_jj - 2 G_ij.
For source pair i,j the squared error is
  D_ti - (D_ti + D_ij - D_tj) w + D_ij w^2.
The adapter supplies a candidate minimizer, Hessian factor and bound multipliers.
RE2 verifyConvexQuadraticMinimum checks all 24,715,248 one-dimensional optima.
The adapter ranks them using exact cross products and stores the winning
certificate for each target. Replay regenerates all losing certificates in memory.
This run uses the JavaScript proof runtime. It does not claim a Lean proof.

ANY NUMBER OF SOURCES  /  LOWER AND UPPER BOUNDS
For a target t, the numerical active-set routine proposes feasible weights
as integers with denominator L = 10^14. Let Y = L (candidate - t), where t is
the vector of target samples. Projection scores are s_j = <Y, X_j - t>.
The RE2 LP planner solves min s.w on the simplex of allowed sources.
The original LP is checked with a primal and dual witness, returning m > 0.
A second RE2 Farkas check rules out a projection <= m - 1 in these integer units.
By Cauchy-Schwarz, all allowed convex blends have squared residual >= m²/||Y||².
The feasible proposal has squared residual ||Y||²/L². The measured maximum
bracket width in relative waveform error is below 3.1e-12 over all 368 targets.
The adapter uses exact fractions for threshold decisions. Decimal displays are
rounded. Support bounds are model-specific and do not constrain arbitrary DSP.
No global optimality of the Tone metric is implied by these checks.

MINIMUM RETAINED SETS
Every omitted target must be reconstructed independently using only retained
originals. The goal is fewest original files, not fewest bytes or mix channels.
At the two example limits, 10% and 20%, the LP bounds require 364 and 342
individual originals respectively. Additional disjoint exclusions in conflicts.csv
require at least one member of each listed pair. In each row, even the first
target is impossible at the stated limit if both sources are absent. The
adapter checks disjointness and that no pair overlaps the mandatory set.
It then verifies simultaneous constructions of exactly 366 and 348 retained
files. Both feasible constructions also pass after 24-bit rounding. The minimum
is for the continuous, unrounded convex model. Other limits or transformations
could change it. These are example minimum sets, not deletion recommendations.

TONE  /  NUMERICAL COMPARISON
Separate NumPy search. A 65,536-point FFT on each channel gives complex
responses. Power in each band averages both channels and bins in the band.
The cross term is retained before taking the logarithm. This is equivalent to
summing waveforms first. The 25 centers are 1000 * 2^(k/3) Hz for k=-15..9.
Edges are a sixth octave either side. Each curve is 10 log10(mean band power)
minus the arithmetic mean across its bands. This removes a constant dB offset.
Error is RMS of differences in these centered dB curves, equally weighted.
We searched every allowed single and 19 interior weights (5%, 10%, ..., 95%)
for each distinct pair, 469,589,712 candidate pair/weight/target combinations.
We report the best 50/50 separately. This is a grid search, not a continuous
optimum or a perceptual guarantee. The 100-band diagnostic divides each coarse
band into four equal log intervals and rescores the same recipes without refitting.
It reuses the same recordings. There is no held-out listening test. Equal band
weights may overemphasize frequencies where a cabinet is quiet.
The PDF overall medians use ideal recipes. The index and example scores use
rounded output WAVs. Maximum absolute shift from rendering across either mode
is below 0.00026 dB for the 25-band metric.

DATA FILES
  inventory.csv        File names, audio format, source and analysis hashes.
  matches.csv          One row per target. IDs use inventory.csv. Fractions in
                       wave_B_exact specify w. tone_B_pct is 100*w. The single,
                       equal and wave prefixes select by waveform. tone_single,
                       tone_equal and tone select by frequency shape. hull is the
                       feasible many-source candidate. *_nrmse = fractions,
                       *_db25 and *_db100 = dB. *_export fields use rounded PCM.
  spectra_db.csv       25 centered dB points per target per recipe.
  exports.csv          SHA-256 of every exported IR, with path relative to IRs/.
  minimum_sets.csv     Bounds, construction sizes and worst replacement error.
  keep.csv             Explicit 0/1 kept and individually mandatory flags.
  replacements.csv     Exact source fractions for omitted files at each limit.
  conflicts.csv        Disjoint exclusion tests proving extra slots are required.
  gram.json            Signed integer dot products as decimal strings.
  proposals.json       Feasible many-source weights. Rows in ID order.
  certificates.json    Winning Wave QPs and supporting LP/Farkas certificates.
  exclusions.json      Extra subset tests and proposed feasible weights.
  exclusion_proofs.json  Exact supporting bounds for the exclusion tests.
  SHA256SUMS.txt       At package root. Integrity hashes exclude the manifest.

REPLAY
Tested with Python 3.12, NumPy 2.3.5 and Node.js 24.24.0. No npm dependencies.
Use a working copy. Replay regenerates data/ and IRs/ in that copy, not the
static index or report. Use the original ZIP unchanged, with SHA-256
8c674f057d0b25db90bb71682a90366ef5947c851d36472810c2c65980e4486a
From the extracted package root, run

  python replay/run.py RE2 "/path/to/Soundwoofer - Early Access Pack (1).zip" 4

The final number controls parallel Node processes. Do not use Python -O or
PYTHONOPTIMIZE because replay uses assertions. This is a fixed-pack test.
Changing archive IDs or contents requires a new run design and new subset
witnesses. Two clean runs on this system gave byte-identical result tables,
proof data and exported audio. Floating-point details may vary by platform.
The script checks rejection of corrupted QP and LP certificates. Only six
unchanged RE2 runtime files, LICENSE and NOTICE are bundled in RE2/.
Their six Git blob IDs are verified at runtime. A matching checkout may
replace the RE2 argument. The linear profile's 1,024 limit is applied with
withDimensionLimit for the LPs only. QPs use the default profile.

Repository and tested revision
https://github.com/HMarcusWH/Riemann-Encabulator-2/tree/4dddfd116173ccdc715a0820f0dfdc2fdd284492
  companions/proof-runtime/domains/certificates.mjs  lines 14 and 118
  companions/proof-runtime/domains/linear-program.mjs  line 71
  companions/proof-runtime/exact.mjs  lines 1-17
  companions/proof-runtime/ldl-verifier.mjs
  companions/proof-runtime/domains/algebra.mjs
  companions/proof-runtime/domains/internal/solve-square.mjs
