# Capture package

[Project](../README.md) · [CLI reference](../docs/CLI.md) · [Studio workflow](../docs/PLANNER.md) · [Experiments](../docs/EXPERIMENTS.md) · [Tests](../tests/README.md)

From the repository root, install [requirements.txt](requirements.txt) using Python 3.12. Run `python -m capture --help` to list commands and `python -m capture plan --help` for one command's options. The entry point is [`__main__.py`](__main__.py).

## From recordings to a score

| Commands after `python -m capture` | Purpose | Where to read |
| --- | --- | --- |
| `demo`, `simulate` | Replay public profiles or a complete archive while hiding later positions | [session.py](session.py), [replay.py](replay.py) |
| `import` | Index a WAV, folder or ZIP, record hashes and calculate profiles | [audio.py](audio.py), [library instructions](../docs/PLANNER.md#bring-another-ir-library) |
| `plan` | Read recorded slots, request a take or suggest a provisional stop | [planner.py](planner.py), [session.py](session.py) |
| `render`, `phase` | Interpolate spectral profiles or delay-align two endpoint recordings | [virtual.py](virtual.py), [phase.py](phase.py) |
| `score` | Compare a saved model with later recordings without refitting | [session.py](session.py), [scoring guide](../docs/PLANNER.md#score-a-frozen-model) |
| `dictionary`, `blend` | Compress a known library and mix normalized tones | [dictionary.py](dictionary.py), [dictionary guide](../docs/EXPERIMENTS.md#tone-dictionary) |
| `freeze`, `validate` | Bind model and exports to a trial, then score held-out WAVs | [trials.py](trials.py), [resynthesis.py](resynthesis.py), [trial guide](../docs/EXPERIMENTS.md#frozen-stereo-trials) |
| `abx` | Check private listening logs | [Listening protocol](../docs/LISTENING.md) |

For a demo or saved session use a new output directory. Other commands take a filename or print JSON. See [the command table](../docs/CLI.md#choose-a-command). Keep `decision.json` with the requested action, `model.json` with the frozen predictions and `predictions.json` with the WAV mapping. Early decisions can precede a usable model. A provisional stop is an instruction to save the model before collecting withheld measurements.

## Where to change a method

- **Classic planner** · [Planner](planner.py) and [reference-only control](control.py). Keep [the original protocol](../benchmarks/PROTOCOL.md) reproducible.
- **Experimental estimators** · [Ten-take transfer](transfer.py), [exact bounds](bounds.py), [split and detail layers](scales.py), [detail search](detail.py), [active queries](ambiguity.py) and [geometry](geometry.py).
- **Benchmark runners** · [Runner table and dependencies](../docs/REPRODUCE.md#which-replay-should-i-run). [Soundwoofer input checks](soundwoofer.py), [classic replay](replay.py), [layout audit](audit.py), [frontier](frontier.py), [library study](library_study.py) and [known-grid trial validation](validation.py). [study.py](study.py) runs the integrated checks.
- **RE2** · [engine.py](engine.py) checks the pinned adapter. [formal.py](formal.py) tests finite first-band systems. See [the scope of the checks](../docs/EXPERIMENTS.md#integrated-replay).

For new work see the [proposed data contracts](../Roadmap/specs/interfaces.md). They are design notes. The CLI help describes what is installed today.
