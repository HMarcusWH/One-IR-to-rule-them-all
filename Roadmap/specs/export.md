# IR20c · Hear the file the pedal will get

[Roadmap](../README.md) · [Audition](audition.md) · [Tone design](tone.md) · [Measured shortening test](../research/musicians.md#soundwoofer-feasibility-check)

**Goal** · A player who found a cabinet blend can compare the full sound with one portable WAV on the same phrase. When the signal path needs a running processor, export the linear part and a routing recipe with the rest clearly named.

## Decide what fits in a file

Walk the recipe as a signal graph. A fixed combination of filters, constant gains, delays and polarity on a common input can be represented by its response to a unit impulse. Require the exact input and output channel mapping. Fold each fixed series path by convolution and each parallel path by summation after timing is established. Exclude monitoring-only trims and backing stems.

| Path | Output |
| --- | --- |
| Two fixed microphones on the same amp signal | Aligned or intentionally raw combination with a mono preview. Preserve the stereo version separately. |
| Fixed cab plus linear EQ or crossover | One filtered response per supported input/output pair. Document any truncation. |
| Independent DI and distorted amp, compression, drive, changing gain or a moving microphone | Export eligible static filters and a live routing recipe. Refuse a claim that one static WAV captures the whole chain. |
| Headphone room sound with a dry feed to front of house | Two named outputs. Omit the monitor room from the stage file by default. |

## Build the render path

1. **Resolve inputs.** Check source digests, rate, channel order, onset, polarity and gain. Resample once to the working rate with an anti-aliasing filter and explicit delay compensation. Preserve a dry comparison.
2. **Align by ear and measurement.** Extend [phase.py](../../capture/phase.py). Estimate lag in a bounded window, refine to fractional samples and show competing peaks. Use one delay per stereo pair to preserve its internal timing. Offer polarity, offset, lock and bypass controls. Flag ambiguous correlation and strong mono cancellation. Never silently flip a mic.
3. **Mix.** Apply the saved gains, weights, optional EQ and routing. Pad before shifting. Render both stereo and the selected mono rule. Show peak, arrival and spectral changes relative to the raw blend. Preserve the preferred creative misalignment if explicitly locked.
4. **Fit the target.** Store profile ID and revision, rate, bit depth, channel rule, sample limit, padding, window or fade, gain policy and the origin of each assumption. Compare a hard cut, a tapered tail and a constrained short fit to the full target. For the fit, minimize weighted complex residual on a bounded frequency grid with regularization, fixed length and headroom. Remeasure after quantization. Present the simpler candidate when a more complex one brings no improvement.
5. **Listen to the bytes.** Decode the final WAV with [audio.py](../../capture/audio.py). Compare full and shortened paths through identical convolution and a common loop. Include matched and raw playback. Show the largest changed bands, lost tail energy, clipping, channel loss and any extra latency. Save the WAV, device profile and [recipe](interfaces.md#data-contracts). Keep the original file untouched.

Start with a generic mono 48 kHz, 16-bit, 2,048-sample profile. Include a 1,024-sample stress test and confirm device-specific rules from the [manufacturer](https://kb.line6.com/impulse-response-irs) before naming a preset. The existing hard cut takes the left or mono channel. A stereo downmix and a hardware import with a fade are separate experiments.

## Bass path

Use complementary low and high filters. A useful control is `high = delayed_identity − low`, so summing the bypassed branches recovers the delayed input. Feed the low band clean and the high band through the cab. Compensate path delays before combining. Let the player sweep the crossover while checking bass fundamentals, phase and mono playback. If the clean signal branches before a nonlinear amp stage, offer separate routing and a cab file for the upper path.

## Acceptance

- Compare convolution with the collapsed impulse against the original linear graph on an impulse, noise and the same user-supplied phrase. Freeze a sample-domain tolerance for the float control and a separate quantization tolerance. For a shortened file, report deviation from the full chain as a distinct measurement.
- Test opposite polarities, unequal rates, delayed stereo, a silent channel, short and long tails, clipping, DC, unsupported channels, a split before drive and a bypassed crossover. Never silently clip, downmix or discard a nonlinear block.
- Replay [all 368 profiles](../replay/audition/README.md). The hard cut changed 116 by more than 2 dB at 100 bands. Compare every proposed alternative on the same inputs and publish regressions. Use a held-out phrase and an actual pedal return before making a hardware playback claim.
