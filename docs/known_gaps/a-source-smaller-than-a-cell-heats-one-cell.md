---
version: 1
id: a-source-smaller-than-a-cell-heats-one-cell
slug: a-source-smaller-than-a-cell-heats-one-cell
title: A source smaller than a cell heats one cell.
date: unknown
legacy:
  position: 7
  group: '**Known gaps (tracked, not gated yet):**'
kind: physics
gate: unknown
closes_at: 'unscheduled: closed for actions; a `HeatSource` built in code has no step'
---
**A source smaller than a cell heats one cell.** Heat's deposit puts all of a sub-cell source's power into
the cell it sits in, so total power is right but its density is P/dx³: 64× higher at 0.05 m cells than at 0.2 m.
Peak temperature near a spark therefore depends on the rig. *Closed for actions (2026-11-15):* an `ignite` must
have a radius of at least 0.3 m and a `strike` a width of at least 0.2 m, the coarsest rig's cell
(`data/world/actions.yaml`, held by `tests/test_act_validation.py`). A `HeatSource` built directly in code can
still be smaller.
