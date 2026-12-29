# Reconstruction experiments

The Marshall and Peavey recordings were known during development. Treat all choices here as exploratory. The classic planner and its original frozen replay are still the default.

## Ten-take transfer

Run from the root with the usual [capture dependencies](REPRODUCE.md). Each output directory must be new.

```sh
python -m capture demo --policy ten --bands 100 --out work/ten
python -m capture render work/ten/model.json --mic E906 --position 0.5 --out work/e906.wav
python -m capture.audit --ledger work/layouts.jsonl
```

The same policy works with [plan and simulate](PLANNER.md) and a complete matching calibration. Use the four study microphone labels and start, middle, end. Sheet order can differ. The layout always asks for everything except Beta58 start and E906 middle. It accepts extra observations. The default correction is 0.25. Use `--alpha 0` for the same-layout additive control. The risk field reports correction magnitude only. A fixed stop can fail. Score withheld captures separately.

For target Y, reference R and least-squares extension W from observed slots S, predict W Y[S] + α(R − W R[S]). Keep measurements unchanged. This costs 12 + 10 = 22 recordings for a reference and one target. At 100 bands the two hidden positions per cabinet gave worst errors of 1.868 and 1.873 dB. The [report](../benchmarks/transfer_bounds.json) separates measured export errors from model errors.

## Exact scope

The search includes every connected layout with 6–11 takes. Fewer than six cannot identify the six additive coefficients. A full grid has no holdout. One layout and one α in [0,1] must satisfy both cabinets. The combined row additionally requires both resolutions. For 100 bands only one ten-take layout and no smaller layout passes. At 25 bands seven suffice for a hindsight layout. These minima concern this estimator, the published quantized grids and a worst-position threshold of 2 dB.

Each ledger line contains the measured zero-based indices, a positive inverse denominator and the inequalities by resolution. For each missing index in order, Marshall then Peavey, [a,b,c] means aα² − 2bα + c ≤ 0. The sign of each pairwise interval overlap is checked by integer squaring with sign guards. Closed intervals on a line intersect iff they pairwise intersect. Decimal labels are for display. Replaying reconstructs all constraints and checks the ledger digest. RE2 verifies the positive definite matrices and all 250 corrected band fits. The interval decision runs in [Python](../capture/bounds.py).

## Native RE2 replay

Use a separate trusted checkout. The six historical JavaScript modules must match the pinned revision byte for byte. The public run works without the original audio. Append `--pack /path/to/pack.zip` to remeasure the private archive.

```sh
git clone https://github.com/HMarcusWH/Riemann-Encabulator-2.git work/re2
git -C work/re2 checkout a699fe0810e45447ef43ecaf43ae1c18bb50af14
(cd work/re2 && cargo build --locked --release --manifest-path companions/mcp/native/Cargo.toml)
python -m pip install 'pydantic>=2.11,<3'
python -m capture.audit --re2 work/re2
```

The MCP handler calls Rust and independently replays the evidence in Python. Its [four diagnostics](../benchmarks/normal_blocks.json) use the measured normal matrix and the first corrected band RHS of each fold. A unit pivot cancels one pair in the two-term integral complex. Other output rows receive grade one. The translated copies have step four. Condition discovery checks the chain bound before and after cancellation. None of these RHS vectors belongs to the integer image in the chosen units. The audio fits use rational coefficients. Boardman theorem 8.2 remains an obligation for this translated construction. These diagnostics make no claim of acoustic convergence, perceptual identity or a Lean proof of the capture algorithm.

## Nine-take multiscale fit

```sh
python -m capture demo --policy split --bands 100 --out work/nine
python -m capture demo --policy ambiguity --re2 work/re2 --out work/active
python -m capture.frontier --re2 work/re2
```

For the fixed split policy leave out Beta58 start, E906 middle and SM7B start. Cost with one reference is 21 of 24. With the same four microphones the live planner accepts the same CSV as the ten-take experiment. Both fixed plans require a reference. Use the classic policy to reproduce the original paper.

Let W predict by the additive model and B predict by the same-mic mean. For each layer form L = w W + (1 − w) B and predict L Y[S] + α(R − L R[S]). For the broad component use (w, α) = (0.9, 0.5). For detail use (0.6, 0.2). The projection averages groups of four normalized dB values at 100 bands. This differs from recomputing power at 25 bands. At 25 bands all energy is in the broad component. Preserve actual measurements.

The [frontier](../benchmarks/frontier.json) evaluates weights 0 to 1.3 and corrections 0 to 0.6 in tenths independently on each layer. It combines squared residuals by orthogonality. Of 456 eight-take and 216 nine-take layouts, only one nine-take layout passed on both cabinets at 100 bands. The best eight-take error was 2.153 dB. The search uses floating point. The selected nine-take margins use separate integer arithmetic. These results apply to the tested grid of coefficients. Neither a continuous optimum nor a prospective error bound follows.

| Worst hidden error across the two cabinets | 25 bands | 100 bands |
|---|---:|---:|
| Nine, split | 1.488 | 1.940 |
| Ten, scalar | 1.208 | 1.873 |

The [Schur implementation](../capture/scales.py) eliminates the diagonal microphone block by centering position columns within microphones. Four mics and three positions leave a 2 × 2 solve instead of 6 × 6. The search checks every extension against the full integer inverse and caches recent layouts.

## Adaptive query control

For each candidate slot, the active policy compares additive, same-mic, quarter transfer and split predictions. It bins the distance from the additive curve in half-dB increments. Measured slots have zero disagreement. A query minimizes the largest bin population, preferring higher estimated risk and then lower slot index. If the menu cannot separate the models, use the highest risk. The stop checks the maximum risk over **all** slots and a prospective guard. The models are refit from the observed prefix. A query recommends what to measure next, even when a provisional stop means it need not be taken.

With `--re2`, the exact finite-menu solver replays shift registers encoding those integer bins and independently checks the choice. This certifies the menu objective only. The standalone planner uses the same deterministic rule. [Replay](../capture/frontier.py) includes the alternatives on each policy's actual mask. At 25 bands reference-assisted active runs still used nine measurements. The cold Marshall run falsely stopped at eight (2.461 dB). All four active runs at 100 bands needed twelve. Keep the failed results when evaluating this policy.
