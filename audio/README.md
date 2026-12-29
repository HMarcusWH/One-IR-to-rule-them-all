# Listening examples

[Project](../README.md) · [Offline tools](../lab/README.md) · [Listening protocol](../docs/LISTENING.md)

The six archives contain **1,808 derived WAVs**. They preserve the original study paths. The [368 measured Soundwoofer IRs](../data/soundwoofer/README.md) are stored separately. See the [data terms](../DATA_LICENSE.md) before reusing or distributing them.

| Archive | WAVs | Contents |
|---|---:|---|
| [pilot-wave.zip](pilot-wave.zip) | 368 | Stereo two-source mixes fitted to the waveform |
| [pilot-tone.zip](pilot-tone.zip) | 368 | Stereo two-source mixes for the tone experiment |
| [palette-80.zip](palette-80.zip) | 368 | Mono filters from the 80-profile, 2 dB palette |
| [palette-35.zip](palette-35.zip) | 368 | Mono filters from the 35-profile, 3 dB palette |
| [positions-7.zip](positions-7.zip) | 168 | Mono filters along the fixed seven-slot, 25-band tracks |
| [positions-11.zip](positions-11.zip) | 168 | Mono filters along the fixed eleven-slot, 100-band tracks |

All examples are 24-bit / 44.1 kHz. The mono filters are synthesized from spectral shapes. The pilot stereo mixes preserve timing and phase contributions from their inputs. Use an IR loader or convolution plugin. An impulse response played directly sounds like a short click.

## Restore the examples

From the repository root, use Python 3.12. To restore one collection, use the ZIP name without its extension.

```sh
python tools/unpack.py --only positions-7
```

To use the archived [pilot index](../pilot/index.html) with its linked WAVs, restore both collections from the repository root.

```sh
python tools/unpack.py --only pilot-wave
python tools/unpack.py --only pilot-tone
```

To restore all six, run `python tools/unpack.py`. Each WAV is checked against its study manifest. A differing local file stops restoration. Existing identical files stay in place.

Open [the pilot index](../pilot/index.html) locally after restoring both pilot archives. The [capture replay](../lab/Capture-Replay.html) and [virtual IR lab](../virt/Soundwoofer-IR-Lab.html) work without these ZIPs. For the classic nine-take demo use [the studio walkthrough](../docs/PLANNER.md#try-the-public-demo). For nine takes at 100 bands see [split](../docs/EXPERIMENTS.md#nine-take-multiscale-fit) and [detail](../docs/EXPERIMENTS.md#detail-refinement).

[Back to the project](../README.md)
