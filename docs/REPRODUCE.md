# Reproduce the research

Run commands from the repository root with Python 3.12 and Node.js 24 on PATH. The reference environment used Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and Node.js 24.24.0 on Linux. Use Python with assertions enabled. Keep the measured source ZIP outside Git.

## 1. Check the preserved evidence

```sh
python tools/check.py
```

This uses only Python’s standard library and Node. It restores six ZIP collections into the two study folders. Existing identical WAVs are preserved and differing files stop the unpacker. To restore one collection alone, use `python tools/unpack.py --only positions-7`. It checks both SHA-256 manifests, all 1,808 derived WAVs, the input inventories, the Gram matrix and the offline HTML build. It checks the original index, the small gain demo, finite and all-mixture results, and the mathematical certificates. This step uses the saved measurements and witnesses. It does not rerun the original 24.7 million pair fits.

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

This reconstructs the waveform witnesses, all 12 palettes, integer directions, mass bounds, branch trees and summary table. It starts with saved search candidates and measurements, then runs the exact checker. See [the search notes](../research/README.md) for what is regenerated. Solver tie-breaking can yield different valid witnesses on different platforms.

## 4. Replay from the original measurements

Supply the actual external path in place of PACK.zip. The virtual run checks the archive digest, reconstructs the integer PCM Gram matrix, verifies full rank and spectral features, replays both grid searches, renders 1,072 files and repeats the session tests with the withheld inputs removed. The following command operates in a temporary directory.

```sh
python tools/check.py --pack "/path/to/PACK.zip"
```

This compares numerical output byte for byte with the reference environment. Investigate platform differences if floating-point libraries produce slightly different bytes.

The first pilot exhaustively checks all source pairs. Run that longer reconstruction in a separate working copy because it replaces result files. Its own [readme](../pilot/README.txt) specifies the metrics and inputs. From the repository root, an example using four workers is

```sh
git worktree add --detach ../ir-pilot-replay HEAD
cd ../ir-pilot-replay
python pilot/replay/run.py pilot/RE2 "/path/to/PACK.zip" 4
python tools/check.py
```

## 5. Generate new sounds

These examples create new WAVs using the saved 25-band models. The destination must be new.

```sh
python virt/generate.py --mix 33:0.6,167:0.4 --limit 2 --out blend.wav
python virt/generate.py --cab Marshall --mic SM7B --position 0.35 --out mic.wav
```

The offline app also exposes the finer 100-band mic model. To use your own captures follow [the new-session protocol](NEXT-SESSION.md).
