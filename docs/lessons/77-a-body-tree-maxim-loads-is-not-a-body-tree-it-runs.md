---
version: 1
id: 77
slug: a-body-tree-maxim-loads-is-not-a-body-tree-it-runs
title: A body tree Maxim's loader accepts is not a body tree its mechanisms run on; every shipped body is flat on one root
date: '2026-12-17'
section: Perception and the body
amended: []
---
**Maxim's embodiment loader recurses into `children` with no limit, so a body built as a tree of parts loads. But its
mechanisms assume one flat root: a `requires` gate sees only its own part and the root, derived health ignores
child entities, `world_set_axis` writes root sensors only, and sensor and drive names are flat, so repeated parts
overwrite each other. Whether Maxim "supports" a body plan has to be tested by running its mechanisms on that plan,
not by whether the file loads.** *Evidence:* read and run at Maxim `origin/main` `109f07901` for the composable-bodies
research (`docs/design/research/composable_bodies/maxim_bodies.md`, probes and output under its `evidence/`). The
loader recurses at `spec.py:581-583`; none of the 104 bundled components uses `children`. A quadruped tree (torso, four
legs, tail) loaded and yielded four separate `walk_to` tools, one per leg. Damaging one leg to 0.10 blocked only that
leg's tool. A `requires` on the tail placed on a leg's affordance loaded with a warning (`spec.py:485-506`) and never
blocked, with the tail at 0.0. With three parts damaged, the root had no derived `health` (`sem.py:925-964`). `extends`
merges by `deep_merge`, which replaces lists whole (`component_registry.py:70-83`), so an inherited part list can't
gain one part. Maxim records no plan for composable or non-human bodies (searched `docs/plans/` and `DECISIONS.md`).
*Consequence:* the composable-bodies entry in `docs/plans/long_term_features.md` lists these gaps as asks to raise
through Maxim's process, beside OD-C10 (root-only `world_set_axis`), when its trigger fires. Until then Overdrive
designs nothing that relies on Maxim running a body tree.
