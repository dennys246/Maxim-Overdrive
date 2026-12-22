---
version: 1
id: an-imagined-object-enters-the-books-on-no-input-line
slug: an-imagined-object-enters-the-books-on-no-input-line
title: An imagined object enters the books on no input line
date: '2026-12-19'
kind: physics
gate: 'none: no input line exists to gate yet; the destruction books are gated in tests/test_destroyed_mass.py'
closes_at: 'unscheduled: no step books the world''s inputs yet; `tile_and_client.md` §5.4''s ledger lists sources and combustion, and an imagine line would join it'
---
**An imagined object enters the books on no input line.** The mass ledger (O249, O251) books what destruction moves: the
debris pool and the air fill. The world books no input: a source's power reaches the cells with no counter (the
destruction gates compute it as P times t), and an `imagine` record's object is painted (`MaterialGrid.paint`) with its
mass and heat on no line, at the temperature of the cells it replaces, so one painted into hot air starts hot (the
mirror of `a-destroyed-cell-fills-with-air-at-the-solid-s-temperature`). **Measured** (round 1 of the mass ledger,
Physics P1, `docs/design/reviews/mass_ledger/round1_physics.md`): a 0.6 m wood crate imagined at ambient, at (2.2, 1.2,
0) after a 500 kW fire's 150 s, adds 129.60 kg and 4.40 MJ above 0 °C (1.9% of that world's heat; 2.8% of a fresh
scene's) at 0.2 m and at 0.1 m. Into hot air (delta 1, Physics DP2, `delta1_physics.md`): a 0.4 m wood cube imagined on
the burning crate lands on air up to 52 °C at 0.2 m and 122 °C at 0.1 m and adds 1.98 and 2.14 MJ, against 1.31 MJ at 20
°C: 0.68 and 0.84 MJ from no source. Nothing is lost: the books can't be checked from the world's own state, only with
inputs computed outside it. The admin `set_material` (`boundaries.md` §6.1), when it is built, would remove a cell's
mass and heat on no line too: its step books it through Topology's destroy or adds its own line.
