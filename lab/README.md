# Offline listening tools

[Project](../README.md) · [WAV examples](../audio/README.md) · [Browser tests](../docs/REPRODUCE.md#check-the-witnesses-and-browser-tools)

Download an HTML file with **Download raw file** or extract the [repository ZIP](https://github.com/HMarcusWH/One-IR-to-rule-them-all/archive/refs/heads/main.zip). Open the saved file in a modern browser. GitHub displays source when you browse an HTML file online.

| Open locally | What you can do | Files you need |
| --- | --- | --- |
| [Soundwoofer-IR-Lab.html](../virt/Soundwoofer-IR-Lab.html) | Move a mic, switch between fixed seven- and eleven-take models, blend two tone profiles and download a filter | Just the page |
| [Capture-Replay.html](Capture-Replay.html) | Step through eight sessions, inspect the guard and export a predicted IR | Just the page |
| [abx.html](abx.html) | Listen to hidden X and identify A or B over 16 trials | A dry recording and two IRs, or two rendered clips |

The virtual lab and replay are generators. They show curves and export WAVs. The ABX page is the listening tool. The replay covers the classic cold and transfer runs only. For the newer fixed models and active queries see [the experimental commands](../docs/EXPERIMENTS.md).

There is also an [archived pilot index](../pilot/index.html). It links to already rendered files. First [restore the two pilot archives](../audio/README.md#restore-the-examples), then open the index locally with the original folder layout intact.

An IR on its own sounds like a click. To hear the tone, load the WAV into an IR loader or convolution effect after the amp stage. Bypass the existing cabinet block when evaluating a replacement. Keep the same performance and level across comparisons.

[ABX](../docs/LISTENING.md) tests whether the difference is audible. The proposed [adaptive A/B workflow](../Roadmap/specs/audition.md) asks which sound the player likes. Only the former has a listening page today.

## For developers

| Page | Edit | Check from the root |
| --- | --- | --- |
| Virtual lab | [form.html](form.html) and [dsp.js](dsp.js) | `python lab/build.py` compares against the archived page. Use `--out work/new-lab.html` for a separate build in an existing folder. |
| Capture replay | [replay.template.html](replay.template.html) and [replay.py](replay.py) | `python -m lab.replay` checks the standalone page and [capture map](../docs/capture-map.svg). Add `--write` to regenerate both. |
| ABX | [abx.html](abx.html) | `node tests/abx.mjs` and `python tools/test_abx_browser.py` |

The virtual lab lives in the [preserved virtual study](../virt/). Keep its original files and manifests unchanged.
