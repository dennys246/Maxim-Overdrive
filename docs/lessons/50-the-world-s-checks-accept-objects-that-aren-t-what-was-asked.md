---
version: 1
id: 50
slug: the-world-s-checks-accept-objects-that-aren-t-what-was-asked
title: "The world's checks accept many objects not judged fully what was asked for"
date: '2026-11-29'
section: Game and general engineering
amended: []
---
**Most specs the world accepted were judged only partly, or not, the object asked for.** *Evidence:* the spec generator
spike, stage 1 (`docs/design/research/specgen_spike/results.md`, "§6, decided", dev split). Of the 27B reference model's
120 paired samples, 116 pass M1 and 106 are also not degenerate; the owner, blind to model and arm, labelled 20 of those
106 "yes", 71 "partly" and 15 "no". H, the good-spec rate, is 0.167 [0.083, 0.267] against a bar of 0.8. `place` checks
legality, not meaning, so this measures the gap between them, not a fault in `place`. Its limits: one labeller, one
rubric under which "partly" isn't good, a page that shows exact shapes rather than cells, and the owner's exposure to an
analysis of how much the decision turned on these labels. *Consequence:* when imagination reaches the game (O57), the
world's acceptance can't stand in for "the object asked for": a generator rewarded on acceptance would learn to pass the
checks, as the plan already feared for physics, and whoever asked for an object has to read what was placed.
