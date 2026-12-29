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
