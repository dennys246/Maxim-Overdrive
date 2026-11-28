---
version: 1
id: 24
slug: a-sensor-must-be-something-a-receptor-could-sense-read-outs
title: A sensor must be something a receptor could sense; read-outs that are true can still be oracles
date: '2026-11-20'
section: Working with Maxim
amended: []
---
**Lesson 22 was half right.** *Evidence:* the fire redesign's bio-faithful research (`docs/design/fire_model.md`
§5, `research/fire_ladder/6_biofaithful_sem.md` §1.3) found that two of T18's derived labels, flammable and porous,
can't disagree with the world but still give every NPC knowledge no receptor delivers: they are material constants,
so an agent reading them learns our table, not fire. The other labels (soaked, burning) were yes/no, which thresholds
a whole entity's mean, the D25 hazard lesson 22 itself cites; `states_of_matter/sem.md` N2 ("fractions, never
labels") had already said so. *Consequence (pending the owner's ruling on fire_model §11 item 7):* the world computes the
physical stimulus at the receptor (tissue temperature at receptor depth, with incident flux internal; concentrations at the
nose; luminous flame in view), Maxim's receptors transduce it, and state reaches an NPC only as continuous fractions through a
percept. Two leak tests decide where a quantity lives: could an instrument at that spot measure it without a
nervous system (the world's), and is it transduction, meaning a threshold, gain, adaptation or latency (the
receptor's). Tissue is world physics even when its constants come from physiology papers: skin conduction and burn
damage belong to the world, or the body gets a second heat path (design review, `reviews/fire_model/bio_faithful.md`
S4). For any engine embedding agents: "computed from the world" is necessary for a sensor, not sufficient; it must
also be sensible.
