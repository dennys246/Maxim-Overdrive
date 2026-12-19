# Architecture lens: step 5b PR (1), data and loaders

Diff read: `pr1.diff` (branch `phase1/bodies-data` against dc460e1), with `commit_messages.txt` and the frozen `tree/`.
I ran the code in `architecture-copy/`: the module tests, `lint-imports`, and a load of `content/bodies/human.yaml`.

**Counts:** BLOCKER 1, SHOULD-FIX 9, NIT 5.

## BLOCKER

**A1. `docs/generated/fields.md::Unit table` is stale against `src/simcore/core/fields.py::UNITS`, so
`tests/test_fields.py::test_the_committed_artifact_is_the_registry_byte_for_byte` fails on the frozen tree.**
`UNITS` gained `"m/s"` in the uncommitted part, because `body/spec.py::_POSTURE` annotates `speed_m_s` with it.
The committed artifact was not regenerated. Verified: `pytest tests/test_fields.py` gives 1 failed. A diff of
`fields.render()` against the file shows the one missing line, `` | `m/s` | metres a second | ``. The gate goes red.
Fix (verified by reading the diff): regenerate `fields.md`.

## SHOULD-FIX

**A2. `fields.py::UNITS` is not the closed vocabulary that its comment, O176 R1 and the checklist claim.**
- The comment says it holds "every unit any module carries". The checklist marks the item done ("holds every unit 5b
  carries").
- But nothing holds `schema.Field(units=...)` to it. The format schemas carry units that are outside it:
  `"C"` (`chemistry.py::ambient_cap_c`), `"W/(m K)"`, `"kg/m3"`, `"kg/m3 of bulk"`, `"J/kg"`, `"J/mol"`, `"1/m"`,
  `"1/s"`, `"primitives"`, `"segments"`, `"nodes"`, `"id"` and others (`tests/fixtures/formats/schemas.txt`).
- `"C"` and `UNITS`' `"degC"` are two names for one unit, which is exactly what O176 R1 ("not one list per layer")
  forbids.
- O176 R1 and the checklist also name the delivered unit `celsius`; the code spells it `degC`.
- `"m/s"` was added only because a new schema used it. That shows the vocabulary grows by hand at each new
  annotation and is held by no check.

Failure scenario: PR 3's stimulus row declares `celsius` (the checklist's word). It passes, and two spellings of
one unit are now in "the one vocabulary".

Fix (unverified): either hold `Field.units` to `UNITS` in `schema.py`, or a test over every `Format` (the
`test_formats.py` walk already reaches every field), and rename `"C"`. Or narrow the claim, and record the schema
annotations as a backlog row. Either way, the checklist should not say "done" while this is open.

**A3. `tests/test_tooling_config.py::CORE_PUBLIC_SURFACE` gains `simcore.core.items` against `sem_stimuli.md` §7.3,
and no decision records it.**
- §7.3 says the surface "gains only `body.spec` (5b), `stimuli.wire` and `stimuli.schema`". The 5b brief requires a
  contract change to be an owner ruling, "never a quiet edit". The only trace is "with `items`" in a checklist
  parenthesis.
- It is worse than a wording slip. `items.py`'s docstring and `bodies.md` §2 both say the `Items` world state (the
  item table, its holders and charges, written by the applier and the motion step) joins this same module. Once
  PR 2 adds it, the file gates, protocol and host may import the live item table directly through the skip-layer
  surface.

Fix (unverified): put the item-type formats where a file gate may read them without the module that later holds
`Items` (a separate module), or get the owner's ruling and correct §7.3's owner line.

**A4. `pyproject.toml::body-protected` lands before `store.py`, and with an allowed-importer list that PR 2 will have
to change.**
- §7.3's table says this contract lands "5b, with `store.py`". This PR lands it now and pins the exact list in
  `test_only_layer_6_the_stimuli_and_the_adapters_may_import_the_body`: `simulation`, `applier`, `frames`,
  `stimuli`, `adapters`.
- `boundaries.md` §2.2's layer 6 is wider: construction and `World` are in it. The 5b brief's file list has PR 2
  editing `inputs.py` ("the header's world part names the new documents"), `checkpoint.py` and `tick_digest.py`
  (members 6, 7, 9) for bodies.
- 6c's settled pattern (`inputs.py` docstring, the step 6c Architecture BLOCKER) reads every world document by its
  format inside the core, in `inputs.build`. An archetype named in the header therefore needs `inputs.py` to import
  `body.spec`, and `lint-imports` then goes red.
- The new loaders also take the older `load_recipes` path (build the typed object in the adapter) rather than the
  `read_recipe_documents` → `inputs.build` path that a world's documents take. PR 2 will rework them too.

Failure scenario: PR 2 adds `ARCHETYPE` to `WorldDocuments`, and `body-protected` breaks. The PR then changes the
contract and its test, which is a second move of this PR's contract.

Fix (unverified): rule now which core modules count as layer 6 for the body, or land the contract with `store.py`
as §7.3 says.

**A5. `core/items.py::MAX_ITEM_TYPES` says "a type number is a u16 on the wire (bodies.md §7.1)", but §7.1 says
`item` is **u8**.**
§7.1's row size, 25 B (4 + 1 + 12 + 4 + 4), confirms u8. The loader accepts up to 65,535 types; PR 4's encoder has
room for 255.

Failure scenario: the 256th type loads and numbers fine, then truncates or fails on the wire in PR 4.

The citation is false either way. Fix (unverified): bound by the contract's width, or correct the contract by an
owner ruling first.

**A6. The reach data is not what O194 R2 rules, but the checklist marks it done.**
O194 R2 says `reach_m` ("arm plus lean") comes "from a cited anthropometric source with its percentile and
population named, never a round number". In `scripts/human_archetype.py`:
- `STAND_LEAN, CROUCH_LEAN = 0.2, 0.3` are round `[engineering]` numbers.
- The cited arm, 0.698 m, is only part of reach. Standing reach is 0.898 m, so 22% of it is uncited.
- The checklist line for §3.2 and O194 says "the data and the loader done, PR 1".

Name the deviation, by an owner ruling or a backlog/known-gap row with the number, or cite a lean, and don't mark
the item done until then.

**A7. The cited anthropometry contradicts the archetype's `[engineering]` collision radius, and nothing says so.**
Verified by loading `human.yaml`: in both postures, `upper_arm_*_1` (r = 264.3 mm) and `forearm_*_1` (r = 256.8 mm)
lie outside the 250 mm cylinder. ANSUR's biacromial breadth (415 mm) plus the arm's circumference puts the arms
outside tile §2.1's "radius 0.25 m, shoulder width *from memory*".
- The loader refuses no site outside its posture's cylinder (`spec.py::_posture` checks the step, not the points).
- Neither the script's docstring nor a known gap names the conflict.

Failure scenario: a body clears a wall by its cylinder. In PR 3, tissue reads cells at a skin point that is 14 mm
inside that wall.

Fix (unverified): either the loader refuses sites outside the cylinder and the data or radius moves, or the
conflict is entered as a known gap with these numbers.

**A8. A contract is stated only in a docstring.**
`spec.py` says "The first posture is the one a body joins in". `_first_posture_reaches_below_its_shoulders` applies
O194 R4's rule to the *first* posture, while R4 and the checklist say a *standing* body. No design document says
that join uses the first posture. PR 2's `join` and the actor table depend on it, so by "one owner per contract" it
belongs in `bodies.md` §3.2, in place. As written, an archetype listing `crouch` first passes the check against
crouch's shoulders, and a standing reach above the shoulders loads.

**A9. The need file may need a second shape move in PR 3.**
`bodies.md` §8.2 says "The `linear` law (a constant rate per store, from data) needs no module". `spec.py::_STORE`
has no rate slot, and `PARAMS` is one flat map per file. The fixture's single `rate` param can't serve a need with
two stores. PR 3 must either add a per-store field (a second shape change to `NEED_FILE`, against the brief's
"each format's shape moves once"), or encode store names in param keys, which collides with §7.4's literal-name
lint. Decide the slot now.

**A10. The code deviates from the contract's wording, and the contract was not corrected.**
- `bodies.md` §3.2 has each posture declare "its walking step in mm per tick". The format declares `speed_m_s` and
  derives the step at load from `tick_us`.
- §8.2 gives a law "a cadence in ticks". The format has `cadence_s`, not judged as whole ticks until PR 3.

The code's choice follows `schema.py`'s "content stores time in world units, never ticks" and is the better one.
But the brief allows `bodies.md` to "correct itself against the code", and it wasn't, so two statements now
disagree. A related inconsistency: `load_archetype` takes `tick_us` and judges at load, while `load_need_file` doesn't.

## NIT

- **N1. `body/spec.py`:** 446 of 500 lines, holding four formats (archetype, instance, need file, coupling file).
  §7.1 gives "site sets in body metres" to `geometry.py`, which `body-layers` places *below* `spec`. A later
  `geometry.py` can't import `Pose`/`SkinPoint` from `spec`, so either those move or the layer order does. Worth
  settling before PR 2 adds to it.
- **N2. `spec.py::_LAW`:** the need file carries the law's `name` and `version`, which the registered module also
  owns (§8.2: "a law, by registered name and version: a module"). That is two owners of one version. Say which one
  registration trusts and that it cross-checks.
- **N3. `loaders.py::load_item_types`:** keys types by `p.stem` without `_stem`/`identity_key`, unlike the other
  three new gates. `Torch.yaml` gets `UNKNOWN_KIND` rather than `BAD_NAME`.
- **N4. `spec.py::NeedFile`:** `effectors` and `bands` stay raw mappings while `stores` are typed `Store`s. That is
  uneven, and PR 3's consumers will re-index strings.
- **N5. `items.py::CONSUMABLE`, `spec.py::_STORE`/`_EFFECTOR`/`PARAM`:** `Choice(tuple(UNITS))` admits `"-"` ("a
  keyed table"), `"material id"` and `"region id"` as a consumable's or a store's unit.

## Checked and found sound

- `items.py` sits outside `core/body` and `body-protected`.
- `MEMBRANE_SURFACE` subtracts both new modules, and the membrane contract forbids them.
- skip-layer classifies `simcore.core.body`.
- `lint-imports`: 13 kept, 0 broken.
- The item and index formats match tile §3.2 and `bodies.md` §5.1.
- The type index is append-only, held to a golden.
- The body instance reserves `scars` and `regulation`.
- `human.yaml` has one source, the script, held by a test.
- `content/` not being in the wheel or `data.py` is tracked: checklist "The game package and its `content/`".
