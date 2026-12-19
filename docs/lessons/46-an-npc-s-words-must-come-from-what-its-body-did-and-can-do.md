---
version: 1
id: 46
slug: an-npc-s-words-must-come-from-what-its-body-did-and-can-do
title: "An NPC's words must come from what its body did and why it can't, or the voice invents the effort"
date: '2026-12-03'
section: Acting, refusals and learning
amended:
- date: '2026-12-18'
  why: slice 2's session 5 shows a persona's trait and a stale state invent too; facts now come from a typed snapshot
---
**A voice told that its body can't do something, but not why or what the body did, narrates attempts the body never
made; tell it what the body did, and why it can't.** *Evidence:* the vertical slice's scripted vendor, session 4 (2026-12-03,
`docs/design/reviews/slice_week4/session4.md`). It had one extinguisher charge (`npc.yaml`, `charges: 1`) and spent it
at tick 2,986. Through six more kindles its body could only warn or flee, yet its model lines claimed "Throw water from
a bucket", "Trying hoses but crate won't go out", "Used a mop, then some water" and "tried water, oil, nothing works":
35 model lines, none canned. In `warn`, its state 11 times, the prompt said "the {target} is burning and you can't put
it out" (`voice.py::facts`), with no cause (its charge was spent) and no record of what it had done; the model turned
"can't" into failed attempts. The owner still read it as alive ("uniquely responsive to me and the environment"),
and read the gap as the vendor "trying to engage with the environment but ... struggling". Rao et al. 2024
(https://arxiv.org/html/2407.03460v1) report the same failure for Minecraft NPCs (a failed give narrated as done) and
fix it by feeding each function's result into the next prompt and offering only the persona's functions. Maxim at
`22195a68` has no check of speech against the action record (searched: speech, hallucination, provenance,
`speech_param`; what it handles is a tool name the model invents, which an alias map redirects to a registered
tool, `src/maxim/runtime/executor.py:47-52`). *Consequence:* for the world, a Maxim NPC's voice is told each action's outcome on the clock it acts on and the
cause of any inability (an empty extinguisher, not just "can't"), and past-tense narration is built only from
executed events. For Maxim, a
Phase 3 question: whether speech should be checked against the body's action record, and whether the deferred
plan's "grayscale visibility in `tools_block`" (`docs/plans/deferred/sense_tool_registry.md:142`) is the place for it. Research:
`docs/design/reviews/slice_week4/action_bar_dive.md`.

*Amended 2026-12-18 (slice 2, `docs/design/reviews/slice2_build/session7.md`):* the rule held only by attention, and
slice 2's vendor broke it three ways 15 days later: its persona's "tired" became an "energy" the vendor doesn't have
(4 of session 5's 16 lines), its flight was always "for the alley's mouth" though `npc.refuge` may pick the far end,
and answers were told its last change of state, which can be minutes old. The fix builds each prompt from a typed
snapshot of the speaker read when the line is asked for (`spikes/slice2/slice2_server/grounding.py`), with a test per
fact. On the same model, 20 lines per prompt, lines naming a body state fell from 7 of 120 to 0 of 120, and "mouth"
while fleeing to the far end from 10 of 40 to 0 of 40. *Consequence:* a voice's facts are a typed record of what the
speaker's rules hold, built when the line is asked for, and a persona names manner, never a bodily state.
