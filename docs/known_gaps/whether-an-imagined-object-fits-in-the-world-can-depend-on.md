---
version: 1
id: whether-an-imagined-object-fits-in-the-world-can-depend-on
slug: whether-an-imagined-object-fits-in-the-world-can-depend-on
title: Whether an imagined object fits in the world can depend on the rig.
date: unknown
legacy:
  position: 13
  group: '**Known gaps (tracked, not gated yet):**'
kind: physics
gate: unknown
closes_at: 'unscheduled: the thin-features rule as a minimum authored size would remove it; no step is named'
---
**Whether an imagined object fits in the world can depend on the rig.** `imagination.place` refuses an object
"smaller than one cell at this resolution" when it covers no cell centre, which can happen at the coarse rig and
not at a finer one, and at the truth grid too. Measured at the offset (0.503, 0.503, 0.003) m, 2026-11-22: a wooden
footstool with 4 cm parts and a glass aquarium on a steel stand are refused at 0.1 m, and a steel locker of 1 cm
sheets at 0.05 m (D34). Its size and mass budgets are rig-independent; this check
isn't. The thin-features rule (`docs/design/world_model.md` §1.1) as a minimum authored size
would remove it.
