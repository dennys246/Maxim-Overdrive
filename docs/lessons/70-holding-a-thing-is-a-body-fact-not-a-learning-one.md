---
version: 1
id: 70
slug: holding-a-thing-is-a-body-fact-not-a-learning-one
title: "What an agent senses and holds are facts the host owns; Maxim decides both itself today, and ties holding to credit"
date: '2026-12-12'
section: Acting, refusals and learning
amended: []
---
**Whether an agent perceives a thing and whether it holds one are facts about its body and the world: they come from
the host, not from the agent's own tools, and never depend on its learning path.** *Evidence:* read at Maxim
`origin/main` `2247994bd` (2026-12-12) for the owner's discover, touch, grab and use design, and run in this branch's
review (`docs/design/reviews/affordance_lifecycle/round1_executor.md`). `tools/discovery.py::SensePresenceTool` lists
every scene entity with its affordances and live sensor values, and `sense(name)` reads any entity at any range: a
stronger oracle than lesson 24's. Mechanism B decides acquisition from an affordance name and a flag on a tool's
successful return, which under this game's propose, receipt and settle contract would hold a thing before the world
decides the grab. Maxim's open bug D86 already finds acquisition unreachable in production; the review's runs add that
it happens only when credit booking runs (no bridge, interactive mode or a speculative call all skip it), that a
booking exception skips it too (read, not run), and that a drop leaves `read_*` tools behind. The search also taught
the method: a first draft missed D86 (`docs/bugs/`) and the grounding line, which owns transfer between things, and
asked for kind-keyed credit against that line's thesis. *Consequence:* step 5b adopts the design (O171), so the world applies
a pick-up as a logged intent and tells the agent as a fact, and discovery comes through sight (O159), never a scene
list (lesson 66 holds the same for routes). For Maxim, OD-C19 asks each owning plan (O170), and OD-I14 is evidence for
D86. Before an upstream draft, search Maxim's `docs/bugs/` and the active lines, not only `docs/plans/`.
