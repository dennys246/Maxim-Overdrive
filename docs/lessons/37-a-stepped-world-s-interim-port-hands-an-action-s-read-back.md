---
version: 1
id: 37
slug: a-stepped-world-s-interim-port-hands-an-action-s-read-back
title: A stepped world's interim port hands an action's read-back whatever physics ran on that call, and Maxim learns from it
date: '2026-11-22'
section: Working with Maxim
amended: []
---
**Through a submit-and-step port, Maxim's "read right after execute" shows an instant effect (a strike's crater) in the
action's own read-back, but a slow one (a fire's heat) on whichever later call happens to run a physics tick, and Maxim
learns from that read-back.** *Evidence:* since step 5a's PR 4a a frame is published once per tick (sim_core.md §4), so
the bridge writes through a `Port` its test or host owns (§13): each call that reaches stage 2 is one record and one
tick (`tests/test_sem_bridge.py::test_the_membrane_steps_only_through_its_port_one_tick_per_call_that_reaches_stage_2`).
The PR's Bio-faithful review drove pymaxim 1.3.3's `ModulatorAffordanceTool` through that port, alternating `ignite` and
`extinguish` on the crate: `temperature_max` read back 20.0 for calls 1 to 4, 21.29 on call 5 (a physics tick) and 22.15
on call 10, an extinguish. In 1.3.3 that read-back is more than logging, though it is not reward credit:
`maxim/embodiment/tool_bridge.py` reads every sensor after `execute` (line 584), passes the readings to
`Cerebellum.observe_from_action(actual=...)` (line 885) whenever a cerebellum is attached (line 860), and puts them in
the tool's output as `entity_state` (line 908), which reaches the LLM. The cerebellum is a forward model "for sensory
prediction instead of reward" (`cerebellum.py`'s docstring), so the douse's predictor learns to expect heating, and the
model reads that it heated; NAc's credit comes from the interoceptive drives, not from this read. Lesson 23's amendment
("the cascade read is logging, never credit") holds for reward, not for prediction or the prompt (PR 4a delta 2, D2-N2).
*Consequence:* no outcome bar is measured through the port (§13), and `phase1/agents` replaces it with a pending result
and the effect in a later frame. For Maxim: this is lesson 6's point, already Phase 3's OD-A16 (effects measured later;
the cerebellum observing at settle), and this is new evidence for it, not a new item.
