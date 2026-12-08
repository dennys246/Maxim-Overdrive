---
version: 1
id: O125
slug: fire-s-data-ships-empty-and-cites-what-it-holds
title: Fire's data ships empty, cites what it holds, and leaves the closure checks to chemistry v1 (owner, 2026-12-07).
date: '2026-12-07'
who: owner
owner_section: []
---
**Fire's data ships empty, cites what it holds, and leaves the closure checks to chemistry v1 (owner, 2026-12-07).**
Step 6.0a's rulings, asked before code and during its review (`docs/design/reviews/fire_data/README.md`):
- `data/materials/chemistry.yaml` ships empty: every candidate value is tagged "from memory" (tile_and_client §5.1),
  and a value enters `data/` only with a primary source read. The format and its refusals are tested on synthetic
  Apache fixtures (`tests/fixtures/fire/`).
- Chemistry carries the provenance, through `schema.Field`'s provenance record; `core.yaml` stays v0 without it.
- fire_model §9.1's closure checks (atom balance, the Hess solve, net-heat cycles), transitions, the RAMP schema and
  the components' thermal properties go to chemistry v1, before 6.1; v0 reserves their keys.
- Retired recipe ids stay in `chemistry.yaml` (review A-S4 rejected): retiring a recipe deletes its file, which
  already moves the recipe-set digest step 6c's header records.
- fire_solid §7's placement cell is corrected on 6.0a's branch, outside its brief's files (review A-S7).
fire_solid §5.1 states the result in place.
