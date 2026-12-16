---
version: 1
id: O134
slug: slice-2-build-rulings-on-the-room-rack-and-plume
title: Slice 2's build-review rulings on the room, the rack and the dumpster's plume (owner, 2026-12-14).
date: '2026-12-14'
who: owner
owner_section: []
---
**Slice 2's build-review rulings on the room, the rack and the dumpster's plume (owner, 2026-12-14).** The build review's round 1 (`docs/design/reviews/slice2_build/`) found four modelling choices that were the owner's, put to them with a recommendation each; they took each recommendation. (1) A tripped rack leaves the fan as it was: the trip takes the AI's hand off the switch, not the fan's power (Architecture A1: a trip that stopped the fan locked the rack down for good once the room passed 80 °C). (2) The room has no envelope leak; the fan alone ventilates it, as `docs/plans/slice2.md` §3.3 says (A2: an unrecorded 50 W/K had crept in). (3) The dumpster stands a metre off the data center's wall, so its fire rises as a free plume (Physics PH2: against the wall it rises as its mirror image's, about four times hotter at the intake); since a free plume is narrow, the fan's intake hangs over it at the end of a duct from the wall, which the author put to the owner after measuring that a wall-mounted intake a metre away draws clean air. (4) The heat the fan draws from a plume is debited from what that fire gives the cells, at most its convective power, so every joule lands once (PH5: about 38% was counted twice at peak).
