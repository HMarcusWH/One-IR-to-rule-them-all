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

Run from the repository root with Python 3.12. This check uses the standard library. It checks the archive digest before reading any WAV, checks the ordered filenames and per-file hashes against both inventories, and verifies the paths used by both slot sheets.

```sh
python tools/reproduce.py --verify-only
```

To index all 368 files, choose a fresh output directory. To try the classic planner, give it the Marshall target and the Peavey reference.

```sh
python -m pip install -r capture/requirements.txt
python -m capture import data/soundwoofer/early-access.zip work/bank
PACK="data/soundwoofer/early-access.zip"
python -m capture simulate benchmarks/slots/Marshall.csv --source "$PACK" --reference benchmarks/slots/Peavey.csv --reference-source "$PACK" --out work/marshall
```

The simulation should request nine target recordings and predict the remaining three. Open `work/marshall/model.json` to inspect the model. For the reverse direction and scoring, see [both cabinet runs](../../docs/PLANNER.md#replay-the-two-soundwoofer-cabinets).

The historical study IDs start at 1 in ZIP order. The import command assigns indices from 0 in sorted path order. Match by WAV hash using the [ID mapping example](../../docs/HANDOVER.md). Preserve names, directory prefixes and order when working with the original. Repacking identical audio changes the archive digest.

## Scope and attribution

Credit [Soundwoofer](https://soundwoofer.com/) and the contributors to the original recordings. The ZIP contains no license file. See [data terms](../../DATA_LICENSE.md) before reuse. The [six listening archives](../../audio/README.md) contain 1,808 derived WAVs. The two measured grids were used during development. Independent sessions and human listening results remain pending.
