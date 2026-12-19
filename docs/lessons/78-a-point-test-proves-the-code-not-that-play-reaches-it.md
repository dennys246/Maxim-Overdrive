---
version: 1
id: 78
slug: a-point-test-proves-the-code-not-that-play-reaches-it
title: A test at one point proves an NPC's rule can fire; whether a player can reach it needs a sweep over the space they use
date: '2026-12-17'
section: Acting, refusals and learning
amended: []
---
**A test that puts the player at one chosen point proves that an NPC's rule can fire. It does not prove that a player
can make it fire. A rule that depends on where the player and the NPCs stand needs a test that sweeps the floor the
player actually uses, with each NPC in each place it can be.** *Evidence:* slice 2's week 2 tests placed the player at
(7.0, 2.2) m, named "under the camera" though it is 1.4 m east of it, on the only side where the data center's AI
could out-hear the vendor. The scripted session asked the AI only after the vendor had fled. Two review rounds
accepted the fix on that point, with a mutation that showed the test could fail. In session 1 (2026-12-17, O199), all
8 of the owner's lines went to the vendor: a sweep found the AI hears at 0 of 221 floor points in front of its window.
How far the player can reach also changed with the vendor's state: 361 alley points with the vendor at its stall, 0
with it at (5.6, 2.2), and 1,048 with it fled to (0.8, 2.0). *Consequence:* a test of a spatial rule names the space it
holds (where a player would stand to use it) and sweeps it, once for each place the other actors can be. A mutation
proves that a test can fail, not that it covers the space. The same holds for every Maxim NPC whose percepts depend
on position: a membrane test at a single point is evidence about the code, not about play.
