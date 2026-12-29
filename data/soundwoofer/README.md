# Soundwoofer Early Access Pack

[Project](../../README.md) · [Study inventory](../../virt/inventory.csv) · [Replay guide](../../docs/REPRODUCE.md) · [Data terms](../../DATA_LICENSE.md)

[early-access.zip](early-access.zip) is the original **Soundwoofer - Early Access Pack.zip** supplied for these experiments. Only the outer filename changed. The repository stores the complete ZIP as an ordinary Git file. Cloning the repository or extracting GitHub’s repository download includes the data. Leave this inner ZIP intact.

| Property | Value |
| --- | --- |
| Size | 10,781,505 bytes |
| SHA-256 | `8c674f057d0b25db90bb71682a90366ef5947c851d36472810c2c65980e4486a` |
| Recordings | 368 distinct cabinet impulse responses, 24-bit PCM at 44.1 kHz |
| Channels | 334 stereo and 34 mono |
| Matched grids | [Marshall MF280B](../../benchmarks/slots/Marshall.csv) and [Peavey EX412](../../benchmarks/slots/Peavey.csv), 12 takes each |

## Verify or use the recordings

Run from the repository root with Python 3.12. The standard-library verifier checks the ZIP digest first, then matches every filename and SHA-256 hash in study order against both inventories. It also checks the 24 paths on the two slot sheets.

```sh
python tools/reproduce.py --verify-only
```

To index the pack and try the classic planner, use fresh output directories. The two commands read the ZIP independently. You can skip the import if you only want the simulation.

```sh
python -m pip install -r capture/requirements.txt
python -m capture import data/soundwoofer/early-access.zip work/bank
PACK="data/soundwoofer/early-access.zip"
python -m capture simulate benchmarks/slots/Marshall.csv --source "$PACK" --reference benchmarks/slots/Peavey.csv --reference-source "$PACK" --out work/marshall
```

Open `work/marshall/decision.json`. Expect `provisional_stop` after nine Marshall takes, three predictions and a maximum held-out error of **1.648 dB** at 25 bands. This run also uses all twelve Peavey recordings as its reference. The [cabinet walkthrough](../../docs/PLANNER.md#replay-the-two-soundwoofer-cabinets) shows how to reverse direction and score the saved model.

The historical study IDs start at 1 in ZIP order. The import command assigns indices from 0 in sorted path order. Match by WAV hash using the [ID mapping example](../../docs/HANDOVER.md#match-the-right-recording). Preserve names, directory prefixes and order when working with the original. Repacking identical audio changes the archive digest.

## Scope and attribution

Credit [Soundwoofer](https://soundwoofer.com/) and the contributors to the original recordings. The ZIP contains no license file. See [data terms](../../DATA_LICENSE.md) before reuse. The [six listening archives](../../audio/README.md) contain 1,808 derived WAVs. The two measured grids were used during development. Independent sessions and human listening results remain pending.
