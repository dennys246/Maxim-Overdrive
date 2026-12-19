---
version: 1
id: O218
slug: contact-is-one-implicit-solve-per-contact-cluster
title: "`fire_solid.md`: Contact conduction is one implicit solve per contact cluster, the objects and skins its `contact` rows join (owner, 2026-12-18)."
date: '2026-12-18'
who: owner
owner_section:
- log: fire_model
  path: docs/design/fire_solid.md
  cell: "§3.2"
---
**`fire_solid.md`: Contact conduction is one implicit solve per contact cluster, the objects and skins its `contact` rows join (owner, 2026-12-18).** Source: the fire_solid amendment's contract choices (C1–C6, sent to the owner through the coordinating session), after the status pass on `reviews/fire_solid/fold.md` (O208); the owner: "yes, accept all six, and check the fire note first" (2026-12-18, relayed). This record is the ruling. - **The rule:** the contact conductance joins the two sides in one system, so each side gains exactly what the other loses, at any node size. - **Why** (D, one 0.5 s step at h = 1,000 W/m²K, object node 600 K at 560 J/m²K): Robin solves on both sides with the other frozen don't conserve (79.2 against 110.5 or 147.5 kJ/m², Determinism FS-S12); a flux computed once on the object side and handed to the skin overshoots the skin's first node when its capacity is under h·Δt (842 K against the object's 458 K at 75 J/m²K), which collides with refining node spacing, and exchanges 79.2 kJ/m² against 68.1 coupled. The coupled solve stayed bounded at every capacity tried. - **Cost:** a solve per contact cluster instead of per column.
