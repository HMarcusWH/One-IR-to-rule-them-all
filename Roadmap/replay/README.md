# Reproduce the roadmap experiments

[Roadmap](../README.md) · [Player research](../research/musicians.md) · [Capture results](../research/measurements.md) · [Supported study](../../docs/EXPERIMENTS.md#integrated-replay)

These are research scripts and saved results. They run separately from the supported capture commands. The [original recordings](../../data/soundwoofer/README.md) are bundled with One-IR. These simulations use synthetic votes. No participant logs or executable builds are included here.

## Check the published numbers

From the repository root with Python 3.12 and assertions enabled, run

```sh
python -m pip install -r capture/requirements.txt
python -B Roadmap/replay/audition/check.py
python -B Roadmap/replay/planning/check.py
```

To rerun the measured audition, vote errors, shortening and phase-template experiments, run `python tools/reproduce.py --only roadmap` from the repository root. This checks all three regenerated reports against the published results.

Both `check.py` commands use the saved results. They verify the file digests, counts and reported comparisons. To recompute the layout, recovery and sensitivity tables from public inputs, run the [roadmap tests](../../tests/test_roadmap.py).

```sh
python -m unittest discover -s tests -p test_roadmap.py -v
```

## Recompute each experiment

| Input available | What can be reproduced | Instructions |
| --- | --- | --- |
| Public grid profiles | All 4,096 masks, 24,564 hidden rows, single deletions and detail model perturbation bounds | [Grid screen](planning/README.md#baseline-and-optional-archive) |
| Original Soundwoofer ZIP | 368 family-excluded targets, 2,944 single-vote mistakes and the 2,048-sample cut | [Audition protocol](audition/README.md#reproduce-from-the-source-pack) |
| Original Soundwoofer ZIP | 12 clean and 144 single-loss phase-template renders | [Optional source replay](planning/README.md#baseline-and-optional-archive) |
| Pinned preview of RE2 and Lean | Five small designs, mic track placement, one finite proof packet and independent review | [Preview build](planning/README.md#pinned-re2-preview) |

For recomputation in a POSIX shell set the paths below from the repository root. Start the [audition procedure](audition/README.md#reproduce-from-the-source-pack) inside `"$IR/Roadmap/replay/audition"`. The [planning procedure](planning/README.md#baseline-and-optional-archive) changes to `"$KIT"` itself.

```sh
IR="$PWD"
KIT="$IR/Roadmap/replay/planning"
PACK="$IR/data/soundwoofer/early-access.zip"
RE2="/absolute/path/to/re2-preview"
```

`PACK` and `RE2` are needed only for steps using those inputs. Use the exact preview revision in the [planning notes](planning/README.md) and its matching worker. Install `python -m pip install 'pydantic>=2.11,<3'` alongside the capture dependencies for the Python handler. Keep the [supported backend](../../docs/EXPERIMENTS.md#native-re2-replay) in a different checkout.

Use temporary output directories, then compare against the stored JSON. Keep the fixture files and their `SHA256SUMS` together. A change to a research method needs its own result set and explanation. See [data terms](../../DATA_LICENSE.md) before sharing any derivatives.
