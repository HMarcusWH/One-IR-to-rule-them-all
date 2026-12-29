# Reproducing or extending the study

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

Keep the measured WAVs, unredacted logs and local outputs in `work/` or outside the checkout. Review the [data terms](DATA_LICENSE.md). A derived model can contain the tone profiles of the source recordings.

## Change the code

Run the following checks from the repository root with Python 3.12 and Node.js 24.

```sh
python -m pip install -r capture/requirements.txt
python -m unittest discover -s tests -v
python -m capture.replay
python -m capture.control
python -m lab.replay
node tests/abx.mjs
```

- For policy changes, keep the frozen policy and its evidence reproducible. Identify the new comparison separately, include a case where it fails and state which measurements it could see.
- For the interactive replay, edit [the template](lab/replay.template.html) and [builder](lab/replay.py). Run `python -m lab.replay --write` to update the self-contained HTML and the README diagram. Review the generated diff.
- For historical studies, preserve the pinned source snapshots, WAV archives and manifests. The [reproduction guide](docs/REPRODUCE.md) covers exact witnesses, numeric regeneration and browser tests.

The [verification workflow](.github/workflows/verify.yml) runs on public inputs. Only the optional checks against source recordings require the private ZIP.
