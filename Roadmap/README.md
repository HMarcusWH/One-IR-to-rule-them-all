# One-IR roadmap

[Project home](../README.md) · [What's working today](../docs/README.md) · [Specifications](specs/README.md) · [Research](research/README.md) · [Replay the evidence](replay/README.md)

**First demo to build — play one riff, make eight choices, take one WAV to rehearsal.**

Loop an amp recording with the cab bypassed. Use two footswitches to choose between level-matched sounds while the band plays. The next pair changes with each vote. Compare a favorite, a new blend and the previous winner. Hear the actual pedal-length file before saving it.

**Status** · Everything in the build table is proposed. The [research scripts](replay/README.md) run today. The existing [offline lab](../lab/README.md) offers virtual placement, manual blends and a separate blind listening test. It has no adaptive preference UI. No independent cabinet session or human preference result is included.

## What already exists

Use the [command reference](../docs/CLI.md) for available operations. Today's `ambiguity` policy selects **measurements** by model disagreement. The [audition prototype](replay/audition/README.md) simulates **listener choices** with a spectral distance. The [ABX page](../docs/LISTENING.md) tests discrimination. None of these currently learns a player's preferences from a live session.

The existing [renderer](../docs/EXPERIMENTS.md#microphone-geometry) supports linear and quadratic interpolation. The existing [dictionary](../docs/EXPERIMENTS.md#tone-dictionary) accepts explicit blend weights. The roadmap adds measured placement uncertainty, automatic search and device-specific export. The [partial recovery replay](replay/planning/partial.py) checks historical layouts offline. It has no effect on a live stop.

## Pick a starting point

- **Player or producer** — start with the [listening workflow](specs/audition.md) and [tone controls](specs/tone.md). The [player research](research/musicians.md) links the ideas to specific requests.
- **Capture engineer** — the [retake planner](specs/capture.md) addresses a concrete failure. Each of nine lost takes left the fit solvable and pushed the worst WAV error above 2 dB.
- **Developer** — start with [interfaces and fixtures](specs/interfaces.md). IR20a can use local files and the existing renderer immediately. IR11 can proceed independently against the pinned RE2 snapshots.
- **Reviewer** — check [the release criteria](specs/verification.md), [RE2 scope](research/re2.md) and [independent recording plan](../docs/ROADMAP.md). The last document covers the next physical session.

## Build order

[See how the components connect](specs/README.md) · [See the merged IR00–IR10 changes](../docs/README.md#what-has-already-landed)

The IDs preserve the original IR11–IR21 plan. IR20 is split into smaller changes so the player-facing experiment can start before the entire capture project ships. Dependencies below apply to the proposed integrations. Test doubles and recorded inputs can be used earlier.

| Work | Requires | Proposed change | Evidence to accept it |
| --- | --- | --- | --- |
| [IR20a · Audition](specs/audition.md) | Current library and lab | Loop, hidden A/B, undo, keyboard and MIDI | Eight decisions present nine distinct candidates in the binary control. Rewind reproduces history. |
| [IR11 · Compatibility](specs/verification.md#ir11-compatibility) | Current and candidate RE2 builds | Isolated backend, identity checks and historical replay | Old and candidate fixtures pass on their named builds. A mixed installation is refused. |
| [IR12 · Partial recovery](specs/capture.md#ir12-recovery-per-slot) | IR11 | Per-slot decoder, blind direction and missing-anchor status | Match all 24,564 [offline outcomes](replay/planning/partial.json) through the new adapter. |
| [IR13 · Price and loss](specs/capture.md#ir13-cost-and-loss) | IR12 | Search the full twelve-slot grid with loss scenarios and explicit costs | Reproduce 217 structurally resilient layouts and all small-menu optima. |
| [IR14 · Noise](specs/capture.md#ir14-weighting-and-uncertainty) | IR12 | Weighted fitting and sensitivity of the actual detail model | Recover the equal-weight baseline and verify the layer gains. |
| [IR15 · Retakes](specs/capture.md#ir15-retake-or-continue) | IR13, IR14 | Recommend repeat, replacement, guard or stop | Revoke stale stops in all nine loss cases. |
| [IR16 · Portable evidence](specs/verification.md#ir16-portable-evidence) | IR11, IR12 | Bind sessions, receipts and rendered files to the original question | Review on another installation and reject substitutions. |
| [IR17 · All bands](specs/verification.md#ir17-all-band-replay) | IR14, IR16 | Reuse exact calculations and report proof coverage | All requested band identities checked or explicitly unresolved. |
| [IR18 · Eight takes](specs/capture.md#ir18-eight-take-study) | IR14–IR16 | Test identifiable interactions under a frozen budget | Publish the outcome even if every method fails. |
| [IR19 · Virtual microphone](specs/virtual.md#ir19-move-a-virtual-microphone) | IR14, IR16 | Record physical coordinates and estimate intermediate placements | Check geometry now and score real intermediate takes when available. |
| [IR20b · Design a tone](specs/tone.md) | IR20a, IR14, IR16 | Personal language, isolated reference, mix and constrained synthesis | Compare measured file, blend and correction on a second phrase. Virtual placement also needs IR19. |
| [IR20c · Deliver a WAV](specs/export.md) | IR20a for measured files, IR20b for synthesis | Delay, phase, bass split, mono preview and device export | Decode the final file and compare it with the intended linear path. |
| [IR20d · Personal rigs](specs/virtual.md#ir20d-personal-rigs) | IR16, IR20c | Acoustic pickup matching, room monitoring and measured rig correction | Score held-out material per instrument and output path. |
| [IR21 · Adoption](specs/verification.md#ir21-adoption) | Each feature under consideration | Paired controls, listener trials and release reporting | Publish coverage, misses, cost, uncertainty and omissions. |

## Keep the experiments distinct

| Experiment | Known evidence | Still open |
| --- | --- | --- |
| [Finding a sound](research/musicians.md#soundwoofer-feasibility-check) | Eight simulated choices reached within 0.5 dB of the best available error in 157/368 cases versus 83/368 for a fixed list. | Do players prefer the result or reach a keeper faster? |
| [Predicting a missing take](research/measurements.md) | A nine-take model passed on two known grids. None of the tested layouts stayed under 2 dB across every single loss. | Will a new cabinet transfer, and will a real retake restore the result? |
| [Exporting to hardware](specs/export.md) | A simple length cut changed 116/368 profiles by more than 2 dB. | How close is actual device playback and can a shorter fit improve it? |

Preserve the [frozen study](../benchmarks/PROTOCOL.md) and the [classic CLI](../docs/PLANNER.md) as controls. For each new PR, link the relevant section, include a failure case and update the status with a runnable command and evidence. Use the [contribution guide](../CONTRIBUTING.md) for private data and test rules.
