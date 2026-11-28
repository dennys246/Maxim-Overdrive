---
version: 1
id: B25
slug: separation-of-concerns-licensing
title: Separation of concerns; licensing
date: unknown
rule: Separation of concerns; licensing
lands_with: Phase 1 step 7, with the second engine file
status: open
---
The engine half (`client/addons/engine/`, Apache-2.0) must not depend on the game (`client/game/`, rights reserved). GDScript's global `class_name` makes that dependency free: any class declared under `game/` is visible in `addons/engine/` with no path. Check: no `res://game/` path and no `class_name` declared under `game/` referenced from `addons/engine/`, in `tests/test_client_project.py` or `scripts/godot_check.py` (S2A-S4).
