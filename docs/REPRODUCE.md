# Reproduce the research

[All guides](README.md) · [Quick checks](../tests/README.md) · [Integrated native study](EXPERIMENTS.md#integrated-replay) · [Roadmap replays](../Roadmap/replay/README.md)

Start from the repository root with Python 3.12. Install Node.js 24 for JavaScript verification and the integrated study. Shell examples assume a POSIX shell. The reference environment used Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and Node.js 24.24.0 on Linux. Use Python with assertions enabled.

## Run from a clean checkout

A normal clone or extracted repository download includes the [original Soundwoofer ZIP](../data/soundwoofer/README.md). Leave the inner ZIP intact. The verifier reads entries directly. No separate pack download, audio setup or account is required.

```sh
python tools/reproduce.py --verify-only
python -m pip install -r capture/requirements.txt
python tools/reproduce.py
```

The first command needs only Python. It checks the ZIP, 368 WAVs in study order, both inventories and the 24 grid paths. The last command runs all six stages below with the bundled JavaScript verifier. Allow several minutes for the exhaustive pilot.

A successful default run prints `Completed Soundwoofer stages: checks, capture, live, roadmap, witnesses, pilot`. Messages about omitted native RE2, Lean and real browser checks are expected with the default command.

The runner stops at the first failure and removes temporary output. It restores the derived WAVs under `pilot/IRs/` and `virt/examples/`, both ignored by Git. If an existing WAV differs, the unpacker stops so you can inspect the local file.

| Stage | What the runner does |
| --- | --- |
| `checks` | Validate documentation, run the Python tests and ABX logic, compare fixed layouts and offline pages, remeasure the ZIP and reproduce 1,072 virtual exports and 92 simulated browser downloads. |
| `capture` | Recompute the classic, control and experimental results, both dictionary resolutions and 12 frozen studio trials. |
| `live` | Repeat 90 decisions over eight sessions with only requested WAVs available to the planner. |
| `roadmap` | Recompute the 368 simulated targets, 2,944 single-vote errors, shortening test and 156 clean or single-loss renders. IDs and counts are exact. Floating-point comparisons allow 1e-9 absolute error. |
| `witnesses` | Rebuild and check the palette and waveform certificates from [saved search candidates](../research/README.md). Solver-dependent byte differences are reported separately. |
| `pilot` | Recompute the Gram matrix, proposals, all 24,715,248 pair optima, exclusion proofs, tables and 736 stereo WAVs in an empty work directory. Check all 749 generated files against the pinned pilot manifest. |

Use `--only` to select one or more stages. Each invocation verifies the archive first. Only the pilot uses `--workers`, which defaults to three.

```sh
python tools/reproduce.py --only capture live
python tools/reproduce.py --only pilot --workers 4
```

### Which ZIP does each command read?

| Command | With no pack argument | To select another copy of the exact ZIP |
| --- | --- | --- |
| `python tools/reproduce.py` | Bundled ZIP | `--pack PATH` |
| `python tools/check_live.py` | Bundled ZIP | Positional `PATH` |
| `python tools/check.py` | Saved results. Add `--pack` for the bundled ZIP. | `--pack PATH` |
| `python -m capture.validation` | Bundled ZIP | `--pack PATH` |
| Other [capture modules](#which-replay-should-i-run) that accept `--pack` | Saved profiles. Add `--pack` for the bundled ZIP. | `--pack PATH` |

The main runner requires a path after `--pack`. An explicit missing or changed ZIP fails. Keep the bundled copy in place for the documentation and checkout tests. For other recordings, use [import and simulation](PLANNER.md#bring-another-ir-library).

### Optional checks

Add `--re2 DIR` for [native RE2](EXPERIMENTS.md#native-re2-replay) and `--lean EXE` alongside it for the eight formal handoffs. If you select stages with `--only`, include `capture` for either option. The `--browser` flag adds the [real browser checks](#check-the-witnesses-and-browser-tools) after the selected stages. After setting up all three dependencies, run

```sh
python tools/reproduce.py --re2 work/re2 --lean /path/to/lean --browser
```

The [separate RE2 preview probes](../Roadmap/replay/planning/README.md#pinned-re2-preview), [report typesetting](../research/README.md#rebuild-the-reports) and [machine timings](EXPERIMENTS.md#check-the-cost-of-the-reduced-solve) have their own procedures. Replaying these two known grids provides no new cabinet or listening data. For a quick demonstration with saved profiles, try the [demo](PLANNER.md#try-the-public-demo).

## Which replay should I run?

Use the [capture requirements](../capture/requirements.txt) for the module commands below. Each row describes a separate entry point. Unless a file is explicitly requested, the runners compare with the saved [benchmarks](../benchmarks/README.md).

| Command | What it checks | Additional inputs |
| --- | --- | --- |
| `python -m capture.replay` | Classic decisions, trajectories, hidden errors and exact fits | Node. Add `--pack` to recompute the raw phase comparisons. |
| `python -m capture.control` | Reference-only orders and the error at each fitted prefix | Public profiles |
| `python -m capture.audit` | Ten-take transfer, interval search and checked fits | Node. Optional `--pack`, `--ledger FILE` and `--re2 DIR`. The last also checks native normal blocks. |
| `python -m capture.frontier` | Split-model coefficient search, active queries and same-layout controls | Optional `--pack` and `--re2 DIR` for measured inputs and native query checks |
| `python -m capture.detail` | Three-scale search and integer margins on the selected layout | Optional `--pack` |
| `python -m capture.library_study` | 25-band dictionary | Add `--pack` for the 100-band library and `--re2 DIR` for geometry and jets. |
| `python -m capture.validation` | Twelve known-grid freeze/validate runs, resolution sweep and two extra paths | Uses the bundled ZIP by default. |
| `python -m capture.formal --re2 DIR --lean EXE` | Eight first-band systems and finite proof obligations | Native RE2 and Lean 4.37.1 |
| `python -m capture.study` | Runs the first six rows together | Node. `--pack` adds validation. `--re2 DIR` enables the native checks. `--lean EXE` with RE2 adds formal checks. |

See [ZIP selection](#which-zip-does-each-command-read) for the module defaults. Replace `DIR` with a [built checkout at the supported pin](EXPERIMENTS.md#native-re2-replay) and `EXE` with the Lean executable. Check the [combined invocation](EXPERIMENTS.md#integrated-replay) before comparing results. `capture.validation` reproduces a study. The CLI command [capture validate](CLI.md#choose-a-command) scores your own sealed trial.

For new output use `--out` instead of comparing. `capture.control` takes a new CSV filename. `capture.replay` creates a new directory. The six individual JSON runners take a directory and refuse to replace report files. The library runner writes `library.json` when run without native geometry. `capture.study` only checks existing results. The [roadmap experiments](../Roadmap/replay/README.md), original archives, pair search and browser tests run separately.

## 1. Check the preserved evidence

```sh
python tools/check.py
```

This uses only Python’s standard library and Node. It restores six ZIP collections into the two study folders. Existing identical WAVs are preserved and differing files stop the unpacker. To restore one collection alone, use `python tools/unpack.py --only positions-7`. The full `check.py` run checks both SHA-256 manifests, all 1,808 derived WAVs, the input inventories, the Gram matrix and the offline HTML build. It checks the original index, the small gain demo, finite and all-mixture results, and the mathematical certificates. This step uses the saved measurements and witnesses. It does not rerun the original 24.7 million pair fits.

Expected final line is `All requested checks passed.` The reference [RE2 log](../virt/audit/results.txt) lists the minimum counts, rejected invalid witnesses and checked programs.

## 2. Check the search over positions and the generator

```sh
python -m pip install -r requirements.txt
python tools/check.py --numeric --ui
```

The numerical replay reconstructs the layout tables and fits in a temporary directory. The UI test exercises 92 exports using a simulated DOM and measures their samples independently in NumPy. Browser behavior and listening tests remain separate. Both checks can also run individually.

The browser app is self-contained. Run `python lab/build.py` to compare against the original. Use `python lab/build.py --out my-lab.html` to write a new file from edited sources. The template and FFT renderer are [form.html](../lab/form.html) and [dsp.js](../lab/dsp.js).

## 3. Derive and verify the witnesses again

```sh
python -m pip install -r research/requirements.txt
python research/rebuild.py
```

This reconstructs the waveform witnesses, all 12 palettes, integer directions, mass bounds, branch trees and summary table. It needs Node.js for the final verifier. It starts with saved search candidates and measurements, then runs the exact checker. See [the search notes](../research/README.md) for what is regenerated. Solver tie-breaking can yield different valid witnesses on different platforms.

## 4. Replay from the original measurements

Use Python 3.12 with NumPy from `requirements.txt` and Node.js 24 for both commands. The virtual run restores the reference WAVs, then regenerates results in a temporary directory. It checks the archive digest, reconstructs the integer PCM Gram matrix, verifies full rank and spectral features, replays both grid searches, renders 1,072 files and repeats the session tests with the withheld inputs removed.

```sh
python tools/check.py --pack
```

This compares numerical output byte for byte with the reference environment. Investigate platform differences if floating-point libraries produce slightly different bytes.

The [pilot](../pilot/README.txt) exhaustively checks all source pairs. The runner copies only the historical scripts into a temporary directory, invokes them against the original ZIP and verifies the regenerated files without replacing any results in the checkout.

```sh
python tools/reproduce.py --only pilot --workers 4
```

## 5. Generate new sounds

These examples create new WAVs using the archived 25-band models and NumPy. The destination must be new. Source IDs here come from [the one-based study inventory](../virt/inventory.csv). For your own files use [the zero-based import workflow](CLI.md#quick-run-with-public-data).

```sh
python virt/generate.py --mix 33:0.6,167:0.4 --limit 2 --out blend.wav
python virt/generate.py --cab Marshall --mic SM7B --position 0.35 --out mic.wav
```

The `--limit` option selects one of the [stored palettes](../virt/palette_counts.csv). The offline app also exposes the finer 100-band mic model. To use your own captures follow [the new-session protocol](NEXT-SESSION.md).

## 6. Verify the adaptive study and browser

```sh
python -m pip install -r capture/requirements.txt
python -m unittest discover -s tests -v
python benchmarks/compare_capture_plans.py --csv comparison.csv
cmp comparison.csv benchmarks/capture_plan_comparison.csv
python -m capture.replay
python -m capture.control
python -m lab.replay
python tools/check_docs.py
python tools/check_pairs.py --workers 3
node tests/abx.mjs
```

Choose a fresh name for the comparison CSV each time. Run `python -m capture.replay --pack` to check every hash, recompute the input curves and reproduce the ten timing comparisons. The [live guide](PLANNER.md) describes the source-dependent commands.

### Check that unrecorded WAVs can be absent

```sh
python tools/check_live.py
```

This studio replay defaults to the bundled ZIP. It also accepts a path as a positional argument. The driver keeps the bank separate from the planner. It gives the live command a temporary directory, initially empty, and a separate reference when needed. Each request adds only the WAV just requested. The temporary filenames carry no pack IDs. It checks the full trajectory including every status, requested slot, risk and guard value. After the first stop the driver runs a complete ZIP simulation and compares the decision, stored model and rendered WAVs. For the four sessions with omissions it also scores the frozen model and checks the regenerated WAV error against the benchmark. All 90 decisions across the eight sessions matched, including the cold failure. The [driver](../tools/check_live.py) does not publish recordings.

### Check the witnesses and browser tools

The pair verifier repeats all 24,715,248 quadratic optimizations from the integer Gram table in temporary files and compares every result with the archived witnesses. It requires no archive, solver package or write access to the studies. The ablation in `capture.control` is exploratory and separate from the frozen sequential plan.

The [capture replay builder](../lab/replay.py) checks the generated HTML and SVG against the saved copies and all 90 steps against the trajectory. For browser tests, use a working `google-chrome` on PATH or install Chromium with Playwright as shown below. The scripts prefer `google-chrome` when present. If a broken launcher shadows Playwright’s browser, remove that launcher from PATH for the test.

```sh
python -m pip install -r requirements.txt playwright==1.56.0
# Skip this step if google-chrome is already available.
python -m playwright install chromium
python tools/test_replay_browser.py
python tools/test_abx_browser.py
```

The [download test](../tools/test_replay_browser.py) opens both IR tools without a server and remeasures 21 WAV downloads, including all 14 final omissions. The [ABX test](../tools/test_abx_browser.py) exercises both modes with synthetic pulses and reads the hidden answers to test the scoring logic. It provides no perceptual evidence.

## What continuous integration covers

The [workflow](../.github/workflows/verify.yml) runs four public jobs.

| Job | Scope |
| --- | --- |
| `study` | Checks, live decisions, roadmap simulations and research witnesses from the bundled evidence |
| `pairs` | Clean pilot regeneration from the original recordings, including all pairs and exclusion witnesses |
| `listening` | ABX logic, real browser playback with synthetic inputs, mobile and desktop layouts and WAV downloads |
| `transfer` | Release build of the pinned native worker and the capture stage with the original WAVs |

Run the Lean review separately with the pinned worker. CI cannot report a new cabinet session or a human listening result.

[Back to the project](../README.md) · [Study inputs and limitations](HANDOVER.md)
