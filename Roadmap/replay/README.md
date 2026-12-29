# Reproduce the roadmap experiments

[Roadmap](../README.md) · [Player research](../research/musicians.md) · [Capture results](../research/measurements.md) · [Supported study](../../docs/EXPERIMENTS.md#integrated-replay)

These are research scripts and saved results. They run separately from the supported capture commands. No private recordings, participant logs or executable builds are included here.

## Check the published numbers

From the repository root with Python 3.12 and assertions enabled, run

```sh
python -m pip install -r capture/requirements.txt
python -B Roadmap/replay/audition/check.py
python -B Roadmap/replay/planning/check.py
```

Both checks use the saved results. They verify the file digests, counts and reported comparisons. To recompute the layout, recovery and sensitivity tables from public inputs, run the [roadmap tests](../../tests/test_roadmap.py).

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

Use temporary output directories, then compare against the stored JSON. Keep the fixture files and their `SHA256SUMS` together. A change to a research method needs its own result set and explanation. See [data terms](../../DATA_LICENSE.md) before sharing any derivatives.
