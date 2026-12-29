# IR20b · Turn a request into an editable sound

[Roadmap](../README.md) · [Audition first](audition.md) · [Recipes](interfaces.md) · [Export](export.md)

**Example request** · “Eight-string in Drop E. Keep my pick attack. Tighten the palm mutes, take out the fizz and leave the bass some space.”

Give the player three ways to start. They can choose a favorite during [blind listening](audition.md), load their own reference or describe a change. The output is a set of alternatives with an audible comparison and an editable recipe.

## Translate musical language

- Parse the request into source context, change, strength and protected attributes. Distinguish the role of tuning and genre as context from EQ instructions. Start with a small editable vocabulary covering warmth, brightness, fizz, bite, body, tightness, openness and attack. Preserve unrecognized words for clarification.
- Show a proposed edit and play two contrasting examples. For “less fizz,” test a gentle high-band reduction against a narrower resonance correction. For “keep the attack,” measure the onset contrast on the player's own phrase and audition it separately. A static response may be inadequate for a change that depends on playing dynamics.
- Learn a regularized ranking over feature differences from that player's choices. For a preference A over B, increase the score of A relative to B with a bounded step. Split training and evaluation by phrase. Use a neutral prior for a new rig, retain per-word corrections locally and allow reset. Test contradictory instructions and abstain if the examples stay ambiguous.

## Match a reference

1. Accept an isolated user-supplied guitar or bass reference and the current rig's pre-cab loop. Mark paired reamps of the same performance separately from unrelated recordings. If the reference contains the whole band, route it to mix context. Avoid interpreting other instruments as the cabinet.
2. Exclude silence and clipped frames. Match active regions in time for paired inputs. For unrelated phrases compare robust summaries over comparable playing styles. Keep gain separate. Downweight bands with poor coverage and leave unexcited frequencies unchanged.
3. Estimate a target log-magnitude change. Bound boosts and cut depth, smooth narrow spikes and avoid inverting deep nulls. Show unsupported bands and residual error. Offer a correction after the existing cab or a complete replacement for a bypassed cab. Record the mode to prevent double filtering.
4. Compare the rendered candidate on a second phrase. A reference can guide the spectral shape. An isolated recording alone cannot identify the original head, cabinet, mic or effects uniquely.

## Fit in the mix

Use the same phrase for each alternative. Take a synchronized backing track without that guitar as a separate input. Keep its fader fixed. Estimate overlap on active time-frequency bins across verse, chorus and muted passages. Flag masking by bass and kick in the lows, or a conflict with vocals and cymbals above. Let the player mark the instruments or bands to protect. When stems are absent, report aggregate overlap only.

Offer solo, full mix, mono sum and level-only controls. Compare a gain change, EQ change and cab change at matched audition level. If a level adjustment is enough, present it. A trade-off that helps a chorus but hurts the verse should remain two labeled options. Time-varying EQ or phrase-dependent changes need a live processor or separate presets.

## Search and synthesize

| Candidate | Construction | Check |
| --- | --- | --- |
| Nearest file | Weighted distance on full-resolution profiles. Exclude disabled and related sources in evaluations. | Retain the source identity and compare the true WAV. |
| Sparse blend | Search a shortlist of distinct sources. Fit nonnegative, unit-sum weights to the target curve with bounded complexity. Compare one, two and three sources before increasing the count. | For each support, check the exact quantized constraints and residual. Report shortlist coverage. |
| Virtual placement | Search within measured mic tracks using [IR19](virtual.md). | Preserve physical units, anchor IDs, interpolation model and uncertainty. |
| Generated correction | Apply bounded, smoothed residual EQ to an eligible anchor, using minimum phase or the measured phase template. | [Remeasure the final PCM](export.md). Retain the anchor as a bypass comparison. |

Use [the existing projection search](../../research/search/tone.py) to propose weights and the [RE2 runtime](../../virt/audit/re2.mjs) where its certificate applies. Unconstrained least squares alone does not enforce blend weights. A convex blend of dB curves and an aligned sum of waveform samples produce different sounds. Label the recipe domain and optimize again on the rendered result when necessary.

Keep separate scores for spectral error, protected-band change, mix overlap, waveform artifacts, device fit and preference. Eliminate invalid recipes, retain ties and show the trade-offs among feasible candidates. Never silently trade away a user-locked attribute. If the best candidate is still poor, play the residual and retain the original favorite.

## Acceptance

- Recover a known identity and a feasible synthetic two-source target. Test a deliberately unreachable target, a near-zero input band, phase cancellation, invalid weights and a changed reference. No invalid recipe can be labeled a match.
- Keep the 31-family exclusion rule for all 368 measured targets. Compare nearest, blend and correction on the same hidden targets. Report maximum and median error, 2 dB coverage, source counts, clipping, runtime and misses. Mark synthesized results separately from file retrieval.
- Use predeclared phrases for blind preference trials. Compare against level-only and EQ-only controls in the mix. Include a second instrument or rig to test whether a saved preference transfers. Record negative outcomes and no preference.
