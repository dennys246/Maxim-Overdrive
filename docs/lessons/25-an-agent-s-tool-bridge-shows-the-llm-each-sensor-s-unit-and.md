---
version: 1
id: 25
slug: an-agent-s-tool-bridge-shows-the-llm-each-sensor-s-unit-and
title: An agent's tool bridge shows the LLM each sensor's unit and value, so a faithful stimulus is still a label to the LLM
date: '2026-11-20'
section: Working with Maxim
amended: []
---
**Delivering physics instead of labels doesn't keep a language model from reading the physics as a label.**
*Evidence:* Maxim generates a read tool per sensor ("Returns value in {sensor.unit}", returning `value` and `unit`)
and a sense tool naming every sensor (`embodiment/tool_bridge.py:295-321`, `:1002-1020` at `origin/main`
`043eab8f`), found by the SEM stimulus design review (`reviews/sem_stimuli/bio_faithful.md` S2). A skin sensor reads
"celsius … 47.3", and 47 °C means "burning" to the LLM. The same review round found two smaller traps: Maxim clamps
NaN to the top of a sensor's range (`max(lo, min(hi, nan))` is `hi`), and a single digest over the whole stimulus
registry would freeze every law it was meant to keep replaceable (`architecture.md` A-B2). *Consequence:* no
learning claim rests on an LLM-primary NPC alone (substrate-side measures, a counter-prior or dose–response
instead); a question to Maxim on withholding world-channel read tools (`sem_stimuli.md` M19); NaN refused at three
layers; and versions recorded per bound row. For any engine: audit what the agent's *language* channel sees, not
only what its sensors carry.
