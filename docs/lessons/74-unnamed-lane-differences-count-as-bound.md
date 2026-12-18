---
version: 1
id: 74
slug: unnamed-lane-differences-count-as-bound
title: A replay that can't name a lane must assume the NPC lived it
date: '2026-12-17'
section: Game and general engineering
amended:
- date: '2026-12-17'
  why: the code round found replay compared no combined hash when the lane sets differed (O195)
---
**Checking what each NPC perceived in a replay costs log bytes per NPC per tick, and the cheap form can't always say
which NPC's stimuli differed.** *Evidence:* the SEM 5a half (O191). Every lane's chain on every tick line would grow
the line with the lane count, an estimated few hours to the 64 MiB log cap at 200 NPC lanes (unmeasured).
- **What 5a logs:** one combined hash per tick, plus per-lane chains at least 100 ticks apart.
- **What the delta round found:** four of five lenses showed this cheap form leaves a difference unnamed:
  - in a log's last 99 ticks;
  - after a restore;
  - when the replay's lanes aren't the log's. The code round then found worse: five of six lenses showed replay
    compared no combined hash at all there, and called a moved lane exact. Replay now chains over the log's lanes, and
    a tail it can't check makes it inexact (O195).

*Consequence:* an unnamed difference counts as bound whenever any lane in the log is bound (owner, O191 item 3).
Replay then refuses rather than reruns an agent on stimuli it never lived, and a false refusal costs only a tier-2
rerun. When a game logs a summary of what its agents sensed, decide up front what an unattributable mismatch means:
the safe answer treats it as touching the agent.
