---
version: 1
id: 23
slug: maxim-s-sensors-pull-so-a-frame-must-be-published-when-an
title: Maxim's sensors pull, so a frame must be published when an action applies, not only when time moves
date: '2026-11-20'
section: Working with Maxim
amended: []
---
**Maxim's `Sensor.read()` is a pull with no tick argument, and its modulator tool reads every sensor on the entity right
after `execute` returns, as the action's "cascade effects" (`ModulatorAffordanceTool`, pymaxim 1.3.3). A world that
publishes frames only at physics steps would show the agent the world from before its own act.** *Evidence:* step 3b
part (a) moved the SEM instruments onto published frames (`simcore/core/frames.py`). With publication removed from the
window's close (a planted mutation of `World.__init__`),
`tests/test_sem_bridge.py::test_strike_moves_the_integrity_sensor` went red: the strike landed and the integrity reading
did not move. *Consequence:* every write window that closes publishes, so an application's effect is in the next read
(since step 5a's PR 4a, one frame per tick that applied a record or ran physics, held by
`tests/test_ownership.py::test_the_shipped_path_publishes_one_frame_per_tick_with_a_record_or_physics`). For any engine:
an agent that perceives by pulling needs its own act reflected in the next pull, or its efference copy has nothing to
match; publish on change, and make the action's commit a change. *Amended 2026-11-20 (`sem_stimuli.md` §6.2):* NPC
stimuli are pushed each tick, so the post-`execute` cascade read sees the pre-act frame. Push and pull now hold at
different layers; the cascade read is logging, never credit, and the act's effect reaches the actor in the next tick's
frame.
