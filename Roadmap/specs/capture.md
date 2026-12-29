# Recover what is still usable and choose the next take

[Roadmap](../README.md) · [Interfaces](interfaces.md) · [Loss measurements](../research/measurements.md) · [Verification](verification.md) · [Current studio guide](../../docs/PLANNER.md)

The proposed studio tool should answer three questions after every event. Which responses can still be estimated? Which have enough evidence for the intended use? Is the next minute best spent repeating a take, moving the microphone or stopping? Keep the existing planner available as the control.

## IR12 Recovery per slot

**Input** · A stable list of mic–position slots, observed mask, requested outputs, exact design rows, frequency basis and available phase anchors. Begin with the six independent columns used by [the grid solver](../../capture/bounds.py). The full grid has 12 rows, one for each of four mics at three sites.

1. Build a small Rust interface to the pinned X08 recovery operation after [IR11](verification.md#ir11-compatibility). Give the independent Python checker the original ordered rows and targets. Preserve measured slots verbatim. Allow a disconnected layout to supply an individual preview.
2. For observed design `A` and a requested column `t` representing a target row transposed, return a decoder `z` with `Aᵀz = t` and a witness `y` with `z = Ay`. Check both identities with rational arithmetic. The second puts the decoder in the column space, which gives minimum Euclidean norm. Report `zᵀz` and apply `zᵀ` to the observed band values.
3. Otherwise return a blind direction `v` with `Av = 0` and `tᵀv ≠ 0`. If the operation is unsupported or the checker fails, return unresolved. Keep these cases distinct from a certified blind direction.
4. Record measured, recoverable, blind or unresolved per slot. Independently record whether an accepted same-mic phase anchor exists, whether the noise cap holds and which acoustic model is eligible. A recoverable magnitude without an anchor may give a labeled synthetic preview. It cannot inherit a measured phase claim.

**Acceptance** · Enumerate the 4,094 nonempty, incomplete masks. The [24,564 omitted rows](../replay/planning/partial.json) partition into 8,268 on connected designs, 4,200 recoverable on disconnected designs and 12,096 blind. Compare all connected decoders with the current exact solution. Only 62 of the 4,200 partial predictions passed the combined additive acoustic test. Verify against the stored measurements separately. Test empty and full masks, changed row order, altered decoder, fabricated blind direction, missing anchors and dependent rows.

## IR13 Cost and loss

**Input** · Requested slots, permissible observations, installed setup, cost per take, travel costs, allowed losses (zero or one initially), squared gain cap per target, declared input radius and reference cost. Report setup, sweeps, stand moves, elapsed minutes and reference cost in separate units. State any conversion to an aggregate price.

- In One-IR enumerate masks 0 through 4095. Use bit order from the signed-off slot list. Cache IR12 outcomes by surviving mask and question identity. For each proposal check the intact layout and every allowed single deletion, including requests that became missing because of the loss.
- For independent costs, sum costs of selected takes. When travel matters, compute the cheapest route ending at each selected slot from the cheapest predecessor route plus its move and setup cost. Include the starting stand position in the base cases. Keep alternative orders when tied. If simultaneous sweeps are possible, price a sweep as an action covering all its slots.
- Enforce each requested gain bound on the same surviving panel. For unit radius and unit output weights, a squared gain limit of 3 bounds the squared error from input perturbations alone. Report model error separately. Minimize total price among admissible plans, preserve equal optima and return the tested mask IDs. Unknown costs, timeouts or unreviewed masks preclude an unconditional cheapest-plan claim.
- Cross-check eligible subproblems with [the native designer](../replay/planning/target.py). The preview supports up to eight observations, eight generators, twelve coordinates and one erasure. Convert its menu-local bit order back to the full grid. Combining separate local winners can discard a global optimum.

**Acceptance** · Reproduce 217 layouts that stay connected after any one loss, including the complete grid. For the [eight-option tests](../research/measurements.md), the clean and one-loss prices are 3 and 6 for one target, 6 and 8 for four targets. Check all ties, all 256 masks per menu and no feasible single-target robust plan at cap 2.99. Test asymmetric moves, zero price, invalid negative price, ties and interrupted enumeration. The structural search must never report an acoustic pass.

## IR14 Weighting and uncertainty

Start with the unweighted [multiscale fit](../../capture/scales.py). Accept a positive-definite measurement metric with declared units, provenance and row ordering. Use X06 to check weighted projection where supported. Verify rank and the weighted normal residual independently. Reject indefinite or singular metrics in this mode. Apply X07 residual bounds only after its hypotheses pass. Retain the uniform fit as a comparison.

Propagate perturbations through each actual layer of the detail estimator, including the additive row, same-mic mean, reference correction and shrinkage. Compute the largest layer gain for orthogonal band projections using the [derivation](../research/measurements.md#put-a-noise-number-on-the-actual-detail-model). Recompute the operator for a different metric. For coupled layers use a joint bound or report unknown. Keep separate fields for target noise, reference uncertainty, model mismatch, phase source and WAV quantization.

**Acceptance** · Identity weights reproduce the baseline within the declared numerical tolerance. Recompute [the exact gain test](../replay/planning/perturb.py) and inject perturbations along the attaining directions. Compare measured changes against the bound. The 0.0590 dB joint radius is a conditional calculation for these known inputs. Use independent repeats to estimate studio noise. With no repeats mark calibration pending.

## IR15 Retake or continue

Extend [session handling](../../capture/session.py), [the planner](../../capture/planner.py), the CLI and the offline replay behind a new policy. Use [append-only events](interfaces.md#data-contracts). Keep accepted, suspect, rejected and superseded takes. A replacement gets a new ID and points to its predecessor. Exclude inactive recordings from both fit and phase selection.

1. Rebuild the current usable set. Invalidate a prior stop and dependent predictions when any contributing input, reference or assumption changes. Preserve the earlier snapshot for audit.
2. Recompute IR12 and IR14. Offer direct replacement, a new position, a repeat for uncertainty or a prospective guard. Rank feasible actions first by restored required coverage, then expected risk reduction per declared cost. Break remaining ties by stable slot ID. Display uncertainty and the reason for the next action. Use only visible observations and the declared reference.
3. Save a guard prediction before the guard is opened. If its result contradicts the stop, retain that failure and continue. Distinguish a provisional stop, budget exhaustion, inability to fit and a fully measured grid. A complete grid has zero withheld predictions.

**Example** · Losing X1A start from the detail layout leaves eight usable takes and a connected design. Revoke the stop and request a replacement of X1A start. The archived replay can restore the old reading. A physical replacement has to be scored again.

**Acceptance** · Exercise all nine losses, a suspect take that becomes accepted, a wrong mic, missing phase anchor and restart after rejection. Compare the next action and digest before and after reload. Change hidden target files and verify identical recommendations. Preserve the cold Marshall false stop and the reference-only schedule as controls. Publish coverage, replacements and cost alongside false stops. See the [144 loss-case renders](../replay/planning/results.json).

## IR18 Eight take study

The current eight-take screen failed even with a hindsight choice among three formulas. Treat a smaller budget as a research question. Include the guard in the eight target takes and count the complete reference separately.

1. Freeze masks, target slots, bands, budget, selection policy, loss rule and tolerance. Reserve one measured guard. Fit on the other visible takes and save predictions before revealing the guard.
2. Add one identifiable interaction at a time, beginning with a mic-specific slope over position. Check rank with X06. Compare a fixed low-rank reference residual and separate shrinkage on 25→50 and 50→100 details. Refuse terms the visible rows cannot identify. If the guard passes, apply the predeclared refit and freeze the final predictions.
3. Compare identical masks against same-mic interpolation, additive, quarter transfer, split and detail. Separately compare the fixed reference-only ordering. Keep the results for every attempted mask, failed guard, full-grid fallback and unrenderable slot.
4. For a development pass require every omitted model and decoded WAV error to be at most 2 dB at both 25 and 100 bands in both directions. Report 200 and 400 bands as diagnostics. Publish a negative result if no method qualifies.

A threshold on known grids cannot establish transfer to an unseen cabinet. Follow the [independent recording plan](../../docs/ROADMAP.md) before proposing a default change.
