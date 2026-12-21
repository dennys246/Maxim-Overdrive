---
version: 1
id: kindle-judges-a-region-by-its-bounding-box
slug: kindle-judges-a-region-by-its-bounding-box
title: Kindle judges a region's surface by its bounding box.
date: '2026-12-19'
kind: physics
gate: 'none: tile §3.2 states the box rule for 5b; tests/test_bodies.py holds it on the alley, whose regions are all boxes'
closes_at: '6.1b, whose target rule (torch_pilot.md §3) replaces the box rule; before any scene kindles a non-box region'
---
**Kindle judges a region's surface by its bounding box.** At 5b a kindle's target is the solid region whose
authored box surface lies within 50 mm of the point, the point no deeper than 50 mm inside (tile §3.2;
`kindle.target`). For a box region that is its surface. For any other shape it is its bounding box's. Measured
2026-12-19 (Physics F2) on a cylinder of radius 0.5 m: a point on the curved surface at 45° is refused
`not_on_surface`, while a point in air about 0.2 m off the surface is accepted. A region of several primitives is
judged by the box around all of them. The alley's and both slices' regions are boxes, so no shipped scene meets it. The sphere also lands
past its target: a crouched kindle on `wall_south` 0.2 m above the floor puts 13.9%, 13.6% and 13.8% of its energy
into `floor` at 0.2, 0.1 and 0.05 m (Physics F7), while its receipt names only the wall.
