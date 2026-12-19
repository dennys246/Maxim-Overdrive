---
version: 1
id: O220
slug: the-flame-flux-is-absorbed-in-depth-and-verified
title: "`fire_solid.md`: q''_fl is absorbed in depth with the heater's κ, and 6.1 verifies the flame path against a superposed closed form (owner, 2026-12-18)."
date: '2026-12-18'
who: owner
owner_section:
- log: fire_model
  path: docs/design/fire_solid.md
  cell: "§4.4"
---
**`fire_solid.md`: q''_fl is absorbed in depth with the heater's κ, and 6.1 verifies the flame path against a superposed closed form (owner, 2026-12-18).** Source: the fire_solid amendment's contract choices (C1–C6, sent to the owner through the coordinating session), after the status pass on `reviews/fire_solid/fold.md` (O208); the owner: "yes, accept all six, and check the fire note first" (2026-12-18, relayed). This record is the ruling. - **The rule:** the flame's flux goes in at the same depth profile as the heater's (§4.1, as §4.6's FDS runs), and a 6.1 gate runs the solid with losses off and constant k and c under a flux stepped by q''_fl at a prescribed t_flash, against the heater solution superposed and shifted (conduction is linear there). - **Why:** the flame path had no verification reference (Physics P-B3), and q''_fl's absorption site was unstated (its NF2), so convection left on while flaming or a misplaced deposit would be fitted away into q''_fl, which `torch_pilot.md` TP2 reuses on every flaming part. Options not taken: surface or split absorption; an FDS case with a stepped `EXTERNAL_FLUX`, which stays optional; a known gap.
