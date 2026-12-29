# Reproduce the research

[All guides](README.md) · [Quick checks](../tests/README.md) · [Integrated native study](EXPERIMENTS.md#integrated-replay) · [Roadmap replays](../Roadmap/replay/README.md)

Start from the repository root with Python 3.12. Install Node.js 24 for JavaScript verification and the integrated study. Shell examples assume a POSIX shell. The reference environment used Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and Node.js 24.24.0 on Linux. Use Python with assertions enabled. Keep the measured source ZIP outside Git.

For a first run without the private pack, follow [the public demo](PLANNER.md#try-the-public-demo). The checks below are independent. The [verification workflow](../.github/workflows/verify.yml) runs the public checks from a fresh checkout.

## Which replay should I run?

Use the [capture requirements](../capture/requirements.txt) for the module commands below. Each row describes a separate entry point. Unless a file is explicitly requested, the runners compare with the saved [benchmarks](../benchmarks/README.md).

| Command | What it checks | Additional inputs |
| --- | --- | --- |
| `python -m capture.replay` | Classic decisions, trajectories, hidden errors and exact fits | Node. Add `--pack ZIP` to recompute the raw phase comparisons. |
| `python -m capture.control` | Reference-only orders and the error at each fitted prefix | Public profiles |
| `python -m capture.audit` | Ten-take transfer, interval search and checked fits | Node. Optional `--pack ZIP`, `--ledger FILE` and `--re2 DIR`. The last also checks native normal blocks. |
| `python -m capture.frontier` | Split-model coefficient search, active queries and same-layout controls | Optional `--pack ZIP` and `--re2 DIR` for measured inputs and native query checks |
| `python -m capture.detail` | Three-scale search and integer margins on the selected layout | Optional `--pack ZIP` |
| `python -m capture.library_study --re2 DIR` | Geometry, jet tests and 25-band dictionary | Native RE2. Add `--pack ZIP` for 100-band library results. |
| `python -m capture.validation --pack ZIP` | Twelve known-grid freeze/validate runs, resolution sweep and two extra paths | Original ZIP |
| `python -m capture.formal --re2 DIR --lean EXE` | Eight first-band systems and finite proof obligations | Native RE2 and Lean 4.37.1 |
| `python -m capture.study --re2 DIR` | Runs the first six rows together | Node and native RE2. `--pack ZIP` also runs validation. `--lean EXE` also runs formal checks. |

Replace `ZIP` with the absolute path to the [original archive](HANDOVER.md#inputs-and-rights), `DIR` with a [built checkout at the supported pin](EXPERIMENTS.md#native-re2-replay) and `EXE` with the Lean executable. Check the [combined invocation](EXPERIMENTS.md#integrated-replay) before comparing results. `capture.validation` reproduces a study. The CLI command [capture validate](CLI.md#choose-a-command) scores your own sealed trial.

For new output use `--out` instead of comparing. `capture.control` takes a new CSV filename. `capture.replay` creates a new directory. The six individual JSON runners take a directory and refuse to replace report files. `capture.study` only checks existing results. The [roadmap experiments](../Roadmap/replay/README.md), original archives, pair search and browser tests run separately.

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

Supply the actual external path in place of PACK.zip. The virtual run checks the archive digest, reconstructs the integer PCM Gram matrix, verifies full rank and spectral features, replays both grid searches, renders 1,072 files and repeats the session tests with the withheld inputs removed. The following command operates in a temporary directory.

```sh
python tools/check.py --pack "/path/to/PACK.zip"
```

This compares numerical output byte for byte with the reference environment. Investigate platform differences if floating-point libraries produce slightly different bytes.

The first pilot exhaustively checks all source pairs. Install `requirements.txt` and have Node.js 24 available. Run this longer reconstruction in a separate working copy because it replaces result files. The example uses a Git checkout. If you downloaded a ZIP, extract a second copy and run the two Python commands there. Its own [readme](../pilot/README.txt) specifies the metrics and inputs. From the repository root, an example using four workers is

```sh
git worktree add --detach ../ir-pilot-replay HEAD
(
  cd ../ir-pilot-replay || exit 1
  python pilot/replay/run.py pilot/RE2 "/path/to/PACK.zip" 4 && python tools/check.py
)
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

Choose a fresh name for the comparison CSV each time. The unmodified source ZIP is optional. With it, run `python -m capture.replay --pack "/path/to/PACK.zip"` to check every hash, recompute the input curves and reproduce the ten timing comparisons. The [live guide](PLANNER.md) describes the source-dependent commands.

### Check that unrecorded WAVs can be absent

```sh
python tools/check_live.py "/path/to/PACK.zip"
```

This optional studio replay uses the original ZIP in a separate driver. It gives the live command a temporary directory, initially empty, and a separate reference when needed. Each request adds only the WAV just requested. The temporary filenames carry no pack IDs. It checks the full trajectory including every status, requested slot, risk and guard value. After the first stop the driver runs a complete ZIP simulation and compares the decision, stored model and rendered WAVs. For the four sessions with omissions it also scores the frozen model and checks the regenerated WAV error against the benchmark. All 90 decisions across the eight sessions matched, including the cold failure. The [driver](../tools/check_live.py) does not publish recordings.

### Check the witnesses and browser tools

The pair verifier repeats all 24,715,248 quadratic optimizations from the integer Gram table in temporary files and compares every result with the archived witnesses. It requires no archive, solver package or write access to the studies. The ablation in `capture.control` is exploratory and separate from the frozen sequential plan.

The [capture replay builder](../lab/replay.py) compares the generated HTML and SVG with the checked-in copies, checking all 90 steps against the trajectory. The browser checks below use `google-chrome` on PATH or the Chromium build installed for Playwright. If needed, install Chromium with `python -m playwright install chromium` after installing Playwright.

```sh
python -m pip install playwright==1.56.0
python tools/test_replay_browser.py
python tools/test_abx_browser.py
```

The [download test](../tools/test_replay_browser.py) opens both IR tools without a server and remeasures 21 WAV downloads, including all 14 final omissions. The [ABX test](../tools/test_abx_browser.py) exercises both modes with synthetic pulses and reads the hidden answers to test the scoring logic. It provides no perceptual evidence.

## What continuous integration covers

The [workflow](../.github/workflows/verify.yml) runs four public jobs.

| Job | Scope |
| --- | --- |
| `study` | Markdown links, Python tests, fixed and classic tables, replay page, manifests, regenerated layouts and simulated DSP downloads |
| `pairs` | All source pairs and the individual and grouped exclusion witnesses |
| `listening` | ABX logic, real browser playback with synthetic inputs, mobile and desktop layouts and WAV downloads |
| `transfer` | Release build of the pinned native worker and the public `capture.study` run |

Check source-pack remeasurement, Lean review and [research witness regeneration](../research/README.md#rebuild-the-research-snapshot) separately. CI cannot report a new cabinet session or a human listening result.

[Back to the project](../README.md) · [Study inputs and limitations](HANDOVER.md)
