# Reconstruction, prediction and the role of RE2

## What counts as a recording?

One recording is one measured mic and position on a cabinet. Several microphones might run during the same sweep. This experiment counts the resulting IRs, with no estimate of sweep time. Each label refers to an archive ID in inventory.csv. The 2 dB target is a working tolerance. There was no listening panel.

The input contains 368 distinct 24-bit / 44.1 kHz PCM responses. Of these, 334 have two channels and 6,302 frames, 32 have one channel and 3,840 frames, and two have one channel and 5,514 frames. For waveform comparisons we duplicate mono into both channels and zero-pad to 6,302 frames. We preserve timings, signs and levels. The resulting integer PCM vectors x_i give the Gram matrix G_ij = x_i · x_j. Its determinant modulo 65,537 is 7,187. Thus the original real vectors are linearly independent. Exact recovery by linear combinations of a fixed subset requires all 368.

## Tone measurements

We take 65,536-point real FFTs. For each third-octave band centered at c = 1,000 × 2^(k/3) Hz for k = −15 through 9, we average linear squared magnitudes over channels and FFT bins from c × 2^(−1/6) inclusive to c × 2^(1/6) exclusive. We convert power to decibels with 10 log10 and subtract the curve's mean in dB. At 100 bands we split each of the same bands four ways on a logarithmic axis before averaging. A common change in gain disappears. Reported RMS error is the square root of the mean of squared differences in dB, with equal weight per band. Individual band errors can exceed that RMS.

The proof and layout searches work with these numbers rounded to 0.0001 dB. The comparisons to rendered WAVs use the unrounded measurements. The metric omits phase, absolute delay, overall level, interchannel differences and detail within a band. The numerical extraction of the spectra is outside the exact certificate check.

## How many positions can be skipped?

The two comparable grids in the Växhuset Session are Marshall MF280B speaker B and Peavey EX412 (Slant) speaker D. Four mics share labels for start (0,0), middle (5,5) and end (10,10). The third coordinate is 0 for Beta 58 and SM7B, 1 for E906 and X1A. We omit the separate 45-degree captures. The labels lack independent calibration.

For a fixed cabinet and band we fit y(m,p) = a_m + b_p by ordinary least squares, with b_start fixed at zero. Each recorded mic-position pair is an edge of a graph on four mics and three positions. A unique fit to all cells requires the graph to be connected. A connected graph on seven vertices needs at least six edges. Preserving all measured curves directly, we predict only unmeasured entries from the fit. There are no learned coefficients shared between cabinets.

The program design.py checks every connected subset. It uses floating-point arithmetic to propose an inverse of the normal matrix, then checks the scaled integer identity and compares squared errors as fractions. For each budget the score is the largest RMS error across both cabinets and all omitted slots. The 12-input case is zero by convention because every target is retained. The model is refit for each layout. A larger budget can give a slightly higher optimum because the fit must use every selected capture.

| Bands | Captures per cabinet | Passing layouts at 2 dB | Worst error of best layout |
|---|---:|---:|---:|
| 25 | 6 | 0 / 432 | 2.4493 dB |
| 25 | 7 | 5 / 612 | 1.7092 dB |
| 100 | 7 | 0 / 612 | 2.7939 dB |
| 100 | 10 | 0 / 66 | 2.0582 dB |
| 100 | 11 | 1 / 12 | 1.8339 dB |

The seven chosen slots are Beta 58 start and end, E906 start, SM7B middle and end, X1A start and middle. Their IDs in that order are 331, 332, 335, 340, 339, 341 and 343 for Marshall, and 344, 345, 348, 353, 352, 354 and 356 for Peavey. Refitting that same layout at 100 bands gives 2.9680 dB. The eleven-slot plan omits only Beta 58 start.

The shared layouts were selected after seeing all 24 curves. The reported minima are retrospective and conditional on this additive model, these labels and the error metric. Choosing a seven-slot layout from Marshall alone, then fitting the corresponding seven Peavey inputs, gave a worst Peavey error of 1.71 dB. Selecting on Peavey and fitting Marshall gave 2.52 dB. Freeze the layouts before measuring a third cabinet for a prospective test.

The slider interpolates in dB from start to middle and from middle to end. A bound on three nodes also bounds the error between the two corresponding piecewise-linear curves, by the triangle inequality. Physical movement between nodes can follow a different curve. In a separate check, measure.py finds ten collinear triples matching cabinet, mic, speaker and trailing labels. Predicting an interior tone directly from two endpoints meets 2 dB in six of ten cases. These tracks overlap the grids. The oracle columns in position_tests.csv use the held-out answer to optimize a single blend weight and are only diagnostics.

## How many original profiles span the pack within tolerance?

Let T_i be the 25 integer band values for source i. The allowed target family consists of every sum of T_i with nonnegative weights totaling one. This describes geometric interpolation of normalized band powers. The retained set K must consist of original profiles. Each label has a fixed convex recipe P_i using K. Kept inputs reproduce themselves. All 368 measured labels were used to learn the recipes.

**Upper bound.** For any nonnegative weights w_i with sum one,

    ||Σ w_i (T_i − P_i)||₂ ≤ Σ w_i ||T_i − P_i||₂ ≤ max_i ||T_i − P_i||₂.

Thus it suffices to check 368 recipes to cover the continuous family. Each original is itself a permitted target. At tolerance d dB, the integer-vector Euclidean radius is r = 50,000 d. Each palette in models supplies a feasible construction. The guarantee applies to shapes before rendering. It does not cover PCM mixtures, arbitrary filters or all physically possible gear.

**Lower bound.** For a nonzero direction v and target i form the set C of original indices j satisfying

    v · (T_j − T_i) ≤ r ||v||₂.

Every feasible K must hit C. If all retained indices lie outside C, every convex combination of them has projection strictly larger than the permitted projection, contradicting Cauchy–Schwarz. The adapter computes these sets by integer comparisons and RE2 checks minimum projections on their complements.

Assign nonnegative rational masses to these required sets, with total mass at each candidate index at most one. Every feasible set of retained profiles has size at least the ceiling of the sum of those masses, by summing the hit requirements. For 1.75, 3.5, 4 and 5 dB we also branch on including or excluding indices. Each leaf proves that a requirement is impossible or supplies a fresh mass bound on the remaining indices. Both branches are verified. The resulting lower bounds equal the recipe counts at all twelve tested tolerances. The figures do not bound models with arbitrary synthetic basis vectors or nonlinear decoders.

## Preserving sample waveforms over every blend

Here the space changes to the complete PCM vectors. Each omitted original has one nonnegative unit-sum recipe in retained originals. Kept originals pass through unchanged. Define ε as the allowed relative error. For any nonnegative weights the residual norm must be at most ε times the input norm. By homogeneity it suffices to reason on the entire nonnegative cone. Relative error can increase inside this cone when components cancel.

A concrete example from the individual-file solution uses 85% of source 348 and 15% of source 265. The 348 replacement alone misses by 19.34%. With 265 unchanged, the mix misses by 20.60%. Run python audit/finite.py for the sample and the separate individual-file minima.

**Lower bound for all mixtures.** Suppose a group E of one or two sources is entirely omitted. Choose a unit-sum target t supported on E. Add a nonnegative mixture z of previously forced retained sources. Its residual is zero. For direction Y = probe − t, let m be the minimum of Y · (x_j − t) over j outside E. If m > ε ||Y||₂ ||t + z||₂, every allowed reconstruction of t is too far away even after adding the unchanged z. At least one member of E must be kept. The checks use integer comparisons after clearing scale factors. At 10%, 364 individual requirements plus two disjoint pairs force 366. At 20%, 349 individual requirements plus five disjoint pairs force 354.

**Upper bound for all mixtures.** Let X_o and X_k contain omitted and kept columns, R contain omitted residuals, and B be auxiliary columns built from kept originals. In unscaled units the certificate proves (X_o + B)ᵀ X_k is entrywise nonnegative. For any u,v ≥ 0,

    ||X_o u + X_k v||²
      = uᵀ(X_oᵀ X_o − Bᵀ B)u + ||X_k v − Bu||² + 2uᵀ(X_o + B)ᵀ X_k v
      ≥ uᵀ(X_oᵀ X_o − Bᵀ B)u.

The symmetric matrix X_oᵀ X_o − Bᵀ B − Rᵀ R / ε² is the sum of a positive definite part and an entrywise nonnegative remainder. The former is verified after positive diagonal scaling by an exact LDLᵀ factorization. The latter is checked entry by entry. Both give nonnegative quadratic forms on u ≥ 0. This proves ||Ru|| ≤ ε ||X_o u + X_k v|| for the supplied recipes. Counts are specific to fixed substitutions and exclude equalization, retiming or reoptimizing for each blend.

## Source and verification boundary

The included subset is from [Riemann Encabulator 2 at 4dddfd116173](https://github.com/HMarcusWH/Riemann-Encabulator-2/tree/4dddfd116173ccdc715a0820f0dfdc2fdd284492/companions/proof-runtime). The adapter re2.mjs verifies six Git blob IDs before loading the modules. Paths below are relative to RE2/companions/proof-runtime.

| Source | Role |
|---|---|
| domains/linear-program.mjs | Plans minimum-projection linear programs on simplices |
| domains/certificates.mjs | Checks linear and convex quadratic certificates |
| ldl-verifier.mjs | Checks exact LDLᵀ factorizations |
| exact.mjs, domains/algebra.mjs, domains/internal/solve-square.mjs | Rational arithmetic and linear algebra |

The Python adapter and offline numerical search supplied the DSP, candidate sets, separating directions, counting arguments and recipes. The preserved certificates remove the need to repeat the search. Running check.py verifies the integer and rational inequalities and calls the RE2 JavaScript runtime for 2,858 LPs, two positive definite matrices and 50 quadratic fits for the selected 25-band seven-slot design. Deliberately corrupted witnesses are tested too. The full enumeration and 100-band sensitivity analysis are separate Python checks. These are executable checks with ordinary software and floating-point acquisition stages. No Lean proof or acoustic simulator is involved.

## From shapes to WAV files

The renderer interpolates log magnitude, rolls off the extremes and forms a minimum-phase prototype using the real cepstrum. It tapers, truncates and quantizes a 24-bit mono WAV at 44.1 kHz, measures the resulting band errors and iterates. Each retained output is the best iteration encountered. Truncation and quantization are numerical operations. Listen at matched levels and check the target loader's length limit.

The 80-profile and 35-profile palettes each have 368 rendered comparisons. Their 25-band maxima are 1.99488 and 2.99958 dB respectively. When measured in 100 bands, the same exports reach 4.17255 and 4.72829 dB. The gallery also includes 168 position exports per plan. Only the original start, middle and end have physical references. check_sessions.py removes all withheld WAVs and compares exports byte for byte. It establishes independence of the fit from optional input files once the layout is frozen. The layout selection was retrospective.

The HTML tool uses a finite slider and digital exports. The continuum is a property of the parameterized model. It implies neither infinitely many distinct digital files nor infinitely many perceptually distinct sounds.
