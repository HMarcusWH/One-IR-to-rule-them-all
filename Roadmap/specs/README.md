# Build specifications

[Roadmap and full dependencies](../README.md#build-order) · [Existing capabilities](../../docs/README.md#what-has-already-landed) · [Data contracts](interfaces.md) · [Evidence](../research/README.md)

All features here are proposed. Start with a failing fixture, implement one behavior and replay the relevant control. The diagram shows how the proposed components exchange data. The [build table](../README.md#build-order) gives the PR dependencies.

```mermaid
flowchart TD
    L["Local IR library"] --> A["Blind audition"]
    F["Frozen capture session"] --> R["Per-slot recovery"]
    R --> P["Retake decision"]
    R --> V["Virtual microphone"]
    A --> T["Tone search"]
    V --> T
    A --> E["Device export"]
    T --> E
    E --> W["Decoded WAV preview"]
    P --> C["Session evidence"]
    W --> C
```

| First change | Read | First check |
| --- | --- | --- |
| A player can keep a favorite | [IR20a](audition.md) | Replay a vote, undo it and restore the same candidate pair. |
| A player can describe or match a sound | [IR20b](tone.md) | Recover a known blend and decline an infeasible target. |
| A player can hear the exported result | [IR20c](export.md) | Reopen the WAV and compare its output with the full chain. |
| An engineer can detect a lost take | [IR12–15 and IR18](capture.md) | Drop X1A start and check that the prior stop is revoked. |
| A player can explore a mic path or personal rig | [IR19 and IR20d](virtual.md) | Check the geometric fixture and keep acoustic validation pending. |
| A reviewer can reproduce the decision | [IR11, IR16–17 and IR21](verification.md) | Reject a proof or WAV from another session. |
