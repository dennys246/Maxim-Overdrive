# OD-A20 gates, redesigned: the probe and its run (pymaxim 1.3.5)

Run 2026-12-19 by the part 0 author on the locked pymaxim 1.3.5 (this worktree's venv), each leg a fresh process under
`env -i TZ=UTC0 MAXIM_OFFLINE=1 HOME=<scratch>`. Maxim's clock is frozen at a chosen instant (`time.time` replaced before
`maxim` is imported), so no wall read and no spawn delay decides the result. Instants: 2027-01-15 00:00:05 and
12:00:05 UTC. `plant` sets `TemporalSignature.similarity` to 1.0 (the control).

```python
"""OD-A20 redesign probe: Maxim's clock frozen at a chosen instant in a spawned process (no wall read decides it)."""
import json, sys, time
T0 = float(sys.argv[1]); DELTA = float(sys.argv[2]); MODE = sys.argv[3]; PLANT = sys.argv[4] == "plant"
time.time = lambda: T0  # the frozen machinery: every Maxim wall read sees T0
from maxim.decisions.nac import NAc as NucleusAccumbens
from maxim.time.temporal_signature import TemporalSignature
if PLANT:
    TemporalSignature.similarity = lambda self, other: 1.0
nac = NucleusAccumbens()
anchor = TemporalSignature.from_timestamp(T0 - DELTA)
if MODE == "lone":
    act = float(sys.argv[5])
    nac.update_eligibility("npc", "a", act, temporal_sig=anchor)
    while ("npc", "a") in nac._eligibility:
        nac.decay_eligibility(0.9)
else:  # shares: an anchor-only node beside a live-trace node
    nac.update_eligibility("npc", "a", 1.0, temporal_sig=anchor)
    for _ in range(44):
        nac.decay_eligibility(0.9)
    assert ("npc", "a") not in nac._eligibility
    nac.update_eligibility("npc", "b", 1.0)
print(json.dumps(sorted(nac.distribute_reward("npc", 1.0))))
```

| Leg | Real (1.3.5) | Plant (similarity 1.0) |
|---|---|---|
| Gate 1, lone anchor node 0.0336, Δ 20 s, midnight | `[]` (nothing credited) | `a` 1.0 |
| Gate 1, the same at noon | `a` 1.0 | `a` 1.0 |
| Gate 2a, lone anchor node 0.03336 at noon, Δ 1 s | `a` 1.0 | `a` 1.0 |
| Gate 2a, the same, Δ 290 s | `[]` | `a` 1.0 |
| Gate 2b, anchor node beside a live trace (1.0 each), Δ 1 s | `a` 0.2307681, `b` 0.7692319 | `a` 0.2307692, `b` 0.7692308 |
| Gate 2b, the same, Δ 290 s | `a` 0.2304286, `b` 0.7695714 | `a` 0.2307692, `b` 0.7692308 |

Each gate's assertion (equal credit across its two legs) fails on the real code and passes under the plant, so each
can go red and its red comes from the calendar or the pacing alone. The class is `maxim.decisions.nac.NAc` at 1.3.5
(the checklist called it `NucleusAccumbens`).
