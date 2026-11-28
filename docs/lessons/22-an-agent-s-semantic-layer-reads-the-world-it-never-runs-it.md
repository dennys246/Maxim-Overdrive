---
version: 1
id: 22
slug: an-agent-s-semantic-layer-reads-the-world-it-never-runs-it
title: An agent's semantic layer reads the world; it never runs it
date: '2026-11-20'
section: Working with Maxim
amended: []
---
**SEM is where an agent perceives and acts, so it is tempting to let it carry world rules too.** *Evidence:* the
accelerant design (T18) began as SEM labels (porous, flammable, an accelerant with speed and intensity modifiers)
and a spread mechanism keyed on those labels. Our bridge already defines an Entity as sensors that reduce over
cells and modulators that act on them (`simcore/adapters/sem/bridge.py`), so a spread rule there would have made the
agent interface decide outcomes the authoritative server should, thresholded a whole entity's mean (D25), and taught
Maxim our rule table instead of fire's regularities. *Consequence:* T18: the accelerant is a per-cell pore-loading
field in the physics; SEM sensors derive porous, flammable and soaked from fields, and a `soak` modulator (Phase 2)
writes the field through the physics. For any engine embedding agents: tags an agent perceives are read-outs of
simulated state, so they can't disagree with the world, and interactions come from one set of laws rather than a
growing table of tag pairs. New sensors and modulators need no Maxim change; a new SEM concept would.
