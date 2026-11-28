---
version: 1
id: 1
slug: one-simulation-truth-beats-resolution-tiers
title: One simulation truth beats resolution tiers
date: '2026-11-16'
section: World and physics
amended: []
---
**Letting different machines simulate the world at different resolutions makes them play different games.**
*Evidence:* PR 1's eight review rounds kept finding outcomes that depended on the cell size: a fire's crate integrity
0.70 / 0.57 / 0.51 at turn 22 across 0.2 / 0.1 / 0.05 m; a strike accepted at one rig and refused at another; a
breach flipping. *Consequence:* simulate one truth resolution everywhere and scale only rendering
(`docs/design/world_model.md`, D20). A machine's time budget may only sleep provably quiet regions or slow time; it
may never change what is simulated (D21).
