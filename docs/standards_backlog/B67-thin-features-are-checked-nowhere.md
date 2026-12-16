---
version: 1
id: B67
slug: thin-features-are-checked-nowhere
title: Thin features are checked nowhere (found 2026-12-12)
date: '2026-12-12'
rule: Thin features (CLAUDE.md, Rules that matter here; world_model §1.1)
lands_with: the scene check in `docs/plans/dev_velocity.md` V6, or the first branch that authors a scene, whichever comes first
status: open
---
CLAUDE.md and `docs/design/world_model.md` §1.1 require a thin feature to be at least two cells of the 0.2 m grid thick, fuel objects excepted. Nothing checks it: `simcore/core/scene.py`, `geometry.py` and `imagination.py` test no thickness, and no test does (grep on `91120b1`). Fuel recipes have a minimum slab thickness (`fuel_catalogue.py`), but fuel objects are the rule's exemption. So an authored scene or an imagined object thinner than 0.4 m is built, and its outcome can differ across grids, which is what the rule exists to prevent. Exposure is small today (one authored scene, `tests/fixtures/scenes/alley_box.yaml`) and grows with content. The check is a refusal where primitives are made, for authored and imagined geometry, with every rejection path tested and a gate row; until it lands, review holds the rule.
