# Architecture, round on 0820a521 + c9228ffe: the fuel store digested (raw-4)

Reader: Architecture lens (A). Copy: `<scratchpad>/review_raw4/architecture` (export of 7700091a). Interpreter:
`<venv>/bin/python`, `PYTHONPATH=src`, `PYTHONDONTWRITEBYTECODE=1`; `simcore.__file__` confirmed inside the copy.
Also covers the move commit c31e7546 (`R/move_c31e7546.ansi`).

## Findings

### Ar1, BLOCKER: raw-4 ships without the "did the tick run" bit that a known gap says raw-4 closes
`docs/known_gaps/replay-cannot-see-whether-a-tick-ran-or-was-quiet.md::closes_at`, `src/simcore/core/tick_digest.py::SCHEME`

The gap (owner ruling 2026-12-24, under O282) reads `closes_at: 'the next intent-log or digest version change
(6.0b's raw-4): the tick line or the digest carries whether the tick ran'`. This commit makes that digest version
change (`SCHEME = "sha256/raw-4"`, new goldens, header bump), but neither the digest nor the tick line carries the
run/quiet decision. The gap file isn't touched, and the commit message doesn't mention it. So the moment the owner
named for closing the gap passes with no record: a silent deferral.
Failure scenario: after merge the gap still says it closes at raw-4, which is now in the past. Closing it later
needs another named digest or log break (raw-5) and a third re-record of `tests/fixtures/replay/v2/alley.log`, the
re-record this commit was the agreed moment to share. The gap's measured drift (69 vs 74 frames while replay reports
`exact`) stays undetectable.
Resolution belongs to the author and the owner, not this review. Either fold the bit into this break (a §9 change),
or get an owner ruling that moves `closes_at` to a named later moment and record it in the gap file in this branch.

### Ar2, SHOULD-FIX: the token check on `FuelDraft.append` can be bypassed; `draft.tables` is a public, writable attribute
`src/simcore/core/fuel.py::FuelDraft.append`, `FuelDraft.tables`, `FuelStore.commit`

The commit message and the registry now say Topology writes the fuel tables, "holding its token". The check is in
the right kind of place: `holds(token, TOPOLOGY)` at the one mutating method follows the body store's
`narrow`. But nothing stops code from skipping that method. `FuelDraft.tables` is a plain public instance
attribute, `appended` is a public module function, and `FuelStore.commit` accepts any draft whose `tables` changed.
`FuelDraft(...)` can also be built directly, although its docstring says only `FuelStore.draft` makes one. No scan in
`tests/test_ownership.py` mentions the fuel tables.
Verified (`<scratchpad>/review_raw4/architecture-scratch/bypass.py`, run in the copy): `append` with a foreign token
raises `UndeclaredWriter`. `d = store.draft(); d.tables = replace(d.tables, next_object_id=99); store.commit(d)`
succeeds, and the store sits at version 1 with counter 99, written without any token.
Failure scenario: a later PR's code (PR (4)'s `imagine` insert, say) writes `draft.tables = appended(...)` directly.
No test goes red, and the "Topology alone" claim in `fields.py`'s docstring and `docs/generated/fields.md` becomes
false. `world.py`'s docstring already acknowledges the commit side (Ad1, scheduled for PR (4)'s ownership scan of
`FuelStore.commit`'s callers). The `tables` reassignment and the direct `FuelDraft(...)` construction are not in that
item.
Fix (unverified): make the draft's tables private behind a read-only property, or add the reassignment and the
construction to PR (4)'s scheduled scan item in `docs/plans/checklists.md`, so the gap is recorded.

### Ar3, SHOULD-FIX: two documents now list what member 10 holds, and they disagree
`docs/design/sim_core.md` §9 item 10, `docs/design/fire_solid.md` §5.4 ("Digested")

§9 item 10 lists "the fuel tables' columns … then `fuel_store`: counter, surface, version". fire_solid §5.4 lists
"every `FuelStore` table but `contact`, with the counter and the skins' nodes (§3.2)". §5.4 omits the surface and
the version. §9 omits the skins' nodes. The project rule says that when a change touches a contract stated in two
places, the same branch moves it to one owner. This branch edits §9's list but not §5.4's, and
`tick_digest.py`'s member-10 section header cites `fire_solid §5.4` while the module calls §9 its one owner.
Failure scenario: PR (6) (contact, skins) reads §5.4, adds the skins' nodes and doesn't update §9's item 10, or the
other way round. The digest then covers what one owner says and not the other, and no lint sees it, because
`lint_contracts` holds registered vocabularies and this list isn't one.
Fix (unverified): keep the membership in one section (§9, the digest's owner) and make §5.4 a link, or the other
way round.

### Ar4, NIT: restore's type checks on checkpoint parts grow in `Simulation.restore`, and they use two different idioms
`src/simcore/core/simulation.py::Simulation.restore`

The fuel check uses `type(x) is not FuelSnapshot`, and the bodies check next to it uses `isinstance`. Both are
per-part validations of a `Checkpoint`. `Checkpoint.check()` is the method that "refuses a checkpoint whose parts
disagree", but these checks live in the simulation's restore, which is 14 lines below the 500-line module limit
(486 lines). This isn't a defect today. It is the place the next part's check (items, a save's loader) will also
land unless it moves.

### Ar5, NIT: `world_of_inputs`'s docstring claims "`Simulation` calls both; nothing else does", and nothing checks it
`src/simcore/core/world_of_inputs.py` (module docstring)

Today it's true (grep of `src`, `tests`, `scripts`: only `simulation.py`). The import contracts keep
adapters, protocol and host out, but any core module could call `constructed`, and no scan would notice. Either
cite a check or drop the claim.

### On c31e7546 (the move)
I stripped the colour codes, extracted the deleted block from `simulation.py` and the added block from
`world_of_inputs.py`, undid the renames (`constructed`/`check_documents` back to `_constructed`/`_check_documents`)
and diffed them. The bodies of `_constructed`, `_check_documents` and `_fuel_fits`, docstrings included, are byte
for byte the same. The only difference is the trailing blank lines at end of file. Everything else in the commit
belongs to the move, and the commit message names it: the new module docstring, imports moved (simulation.py drops
`FuelSnapshot`, `FuelStore`, `FuelCatalogue`, `WorldInputs`, `Refused`/`RefusalCode`, `WorldLimits`; it keeps
`Scene`, `MaterialTable` and `ActionLimits`, which `from_scene`'s signature still uses), three call sites renamed,
`world_of_inputs` added to two forbidden lists in `pyproject.toml`, the CLAUDE.md layout line, and a checklist
parenthesis naming `FuelStore.commit`'s one caller. Nothing beyond the move changed behaviour.
The split follows a responsibility (construction from inputs, and restore-document checking, are not the clock,
the window or publication), and it isn't a cut at the line count. simulation.py went 531 → 480, and is 486 after
raw-4.

1 BLOCKER, 2 SHOULD-FIX, 2 NIT

## Checked and sound
- **Member 10's form:** stated once as the digest contract, in sim_core §9 item 10, with keys 6–10 and the
  checkpoint's 6–10 updated. No other design restates §9's form (grep `member 10`, `raw-3`, `raw-4` over `docs`,
  `src`; decision records excluded). Code docstrings (`tick_digest.fuel_members`, `checkpoint.py`, `fields.py`,
  `world.py`) point at it. The only conflict is Ar3's membership list.
- **`FUEL_TABLES` is hard-coded but held to the registry:**
  `test_every_digested_registry_field_is_a_member_and_every_saved_one_a_checkpoints` maps `<table>.<column>` back to
  the registry name both ways, so a new digested fuel table left out of `fuel_members` goes red.
- **Invariants are pushed into types:** `World(..., fuel: FuelStore)` is keyword-only and required,
  `Checkpoint.fuel` has no default, `StateDigest.update` and `rest` take `fuel=` as a required keyword, and
  `from_scene` takes `catalogue` as a required keyword. Forgetting any of them is a `TypeError`. The `None` branches
  (`constructed`, `Checkpoint.world`, `World.fuel`, `_fuel_fits`) were all removed, so no flag routes around a
  missing store. No band-aid and no `TEMPORARY` marker were added.
- **Layers:** `fuel.py` importing `fields.TOPOLOGY` and `writers.holds` stays inside the core. The token is passed
  only from `topology.py` (`_TOPOLOGY`), the token's owner.
- **Size tripwires:** I ran `scripts/lint_sizes.check_sizes` over `src/simcore/core` and it was clean. No function in
  simulation.py reaches 30 body lines. simulation.py is at 486/500, tick_digest.py at 275, fuel.py at 257.
- **The registry change:** the three fuel tables are now `(TOPOLOGY, LOADER)`, the same as the debris pool.
  `fuel_pending` is gone, and `fuel_contact` stays reserved, neither saved nor digested.
- **Tests:** `tests/test_tick_digest.py tests/test_fields.py tests/test_ownership.py tests/test_fuel_objects.py`
  through box_quiet, `-n 4`: 214 passed in 3.76 s. The job was queued before the owner paused
  `--kind check`; it finished after the hand-off, and no new job was queued.
- **Plants:** none. The bypass probe and the size check are standalone scripts in `architecture-scratch/`, and no
  file in the copy was modified.
- **Search I skipped:** the sealed-set hook refused one grep that included `spikes/`. I didn't retry it, and I only
  searched `src`, `tests` and `scripts`.
