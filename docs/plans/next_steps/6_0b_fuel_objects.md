# Step 6.0b: fuel objects, contact coupling and spec v1 (`phase1/fuel-objects`)

`fire_solid.md`'s second piece (its scope list and §0's order): fuel objects in their own store, contact coupling,
insertion and the refusals, with spec v1 and the scene's `fuel:` entries (§5.2). **Start when step 5b's code, the
imagination budget step, the mass ledger step (O226), the reviewer status pass on `fire_solid.md`'s fold (O208) and the
fire_solid amendment (O215–O220) have merged, every BLOCKER of that pass and of the amendment's delta rounds set `fixed`
or `deferred` by a reviewer, or overruled by the owner in a record (O25; `reviews/fire_solid/fold.md`, `amendment.md`)**
(§0's order before O264; item 3 judges against the budget step's budget); if any hasn't, stop and tell the
owner. The content store and K1 may run beside you (planning_3 question 6): whichever merges second merges `main` and
adapts, and names its digest break. 6.1 follows you. O264 overrules this gate for 5b's PRs (3) and (4), and O265 cuts
the step into six stacked PRs. Follow [`rules.md`](rules.md).

**Your one job:** a fuel object is a store row with geometry in metres, coupled to the cells by overlap, entering the
world through the scene or a logged `imagine` record, and judged all or nothing against the world's limits.

## What depends on the 5b design's open questions (planning_3 question 2)

Under O264 you start beside 5b's PR (3), so its answers reach the tree only as its PRs (3) and (4) merge; read them
there then, never here, and edit no section they move before they have.
- **Its Q1 (scope).** Widened: `boundaries.md` §6.3 and `sim_core.md` §9 and §14 are as 5b left them, and you edit
  them in place. Not widened: 5b's code moved them from `bodies.md` into those sections; if it didn't, stop and ask.
- **Both answers:** the SEM 5a half and 5b's code each bump `intent_log`, and 5b the vocabulary, so your bump (scope
  item 4) takes the next version after whatever merged before you, never a number already used.

## Scope

1. **The fuel store** (`fire_solid.md` §1.1–§1.4): `FuelStore`, its tables, segments and nodes padded to the largest
   node count (§1.2), representation, overlap and regions (§1.3), insertion at the end of its batch (§1.4, O216); the
   world limits of `data/world/limits.yaml` judged before allocation. Topology is the one writer of its keyed rows
   (checklist "Step 5a", §5.1's keyed-table item). Retire the reserved `fuel_pending` (`fields.py`, its two pins in
   `tests/test_fields.py`, `generated/fields.md`): O216 holds nothing between batches.
2. **Occupancy and contact coupling** (§2, §3.1–§3.2):
   - **The object-only refusals** (O215): `object_only_region` at `applier._check_region` and `Frame.reading`, nothing
     from `region_parts`, learned from `Frame.object_only`; a test per act and per reading, a burnt-out object's region
     and a gone region among them, and one that `region_parts` gives an object-only region nothing.
   - **The ambient rule** (no law heats air cells) and its Known gap (§3.1).
   - **Contact:** rows and skins on contact faces only, each skin sized and counted in the cells it overlaps as §3.2
     says (O217), coupled in one implicit solve per contact cluster (O218); the straddle and contact closed forms of
     §6's table. The contact convergence study (through `simcore.verify`: the skin's node spacing and the time step, the
     0.5 s step against 0.05 s substeps, refined apart, each observed order gated) runs against the semi-infinite
     k·ΔT/√(παt) at 600 and 1,500 s, which O217's depth holds within 0.02% at every dx (D), and at 3,600 s, past t_h,
     its drift reported (NF-D4). The contact bar and §6's round straddle bar ("within 5%") are derived before
     measurement from the scheme's error, never wider than today's without the owner's ruling, or go on B30 in your
     commit; the contact bar you commit is 6.1b's s_floor input.
   - **The skin counted in its cells, measured** (O217): the cells' means under a contact against the erfc profile's
     cell averages (§6's contact row; `_durable/fire_solid_amend/nfd1/options.py` gave 0.196, 0.387 and 0.627 against
     0.196, 0.384 and 0.626 at 1,500 s and 0.2, 0.1 and 0.05 m, `core.yaml`'s concrete); a test per other writer of
     those cells' energy (heat's lateral conduction, deposits, damage) that the cell's field stays the profile's
     integral and energy is conserved; a bit-identical rerun with the writers' rows in another key order; and the rule's
     `process_time` at the limits, lateral conduction included, against a bar you derive before measuring. If the cost
     or determinism bar misses, stop and take it to the owner with its numbers: the alternative is the skin on top of
     the cell with a Known gap and a strict red gate (O217). Never silently.
   - **The joint solve's cost, measured** (deferred here from delta 1, Determinism NF-D3 and NF-D2): name the solver (a
     cluster isn't tridiagonal, so §4.1's Thomas solve doesn't serve it, and say whether BLAS threads enter); name the
     law that owns it and whether a contacting object's depth nodes are inside it, so 6.1's conduction is no second
     solve on them (FS-S12); assemble each cluster in key order, with a test that the scene's `fuel:` entries in another
     order give the same bits; count skin nodes and cluster sizes (§6's counters); measure `process_time` per step at
     the limits' worst tile against the solid's 25 ms. A generic sparse solve measured 84, 214 and 555 ms at 1, 5 and 20
     skin nodes per face (200 m² of strips at 0.05 m, D). A miss is a Known gap with its numbers and goes to the owner
     before you merge.
   - **Delta 2's mechanism items** (the owner: "yes, accept the split", 2026-12-18; `amendment.md`), each stated where
     §2 or §3.2 owns it, each with its test:
     - **How the skin is updated** (Physics ND2-1): which law conducts in depth inside the skin and at its bottom (heat
       across faces the skin spans conducts twice: flux 1.066 and 1.247 of the closed form at 0.1 and 0.05 m), and how
       a lateral, deposit or damage change spreads over the profile; a maximum-principle test (no node outside its
       boundary and initial temperatures; a uniform shift goes to −0.0037·ΔT at 0.1 m, 600 s) and a 2D patch-edge
       reference (`_durable/fire_solid_delta2/delta2_physics/probe.py`).
     - **A skin deeper than its solid** (Physics ND2-2): steel's 419 mm on a 0.4 m plate; the rule (clipped at the face
       material's extent, or what a material change inside the depth does), and a test that no skin node counts in an
       air cell or another material.
     - **Strikes beside a fuel box** (Wire W2-1): how an object-only region takes part in `applier._on_region` (cell
       regions only, as §1.3's box rule, or the object's geometry); a test striking 2 cm in front of a wall beside a
       leaning rod's box.
     - **The skin's field and its check** (Wire W2-2, W2-3; Determinism ND2-4): its registry entry (kind, key, declared
       writers, saved, digested) and §9 member; which copy is authoritative, the cell field or the profile; a check
       that each skin's integral equals its cells' field within a stated quantum, its depth is at least 3√(α·t_h) for
       its material and its face has a `contact` row, run in item 7's rebuild test and by step 9's loader.
     - **Islands against clusters** (Determinism ND2-2) is S1's, with its order test (checklist "S1").
3. **Spec v1** (§5.2; `subcell_solids.md` §11.2; fire_model §9.2): a tagged format with structural parts, the current
   unversioned form as v0 migrated; out of range refused, never clamped; checked against the world's imagination budget
   (the budget step's) and the remaining limits with the batch's earlier requests counted. **The bounds refusal** the
   known gap `place-accepts-an-object-that-loses-most-of-its-geometry-or` waits on lands here: a part outside the world
   is refused, the gap's red gate flips, and you update the gap (its lost-geometry half stays with S1).
4. **The `intent_log` bump** (O137 (2); `checklists.md` "Content identity", the spec v1 item): the header names the spec
   format's version, and the reader reads an absent value as v0; a v0 log's `imagine` records are migrated or refused,
   as you state in `sim_core.md` §14. The `SpecId` items (content identity's W2, T9: the rod's axis under the quantum, a
   v0 spec's id written `v1:`, an absent `role` and its default giving one id) belong to whichever of you and the
   content store merges second, the first tree holding both `SpecId` and spec v1: if the store merged first, they are
   yours (`SpecId`'s version becomes 1: a named break in the store's members, not a scheme bump); if you merge first,
   they are the store's.
5. **The scene's `fuel:` entries** (§5.2): the next scene version, the older refused by version with a test (scenes are
   repo-only). If K1 bumped the scene first, take the version after K1's. If the owner ruled Physics D2 (b) or (c)
   (planning_3 question 1) and chemistry v1 merged before you, this bump carries the refusal of a scene whose
   `ambient_c` is above chemistry v1's declared T∞,max, with a test; you never declare the cap yourself. If you merge
   first, chemistry v1 lands the refusal with the scene's next version: the second of you to merge owns it.
6. **The refusal codes** (§5.3), each at its gate with a test and a gate-registry row: the spec and scene codes, the
   limits codes, `object_ids_exhausted`, and `region_ids_exhausted` (6a's open item). Its cap refuses at two sites,
   `imagination.judge` first (an imagine's reply) and then `regions.new_row` (the scene's paints): change both.
7. **The digest and ledger** (§5.4), and §6's tests that belong to 6.0b: a fuel-free run's pre-6.0b members' digests
   unchanged, and the `FuelStore` members' tick-digest break named (O219; the replay golden's header changes with items
   4 and 5 too: re-record it on CI's Linux image, O152 (4)); the rebuild digest equals the running digest; Hypothesis
   mass conservation and incremental `contact` equal to a full rebuild; the skins' nodes in the digest and the rebuild;
   two same-tick `imagine`s; every §5.3 code; `QUANTITIES` and affordances exactly today's; the work counters at the
   world limits.
8. **6.0a's deferrals marked 6.0b:** Architecture D-N4 (a variant on an unwritten loading is the catalogue's), Physics
   N3 and N4 if chemistry v1 didn't take them.

**Not yours:** the solid (6.1); flames, radiation between objects, acts on objects (`fire_solid.md` §7's owners);
the fuel view on the wire (step 7, §5.6); sub-cell structural parts (S1).

## Files you may touch

`src/simcore/core/` (a new `fuel.py`, `fuel_geometry.py`, `coupling.py`, and `fields.py`, `topology.py`, `scene.py`,
`imagination.py`, `applier.py`, `world.py`, `simulation.py`, `checkpoint.py`, `tick_digest.py`, `refusals.py`,
`limits.py`, `physics.py`, `frames.py` (O215's refusal), and `heat.py`, `deposit.py`, `damage/` and `grid.py` (O217's
writer rule and the skin's field)), `src/simcore/adapters/loaders.py` and `sem/bridge.py` (O215's
refusal only), `src/simcore/host/intent_log.py` and `replay.py`, `scripts/lint_gates.py`, `scripts/gate_rows.py`,
`pyproject.toml` (layer contracts for the new modules), `tests/`, `tests/fixtures/`, `docs/generated/` (`fields.md`,
`refusals.md`), the known gap named in item 3, §3.1's ambient gap (A-S1), any gap item 2's cost names, and
`docs/known_gaps.md` (generated), the content store's `SpecId` module (W2,
T9, if the store merged first), `docs/design/fire_solid.md` §1–§3, §5.2–§5.4, `sim_core.md` §9 and §14, `boundaries.md`
§6.3 and `ip_and_licensing.md` §6 (in place), `docs/standards_backlog/` (B30's row), `docs/plans/checklists.md` ("Step
6", "Content identity", as state), `docs/roadmap.md` (the step 6 row and this step's), and
`docs/design/reviews/fuel_objects/`.

## Review

Executor, Architecture, Wire integrity, Trust boundary, Physics and resolution, Determinism and replay, Performance
(the limits and counters). One round, one delta, then stop ([`rules.md`](rules.md)). **First, measure:** before
code, count the items' lines and tests as `reviews/planning_step6/audit.md` did; past about 1,500 lines (5a's PR 4b
measured 2,000 to 2,500 and was cut in three, O113), propose a cut to the owner.

## Ids

For each id you need, mint it as `records_layout.md` §5 says (O200).

## Exit test

```bash
set -e
test -f src/simcore/core/fuel.py
PYTHONPATH=src .venv/bin/python -c 'from simcore.core.refusals import RefusalCode as R; [getattr(R, n.upper()) for n in ("unknown_recipe","kind_not_admitted","bad_axis","object_ids_exhausted","region_ids_exhausted","world_limit_objects","object_only_region")]'
grep -q 'def test_an_object_partly_outside_the_world_is_refused' tests/test_imagination.py
! grep -B12 'def test_an_object_partly_outside_the_world_is_refused' tests/test_imagination.py | grep -q xfail || exit 1  # the bounds gate flipped
.venv/bin/pytest -q tests/test_imagination.py tests/test_intent_log.py tests/test_replay.py tests/test_formats.py tests/test_cross_tier.py
test -f tests/test_fuel_objects.py; git cat-file -e origin/main:tests/test_fuel_objects.py 2>/dev/null && exit 1   # new
.venv/bin/pytest -q tests/test_fuel_objects.py   # the store, contact, straddle and §6's rows, by name in the PR
.venv/bin/python scripts/lint_standards.py --base origin/main >/dev/null
```

Then `prepush: PASS <sha>` with `MAXIM_OVERDRIVE_ALL_TIERS=1` (the straddle runs at 0.05 m), and every CI job read as
`rules.md` says (six jobs since O169).
