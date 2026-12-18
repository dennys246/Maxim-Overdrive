---
version: 1
id: O194
slug: reach-from-the-shoulder-sites-per-posture
title: 'Reach is measured from each posture''s shoulder sites, its length from a cited anthropometric source, replacing the axis segment (owner, 2026-12-17).'
date: '2026-12-17'
who: owner
owner_section:
- log: tile_and_client
  path: docs/design/tile_and_client.md
  cell: §2.1
---
**Reach is measured from each posture's shoulder sites, replacing the axis segment (owner, 2026-12-17).** Source: the
owner, in conversation while planning character art, accepted the author's proposal ("reach from shoulder sites per
posture, with the arm and lean lengths from a cited anthropometric source") in the words "yes, write up the shoulder
reach ruling for 5b". The contract is `bodies.md` §3.2, its one owner; `tile_and_client.md` §2.1's table and
`kinematics.md` §3.2 link to it. No code reads reach yet, so nothing built changes.
- **R1, the rule.** A point is in reach when it lies within the posture's `reach_m` of either of the posture's two
  shoulder sites (site set `joints`). This replaces DC-N9's 1.5 m from the feet-to-head axis segment.
- **R2, the numbers.** `reach_m` (arm plus lean) and the shoulder sites' positions are archetype data per posture,
  taken from a cited anthropometric source with its percentile and population named, never a round number.
- **R3, no server arm.** The envelope is fixed per posture; the server steps no arm. The difference between it and the
  arm step 8's client draws is the ANALOG Known gap 5b's code enters, in place of "reaches the floor as easily as its
  chest".

*Why (author's reading).* The axis rule admits points up to 1.8 + 1.5 = 3.3 m above the floor, against a standing
overhead reach of roughly 2.1–2.3 m (the author's recollection, to be replaced by the cited source), and a point on
the floor 1.5 m away as easily as one at the chest. Maxim agents learn what their bodies can do from what the world
allows, so the excess would be learned as fact (lesson 75).

**The two open points, ruled (owner, 2026-12-17).** The owner accepted both of the author's recommendations
("Agreed with your recommendations"):
- **R4, the floor.** One radius per posture, with no height cap. A standing body's `reach_m` is less than its
  shoulders' height, so a point on the floor needs `crouch`. A client may send `posture` before `grab` for a player's
  convenience; the world adds none. *(Author's arithmetic:* from shoulders about 1.47 m up, a radius that reached the
  floor 0.3 m from the feet would be about 1.5 m, reaching about 3 m up.)
- **R5, held things.** A held item doesn't lengthen reach in v1; an item that needs to waits for its own ruling.
