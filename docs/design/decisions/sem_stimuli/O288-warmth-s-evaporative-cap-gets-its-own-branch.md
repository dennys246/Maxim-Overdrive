---
version: 1
id: O288
slug: warmth-s-evaporative-cap-gets-its-own-branch
title: 'Warmth''s evaporative cap gets its own branch, design note first; 3b ships the skin''s guard, a red gate and the gaps (owner, 2026-12-26).'
date: '2026-12-26'
who: owner
owner_section:
- log: sem_stimuli
  path: docs/design/bodies.md
  cell: §8.2
---
**Warmth's evaporative cap gets its own branch, design note first; 3b ships the skin's guard, a red gate and the gaps
(owner, 2026-12-26).** Source: 5b PR (3b)'s delta round 1 (Trust N-A); the owner, relayed by the coordinating
session: "agreed with your recommendations", then, once the cap was found to cross a module contract, "agreed with
your recommendations on both", reversing a ruling to build the cap in 3b.
- **The finding.** Warmth's plant evaporates sweat times latent heat at any skin temperature. Gagge 1986 caps it at
  E_max, from the skin's saturation vapour pressure against the air's, with a drip rule and skin diffusion. The
  omission was recorded at BF-6 (`sweat-evaporates-whatever-the-air-holds`) for a hot, humid room; delta 1 found the
  cold side: an accepted file (set points 1 K, sweat ceiling 2e6 g/min) drove the skin to −109.7 K, and the worst
  transient behind the skin's 0.2 °C quantum is cooled by that evaporation.
- **In 3b.** Tissue holds its skin to 0–10,000 K, raising `StoreBoundExceeded` as a need's store does. A strict red
  gate, "the skin stays physical without raising", holds the extreme file; both gaps name it. Latent heat becomes
  Gagge's 0.68 W·h/g (2.448 MJ/kg), primary. No cap code.
- **The cap's branch.** It starts with a design note choosing where the cap lives: warmth's plant given tissue's
  reservoir (the module contract's `PlantStep`), or evaporation moved into tissue's implicit step (a new exchange,
  ledger term and digest layout). Architecture, Physics and Bio-faithful review it. It adds a constant ambient
  humidity to `tissue.yaml`, settles skin diffusion, takes Gagge 1986's respiratory heat loss, E_res and C_res (scan
  lines 942–949; owner, 2026-12-26: "agreed, the cap branch takes breathing's heat loss"), re-derives both quanta
  and flips the red gate. If agents part 1 has merged, a moved quantum changes a row's identity: the row and
  binding-table versions bump, part 1's goldens are re-recorded and older logs are refused by name.
- **Dropped:** a build-time refusal of sweat ceilings the skin can't supply, which would guard a law that is wrong
  outside its domain.
