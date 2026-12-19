---
version: 1
id: O217
slug: the-contact-skin-is-sized-from-diffusivity-and-burn-time
title: "`fire_solid.md`: The contact skin's depth is at least 3√(α·t_h) with t_h = 1,500 s, and the skin is counted in the cells it overlaps (owner, 2026-12-18)."
date: '2026-12-18'
who: owner
owner_section:
- log: fire_model
  path: docs/design/fire_solid.md
  cell: "§3.2"
---
**`fire_solid.md`: The contact skin's depth is at least 3√(α·t_h) with t_h = 1,500 s, and the skin is counted in the cells it overlaps (owner, 2026-12-18).** Source: the fire_solid amendment's contract choices (C1–C6, sent to the owner through the coordinating session), after the status pass on `reviews/fire_solid/fold.md` (O208); the owner: "yes, accept all six, and check the fire note first" (2026-12-18, relayed). Its placement was amended before merge on the delta round's NF-D1 (`reviews/fire_solid/delta1_physics.md`): the owner, "yes, go with skin counted in the cells" (2026-12-18, relayed). This record is the ruling. - **The rule:** α is the face material's diffusivity and t_h §4.6's longest run: 104 mm for `core.yaml`'s concrete, 0.42 m for its steel. The skin is the overlapped cells' sub-cell profile: each cell's field is the volume integral of the skin and the cell's part below it, and every other writer of those cells' energy (heat's lateral conduction, deposits, damage) updates the profile, not only the mean. - **Evidence** (D, a 1D column with the surface held at ΔT; `_durable/fire_solid_amend/nfd1/options.py`): the flux is 0.9998–1.0001 of the closed form at 600 and 1,500 s at 0.2, 0.1 and 0.05 m, and 0.86, 0.95, 0.95 at 1,500 s for a 50 mm skin (`_durable/fire_solid_delta2/delta2_physics/probe.py`). The top cell is within 0.003 of the exact erfc mean to 1,500 s at every spacing; with the skin on top of the cell, the first ruling, it read 0.000–0.008 of ΔT against 0.12–0.63, a cold floor for every cell consumer. - **Cost and fallback:** more skin nodes, and the writer rule's cost, which 6.0b measures, lateral conduction included, with a determinism check. If it misses either bar, it returns to the owner, with the skin on top plus a Known gap and a strict red gate as the alternative; never silently. Options not taken: 25 mm (a cross-grid difference), a fixed 50 mm (holds to about 600 s), and the skin inside the cell beside its own node (as cold as on top, undefined when the skin is deeper than dx).
