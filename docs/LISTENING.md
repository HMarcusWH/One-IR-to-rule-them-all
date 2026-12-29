# A blind comparison of one physical and one predicted response

Download [abx.html](../lab/abx.html) and open it locally in a modern desktop browser. There is no server or signup. Use your own audio. The utility has no network dependencies and emits a JSON trial log on request. The log contains filenames, which may identify a participant. Keep it private.

## Choose a comparison in advance

1. Choose a withheld slot, a short dry performance, the processing chain, the monitoring level and the listener pool. Keep the final prediction frozen before reading the held-out measurement. A useful stress test is Marshall E906 end, pack ID 336. For the [transfer example](PLANNER.md#replay-the-two-soundwoofer-cabinets), pair that measurement with `work/marshall/predicted_006.wav`. Also test the cold failure on the Marshall SM7B end, ID 339.
2. Use **One dry take through two cabinet IRs** to convolve the same input with both filters. The browser decodes to its audio context rate, disables automatic IR normalization, pads both outputs to a common length, and applies one gain per output to match whole-clip RMS while capping the sample peak at 0.8. RMS matching does not guarantee equal perceived loudness. Timing, stereo or tail differences can be audible. To test tone alone, prepare both files with matching channel layout, onset, length and processing before loading.
3. Alternatively, bounce two matching clips through your normal signal chain. Use **Two previously rendered clips**. Use precisely the same audio excerpt and decoded frame count. A recording repeated twice is a useful negative control. Include a separate obvious positive control to confirm the signal chain works.
4. Hand the session to the listener. File identities are randomly assigned to A and B once per session. A fresh independent random bit selects X in each of 16 trials. Switch among all three in the same loop. Submit one decision per trial. No score or correct answer is shown until completion.
5. Save the private log. Keep failed and inconclusive runs. Record the cabinet, guitar or bass take, listening setup, participant code and any exclusions in a separate session sheet.

## Interpretation

For one fixed session with independent fair guesses, the one-sided probability of at least 12 correct out of 16 is 2,517 / 65,536, about 0.0384. Never choose the best result after repeating a session. Predefine how to handle multiple clips, comparisons and repeated listeners. A low score does not demonstrate equivalence. A positive result identifies a difference, without saying which sound is preferred. The browser tests exercise control flow and calculations only. No human listening result is included.
