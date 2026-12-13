---
version: 1
id: 69
slug: before-arguing-a-trigger-read-the-plans-a-decision-kept
title: Before arguing against a trigger, read the plans the decision kept, not only those it changed
date: '2026-12-12'
section: Working with Maxim
amended: []
---
**A capability can be gated by a plan whose trigger the decision you argue against kept on purpose, and the clause
that keeps it is the one to answer.** *Evidence:* the OD-C18 draft (`docs/maxim_upstream/vision_DRAFT.md`) first
argued only against G4's re-keying of the cross-modal fabric. Round 1's Bio-faithful review (BF1) found that
`deferred/substrate_native_orienting.md` already sequences vision before binding and waits on a physical-robot
trigger. The fold then claimed G4 had left that trigger behind; the delta round's Executor review (DX1,
`docs/design/reviews/vision_upstream/delta_executor.md`) found G4's clause keeping it: "the orient line ... keeps its
physical-robot trigger, because Minecraft is not a `maxim.robots` controller". Round 3 then found the draft calling
a per-phase trigger a new convention, though Maxim already has per-item triggers. *Consequence:* before an upstream
argument about a trigger, list every plan the decision re-keyed and every plan it kept, quote the clause that keeps
each, and search for the convention you are about to call new.
