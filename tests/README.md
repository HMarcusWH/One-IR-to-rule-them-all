# Which checks should I run?

[Project](../README.md) · [Contribution guide](../CONTRIBUTING.md) · [Verification tools](../tools/README.md) · [CI workflow](../.github/workflows/verify.yml)

From the repository root with Python 3.12 and Node.js 24, start with the following public checks.

```sh
python -m pip install -r capture/requirements.txt
python tools/check_docs.py
python -m unittest discover -s tests -v
node tests/abx.mjs
```

| If you touch… | Also run |
| --- | --- |
| Guides or CLI arguments | [test_docs.py](test_docs.py) compares the command and policy tables against the parser, parses the documented invocations without executing them, checks the research module list and verifies selected published results. Run the changed workflow as well. |
| Planner, estimator or slot ordering | `python -m capture.replay` and `python -m capture.control`. Compare the [fixed layouts](../benchmarks/README.md#fixed-layout-comparisons) too. |
| Rendered filters or study archives | `python tools/check.py --numeric --ui`. This restores [derived audio](../audio/README.md). |
| HTML or browser DSP | `python -m lab.replay` and [both real browser tests](../docs/REPRODUCE.md#check-the-witnesses-and-browser-tools). |
| Pair and exclusion witnesses | `python tools/check_pairs.py --workers 3` |
| RE2 or the experimental models | [Native study replay](../docs/EXPERIMENTS.md#integrated-replay). State whether you used original measurements and Lean. |
| Roadmap evidence | [test_roadmap.py](test_roadmap.py) runs in discovery. It checks both saved result sets and regenerates public layout, recovery and sensitivity results. [Full instructions](../Roadmap/replay/README.md) cover the private archive and preview backend. |

## Test files by area

| Area | Tests |
| --- | --- |
| Planning, WAV input, interpolation and scoring | [Capture](test_capture.py) and [sessions](test_session.py) |
| Transfer and multiscale fitting | [Ten-take transfer](test_transfer.py), [split and active decisions](test_multiscale.py), [detail](test_detail.py) |
| Geometry and compressed libraries | [Paths and dictionary](test_geometry_bank.py) |
| Frozen trials, validation and listening | [Trial files and ABX logs](test_trials.py) and [browser logic](abx.mjs) |

Automated browser checks verify playback, downloads and scoring with controlled inputs. For human results follow [the listening protocol](../docs/LISTENING.md).
