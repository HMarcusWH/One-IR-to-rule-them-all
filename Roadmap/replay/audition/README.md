# One-IR · An eight-choice experiment

[All replays](../README.md) · [Roadmap](../../README.md)

This is a numerical feasibility test. No participants or listening results are represented. The only audio inputs are measured cabinet impulse responses from the original Soundwoofer Early Access Pack. The ZIP is [bundled with One-IR](../../../data/soundwoofer/README.md).

## Recheck the tables

Run `sha256sum -c SHA256SUMS` and `python -B check.py` from this folder with NumPy installed and assertions enabled. Both operate on the stored files. The check covers scores, family exclusion, menu size and vote counts.

## Reproduce from the source pack

Use Python 3.12.16 with NumPy 2.3.5 and SciPy 1.17.0, as in the One-IR capture dependencies. The original run used [One-IR 8b84547c](https://github.com/HMarcusWH/One-IR-to-rule-them-all/tree/8b84547c9c1315d671bd2ba9b641d1bdb063661b). For this checkout, set IR to the absolute repository root. From this folder, run the following in a fresh environment.

```bash
PACK="$IR/data/soundwoofer/early-access.zip"
python -m pip install -r "$IR/capture/requirements.txt"
export PYTHONPATH="$IR" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
OUT="$(mktemp -d)"
python -B audition.py "$PACK" "$OUT/results.json"
python -B lapses.py "$PACK" "$OUT/lapses.json"
cmp results.json "$OUT/results.json"
cmp lapses.json "$OUT/lapses.json"
```

On other platforms compare numerically if values vary at the final decimal. The source loader verifies the pack and file hashes. The library used 31 cabinet-name groups from capture.library_study. These labels need not correspond to independent physical sessions.

## Measures

Each candidate profile is a normalized 100-band response from capture.audio. The RMS distance equals Euclidean distance divided by ten. Every action compares the current selection with one new candidate. The fixed nine greedily minimize average nearest error on the available library. The adaptive search begins with the same central candidate. It gives each available candidate equal prior weight as a possible preference target. Choose the unheard challenger with largest weighted sum of positive improvements, then multiply weights by 0.9 if the simulated vote agrees and 0.1 otherwise. Normalize and repeat. Ties keep the incumbent. Library index order resolves candidate-selection ties. The actual hidden curve is used for voting and scoring only.

In results.json, IDs are one-based inventory IDs, and choices gives the presentation order. The scores are absolute target errors. Subtract best_available to obtain excess error. The separate shortening_db array follows inventory order, comparing the original-length mono left channel with a 2,048-sample cut after identical resampling and quantization. It is a controlled comparison, with no simulation of a device-specific fade or other firmware behavior.

In lapses.json each comparison is flipped once per target in eight separate replays of each method. best_auditioned records the best of the nine profiles presented by adaptive search as judged with hidden information. It is an upper bound on the opportunity for recovery with a history control. The votes are synthetic and profiles do not measure dynamics, taste, room response, mix compatibility or audibility. Neither experiment trains a listener model on humans.
