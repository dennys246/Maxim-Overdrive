---
version: 1
id: a-body-reaches-through-a-wall
slug: a-body-reaches-through-a-wall
title: A body reaches through a wall.
date: '2026-12-19'
kind: physics
gate: tests/test_bodies.py::test_a_body_cannot_kindle_a_wall_s_far_face_through_the_wall
closes_at: 'step 8 (phase1/tile), before its exit script: a line-of-reach check (O237 R3; checklists.md step 8)'
---
**A body reaches through a wall.** Reach is a distance from either shoulder site (bodies.md §3.2; O221 R1), with no
test of what lies between the shoulder and the point. Measured 2026-12-19 (Physics F4, Bio-faithful SF-3): a body
standing 0.5 m from `wall_south` kindled the wall's far face through its 0.4 m of concrete. `grab`, `drop` and `douse`
use the same check, so a body can take an item through a thin partition. The first delta named the wrong closing
step (OD-C11, locomotion; Bio delta SF-C); O237 R3 gives it to step 8.
