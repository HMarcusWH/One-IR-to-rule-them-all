# Verify a result from the original question

[Roadmap](../README.md) · [RE2 capability map](../research/re2.md) · [Current replay](../../docs/EXPERIMENTS.md#integrated-replay) · [Preview fixtures](../replay/planning/README.md)

An engineer should be able to review the same session on another machine and see which calculations passed, which WAVs were measured, and which questions remain open. The following extensions are proposed.

## IR11 Compatibility

Keep three identities separate.

| Identity | Purpose |
| --- | --- |
| [Historical JS runtime](../../virt/RE2/) | Preserve the vendored modules and their recorded hashes for the pilot and library checks. |
| [a699fe08](https://github.com/HMarcusWH/Riemann-Encabulator-2/tree/a699fe0810e45447ef43ecaf43ae1c18bb50af14) | Reproduce the current [Python adapter](../../capture/engine.py) and IR00–IR10 benchmarks. |
| [4758712d](https://github.com/HMarcusWH/Riemann-Encabulator-2/tree/4758712d73e201eaf2a4c0873d0b93f7176dea28) | Reproduce the preview fixtures from [PR 76](https://github.com/HMarcusWH/Riemann-Encabulator-2/pull/76). Test the final integration revision separately before pinning it. |

1. Describe each supported backend with immutable source revision and tree, adapter and checker identities, schema, native worker identity, compiler version, supported operations and size limits. Use a fresh process with a scoped import path and worker path per revision.
2. Check installation identity and run a semantic probe with a known answer and a corrupted witness. Refuse mismatched code, unsupported operations, changed schema, malformed responses and a worker from another checkout. Capture the reason. A version string alone does not establish compatibility.
3. Reproduce the historical study, then execute [target](../replay/planning/target.py), [rail](../replay/planning/rail.py) and [normal](../replay/planning/normal.py) on the candidate. Keep old evidence checks available. Treat a changed proof identity as a new fixture for review.
4. Test no backend, missing binary, mixed installation and a cold start in CI. Ordinary capture, file import and playback remain usable. A request that explicitly requires RE2 must fail visibly when unavailable.

## IR16 Portable evidence

Extend [freeze and validate](../../capture/trials.py) using a versioned sidecar. Retain the original trial and seal. The reviewer must possess the expected question or its digest independently of the submitted answer.

| Include | How to check it |
| --- | --- |
| Question | Session and ordered slot IDs, coordinate units, reference and active input hashes, observed and requested masks, loss budget, costs, band edges, tolerance, model coefficients and stop policy. Recreate it from the frozen session. |
| Calculation | Ordered exact inputs, operation, backend identity, dependency digests, output witnesses, declared limits, skipped indices and remaining obligations. Use a supported RE2 manifest and joined proof review where available. |
| Sound | One-IR recipe, phase source, device settings, WAV hashes, model scores and decoded scores. Rebuild separately from authorized local inputs. |
| Listening | Predeclared protocol, blinded allocation, exclusions, counts and anonymized summary. Keep identifiable logs private. |

Run verification in a clean environment with the native producer disabled. Verify the question before checking its answer. The [example packet](../replay/planning/normal-evidence.json) covers one finite problem. Two page schedules stabilize at page 2 and three formal premises pass. Integer image membership fails in those units. Both translations retain `theorem_8_2`. Report all four facts and the separate rational fit.

**Acceptance** · Move the bundle to a second path. Reject swapped references, tolerance drift, reordered inputs, an equal-rank proof for a different matrix, a changed PCM byte or a dropped obligation. Missing private inputs must leave remeasurement unavailable while still permitting eligible public checks. A digest alone cannot establish capture date or authorship.

## IR17 All band replay

Expand [the eight first-band cases](../../capture/formal.py) to every applicable 25- and 100-band right-hand side. Index by cabinet direction, layout, layer, operation and original band number. Describe exactly which bands each model uses.

- Prepare a fixed design once. Reuse its factorization for compatible right-hand sides. Verify each band's exact rational identity against its own question. Share proof work only for identical canonical questions with identical source, compiler and checker identities.
- Compare direct, batched and prepared routes on both repeated and unique inputs. A block window over a shared source cannot stand in for unrelated acoustic inputs. Use `solve/check` for recovery. Keep acoustic objectives in One-IR.
- Preflight the preview's 64 KiB input and 160 KiB evidence limits. Split on question boundaries and preserve original indices. Return a list of outstanding indices on refusal, timeout or oversized single question.
- Publish requested, exactly checked, Lean checked, deferred and failed indices. Record build time, cold solve, warm replay median and p95, peak memory, bytes and refusals. Include machine, toolchain, threading and repetitions.

**Acceptance** · Compare every decision with the direct route. Test duplicates, an altered middle band, dropped last batch and incompatible compiler. Partial coverage must be visible. Require equal decisions and measured benefit before switching defaults.

## IR21 Adoption

Provide one replay command extending [the integrated runner](../../capture/study.py) and a browser comparison of recorded traces using [the replay builder](../../lab/replay.py). Show the tested Git revision, input identities, protocol, denominator and skipped work in the CI summary. Separate fresh solves, independent review, formal checks, measured audio and human outcomes.

| Decision | Paired controls | Publish |
| --- | --- | --- |
| Can we stop earlier? | Classic, reference-only ordering, cold start and full capture | False stops, guard failures, retakes, full-grid fallbacks, predicted coverage, reference cost, sweeps and minutes. A full grid supplies zero predictions. |
| Does it reconstruct? | Same-mic anchor, direct interpolation, original and revised estimators | Per-slot model and WAV score, maximum, median, phase and arrival errors, refusals and coverage by resolution. |
| Does it help a musician choose? | Fixed and adaptive search at equal level, time and candidate budget, with order counterbalanced | Time to a keeper, reversals, ties, withdrawals, second-phrase preference, rehearsal use and uncertainty by participant. |
| Does the file travel? | Unrestricted render, simple cut, constrained fit and measured hardware return | Per-format error, clipping, cancellation, latency and blind comparisons. Mark simulated and measured results explicitly. |

Freeze the methods, primary metric, threshold and stopping policy before collecting new material. Pair comparisons within the same cabinet or player and report the number of independent units. Never count multiple masks, bands or repeated votes as new sessions. Keep [human ABX](../../docs/LISTENING.md) separate from preference. Leave [independent cabinets](../../docs/ROADMAP.md) and listener results pending until collected. Publish misses as well as successes.
