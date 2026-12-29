# One-IR · What players want to hear

29 December 2026 · [Roadmap](../README.md) · [Audition design](../specs/audition.md) · [Tone design](../specs/tone.md) · [Export](../specs/export.md) · [Personal rigs](../specs/virtual.md#ir20d-personal-rigs)

**First demo — Play one riff. Make eight choices. Take one WAV to rehearsal.**

Let the player loop a recording of their amp before the cabinet stage or use their own DI through an amp model. Put the backing mix on a separate input. Hide brands and filenames. Compare two sounds at matched loudness, keep the favorite and choose the next challenger from the player's library. Let them undo a vote, keep both or say neither. At the end, audition the winner against a tailored blend and the previous favorite, including a preview of the actual exported file.

## What musicians asked for

These are paraphrases from public player and engineering discussions. The order reflects product judgment and fit with One-IR. The sample is self-selected and English-language. It cannot measure market share, willingness to pay or which vendor has fixed a historical request.

| Player need | Evidence | What to build |
| --- | --- | --- |
| Find a usable cabinet without testing thousands of files or filling hardware slots. | [Helix, testing 1,000s](https://line6.com/support/topic/53851-testing-1000s-of-irs/) · [Quad Cortex, capacity](https://unity.neuraldsp.com/t/impulse-response-capacity/18772) · [Similar filenames](https://unity.neuraldsp.com/t/can-you-add-an-ir-to-favourites/12740) | Group near-duplicates and start from distinct sounds. Keep personal favorites per rig. Allow the player to reveal the source at any point. |
| Keep playing while comparing sounds fairly. | [Footswitch request](https://line6.com/support/topic/67563-auditioning-settings-with-a-footswitch/) · [Looped phrase](https://line6.com/support/topic/22726-best-irs/page/2/) · [Fixed-volume blending](https://unity.neuraldsp.com/t/blending-irs-with-fixed-total-volume/5540) | MIDI footswitches or keys, click-free transitions and loudness matching on the same recorded phrase. Preserve gain and headroom on export. |
| Cut through bass, drums and vocals without turning harsh. | [Producer discussion](https://www.reddit.com/r/musicproduction/comments/1lj2chk) · [Neural DSP user](https://www.reddit.com/r/NeuralDSP/comments/1j9q05f) · [Live cover band](https://www.reddit.com/r/Line6Helix/comments/1uitrcr) | Toggle solo, mix and mono without touching the backing level. Audition verse, chorus and palm mutes before choosing. Flag a balance problem when a cab change has little effect. |
| Describe the sound in musical language and move toward a reference. | [Feel and genre labels](https://www.reddit.com/r/Guitar/comments/swxqr0) · [2022 tone-match request](https://unity.neuraldsp.com/t/use-capture-to-tone-match-songs-tracks/6631) · [2026 request](https://unity.neuraldsp.com/t/tone-matching-like-axe-fx-3/23380) | Start with instructions such as “keep the pick attack, lose the fizz.” Learn the player's meaning through comparisons. Accept a user-supplied isolated reference and their own amp signal. Show the closest existing file, an editable blend and a generated correction. |
| Hear the same cab blend through a pedal with a single slot. | [Two mics in one file](https://www.reddit.com/r/pedals/comments/1bllzwu) · [Blend changes on export](https://www.reddit.com/r/GetGoodDrums/comments/1hss0fu) · [Cross-device request](https://unity.neuraldsp.com/t/help-getting-creating-an-ir-from-the-cab-block/20725) | Align delay and polarity with bypass, preview mono cancellation and render the linear chain. Replay the exported WAV against the same phrase. Show changes caused by downmix, shortening and resampling. |
| Keep bass fundamentals while adding grit and cab character. | [Bass, out of signal paths](https://www.reddit.com/r/Bass/comments/1crs8zk) · [Bass IR level mismatch](https://www.reddit.com/r/Line6Helix/comments/xfuyqg) · [Low-end loss](https://www.reddit.com/r/Hxstomp/comments/1s19d9s) | Offer clean lows and a cab-shaped upper band. Check the crossover and mono sum. A single WAV can combine linear paths from the same input. A separate clean DI before distortion requires a live split. |
| Recover the sound of their own instrument or setup. | [Own cabinet](https://www.reddit.com/r/Line6Helix/comments/rqktyb) · [Far-field curiosity](https://www.reddit.com/r/Hxstomp/comments/15y9zov) · [Acoustic pickup and mic](https://www.reddit.com/r/Logic_Studio/comments/1trl208) | Keep the guided capture planner. Add a matched pickup-and-mic workflow for acoustic guitar. Offer separate room monitoring and front-of-house exports. Avoid promises of identical sound in an unknown venue. |

## Where to compete

Products already advertise [hands-free matched-level auditioning](https://mksmixing.com/automatir), [automatic phase alignment](https://bogrendigital.com/products/irdx-studio), [reference matching](https://developdevice.com/products/ir-matchmaker-tone-capture-app), [IR generation in mix context](https://developdevice.com/products/carve-ir-context-aware-cabinet-ir-generator) and [continuous mic-position modeling](https://github.com/vessel-dsp/ConeTracer). These are vendor or project descriptions. These links document advertised features only.

The bet worth testing is a single workflow that remembers **what this player chose on this rig in this mix**, then finds a reproducible way to deliver it within the hardware limit. Keep the final sound useful without an account or a plugin instance. Save a small local recipe listing source IDs, alignment, gain, weights, optional EQ and export settings. Make edits reversible. A [study of guitar descriptions](https://arxiv.org/abs/2412.11769) found that common spectral explanations of tone words sometimes disagreed with listener judgments. Use words to seed the search and let the player teach it by ear.

## Soundwoofer feasibility check

The experiment treated each of the 368 measured responses as a hidden target and removed its entire cabinet-name family from the candidate library. There were 31 family groups. The simulated voter always chose whichever candidate was closer to the target in level-normalized, 100-band RMS dB. The search saw only the binary vote. Both methods heard nine candidates over eight comparisons.

The fixed list greedily minimized average nearest-profile distance on the available library. The adaptive method began at the same central candidate. After each vote it favored possible target profiles consistent with that answer and chose the challenger with the largest expected reduction in distance. The update used an illustrative 90/10 likelihood. No human preferences were collected.

| Result over 368 targets | Adaptive | Fixed list |
| --- | ---: | ---: |
| Selected the closest available file | 63 | 19 |
| Finished within 0.5 dB of the best available error | 157 | 83 |
| Median distance from the hidden target | 4.883 dB | 5.301 dB |
| Within 2 dB of the hidden target | 0 | 0 |

Adaptive search came closer 186 times, tied 170 and lost 12. Even exhaustive single-file search had a median error of 4.164 dB and no result within 2 dB. This task deliberately removes related cabinets. The 2 dB threshold concerns spectral shape and has no established perceptual interpretation here. The result supports testing a shortlist followed by synthesis.

**Undo matters.** Flipping one vote at each possible round produced 2,944 scenarios. Adaptive search ended within 0.5 dB of the best available error in 577. In 1,165 scenarios it had already presented a candidate that close. The gap motivates a visible history and a final rematch. The scenarios reuse the same recordings.

**Export matters.** The export test resampled each left or mono channel to 48 kHz, scaled and quantized to 16-bit, and compared its full response to a simple cut at 2,048 samples. In 116 of 368 cases, normalized 100-band RMS changed by more than 2 dB. [Line 6 documents real import constraints](https://kb.line6.com/impulse-response-irs). This separate hard-cut test is a software stress test. It does not reproduce a particular pedal's processing or establish audibility.

## What to build first

1. **Bring the listening part of IR20 forward.** Reuse the local library and playback UI. Build a blind preference task with a loop, two switches, neither, favorites and undo. Keep ABX discrimination testing separate. This can start while IR11–IR16 cover capture and review.
2. **Connect selection to synthesis.** Use RE2 to check feasible linear blends, gain bounds and reproducibility. Keep preference ranking empirical. Compare the selected measured file with a phase-aware blend and a constrained correction. Preserve the previous favorite whenever the player rejects the result.
3. **Make the export the last audition.** Check actual output samples, device format and mono compatibility. Give the player a choice between one portable WAV and a richer live chain. Keep nonlinear drive, dynamics and room monitoring separate where needed.
4. **Test with musicians before promoting it.** Counterbalance adaptive and fixed sessions with the same playing time, level and number of choices. Measure time to a keeper, blind preference on a second phrase, selection stability, undo rate and actual pedal playback. Ask whether they would use it at the next rehearsal. Keep new cabinet sessions and human listening results pending.

The [audition replay](../replay/audition/README.md) contains the numerical experiments, per-target results and reproduction steps. No audio is bundled in the replay.
