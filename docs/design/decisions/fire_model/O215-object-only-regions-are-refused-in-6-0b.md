---
version: 1
id: O215
slug: object-only-regions-are-refused-in-6-0b
title: "`fire_solid.md`: An act or a reading on a region that holds only fuel objects is refused from step 6.0b until `subcell_solids.md` S3 (owner, 2026-12-18)."
date: '2026-12-18'
who: owner
owner_section:
- log: fire_model
  path: docs/design/fire_solid.md
  cell: "§2"
---
**`fire_solid.md`: An act or a reading on a region that holds only fuel objects is refused from step 6.0b until `subcell_solids.md` S3 (owner, 2026-12-18).** Source: the fire_solid amendment's contract choices (C1–C6, sent to the owner through the coordinating session), after the status pass on `reviews/fire_solid/fold.md` (O208); the owner: "yes, accept all six, and check the fire note first" (2026-12-18, relayed). This record is the ruling. - **The rule:** `applier._check_region` keeps refusing a region with no cell part, under a new code, `object_only_region`, rather than `region_gone` (a live object isn't gone); `Frame.reading` refuses it instead of 0.0 or NaN; `bridge.region_parts` gives it no instruments and no modulators. `fire_solid.md` §2's widening ("a region with a live object isn't gone") waits for S3, which defines acts on objects. - **Why:** without it a `strike` on a plank craters the floor beneath and reports success (`damage/strike.py` masks by `grid.solid`), and an intact object reads integrity 0.0 (`reductions.region_integrity`). Options not taken: never giving fuel objects a region before S3 (a rewrite of §1.3, scenes, specs, `torch_pilot.md` §3 and `client_objects.md`); limiting strike's loss to the named region (changes strike everywhere). - **Built by 6.0b,** the step that first makes such regions, with a refusal test per act and per reading.
