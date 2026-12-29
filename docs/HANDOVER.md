# Research handover

**29 December 2026 · Marcus Hermansson · Soundwoofer Early Access Pack**

[All guides](README.md) · [Command reference](CLI.md) · [Capture package](../capture/README.md) · [Capture study](../research/PAPER.md) · [Printable brief](../research/Soundwoofer-Capture-Study.pdf) · [Prior work](../PRIOR_ART.md) · [Next trial](ROADMAP.md)

## Code and evidence map

| Starting point | Where the work happens | How to check it |
|---|---|---|
| [Studio session](PLANNER.md) | [Commands](../capture/__main__.py), [session and scoring](../capture/session.py), [WAV import](../capture/audio.py) | [Source-pack check](../tools/check_live.py) |
| [Capture policy](../benchmarks/PROTOCOL.md) | [Online decisions](../capture/planner.py), [masked replay](../capture/replay.py), [reference-only control](../capture/control.py) | [Stopping table](../benchmarks/adaptive.csv), [all decisions](../benchmarks/trajectory.csv) |
| [Interactive replay](../lab/Capture-Replay.html) | [Builder](../lab/replay.py), [template](../lab/replay.template.html), [browser DSP](../lab/dsp.js) | [Browser download tests](../tools/test_replay_browser.py) |
| [Continuous export](PLANNER.md#render-any-point-along-a-measured-track) | [Model reader and interpolation](../capture/virtual.py), [FIR synthesis](../virt/generate.py), [delay alignment](../capture/phase.py) | [Render checks](../virt/render_checks.csv), [timing controls](../benchmarks/phase.csv) |
| [Listening protocol](LISTENING.md) | [Offline ABX](../lab/abx.html) | [Scoring tests](../tests/abx.mjs), [Chrome test](../tools/test_abx_browser.py) |
| [Transfer and detail models](EXPERIMENTS.md) | [Fixed transfer](../capture/transfer.py), [multiscale fit](../capture/scales.py), [candidate selection](../capture/ambiguity.py) | [Bound checks](../benchmarks/transfer_bounds.json), [frontier](../benchmarks/frontier.json), [detail search](../benchmarks/detail.json) |
| [Dictionary](EXPERIMENTS.md#tone-dictionary) | [Codec](../capture/dictionary.py), [library study](../capture/library_study.py) | [25 bands and geometry](../benchmarks/geometry_dictionary.json), [100 bands](../benchmarks/dictionary100.json) |
| [Sealed trials](EXPERIMENTS.md#frozen-stereo-trials) | [Trial files and ABX log scoring](../capture/trials.py), [phase templates](../capture/resynthesis.py) | [Validation driver](../capture/validation.py), [results](../benchmarks/phase_validation.json) |
| [Native checks](EXPERIMENTS.md#native-re2-replay) | [Adapter](../capture/engine.py), [formal runner](../capture/formal.py) | [Numerical diagnostics](../benchmarks/normal_blocks.json), [formal decisions](../benchmarks/formal_blocks.json) |

## Match the right recording

There are several numbering systems. A source ID, import index, grid slot and recording order can all refer to the same WAV with different numbers.

| Field | Meaning |
| --- | --- |
| `id` in the [historical inventory](../virt/inventory.csv) | One-based Soundwoofer identifier. The archived virtual lab, `virt/generate.py --mix` and `pack_id` in [held_out.csv](../benchmarks/held_out.csv) use these IDs. |
| `index` in a new `inventory.csv` | Zero-based row of an import sorted by relative path. `capture blend --indices` uses these numbers. |
| `index` in [held_out.csv](../benchmarks/held_out.csv) | Zero-based row of the study grid. Marshall E906 end is slot 5 and pack ID 336. |
| `order` in a live sheet | One-based time of acquisition. Blank means no take yet. In the historical decision tables the `order` field instead lists the ordered zero-based slot indices. |
| `predicted_006.wav`, `phase_006.wav`, `minimum_006.wav` | Sixth data row of the session sheet, independent of acquisition order. The suffix changes if the sheet is reordered. |

For the original ZIP, **58 of 368** sorted import rows differ from the historical ID minus one. For example, subtracting one from ID 21 gives 20, while the actual import index is 21. Use `wav_sha256` in the historical inventory and `sha256` in the imported one. This example follows the [dictionary import](EXPERIMENTS.md#tone-dictionary) and requires the complete original bank.

```sh
python - <<'PY'
import csv
from pathlib import Path

def read(path):
    with Path(path).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))

study = read("virt/inventory.csv")
bank = read("work/bank/inventory.csv")
index = {row["sha256"]: int(row["index"]) for row in bank}
if len(index) != len(bank) or set(index) != {row["wav_sha256"] for row in study}:
    raise ValueError("Expected the complete original bank with unique file hashes")
by_id = {int(row["id"]): index[row["wav_sha256"]] for row in study}
print("Rows in a different order", sum(i - 1 != j for i, j in by_id.items()))
print("Import index for pack ID 21", by_id[21])
PY
```

The inventory has 37 raw filename groups. [Family exclusion](../capture/library_study.py) removes three known session prefixes to give 31 name families. The two complete four-mic grids are a 24-file subset. Name families and physical sessions answer different questions.

## What to preserve

The two folders [pilot](../pilot) and [virt](../virt) contain the research snapshots. The 1,808 WAVs are grouped into [six archives](../audio) for distribution. Run `python tools/unpack.py` from the root to restore the complete original folders. Their original manifests are pinned in [tools/check.py](../tools/check.py). Treat statements in their historical readmes about the location of files as descriptions of the original runs. Each snapshot carries a copy of the same small RE2 runtime so it can be used independently.

| Milestone | What changed | Evidence |
|---|---|---|
| Feasibility | Tested an exact gain constraint on synthetic examples | [Engineering brief](Soundwoofer-RE2.pdf) and [Node demo](../tools/soundwoofer-demo.mjs) |
| Measured library | For each WAV, excluded it from the candidate library and used its samples as a fitting target. Exhausted 24,715,248 source pairs across all targets for the waveform loss | [Report](../pilot/Soundwoofer-RE2-results.pdf), [pair verifier](../pilot/replay/check.mjs), [matches](../pilot/data/matches.csv) |
| Continuous control | Accounted for waveform cancellation, certified 12 tone palettes and searched shared recording layouts at two resolutions | [Report](../virt/Soundwoofer-Virtual-IRs.pdf), [proof](../virt/audit/METHOD.md), [results](../virt/audit/results.txt) |
| New cabinet | Apply the fixed seven- and eleven-slot plans before opening the withheld measurements | [Recording sheet](NEXT-SESSION.md), [session tool](../virt/session.py) |
| Adaptive recording | Both reference-assisted runs stopped at nine of twelve. The cold plan made one false stop. The reference alone reproduced both orders. | [Planner](../capture/planner.py), [observed outcomes](../benchmarks/adaptive.csv), [control](../benchmarks/reference_control.csv) |
| Listening and timing | Align same-mic responses, compare them against raw blends, and test with local audio | [Ten timing controls](../benchmarks/phase.csv), [blind protocol](LISTENING.md) |

## Find the archived inputs and outputs

| Question | Files |
| --- | --- |
| Which sources approximate a known WAV? | [Pilot index](../pilot/index.html), [pair matches](../pilot/data/matches.csv), [spectral comparisons](../pilot/data/spectra_db.csv) and [export measurements](../pilot/data/exports.csv) |
| Which targets require their own recording? | [Individual minimum sets](../pilot/data/minimum_sets.csv), [replacements](../pilot/data/replacements.csv), [mixture proof](../virt/audit/METHOD.md) and [waveform recipes](../virt/wave_recipes.csv) |
| How do I reproduce a tone palette? | [Minimum counts](../virt/palette_counts.csv), [anchor list](../virt/anchor_list.csv), [models](../virt/models/) and [generator](../virt/generate.py) |
| Where do the fixed positions come from? | [Designs](../virt/designs.csv), [grid errors](../virt/grid_errors.csv), [resolution sweep](../virt/resolution.csv) and [position tests](../virt/position_tests.csv) |
| What came out of each renderer? | [WAV checks](../virt/render_checks.csv), [session checks](../virt/session_checks.csv) and [six derived collections](../audio/README.md) |

Use [the current reproduction guide](REPRODUCE.md) for commands from the repository root. The [pilot notes](../pilot/README.txt) and [virtual study notes](../virt/README.txt) use their respective snapshot directories as working directories.

## What follows from the evidence

- The measured stereo waveform space has rank 368 under the documented padding convention. The exact fixed-gain substitution counts concern mixtures of those vectors. A different loss, retiming or an adaptive substitution model can change the answer.
- The 25-band palette represents every convex combination of normalized dB curves. It requires the recipe for each original label. It covers a continuous mathematical family. It cannot infer an arbitrary room, speaker, angle or unseen microphone from its name.
- The mic-position study uses the only two complete matching four-mic grids chosen for this test. Within each grid, the model estimates one term per microphone and one per track position for each band. Selection used both complete grids. Numerical predictions use only the selected cells after the layout is frozen.
- Five of 612 seven-input designs passed at 25 bands. The winning seven reached 2.97 dB when refit at 100 bands. The sole passing eleven-input design at 100 bands omits the Beta 58 start position. See [layout counts](../virt/resolution.csv).
- The earlier 20% waveform result of 348 is correct for individual targets. Keeping the same recipe inside any blend needs 354. For example, the finite solution for ID 348 has 19.34% relative error alone. Mix 85% of it with 15% of ID 265 and the error reaches 20.60%.

## What the Encabulator checked

The historical JavaScript revision is [4dddfd116173ccdc715a0820f0dfdc2fdd284492](https://github.com/HMarcusWH/Riemann-Encabulator-2/tree/4dddfd116173ccdc715a0820f0dfdc2fdd284492). The [adapter](../virt/audit/re2.mjs) checks six Git blob IDs before loading them. In the virtual library study, RE2 verified 2,858 linear programs, two positive definite matrices and 50 quadratic fits, with deliberately invalid witnesses rejected.

| Included module | Role |
|---|---|
| [linear-program.mjs](../virt/RE2/companions/proof-runtime/domains/linear-program.mjs) | Minimum projection planning |
| [certificates.mjs](../virt/RE2/companions/proof-runtime/domains/certificates.mjs) | Linear and quadratic certificate checks |
| [ldl-verifier.mjs](../virt/RE2/companions/proof-runtime/ldl-verifier.mjs) | Exact matrix factor checks |
| [exact.mjs](../virt/RE2/companions/proof-runtime/exact.mjs) | Rational arithmetic and dimension limits |
| [algebra.mjs](../virt/RE2/companions/proof-runtime/domains/algebra.mjs) and [solve-square.mjs](../virt/RE2/companions/proof-runtime/domains/internal/solve-square.mjs) | Linear algebra |

The later [sequential replay](../capture/replay.py) reuses the same pinned runtime for 2,250 exact fits, 30 positive definite matrices and 30 checks of score maxima. The stopping heuristic can still be wrong.

Python supplies PCM decoding, FFT features, candidate search, counting, proofs around the supplied witnesses, grid enumeration and the reference renderer. Browser DSP is implemented separately in JavaScript. These historical checks use no acoustic simulator, neural network or Lean proof. Numerical checks do not determine audibility.

The [native adapter](../capture/engine.py) separately pins RE2 at [a699fe08](https://github.com/HMarcusWH/Riemann-Encabulator-2/tree/a699fe0810e45447ef43ecaf43ae1c18bb50af14). Its optional [Lean replay](EXPERIMENTS.md#integrated-replay) covers finite conditions, contraction and image tests on eight first-band systems. Accuracy on a new cabinet still requires measurement. The [roadmap preview](../Roadmap/research/re2.md) uses a separate experimental revision.

## Inputs and rights

The source pack contains 368 distinct WAVs. The [inventory](../virt/inventory.csv) records the source IDs and hashes. The [original ZIP](../data/soundwoofer/README.md) is stored separately from both study snapshots under `data/soundwoofer/`. For exact replay, the original ZIP SHA-256 must equal `8c674f057d0b25db90bb71682a90366ef5947c851d36472810c2c65980e4486a`.

The original pilot results ZIP had SHA-256 `7a57c377dc22afcda3fa30db8ed3602ce04361e5fe035ebfa3ed7c9badf60d26`. The virtual study ZIP had SHA-256 `aaf2a4c5cb58cd1232fa9f7acba173543e15c980bf5925b153a6921dee708f0a`. The unpacked contents are checked against the original file manifests.

Project code is available under [Apache-2.0](../LICENSE). [Data terms](../DATA_LICENSE.md) cover the separate status of the original Soundwoofer recordings and derived material. The two historical readmes have updated distribution notes and the manifests reflect those edits. The input and result bytes are unchanged.
