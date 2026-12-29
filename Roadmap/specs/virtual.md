# Move a microphone or match a personal rig

[Roadmap](../README.md) · [Current interpolation](../../docs/PLANNER.md#render-any-point-along-a-measured-track) · [Capture design](capture.md) · [Export](export.md)

## IR19 Move a virtual microphone

**Goal** · Move along a known speaker path and hear which parts come from measurements. The current [renderer](../../capture/virtual.py) interpolates neighboring dB profiles and offers a [three-point quadratic option](../../docs/EXPERIMENTS.md#microphone-geometry). This proposed extension adds measured coordinates, uncertainty and phase-aware alternatives.

1. Save cabinet, speaker, microphone, capsule reference point, origin, distance, angle, axis and units with every take. Assign a track ID. Reject duplicate locations, ambiguous units and joins across different tracks. Keep a normalized coordinate only as a derived value.
2. Propose locations from the outputs the player wants. Generate affine or quadratic value rows and review the corresponding jet or moment rows where available. Do not invent derivative measurements. Feed checked rows into [the loss planner](capture.md#ir13-cost-and-loss) with a per-output cap and loss budget.
3. At measured sites bypass interpolation. Between sites compare nearest, linear and quadratic magnitude, delay-aligned interpolation and a regularized complex residual. Use accepted same-mic phase anchors only. Limit prepared complex solves to explicitly bounded, quantized problems. Leave singular or poorly supported bins unchanged and flag them.
4. In the UI draw actual sites, virtual sites and the supported range. Crossfade between prepared responses while dragging. Show the source points and estimated sensitivity. Reject extrapolation in measurement mode. A creative extrapolation must carry a visible warning through export.
5. Record normalized tone error, absolute arrival error, stereo waveform deviation and decoded PCM score separately. Preserve the [two previous failures](../../docs/EXPERIMENTS.md#frozen-stereo-trials). Timing alignment for a comparison must not erase the reported arrival error.

**Geometry fixture** · Offer sites 0, ¼, ½, ¾ and 1. Request ⅛, ⅜, ⅝ and ⅞. At squared gain cap 3 with one loss, the [checked example](../replay/planning/rail.py) selects 0, ¼, ¾ and 1 for the affine law and all five for the quadratic. Verify worst squared gains 75/56 and 941/320. The three-site affine control has gain 29/8 and misses the cap. The three-site quadratic loses identifiability.

**Physical test** · Record all five sites and reserve four real intermediate takes for scoring. Freeze predictions before accessing the intermediate WAVs. Repeat placement to estimate error in coordinates and sound. Run the same tests after one lost measurement. Passing the geometry fixture says nothing about acoustic accuracy between sites.

## IR20d Personal rigs

**Own cabinet** · Start from the [slot sheet](../../benchmarks/slots/template.csv) and [studio workflow](../../docs/PLANNER.md). Ask whether the player has a full reference and what is physically repeatable. Keep speaker, distance and room fixed along a path. Run a direct capture control. Freeze an independent validation set and retain the costs of setup, mic moves, references and rejected takes.

**Acoustic pickup to microphone** · Record a synchronized pickup and microphone from the same performance with fixed gain. Keep a separate phrase for validation. Align latency and estimate a regularized transfer per frequency from the averaged cross-spectrum divided by the pickup power plus a noise floor. Downweight incoherent frames, bound boosts and smooth isolated peaks. Fit a causal finite filter. Save the original pickup bypass, reference mic identity, instrument and playing context.

**Monitoring** · Keep close-mic, room and personal monitor corrections on named paths. For a measured monitor response allow bounded broad correction only where the measurement is reliable. Avoid aggressive boosts at room nulls. Offer a headphone or full-range monitor preview and an independent front-of-house export. Record the listening position and room with any correction. A new venue requires a new check.

**Acceptance** · Verify identity, known delay and a synthetic bounded filter before real sessions. Reject clipped, unrelated or insufficiently excited pairs. Test each instrument on held-out picking and strumming. Compare bypass, static EQ and the fitted filter at equal level. Reopen each exported file and check that the front-of-house path excludes monitoring-only effects. A single filter cannot reproduce changing body resonances, player dynamics or arbitrary venues. Keep unmeasured uses experimental.
