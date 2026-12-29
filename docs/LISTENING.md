# A blind comparison of one physical and one predicted response

[Guides](README.md) · [Offline tools](../lab/README.md) · [Trial exports](EXPERIMENTS.md#frozen-stereo-trials)

The ABX question is whether X is the same as A or B. You can compare any two compatible sounds. The recording protocol below uses a measured response and a prediction. A [preference audition](../Roadmap/specs/audition.md) is planned separately.

Download [abx.html](../lab/abx.html) and open it locally in a modern desktop browser. There is no server or signup. Use your own audio. The utility has no network dependencies and emits a JSON trial log on request. The log contains filenames, timestamps, gain settings, the hidden assignment and votes. Keep it private.

## Prepare the inputs

| Mode | Files | Limits after decoding |
| --- | --- | --- |
| One dry take through two cabinet IRs | One guitar or bass recording and two impulse responses | Take up to 60 seconds. Each IR up to 5 seconds. |
| Two previously rendered clips | Two bounces from the same time range | Up to 60 seconds each, with exactly the same decoded frame count. |

Use mono or stereo files. Both outputs need a finite, nonzero signal. For a cab comparison use the same amp signal with the existing cabinet bypassed. The page convolves your signal with the IRs. Supply the amplifier stage yourself.

## Choose a comparison in advance

1. Choose a withheld slot, a short dry performance, the processing chain, the monitoring level and the listener pool. Keep the final prediction frozen before reading the held-out measurement. A useful stress test is Marshall E906 end, pack ID 336. For the [transfer example](PLANNER.md#replay-the-two-soundwoofer-cabinets), pair that measurement with `work/marshall/predicted_006.wav`. For a separate stress test use the [cold demo](PLANNER.md#try-the-public-demo), `work/no-reference/predicted_009.wav` and the Marshall SM7B end measurement, ID 339.
2. Use **One dry take through two cabinet IRs** to convolve the same input with both filters. The browser decodes to its audio context rate, disables automatic IR normalization, pads both outputs to a common length, and applies one gain per output to match whole-clip RMS while capping the sample peak at 0.8. RMS matching does not guarantee equal perceived loudness. Timing, stereo or tail differences can be audible. To test tone alone, prepare both files with matching channel layout, onset, length and processing before loading.
3. Alternatively, bounce two matching clips through your normal signal chain. Use **Two previously rendered clips**. Use precisely the same audio excerpt and decoded frame count. A recording repeated twice is a useful negative control. Include a separate obvious positive control to confirm the signal chain works.
4. Hand the session to the listener. File identities are randomly assigned to A and B once per session. A fresh independent random bit selects X in each of 16 trials. Switch among all three in the same loop. Listen to A, B and X in each trial to enable the response buttons. Submit one decision per trial. No score or correct answer is shown until completion.
5. Save the private log. Keep failed and inconclusive runs. Record the cabinet, guitar or bass take, listening setup, participant code and any exclusions in a separate session sheet.

## Check the saved logs

Install the [capture requirements](../capture/requirements.txt) and run this from the repository root. Replace the filenames with the complete private logs from the planned comparison.

```sh
python -m capture abx work/logs/session-01.json work/logs/session-02.json --out work/abx-results.json
```

The [checker](../capture/trials.py) requires 16 sequential trials per log. It rejects duplicate logs, inconsistent choices and incorrect totals or probabilities. It reports the recomputed score, one-sided probability `p` and `bonferroni`, which multiplies `p` by the number of supplied logs and caps it at one. Omitting `--out` prints the same JSON without saving it. The program cannot verify participant identity or whether every planned test was submitted.

## Interpretation

For one fixed session with independent fair guesses, the one-sided probability of at least 12 correct out of 16 is 2,517 / 65,536, about 0.0384. Never choose the best result after repeating a session. Predefine how to handle multiple clips, comparisons and repeated listeners. A low score does not demonstrate equivalence. A positive result identifies a difference, without saying which sound is preferred. The browser tests exercise control flow and calculations only. No human listening result is included.
