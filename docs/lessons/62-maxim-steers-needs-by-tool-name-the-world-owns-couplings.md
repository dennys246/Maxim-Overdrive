---
version: 1
id: 62
slug: maxim-steers-needs-by-tool-name-the-world-owns-couplings
title: Maxim steers hunger, thirst and cold toward tools by name, but no coupling between needs runs, so the world owns every one
date: '2026-12-07'
section: Perception and the body
amended:
- date: '2026-12-14'
  why: zero drift keeps a world-owned need unwritten only for homeostatic and draining drives; see lesson 72
- date: '2026-12-14'
  why: cold raising hunger is the controller's shivering, not a coupling (5b review BF-B1, O176)
---
**A Maxim NPC already acts on survival needs without any change to Maxim: as a `hunger`, `thirst`, `fatigue` or
`cold` drive rises, the action choice favours tools whose names contain matching words. What doesn't run is any
coupling between needs. A body YAML can declare one, and Maxim parses it and never reads it. So every coupling
(dehydration capping sweat, a plasma-volume limit) is the world's to compute.** *Evidence,* read at Maxim `origin/main`
`a36dc17fc` (2026-12-07): `decisions/nac.py:676-682` maps `hunger` to `eat`, `pick_up`, `food`, `consume`, `feed`;
`thirst` to `drink`, `water`, `consume`; `cold` and `thermal` to `warm`, `fire`, `blanket`, `huddle`. At `:2389` a
substring match adds 0.7 of the drive's value to a tool's score, "a semantic stand-in until EC integration". Nothing
maps heat to cooling, so a hot NPC gets no push toward shade. `CouplingSpec` (`embodiment/sem.py:146`, "implementation
deferred post-cradle") is parsed into `EntropicDriveSpec.coupled_to` (`embodiment/spec.py:297-313`). A grep of `src/`
finds no reader, and Maxim records that itself: `docs/plans/autonomic_layer.md` R-4 ("parsed and never read …
reserved for drive interaction"), and `docs/plans/grounding.md` asks each new YAML key to get a reader "unlike
`coupled_to` / `modulated_by`". An earlier draft of slice 3's plan claimed that rising hunger and thirst got no
corrective push. Reading `nac.py` showed the opposite, and the claim was withdrawn before it was committed.

*Consequence:* name the world's acts to match those words (`eat`, `drink`, `rest`, `warm`), and a future NPC's needs
steer it without a Maxim change. Compute couplings between needs in the world's body law, never in body YAML. A coupling
is plant physics only: a controller's response is never one, so cold raises hunger through the shivering the controller
commands, which drains the energy store, not beside it (`bodies.md` §8.2). Even once Maxim implements `CouplingSpec`, it
multiplies a drive's own `drift_rate`, and a need the world owns is a drive with `drift_rate: 0.0` that the world sets
(`base_humanoid.yaml:54`, "world-set, no auto-return"); for a rising drive above 1 that is not enough, because the body
tick still clamps and writes it (lesson 72). A multiple of zero drift is zero, so for world-owned needs the coupling
would stay a no-op by construction. That's no upstream ask while Maxim already records the field as reserved. Slice 3's
plan (`docs/plans/slice3.md` §9) and step 5b's needs-factoring input are where this applies. If a game ever needs Maxim
itself to couple needs, that is a question to Maxim's autonomic plan, not a new item.
