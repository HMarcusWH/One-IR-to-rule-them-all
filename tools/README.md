# Verification tools

[Project](../README.md) · [Reproduction guide](../docs/REPRODUCE.md) · [Test guide](../tests/README.md)

Run these commands from the repository root. Start with [Python and Node setup](../docs/REPRODUCE.md). Keep the original Soundwoofer ZIP outside the repository.

| Task | Command | Inputs and effects |
| --- | --- | --- |
| Check documentation | `python tools/check_docs.py` | Resolves local paths and Markdown section links, including the nested roadmap. No network. |
| Restore examples | `python tools/unpack.py --only positions-7` | Extracts one [archive](../audio/README.md) into its original study location. Omit the option for all six. |
| Check preserved research | `python tools/check.py` | Restores derived WAVs, checks manifests and replays certificates. Existing conflicting WAVs stop restoration. |
| Repeat calculations and UI exports | `python tools/check.py --numeric --ui` | Recomputes layout tables and remeasures 92 exports using a simulated browser environment. |
| Recheck all pairs | `python tools/check_pairs.py --workers 3` | Repeats 24,715,248 pair optimizations, individual exclusions and grouped exclusions from public inputs. |
| Exercise real browser pages | `python tools/test_replay_browser.py` and `python tools/test_abx_browser.py` | Requires [Playwright and a browser](../docs/REPRODUCE.md#check-the-witnesses-and-browser-tools). Uses synthetic listening inputs. |
| Simulate the studio | `python tools/check_live.py /path/to/pack.zip` | Uses original recordings. Makes each WAV available only when requested. |
| Recompute original features | `python tools/check.py --pack /path/to/pack.zip` | Verifies the source pack, measurements and regenerated outputs. |

For the newer estimators use [the integrated runner](../docs/EXPERIMENTS.md#integrated-replay). For proposed work use [the research replays](../Roadmap/replay/README.md).
