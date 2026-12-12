---
version: 1
id: 66
slug: a-pathfinder-over-the-true-map-is-a-map-never-learned
title: "A pathfinder over the true map hands the NPC a map it never learned"
date: '2026-12-12'
section: Perception and the body
amended: []
---
**Maxim plans no paths by design: walking is the body's job. But a body whose pathfinder searches the world's true
map knows routes through places the agent never saw.** *Evidence:* at Maxim `b96c6bc09`, the Minecraft body's
`avatar.move_to {x, z}` is walked by mineflayer's pathfinder, which reads the server's blocks. Maxim has no
persisted spatial frame: `retrosplenial_spatial_frames.md` is deferred, and `memory/spatial.py` is dormant. This
game's design (`tile_and_client.md` §2) runs A\* over the true 0.1 m walk grid, and the body standard's R2 files that
as the spinal role. The engine-components review (round 1, Bio-faithful, BF2) found the gap. Route planning to an
unseen place is hippocampal and prefrontal work, not spinal. The confound has two halves: the free route, and a
`move_to {x, z}` target in world coordinates, which no body senses (OD-C11). *Consequence:* the omniscient planner is an ANALOG
divergence, named in the note and in R2 (O163). Any return-to-place bar has to restrict the planner to the agent's
own map and to egocentric targets first; otherwise it measures the pathfinder and the GPS, not memory. The same applies to Maxim's live-Minecraft evidence,
which reaches Maxim as a pushback within OD-C17.
