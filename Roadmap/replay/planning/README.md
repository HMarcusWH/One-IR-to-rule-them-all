# One-IR development replay

[All replays](../README.md) · [Roadmap](../../README.md)

29 December 2026 · Independent planning experiments for the next One-IR build

The original run used [One-IR 8b84547c](https://github.com/HMarcusWH/One-IR-to-rule-them-all/tree/8b84547c9c1315d671bd2ba9b641d1bdb063661b) and [RE2 PR 76 at 4758712d](https://github.com/HMarcusWH/Riemann-Encabulator-2/tree/4758712d73e201eaf2a4c0873d0b93f7176dea28). The later One-IR README and illustration edits through 28d72e7e leave the tested code and data unchanged. The RE2 source tree used here was 0404853b8b0e02861b9d58c61dd2f0275646a845. The development package identifies itself as 0.10.0.dev0. A newer checkout can produce different proof identities. The scripts use the Python handlers from the checkout and the matching release-mode native binary. These are targeted compatibility and design probes.

This directory contains no measured WAVs or compiled binaries. Run the scripts from trusted checkouts. Raw scores use both known Soundwoofer development grids. The target receives only the surviving rows for fitting and the other cabinet as the full reference. Threshold comparisons use a maximum of individual RMS errors, with overall level removed. Every mask is a sum of powers of two. Bit zero denotes the first listed slot. In target.json, masks are local to the eight entries in options. In results.json, masks are global. A missing feasibility result is JSON null.

## Files

| Script | Stored output | What it checks |
| --- | --- | --- |
| screen.py | results.json | All 4,096 masks classified by connectivity. Three fixed formulas scored on every connected incomplete mask. One-loss tests include the lost position. The optional phase section checks 12 clean and 144 loss-case PCM renders from the original pack. |
| partial.py | partial.json | Independent integer checks for all 24,564 hidden rows, a digest of the ordered native X08 comparison table and acoustic scores for 4,200 recoverable disconnected cases. |
| perturb.py | perturb.json | Exact squared layer gains for perturbing the nine observed curves and twelve reference curves. Synthetic directions attain each gain to numerical tolerance. |
| target.py | target.json | Five small RE2 designs, including a tight-cap refusal of feasibility. For each, the checker rejects a changed decoder. Recounts feasible masks and ties, verifies winning row identities, and scores additive and quarter-transfer predictions. Nine and twelve candidate inputs are refused by this build. |
| rail.py | rail.json | One-mic geometric example using checked jet measurements as parents, then design and replay under one erasure. Coordinates in the JSON are eighths of the path. No new audio measurements. |
| normal.py | normal-evidence.json and normal.json | Produces a joined packet or rechecks the supplied one with the producer disabled, rebuilding the original question from public grids. Only the Marshall detail-broad first bin is used. |
| check.py | Console output | Sanity checks the retained summaries, case counts, comparisons and formal scope. Use the other scripts for recomputation. |

## Baseline and optional archive

Set KIT, IR and RE2 to absolute paths for this directory and the two checkouts. Use a disposable Python 3.12 environment. The original run used Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0 on Linux. Use a fresh directory for new JSON files.

```bash
cd "$KIT"
sha256sum -c SHA256SUMS
python -B check.py
python -m pip install -r "$IR/capture/requirements.txt"
export PYTHONPATH="$IR" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONUTF8=1
OUT="$(mktemp -d)"
python -B screen.py > "$OUT/public.json"
python -B partial.py > "$OUT/partial.json"
cmp partial.json "$OUT/partial.json"
python -B perturb.py > "$OUT/perturb.json"
cmp perturb.json "$OUT/perturb.json"
python - "$OUT/public.json" <<'PY'
import json, sys
stored = json.load(open("results.json"))
stored.pop("phase_detail")
assert stored == json.load(open(sys.argv[1]))
PY
```

The public [partial recovery replay](partial.py) uses a numerical proposal followed by exact integer checks. Its comparison digest comes from a separate X08 run at [a699fe08](https://github.com/HMarcusWH/Riemann-Encabulator-2/tree/a699fe0810e45447ef43ecaf43ae1c18bb50af14). To reproduce the table, visit masks 1 through 4094, then omitted rows in ascending order. Write one ASCII line per case as `mask row blind` or `mask row squared_gain decoder`, with single spaces and an LF terminator. Use zero-based row IDs, reduced fractions including denominator 1, and comma-separated decoder coefficients in observation order. Hash the entire stream. This experiment uses the core X08 operations, which are distinct from the eight-option design search on the preview.

Use the [bundled Soundwoofer ZIP](../../../data/soundwoofer/README.md) from this checkout. This optional step checks the archive and all 368 source hashes, reconstructs the two public grids, then runs the in-memory phase-template renderer. The reference stays intact. Only the chosen target recording is discarded. The script reuses the repository's rendering functions directly. It does not simulate the CLI's stop rule or perform a new sealed session.

```bash
PACK="$IR/data/soundwoofer/early-access.zip"
python -B screen.py --pack "$PACK" > "$OUT/results.json"
cmp results.json "$OUT/results.json"
```

Portable numerical comparisons should allow the last reported decimal to vary across platforms. The clean and loss cases use actual 24-bit encoding and decoding. The 25- and 100-band renderings are separate runs.

## Pinned RE2 preview

Follow the [RE2 build instructions](https://github.com/HMarcusWH/Riemann-Encabulator-2/blob/4758712d73e201eaf2a4c0873d0b93f7176dea28/INTEGRATED-BUILD.md) for dependencies and pinned Lean 4.37.1. Set ENCABULATOR_LEAN to the full executable path. The source path below selects the same API as the planning run. These probes run separately from the supported One-IR backend.

```bash
cd "$RE2"
cargo build --locked --release --manifest-path companions/mcp/native/Cargo.toml --bin encabulator-mcp-native
export ENCABULATOR_NATIVE="$RE2/companions/mcp/native/target/release/encabulator-mcp-native"
export PYTHONPATH="$IR:$RE2/companions/mcp/src"
export LEAN_NUM_THREADS=1 LEAN_IMPORT_WORKERS=1 LEAN_STACK_SIZE_KB=65536 MALLOC_ARENA_MAX=2
python -B "$KIT/target.py" > "$OUT/target.json"
python -B "$KIT/rail.py" > "$OUT/rail.json"
cmp "$KIT/target.json" "$OUT/target.json"
cmp "$KIT/rail.json" "$OUT/rail.json"
env -u ENCABULATOR_NATIVE python -B "$KIT/normal.py" --review "$KIT/normal-evidence.json" > "$OUT/review.json"
cmp "$KIT/normal.json" "$OUT/review.json"
python -B "$KIT/normal.py" --save "$OUT/fresh-evidence.json" > "$OUT/fresh.json"
cmp "$KIT/normal.json" "$OUT/fresh.json"
```

The formal conclusion covers the named finite premises and schedules. Both translated blocks retain theorem 8.2. The acoustic scores are separate numerical experiments.
