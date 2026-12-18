---
version: 1
id: 75
slug: a-convenience-in-a-capability-rule-is-learned-as-fact
title: A convenience in the world's capability rules is learned as fact by the agents who live under them
date: '2026-12-17'
section: Perception and the body
amended: []
---
**A generous interaction radius is a usability choice in an ordinary game. When the actors are Maxim agents learning
what their bodies can do, the world's capability rules are the ground truth they learn from, so any slack in a rule
becomes a false belief about bodies. Capability rules are drawn from a body's measured dimensions; conveniences for a
player belong in the client, which may send extra intents, never in the world's rule.** *Evidence:* `tile_and_client.md`
§2.1's reach (DC-N9, tagged `[engineering]`) was 1.5 m from the feet-to-head axis segment: it admits points up to
3.3 m above the floor, against a standing overhead reach of roughly 2.1–2.3 m (the author's recollection, to be
replaced by the cited source at 5b), and a floor point 1.5 m away as easily as one at the chest, which `bodies.md` §3.2
had marked ANALOG. The owner's question while planning character art, whether reach should belong to a cylinder when
the figure has arms (2026-12-17), found it before any code read it. *Consequence:* O194 measures reach from each
posture's shoulder sites, with lengths from a cited anthropometric source, and leaves a floor convenience (sending
`posture` before `grab`) to the client.
