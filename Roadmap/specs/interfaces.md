# Boundaries between the player, planner and renderer

[Roadmap](../README.md) · [Existing Python package](../../capture/README.md) · [Existing browser tools](../../lab/README.md)

This is a proposed interface, not a list of supported commands. Keep the current `one-ir/grid-v1` and `one-ir/trial-v1` readers working. Store new records in sidecars. Keep the numerical core callable headlessly so Python, browser and hardware runs share fixtures.

## Ownership

| Existing starting point | Proposed addition | Responsibility |
| --- | --- | --- |
| [audio.py](../../capture/audio.py), [dictionary.py](../../capture/dictionary.py) | `capture/library.py` | Index originals and normalized features. Link duplicate recordings, related cabinets and rendered variations without discarding provenance. |
| [ambiguity.py](../../capture/ambiguity.py), [audition prototype](../replay/audition/audition.py) | `capture/preference.py` | Select a pair from public candidates and previous votes. Keep the capture model menu separate. |
| [Browser DSP](../../lab/dsp.js), [ABX](../../lab/abx.html) | `lab/audition.html` and a local worker | Convolve a shared loop, switch blind candidates and handle UI events. ABX keeps its own protocol and logs. |
| [planner.py](../../capture/planner.py), [session.py](../../capture/session.py) | `capture/recovery.py` and `capture/retake.py` | Score available rows, replay acquisition events, compare explicit actions and request the next observation. |
| [engine.py](../../capture/engine.py), [formal.py](../../capture/formal.py) | Versioned backend workers | Verify finite inputs and outputs, return typed evidence and preserve refusals. |
| [virtual.py](../../capture/virtual.py), [resynthesis.py](../../capture/resynthesis.py) | `capture/tone.py` and `capture/device.py` | Optimize recipes, render PCM, decode the actual bytes and compare with the target. |
| [trials.py](../../capture/trials.py), [study.py](../../capture/study.py) | `capture/evidence.py` | Freeze the recipe and policy before validation. Separate private inputs from publishable summaries. |

## Data contracts

Use UTF-8 JSON with a schema version. Use integer sample indices at a declared rate, explicit channel order, linear gains unless the field names dB, and seconds for elapsed time. Reject duplicate keys, unknown versions and nonfinite numbers. Use decimal or fraction strings for exact math. Normalize only the spectral features. Preserve original PCM, level, polarity and timing separately.

| Record | Minimum fields | Invariant |
| --- | --- | --- |
| Source | ID, content digest, sample rate, frames, channels, family, provenance and measurement status | A changed file produces a different identity. A path is a local lookup hint. |
| Listening context | Rig, loop and backing digests, loop bounds, sample rate, band definition, target device and seed | Changing the rig or loop starts a new context. Record which context supplied any prior. |
| Pair and vote | Session, sequence, two candidate IDs, randomized display order, audition gains, action, previous event digest | Resolve A/B to stable IDs before learning. Undo invalidates later decisions derived from the removed vote. |
| Capture event | Session, event ID, slot, take ID, status, measurement digest, cost, predecessor and replacement ID where relevant | Only active accepted takes enter the fit. Repeats and bad takes still count toward expense. |
| Recipe | Inputs, order of operations, time offsets, polarity, weights, filter parameters, device profile, engine identity | Rebuild from source digests. Distinguish spectral interpolation from time-domain mixing. |
| Evaluation | Frozen recipe digest, candidate set digest, rule, units, observed coverage, per-target verdict, actual file digest and unresolved conditions | Withheld measurements and listener identities stay out of planning inputs. |

A minimal vote event after the UI has resolved its display order could look like this. IDs are illustrative local keys. The session table maps them to source hashes.

```json
{
  "schema": "one-ir/preference-event-v1",
  "session": "local-7",
  "sequence": 1,
  "pair": ["ir-041", "ir-126"],
  "gain_db": [-2.1, -3.4],
  "action": "choose",
  "choice": "ir-126",
  "previous": null
}
```

## First fixture

1. Build a local index using [capture import](../../docs/PLANNER.md#bring-another-ir-library). Index by digest, never by file ordering alone. Exercise a reordered folder, renamed duplicate, missing source and equal-distance tie.
2. Use synthetic filters with a known delay, polarity and tilt. Include silence and an incompatible sample rate. Assert that rejection leaves the previous session intact.
3. Save a binary vote sequence. Rebuild the same order and gains after restart. An alternate vote after undo must create a new branch of history. Keep prior recordings and recipes immutable.
4. Save the original device profile and render settings before export. Reopen the WAV and check channels, rate, length, peak and spectral error. An offline review with a missing source must describe exactly what it could verify.

The first version can use local JSON and WAV files. Keep paths, unreleased performances, preset names and listener logs in ignored `work/`. Use opt-in, redacted reports for sharing. No account or network is necessary for the listening loop.
