---
version: 1
id: 73
slug: a-one-shot-resource-needs-its-option-value-in-the-table
title: A mind that scores acts by what they save spends a one-shot resource at once unless keeping it is a value too
date: '2026-12-17'
section: Acting, refusals and learning
amended: []
---
**A utility score that counts only what an act saves now treats a resource that can be spent once as free, so the
mind spends it at the first chance. That kills the dilemma the resource was there to make. Keeping the resource has to
be a value of its own (an option value) in the table the mind is given.** *Evidence:* slice 2's scripted AI
(`spikes/slice2/slice2_server/ai.py`, `data/ai.yaml`, 2026-12-17). Without a `water` value it sprayed the dumpster
9.2 s after it lit, in every run: the one douse that saves everything, over before the player could act or ask. With
`water` at 0.4 it switches the fan off at 9.4 s and keeps the tank. It sprays only when the player asks
(`test_slice2_metrics.py`'s fixture: `fan_off` once, `spray_stall` once, after the request). The same table shows the
cost of getting the value wrong the other way. With `water` 0.4, `wet_cost` 0.7 and `exposure` 0.1, the room head's
best score is 0.1 even when the player asks, under the 0.2 threshold, so that act can never be taken
(`test_slice2_ai.py::test_the_room_head_is_out_of_reach_with_the_shipped_values`). *Consequence:* a value table for
any NPC with a scarce act says what keeping each scarce thing is worth, and a test computes each act's best reachable
score against the threshold, so an act no state can reach is caught in the gate and not in a playtest. For Maxim
agents the same question goes to whatever stands in for the table: what tells the agent that a spent option is gone.
Slice 2's verdict asks it of Phase 3.
