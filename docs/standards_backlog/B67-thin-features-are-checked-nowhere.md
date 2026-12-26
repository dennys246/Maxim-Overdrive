---
version: 1
id: B67
slug: thin-features-are-checked-nowhere
title: Thin features are checked nowhere (found 2026-12-12)
date: '2026-12-12'
rule: Thin features (CLAUDE.md, Rules that matter here; world_model §1.1)
lands_with: 'the scene check in `docs/plans/dev_velocity.md` V6, or the first branch that adds a game scene (format fixtures don''t count), whichever comes first (reworded, owner 2026-12-25)'
status: open
---
CLAUDE.md and `docs/design/world_model.md` §1.1 require a thin feature to be at least two cells of the 0.2 m grid thick, fuel objects excepted. Nothing checks it: `simcore/core/scene.py`, `geometry.py` and `imagination.py` test no thickness, and no test does (grep on `91120b1`). Fuel recipes have a minimum slab thickness (`fuel_catalogue.py`), but fuel objects are the rule's exemption. So an authored scene or an imagined object thinner than 0.4 m is built, and its outcome can differ across grids, which is what the rule exists to prevent. Exposure is small today (one authored scene, `tests/fixtures/scenes/alley_box.yaml`) and grows with content. The check is a refusal where primitives are made, for authored and imagined geometry, with every rejection path tested and a gate row; until it lands, review holds the rule.

Under the old trigger, "the first branch that authors a scene", a strict reading had it fire at `585bccd5` (5b PR (2),
#191, 2026-12-18), which added `tests/fixtures/formats/v2/scene.yaml`, and again at 6.0b PR (2) (#200), which adds
`tests/fixtures/formats/v3/scene.yaml`, both without the rule landing. Both are format fixtures, and their solids
already meet the two-cell rule (0.4 m or more in every extent); the owner reworded the trigger to game scenes
(2026-12-25). #200 lands a floor below the rule (delta review Ed5 (a); owner, 2026-12-24): a scene refuses a solid
primitive 2 mm across or less (`scene_fuel.check_entries`, `out_of_range`), so fuel overlap sees inside every solid
(fire_solid §1.3). That floor holds scenes only; imagined primitives and the two-cell rule itself stay open here. The
rule's known cost: the test scenes that author thin walls on purpose, uncounted. When it lands, the floor and the rule
are one thickness check where primitives are made, not the floor's place in the fuel entries' check (#200 delta 2,
Ae2), and it says whether a primitive's corners are held to whole micrometres: each end is rounded on its own, so a
primitive authored 2.0005 mm across reads at some origins and not others (delta 2, Determinism).
