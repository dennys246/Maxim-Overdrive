---
version: 1
id: O217
slug: the-contact-skin-is-sized-from-diffusivity-and-burn-time
title: "`fire_solid.md`: The contact skin's depth is at least 3√(α·t_h) with t_h = 1,500 s, and it sits on top of the face's cell (owner, 2026-12-18)."
date: '2026-12-18'
who: owner
owner_section:
- log: fire_model
  path: docs/design/fire_solid.md
  cell: "§3.2"
---
**`fire_solid.md`: The contact skin's depth is at least 3√(α·t_h) with t_h = 1,500 s, and it sits on top of the face's cell (owner, 2026-12-18).** Source: the fire_solid amendment's contract choices (C1–C6, sent to the owner through the coordinating session), after the status pass on `reviews/fire_solid/fold.md` (O208); the owner: "yes, accept all six, and check the fire note first" (2026-12-18, relayed). This record is the ruling. - **The rule:** α is the face material's diffusivity and t_h §4.6's longest run, about 96 mm for concrete. The skin is no longer half the finest cell inside it. - **Evidence** (D, rerun of Physics P-S9's 1D model; flux as a fraction of the closed form at 0.2, 0.1 and 0.05 m): 25 mm inside the cell, 0.70, 0.87, 1.26 at 600 s; 25 mm on top, 0.67, 0.75, 0.86; 50 mm on top, 0.996–0.998 at 600 s but 0.88, 0.92, 0.96 at 1,500 s; 100 mm on top, 1.000 at both. - **Cost, named:** more skin nodes, and over its depth the skin counts the top cells' heat capacity twice, booked as Δ(skins). Options not taken: 25 mm with a known gap (a cross-grid difference), and a fixed 50 mm (holds only to about 600 s).
