---
version: 1
id: O279
slug: the-body-s-cited-values
title: 'The body''s cited values replace tile §2.1''s numbers from memory; unsourced values go in marked (owner, 2026-12-23).'
date: '2026-12-23'
who: owner
owner_section:
- log: tile_and_client
  path: docs/design/tile_and_client.md
  cell: §2.1
---
**The body's cited values replace tile §2.1's numbers from memory; unsourced values go in marked (owner,
2026-12-23).** Source: the owner, relayed by the coordinating session: "at the prompt for 3b, accept the cited values",
then on ε "accept 0.98 on the two reviews", then, after 3b's paper round 1, "accept the amendments" (amendment
4). Found building 5b PR (3b): tile §2.1's body numbers, tagged "from memory,
to verify", were off by up to 3× against the sources (lesson 99).
- **Cited, into `data/`:** convection h_c 3.4 W/m²·K (de Dear et al. 1997, a standing thermal manikin in still air,
  read at the abstract); specific heat 2,980 J/kg·K (Xu, Rioux and Castellani 2023, calculated, read at the abstract)
  times the archetype's 84.6 kg (ANSUR II's median), 252 kJ/K; skin ε 0.98 (Steketee 1973, read through two reviews,
  PMC7110787 and PMC4769707: the paper has no abstract the author could read).
- **tile §2.1 is corrected in place** with those sources, word-neutral, and its derived figures recomputed; the old
  numbers are not Known gaps.
- **No primary source:** basal 80 W, the skin-blood-flow gains, the layer depths and the vasoconstricted floor go in
  marked as unsourced, never as cited, and are listed in `known_gaps/warmth-s-unsourced-body-values.md`.
- `bodies.md` §11's worked figures are re-derived for the partitioned scheme (O277) before measuring (B30).
- Amendment 4: radiating from the whole skin area is unsourced (a standing body's limbs and trunk see each other) and
  marked so; the integrated radiative coefficient is validated against de Dear 1997's measured whole-body h_r,
  4.5 W/m²·K, as an outcome bar. Every stand-in parameter, not only the four above, goes in marked unsourced (BF-5).
- Amendment 9 (owner, 2026-12-24, relayed, on the coordinator's recommendation: "apply Fanger 0.73"): the skin radiates
  from Ar/AD 0.73 of its area (standing; Fanger 1970, secondhand: de Dear et al. 1997 quote it), an archetype value,
  replacing amendment 4's full area. The bar reads "4.42, 1.8% below 4.5; no scatter, so no pass band; the range
  is context" (4.3–4.7; owner, 2026-12-24, relayed: "agreed with your recommendations on D1 through D4", the
  coordinator's D2), pinned by `tests/test_tissue.py`.
