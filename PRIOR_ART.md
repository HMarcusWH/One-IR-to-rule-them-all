# Prior work and scope of the contribution

**29 December 2026 · Selected public sources.** This is an engineering comparison of documented capabilities. The only methods executed on the Soundwoofer data here are the open implementations in this repository. No proprietary plugin was reverse engineered or measured, and the sources do not establish priority or exclusivity.

## The closest precedent

Sinjanakhom and Chivapreecha, [Artificial Neural Networks for Real-Time Digital Emulation of Guitar Speaker Cabinet Impulse Response](https://ph01.tci-thaijo.org/index.php/kmutnb-journal/article/view/256926), 2024, describe a Marshall 1960A model conditioned on microphone type, speaker location, distance and off-axis angle. They report signal measures and a listening test. This is direct precedent for generating cabinet IRs at settings missing from a training set. A claim to have invented virtual cabinet positions would be untenable.

The narrower question here is whether a recording engineer could stop measuring a **specific, declared grid** early, with independently checkable evidence for the reconstruction calculations. A real advantage over strong fixed schedules remains to be demonstrated.

## Commercial practice

| Public documentation | Capability that already exists | What this repository tests separately |
|---|---|---|
| [Fractal Audio Systems, Blocks Guide, DynaCab mode](https://www.fractalaudio.com/downloads/manuals/fas-guides/Fractal-Audio-Blocks-Guide.pdf#page=22) | Cabinet and microphone selection with position and distance controls for guitar and bass | Whether an open model can estimate omitted cells from a small subset of a matched grid |
| [Two notes, DynIR](https://us-store.two-notes.com/blogs/news/what-is-the-difference-between-dynir-and-impulse-response) | Multiple mics, movable placements and rooms | How prediction changes with the number of measurements and the resolution of the error metric |

A product’s number of controls does not identify its number of source recordings, interpolation method or test error. The public user interfaces do not provide comparable benchmark results. No claim is made about undisclosed internals.

## Research precedents

| Area | Source and implication |
|---|---|
| Sensor selection | [Optimal sensor placement for the spatial reconstruction of sound fields](https://doi.org/10.1186/s13636-024-00364-4), 2024, optimizes where to sample and evaluates measured room responses. Reducing the number of spatial measurements is an established goal. |
| Sparse inference | Antonello et al., [Room impulse response interpolation using a sparse spatio-temporal representation of the sound field](https://www.audiolabs-erlangen.com/media/pages/resources/aps-w23/papers/234784348d-1663358595/sap_Antonello2017.pdf), 2017, estimate room responses from incomplete spatial observations. The present grid model has no wave propagation, room geometry or spatial bandwidth guarantee. |
| Time alignment | [Dynamic time warping for acoustic response interpolation](https://eurasip.org/Proceedings/Eusipco/Eusipco2009/contents/papers/1569193060.pdf), EUSIPCO 2009, treats temporal alignment before interpolation. Our [two-endpoint experiment](capture/phase.py) estimates only one delay for both channels. |
| Cabinet nonlinearity | Yeh, Bank and Karjalainen, [Nonlinear modeling of a guitar loudspeaker cabinet](https://dafx.de/paper-archive/details/AG5zvKHmRq14rK8R4Uyvew), DAFx 2008, model distortion with a combination of linear and nonlinear components. Every WAV exported here implements a linear filter. |
| Listening and hybrid models | Grimm, [Hybrid modeling of guitar cabinets using FIR filters and neural networks](https://pub.dega-akustik.de/DAGA_2026/files/upload/paper/154.pdf), DAGA 2026, combines technical evaluation and ABX listening. A numerical threshold in this repository cannot substitute for listeners. |

## Claims a reviewer can check here

- [Exhaustive enumeration](benchmarks/capture_plan_comparison.csv) gives nearest placement, same-mic interpolation and an additive model their own best common layouts. Those comparisons concern only these measured grids and implementations.
- [Masked replay](capture/replay.py) includes the first provisional stop even when it fails. The later [reference-only control](capture/control.py) reproduces the same full orders on both grids. Thus the pilot does not establish a capture advantage from updating the order during the session.
- [The exact verifier](virt/audit/re2.mjs) checks rational optimization witnesses. [The earlier study](virt/audit/METHOD.md) also distinguishes guarantees for a finite set of individual tones from guarantees for entire families of blends. Neither verification step proves what an unknown room or cabinet sounds like.

The later [experimental results](docs/EXPERIMENTS.md) separate spectral fit, rendered audio, storage and phase checks. For the requests behind the proposed listening and export workflows see [musician discussions](Roadmap/research/musicians.md).

The practical contribution is a public, reproducible link from a recording budget to the chosen slots, exported filters, explicit errors and limits. It is an invitation to reproduce a result on independent cabinets.
