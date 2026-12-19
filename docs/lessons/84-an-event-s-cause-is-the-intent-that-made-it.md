---
version: 1
id: 84
slug: an-event-s-cause-is-the-intent-that-made-it
title: An event's cause is the intent that produced the change, not the intent that started what changed
date: '2026-12-19'
section: Acting, refusals and learning
amended: []
---
**An event's `cause` names the intent whose application produced the change, not the intent that started the thing
that changed. Tagging an event with its subject's origin turns another actor's act into the agent's own.**
*Evidence:* step 5b PR (2) first tagged a `pilot_ended` event with the pilot's own `kindle`, so a pilot another actor
doused reached its owner as the result of its own intent. Maxim joins an outcome to an act by the act's invocation id
and links a later physical event to its source through `caused_by` (`docs/plans/thalamic_relay.md` §5.2, Maxim
origin/main f5c40b379, read 2026-12-19), so that tag would have presented an exafferent event (someone else put my
fire out) as reafferent (my fire ended as I meant), and credited the owner's `kindle` with an outcome it didn't
produce (review round 1, Bio-faithful SF-1). O224 R5 reversed it: the douse's `(actor, seq)` is the cause, and an
event no intent produced (an expiry, a path a world change blocked) carries its owner's intent. A halted body now
carries no cause at all, since no intent drives it (delta Bio-faithful NIT A). *Consequence:* every event a world
emits into an agent's experience is attributed at the stage that produced it, and an engine test plants the other
attribution and goes red (`tests/test_bodies.py::test_another_actor_s_douse_ends_a_pilot_with_its_own_intent_as_the_cause`,
two actors). It mirrors Maxim's two-slot attribution, so no Phase 3 item is owed.
