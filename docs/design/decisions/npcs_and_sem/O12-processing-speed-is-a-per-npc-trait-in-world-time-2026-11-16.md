---
version: 1
id: O12
slug: processing-speed-is-a-per-npc-trait-in-world-time-2026-11-16
title: Processing speed is a per-NPC trait, in world time (2026-11-16).
date: '2026-11-16'
legacy:
  rows:
  - log: npcs_and_sem
    position: 13
who: owner
owner_section:
- log: npcs_and_sem
  path: docs/design/npcs_and_sem.md
  cell: §4.2
---
**Processing speed is a per-NPC trait, in world time (2026-11-16).** People differ in speed, but that variation belongs to the person: stable, and independent of whose machine hosts the world. Hardware lateness is not that (one host's GPU slows every NPC at once, and most in busy scenes). Each NPC draws an onset multiplier at creation, saved with the agent, from the NPC's keyed stream (§3.4); it scales the modelled onset under either latency policy and never reads the hardware. Its distribution lives in `data/agents/`, validated at load: a lognormal, median 1 at a stated reference age, sigma 0.15 within an age (plausible 0.10–0.25; choice-RT CVs of 0.13–0.15 in age-matched cohorts, `research/speed/individual_differences.md`, *verified* there). Fatigue (§2.3) and per-response noise still vary speed within a person, and per trial that noise is larger than the gap between people. The refinements the review proposes (age, domains, turn gaps) are §12.1 item 5, for the owner.
