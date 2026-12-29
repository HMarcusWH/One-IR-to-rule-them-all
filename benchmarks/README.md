# Capture comparisons

Run from the root with Python 3.12. This comparison uses only the saved grid features.

```sh
python benchmarks/compare_capture_plans.py --csv comparison.csv
```

[The reference table](capture_plan_comparison.csv) contains all 50 method, budget and resolution combinations with identifiable predictions. Each method independently chooses the shared layout with the smallest worst omitted-position error over both cabinets. Nearest takes the closest position on the same mic, breaking ties towards the start. Interpolation holds the endpoint outside a bracket. The additive method estimates a common position effect after subtracting each microphone mean. Integer arithmetic and rational comparisons reproduce all 14 published additive optima.

| Method | Minimum at 25 bands | Best seven, worst 25-band error | Minimum at 100 bands |
|---|---:|---:|---:|
| Nearest | 12 | 3.622 dB | 12 |
| Same-mic interpolation | 11 | 3.622 dB | 12 |
| Additive | 7 | 1.709 dB | 11 |

All minima use a 2 dB RMS limit for every omitted position. Twelve means no omissions met the goal. The fixed seven columns instead use exactly the original seven slots for all methods. The transfer columns choose the layout on one cabinet, then fit and score it on the other. The shared optima have access to the evaluation data during layout selection and provide retrospective comparisons only.

Slot indices start at zero in mic-major order. Within Beta 58, E906, SM7B and X1A the order is start, middle, end. See the [recording sheet](../docs/NEXT-SESSION.md).
