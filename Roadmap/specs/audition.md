# IR20a · Choose a sound by ear

[Roadmap](../README.md) · [Player requests](../research/musicians.md) · [Data contracts](interfaces.md) · [Replay](../replay/audition/README.md)

**Goal** · A player loops one phrase, compares sounds hands-free and keeps a favorite without scrolling through a folder. Eight binary decisions are the initial test budget. The player can stop earlier. The [simulation](../replay/audition/audition.py) is a reference for the selection rule. Building the player and testing human preference are open work.

## First playable slice

1. **Import.** Accept local IR WAVs and a dry amp output with the cabinet bypassed. For a DI recording, supply the amp stage separately. Show a bypass checklist to avoid filtering an already mic'd signal twice. Hold the source loop fixed. Offer an optional backing stem with the test guitar muted.
2. **Prepare.** Analyze uncompressed originals using the [existing band convention](../../capture/audio.py). Deduplicate identical files by hash. Give very similar profiles a common group but keep their separate phase and stereo variants available. Select a representative from each group on the first pass. Do the heavy work in a worker. Preload only the current pair and next candidates.
3. **Listen.** Convolve both candidates from the same timeline. Pre-roll the preceding loop tail before switching at a seam. Apply one static audition gain per candidate over the same non-silent passage, with common stereo gain and a shared peak ceiling. Expose measured level and a raw-level toggle. Use a short crossfade and keep playback running during votes. No microphone or MIDI access is necessary for file playback.
4. **Vote.** A and B have large accessible buttons, keyboard controls and learnable MIDI switches. Trigger once on the selected edge and ignore repeated key events. A first press auditions, a separate confirm action commits. Offer replay, tie, neither, pin, undo and finish. Hide filenames during comparison. Show full history when choosing a keeper.
5. **Leave with a result.** Return the favorite, prior favorite and a dissimilar alternative if available. Play all three at matched levels in the original loop and in a new phrase. Reveal sources on request. Store the recipe and link to [WAV delivery](export.md). Never silently replace a measured favorite with a synthesized approximation.

## Reference selection rule

Start with the uncompressed 100-band model and binary choices. Treat each library curve as one possible preferred tone. Define `D[i,j]` as RMS distance between normalized profiles i and j. Begin with uniform weights and the candidate with the smallest mean distance.

```text
For each remaining comparison
  For each unheard challenger j
    gain[j] = sum_i weight[i] * max(0, D[i,current] - D[i,j])
  Present the challenger with the largest expected gain
  For each possible preference i
    Multiply its weight by 0.9 if the vote agrees with its ordering, else 0.1
  Normalize weights and keep the chosen candidate
```

Keep the incumbent on an exact tie in the numerical control. Use stable library order to break selection ties. The recorded 90/10 update is illustrative. For the UI, skip model updates on uncertain ties, exclude both choices on neither for the current search, and let undo restore weights and eligible IDs. When no challenger remains, finish explicitly. A shuffled A/B display must not invert the preference update.

The prototype stores a dense distance matrix. For large libraries compute candidate distances in blocks with running sums. First establish exact parity on 368 profiles. Measure peak memory and time to the next pair on larger synthetic banks. Label any shortlist approximation and compare it with the complete scan.

## What to remember

Default to session-local preferences. Let a player explicitly save a profile for a guitar, tuning, amp and musical role. Keep different rigs separate. Learned adjective directions can seed later searches with consent. A new search can discard the prior. Retain the auditioned list because one bad late vote can erase a favorite. A request to forget a profile must leave source files untouched.

## Tests before release

| Layer | Required check |
| --- | --- |
| Numerical | On the frozen protocol exclude the target's entire family. Reproduce 186 wins, 170 ties and 12 losses against the fixed nine. Also replay all 2,944 single-vote flips. Reproduce the baseline before testing a new strategy. |
| State | Test a one-file bank, duplicates, exhausted pool, missing file, reversed A/B order, repeat MIDI messages, tie, neither, undo after round eight and restart from saved events. |
| Audio | A and B using the same filter must agree after gain matching. Check silence, polarity, long tails, resampling, no clipped samples, uninterrupted loops and unchanged backing level. Measure switching time on desktop and phone. |
| People | Counterbalance fixed and adaptive sessions with equal time, gain and candidate budgets. Check frozen keepers on a second phrase and record time, preference, reversals, no choice and retention at rehearsal. Log incomplete sessions. |

ABX asks whether someone can tell two sounds apart. This task asks which they prefer. Use separate files, event types, outcome tables and UI labels. See the [existing ABX protocol](../../docs/LISTENING.md).
