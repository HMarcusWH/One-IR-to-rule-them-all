# Which parts of RE2 belong in One-IR?

[Roadmap](../README.md) · [Verification specification](../specs/verification.md) · [Planning replay](../replay/planning/README.md)

29 December 2026 · Proposed work IR11–IR21 · [One-IR](https://github.com/HMarcusWH/One-IR-to-rule-them-all/tree/28d72e7eb632a19e085c6cadceb7346d4d3cc2fd) · [RE2 integration PR](https://github.com/HMarcusWH/Riemann-Encabulator-2/pull/76) · [48-item implementation index](https://github.com/HMarcusWH/Riemann-Encabulator-2/blob/4758712d73e201eaf2a4c0873d0b93f7176dea28/docs/INTEGRATED-48.md)

At review time RE2 main was [a699fe08](https://github.com/HMarcusWH/Riemann-Encabulator-2/tree/a699fe0810e45447ef43ecaf43ae1c18bb50af14), the IR00–IR10 Python pin. PR #76 was open. The planning probes tested the [4758712d source](https://github.com/HMarcusWH/Riemann-Encabulator-2/tree/4758712d73e201eaf2a4c0873d0b93f7176dea28) separately. Pin the actual merge revision after replaying the compatibility tests. The 0.10.0.dev0 package name alone cannot identify the tested worker.

## What the proof covers

A separate review at a699fe08 reproduced three examples and seven formal checks from the historical RE2 audit. The [included example](../replay/planning/normal.py) sends Marshall's first 100-band detail-broad normal system through `compose` on 4758712d and independently runs `review` without the native producer. Both schedules stabilized at page 2 and three formal premises passed. The integer right-hand side failed image membership in the chosen units. Both translations still listed `theorem_8_2`. The rational fit remains usable. These facts need separate fields in the session report.

Use `solve/check` for recovery evidence. The new `evaluate` supports page objectives. Costs, RMS, mic moves, spectral error and waveform quality belong in One-IR's comparison code. A block window shares a compatible source across block indices. It cannot replace a batch of different acoustic right-hand sides. Respect the 64 KiB input and 160 KiB evidence limits. Split using original indices and show any deferred work.

## Where the 48 RE2 changes belong

The numbers refer to the [branch implementation index](https://github.com/HMarcusWH/Riemann-Encabulator-2/blob/4758712d73e201eaf2a4c0873d0b93f7176dea28/docs/INTEGRATED-48.md). Each appears once under its primary use.

| RE2 IDs | One-IR use |
| --- | --- |
| 01–07, 23–24, 43–44, 48 | Compatibility, resource preflight, source-bound questions, portable review, scoped formal claims and coverage in IR11, IR16 and IR21. |
| 12–13, 15, 17, 34–35, 40, 46 | Target selection, indexed coverage, loss panels, cost, noise and geometry in IR12–IR15 and IR19. A charge-branch inequality cannot establish a global price minimum. |
| 08–11, 14, 16, 18–22, 26, 31–32, 45 | Finite diagnostics, exact reductions, prepared solves and routing benchmarks in IR16–IR17. Preserve the distinction between presentation-dependent support, page schedules and integer membership. |
| 33, 42 | Complex fitting experiments and study provenance in IR19–IR21. |
| 27, 30, 36–37, 41, 47 | Research only. Test parameter sensitivity, causal tail models, trace recurrence or relation transfer if a specific finite acoustic model supplies the required data. Compare held-out tails against direct fits and reject prefix-only matches. |
| 25, 28–29, 38–39 | Defer indexed convergence, signed elliptic frames and zeta energy comparisons. No current capture decision requires those mathematical claims. |

The [capture specifications](../specs/capture.md) describe what One-IR should do with the answers. In particular, proving that a target can be decoded in the additive model leaves both its acoustic error and the player’s preference open.
