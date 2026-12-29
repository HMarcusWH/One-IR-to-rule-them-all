# Verification tools

[Project](../README.md) · [Reproduction guide](../docs/REPRODUCE.md) · [Test guide](../tests/README.md)

Run these commands from the repository root. Start with [Python and Node setup](../docs/REPRODUCE.md). The [Soundwoofer ZIP](../data/soundwoofer/README.md) is bundled. Leave it intact.

| Task | Command | Inputs and effects |
| --- | --- | --- |
| Check the source ZIP | `python tools/reproduce.py --verify-only` | Standard library only. Check both inventories, 368 WAV hashes in study order and both grid sheets. |
| Reproduce the studies | `python tools/reproduce.py` | [Six stages](../docs/REPRODUCE.md#run-from-a-clean-checkout). Use `--only` to select stages. Add `--re2 DIR` for native checks, `--re2 DIR --lean EXE` for formal review or `--browser` for Playwright. |
| Check documentation | `python tools/check_docs.py` | Checks local paths and Markdown sections, then follows links from the project README to find unreachable guides. External URLs are skipped. |
| Check documented commands and results | `python -m unittest discover -s tests -p test_docs.py -v` | Cross-checks the [reference](../docs/CLI.md), runner table, examples and selected benchmark values. |
| Restore examples | `python tools/unpack.py --only positions-7` | Extracts one [archive](../audio/README.md) into its original study location. Omit the option for all six. |
| Check preserved research | `python tools/check.py` | Restores derived WAVs, checks manifests and replays certificates. Existing conflicting WAVs stop restoration. |
| Repeat calculations and UI exports | `python tools/check.py --numeric --ui` | Recomputes layout tables and remeasures 92 exports using a simulated browser environment. |
| Recheck all pairs | `python tools/check_pairs.py --workers 3` | Repeats 24,715,248 pair optimizations, individual exclusions and grouped exclusions from public inputs. |
| Exercise real browser pages | `python tools/test_replay_browser.py` and `python tools/test_abx_browser.py` | Requires [Playwright and a browser](../docs/REPRODUCE.md#check-the-witnesses-and-browser-tools). Uses synthetic listening inputs. |
| Simulate the studio | `python tools/check_live.py` | Uses original recordings. Makes each WAV available only when requested. |
| Recompute original features | `python tools/check.py --pack` | Verifies the source pack, measurements and regenerated outputs. |

## Checks called by the archive verifier

[check.py](check.py) calls several smaller tools. Use them individually to investigate a mismatch.

| Tool | Purpose |
| --- | --- |
| [verify_ir_limits.py](verify_ir_limits.py) | Check how many originals the pilot needs to reproduce individual waveform targets under source-count limits. With no arguments it uses the local pilot data. Its optional ZIP is the historical **results** archive. |
| [soundwoofer-demo.mjs](soundwoofer-demo.mjs) | Exercise the small synthetic gain example using the archived RE2 runtime. Run `node ../../tools/soundwoofer-demo.mjs` from [virt/RE2](../virt/RE2/). |
| [test_index.cjs](test_index.cjs) | Exercise the archived pilot index against restored WAVs. |
| [lab/build.py](../lab/build.py) | Compare the rebuilt virtual IR lab with the saved page. |

For the newer estimators use [the integrated runner](../docs/EXPERIMENTS.md#integrated-replay). For proposed work use [the research replays](../Roadmap/replay/README.md).
