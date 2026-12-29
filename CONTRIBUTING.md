# Reproducing or extending the study

[Project](README.md) · [Repository map](docs/README.md#repository-map) · [Build order](Roadmap/README.md#build-order) · [Test guide](tests/README.md)

The most useful contribution is a recording session on an independent guitar or bass cabinet. A failed prediction is valuable evidence. Share a result table, method and exact revision so a reviewer can interpret the numbers.

## Report a session

1. Read the [validation plan](docs/ROADMAP.md) and [studio guide](docs/PLANNER.md). Choose the reference, comparison methods, tolerance and frequency resolution before opening the target recordings.
2. Save the original stopping decision and model. Measure every omitted position, then run `python -m capture score` on that model. Keep a complete grid distinct from a pass. Report intermediate positions and repeatability separately.
3. Include the following details in a GitHub issue or pull request. Remove participant identifiers, private paths and any recordings or models you lack permission to share.

| Item | Include |
|---|---|
| Setup | Cabinet, speaker, instrument, microphones, room, gain, timing, coordinates, angle and units |
| Design | Commit, reference and its cost, policy, resolution, tolerance and any deviations |
| Session | Ordered slots, requested guard, recording count, sweeps and elapsed time if measured |
| Evaluation | Number withheld, maximum and individual errors, rendered WAV errors, failures and model digest |
| Listening | Preselected comparisons, controls, number of participants, all outcomes and limitations |

Leave the [bundled source ZIP](data/soundwoofer/README.md) unchanged. Keep your own measured WAVs, unredacted logs and local outputs in `work/` or outside the checkout. Review the [data terms](DATA_LICENSE.md). A derived model can contain the tone profiles of the source recordings.

## Propose a feature

Start from the [build specifications](Roadmap/README.md). Name the milestone and its prerequisites, show a small passing example and a failure, and link to a replayable result. Keep prototypes in the roadmap distinct from supported commands in the [studio guide](docs/PLANNER.md). When a feature ships, update both its status and the relevant user guide.

## Keep the guides in sync

- Update [the command reference](docs/CLI.md) for a new option or policy. Include a parseable command in a shell example. Add a research entry point to [the runner table](docs/REPRODUCE.md#which-replay-should-i-run) with its requirements and outputs.
- For a new result, link the underlying table from [the benchmark index](benchmarks/README.md). Give the number of cases, withheld set, frequency resolution and whether the score refers to a model or a decoded WAV. Label simulations, development measurements and independent sessions separately.
- Link every new guide from a reachable page. Run `python tools/check_docs.py` and `python -m unittest discover -s tests -p test_docs.py -v`. These checks cover local navigation, parser examples and selected numerical claims. Also exercise the actual commands you changed in a fresh directory.

Preserve existing links, the paths of the two [research snapshots](docs/HANDOVER.md#what-to-preserve) and the original WAV archives. Use a new result set for a new method.

## Change the code

Run the following checks from the repository root with Python 3.12 and Node.js 24.

```sh
python -m pip install -r capture/requirements.txt
python tools/check_docs.py
python -m unittest discover -s tests -v
python -m capture.replay
python -m capture.control
python -m lab.replay
node tests/abx.mjs
```

- For policy changes, keep the frozen policy and its evidence reproducible. Identify the new comparison separately, include a case where it fails and state which measurements it could see.
- For the interactive replay, edit [the template](lab/replay.template.html) and [builder](lab/replay.py). Run `python -m lab.replay --write` to update the self-contained HTML and the README diagram. Review the generated diff.
- For historical studies, preserve the pinned source snapshots, WAV archives and manifests. The [reproduction guide](docs/REPRODUCE.md) covers exact witnesses, numeric regeneration and browser tests.

The [verification workflow](.github/workflows/verify.yml) remeasures the bundled recordings, rebuilds the pilot and research witnesses, and runs native RE2 and browser checks. See [CI coverage](docs/REPRODUCE.md#what-continuous-integration-covers) for the four jobs. [Lean review](docs/EXPERIMENTS.md#integrated-replay) runs separately.
