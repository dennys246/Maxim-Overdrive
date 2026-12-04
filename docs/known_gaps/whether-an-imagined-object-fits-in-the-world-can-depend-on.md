---
version: 1
id: whether-an-imagined-object-fits-in-the-world-can-depend-on
slug: whether-an-imagined-object-fits-in-the-world-can-depend-on
title: Whether an imagined object fits in the world can depend on the rig.
date: unknown
kind: physics
gate: 'none: no strict red gate in tests/ names this gap (counted at R3, 2026-11-28)'
closes_at: 'unscheduled: the thin-features rule as a minimum authored size would remove it; no step is named'
---
**Whether an imagined object fits in the world can depend on the rig.** `imagination.place` refuses an object "smaller
than one cell at this resolution" when it covers no cell centre, which can happen at the coarse rig and not at a finer
one, and at the truth grid too. Measured at the offset (0.503, 0.503, 0.003) m, 2026-11-22: a wooden footstool with 4 cm
parts and a glass aquarium on a steel stand are refused at 0.1 m, and a steel locker of 1 cm sheets at 0.05 m (D34). Its
size and mass budgets are rig-independent; this check isn't. The thin-features rule (`docs/design/world_model.md` §1.1)
as a minimum authored size would remove it. On generated objects (the spec generator spike's M3 at 0.1 m,
`docs/design/research/specgen_spike/stage1/world_side.md`, 2026-11-28, dev): of the specs that pass M1, 126 of 683 from
the small model under A3 and 334 of 1,125 from the reference model are refused at the scene offset or the half-cell
offset, and placed over authored volume is 0.90 and 0.76 (small) and 0.84 at both offsets (reference). A refused spec
counts 0, so the ratio mixes `too_small` refusals with thin volume lost by placed specs.
