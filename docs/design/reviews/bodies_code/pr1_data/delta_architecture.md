# Architecture lens, delta round: step 5b PR (1)'s fold (d13fdff)

Read: `fold.diff` (9ae4edc..d13fdff), `fold.md`, `fold_message.txt`, O214, O201, the tree's `pyproject.toml`
contracts, `tests/test_tooling_config.py`, `sem_stimuli.md` §7.1 and §7.3, `bodies.md` §2, §3.2 and §8.2, and the
checklist. I ran everything in my own copy (`<scratchpad>/review-pr1-delta/arch-copy`), using the worktree's venv
with `PYTHONPATH=<copy>/src` and `PYTHONDONTWRITEBYTECODE=1`:
- `lint-imports --no-cache`: 13 kept, 0 broken.
- `test_formats`, `test_fields`, `test_tooling_config`, `test_body_spec`, `test_item_types`, `test_needs` and
  `test_converters`: 3702 passed and 3 failed. The 3 failures are environmental: they call `git ls-files`, and my
  copy is not a repository.
- `test_replay` and `test_intent_log`: **2 failed** (D1 below).
- Import plants, each restored from `tree/` by copy.

**Counts:** BLOCKER 1, SHOULD-FIX 1, NIT 4. Round-1 Architecture findings: 11 fixed, 1 rejected (agreed), 3 open.

## Fold status, round 1 (Architecture, and Wire S5)

| Finding | Status | Evidence from the tree |
|---|---|---|
| A1 `fields.md` stale | **fixed** | `test_fields.py` passes. The artifact matches `render()`. |
| A2 vocabulary not closed | **fixed** | `test_formats.py:197` holds every format's annotations to `UNITS`, and `:203-204` the catalogue and the frame quantities. `Unit` reads `UNITS`. `C` and `degC` are gone. The rename has a cost the fold missed: D1. |
| A3 / Wire S5 `items` on the surface | **fixed** | O214 R4 rules it. `item_types.py` holds formats only: `ItemType`, `ItemTypes`, `type_numbers`, no world state. `CORE_PUBLIC_SURFACE` and `MEMBRANE_SURFACE` both carry it. §7.3 names it. `bodies.md` §2's `Items` (`core/items.py`) is now a separate future module, which the classification test will force into the skip-layer forbidden list when PR 2 creates it. That is R4's intent. |
| A4 `body-protected` before `store.py` | **rejected (agreed), with residue** | O201 R4 (1), an owner ruling, says "`body/spec.py` with `body-protected`" in PR (1), so the timing objection is answered. My premise that layer 6 is wider was wrong: §7.3 owns this rule and names exactly Simulation, the applier and the frame publisher, which the pinned list matches. Residue: N-a and N-b below. |
| A5 u16 vs u8 | **fixed** | `MAX_ITEM_TYPES = 2**8 - 1`, with a comment citing §7.1's u8. |
| A6 reach from round numbers | **fixed (the claim)** | Per O214 R1. The Known gap names the lean and the crouch with numbers. Checklist line 394 keeps the item open ("the lean and crouch open, O214 R1"). The data itself is the Physics lens's to judge. |
| A7 points outside the cylinder | **fixed** | The loader refuses them (`_inside_the_cylinder`). The Known gap names the 509 mm bideltoid. |
| A8 join posture only in a docstring | **fixed** | `bodies.md` §3.2: "a body joins in the first". |
| A9 no per-store rate | **fixed** | `need_files._STORE` carries `PARAMS`. |
| A10 step and cadence wording | **fixed** | §3.2 says speed is loaded as a step, and §8.2 says seconds. §8.2's new phrase is unclear: N-c. |
| N1 `spec.py` size | **fixed**, new SHOULD-FIX S1 | Split into `archetype.py` (305 lines) and `need_files.py` (241), with `spec.py` a 47-line facade. |
| N2 law name and version twice | **open** | `fold.md` defers it to "the registering module (PR 3)". But the checklist's §8.2 line (438) covers only "refuses an unknown law name", not a version cross-check. A deferral needs a tracked trigger. Add the version check to that line. |
| N3 `_stem` | **fixed** | `loaders._DATA_FILE` is one rule for files and directories. |
| N4 raw effectors and bands | **fixed** | Typed `Effector` and `Band`. |
| N5 pseudo-units admitted | **open, and wider** | No checklist line tracks it. The closure (A2) grew `UNITS` with `"K, quantity"`, `"characters"`, `"objects"`, `"atoms"`, `"primitives"`, `"segments"` and `"nodes"`, alongside `"-"`, `"material id"` and `"region id"`. `Unit()` admits all of them as a store's, effector's, parameter's or consumable's unit. Track it on the §8.2 or §5.1 checklist line with PR 3's registry as trigger, or narrow `Unit` per use. |

## The points the brief asked about

**The `body.spec` facade is sound against skip-layer, the membrane and `body-protected`.** I verified this by plant
(each restored from `tree/`, followed by a clean 13/0 run):

| Plant | Contract broken |
|---|---|
| `import simcore.core.body.archetype` in `adapters/loaders.py` | skip-layer |
| `import simcore.core.body.need_files` in `protocol/messages.py` | skip-layer and `body-protected` |
| `import simcore.core.body.spec` in `adapters/sem/bridge.py` | `membrane-reads-frames` |
| `import simcore.core.body.archetype` in `core/scene.py` | `body-protected` |
| `import simcore.core.body.spec` in `core/inputs.py` | `body-protected` (A4's PR 2 scenario, still live: N-b) |

Why the facade is sound:
- skip-layer uses `allow_indirect_imports = true` on purpose: "the public surface reaches the cells". So reaching
  `archetype` through `spec` is the same pattern as reaching `grid` through `simulation`.
- Both new modules are in skip-layer's and the membrane's forbidden lists.
- `test_the_skip_layer_contract_forbids_every_core_module_outside_the_public_surface` forces the classification.
- The only adapter import is `loaders.py:21`, from `body.spec`.
- §7.3's "gaining only `body.spec`" remains literally true.

**The `item_types` split is sound.** See A3 above. `item_types` imports only `checks`, `converters`, `refusals` and
`schema`, all of which are on the surface.

**The A4 rejection is right on O201 R4.** I withdraw the layer-6 half of A4, which was my misreading. What remains is
documentary (N-a, N-b).

**The design-doc edits did not grow.** Word counts (`wc -w`), 9ae4edc against d13fdff:
- `bodies.md`: 5373 → 5372.
- `sem_stimuli.md`: 5886 → 5886.

Each edit states its contract in place, in its owner section: §3.2 owns postures and join, §8.2 the law, and §7.3 the
surface. O214's `owner_section` is §7.3. No restatement elsewhere: `5b_code.md` and the checklist cite rather than
restate. One gap: the module split itself is not in §7.1/§7.3 (S1).

## New findings

### BLOCKER

**D1. `src/simcore/core/fields.py::FIELDS` (temperature's unit `degC` → `celsius`) moves the intent log header's
`registry` digest. The committed `v1/` replay golden is refused, and the gate is red.**

- `Simulation.identity` digests `asdict(f) for f in fields.FIELDS`, and the unit is one of those fields' values.
- Verified in my copy, with two failing tests:
  - `tests/test_replay.py::test_the_committed_golden_replays_digest_for_digest_where_its_bits_match` raises
    `Refused: the replay's world is not the log's: registry`.
  - `tests/test_intent_log.py::test_each_golden_line_is_what_the_writer_writes_and_reads_back[intent_log_header.json]`
    fails because the registry digest differs: `92be0e91…` committed, `fc6bdef0…` now.
- Proved by reversal: with temperature's unit set back to `"degC"` (and `degC` re-added to `UNITS`), both files give
  128 passed. The merge commit aa3f405 does not touch `fields.py`, so the branch head carries this too.
- The fold message says only "Chemistry's one changed annotation (C to celsius) moves no document, so no version
  bump". It never mentions the registry rename.

Failure scenario:
- Beyond the red gate, every log recorded before this commit is refused on replay by name: the `v1/` golden, and any
  slice playtest log replayed for a bug report.
- This happens one PR earlier than O201 R4 placed the planned digest move. PR (2) carries the `v2/` golden, and
  PR (3)'s fields "move the header's `registry` digest".
- The precedent is O191 with O152/O153 (checklist line 228): when 5a moved the registry, `v0/` was kept as a refused
  reading fixture and `v1/` was re-recorded on CI's image. A registry move is a recorded, golden-bearing event, not a
  side effect of a spelling change.

Possible fixes, all unverified. This is an owner question, because O214 R3 ruled the rename without this cost in view:
- (a) Keep the registry's stored spelling until PR (2)'s `v2/` golden, and land the rename with it.
- (b) Land the registry move here, following the O191 pattern: keep `v1/` byte-identical as a refused fixture, add a
  test that it is refused `content_mismatch: registry`, and record a `v2/` golden on CI's image.

Not acceptable: excluding units from the digest. That hides the symptom.

### SHOULD-FIX

**S1. `sem_stimuli.md` §7.1 and §7.3 do not know `body/archetype.py` or `body/need_files.py`.**
- §7.1's module table, which "supersedes `boundaries.md` §2.2's map by name", lists `core/body/spec.py`,
  `geometry.py` and `sites.py`.
- §7.3's `body-layers` order is `…, store, spec | sites, geometry`.
- The code now has three modules where the contract names one, with an internal edge
  `need_files → archetype` (`need_files.py:17`).

Failure scenario: `body-layers` lands ("5b; the tissue row's PR") written from §7.3. Import-linter's `layers` checks
only listed modules, so `archetype` and `need_files` are unchecked. Then
`geometry.py → body.archetype` (importing `Pose` or `SkinPoint`, round 1's N1 concern) is a downward-layer inversion
that no contract catches. If they are instead added as siblings `spec | archetype | need_files`, the existing
`need_files → archetype` edge breaks the contract.

Fix (unverified): in place in §7.1's first row and §7.3's order, at no word growth. Name `spec.py` as the facade
over `archetype.py` and `need_files.py`, with `need_files` above `archetype`. Or defer to the `body-layers` PR with
a checklist line naming both modules and the edge.

### NIT

- **N-a. The "Lands" cell for `body-protected` in `sem_stimuli.md` §7.3 still says "5b, with `store.py`".** O201 R4
  (1) put the contract in PR (1), and the fold relies on that ruling to reject A4. But O201's `owner_section` is §3.1
  and §11.1, so §7.3 and the ruling now disagree about when the contract lands. Fix: "5b PR (1) (O201 R4)" in the
  cell, at no word growth.
- **N-b. A §7.3 rule change is described in a fold note rather than tracked.** `fold.md`'s A4 row says "PR 2 adds
  `inputs` to its importers if the core reads archetypes there". `inputs` is not one of §7.3's three layer-6 modules,
  so that addition is a change to §7.3's rule and needs an owner ruling, not a quiet contract edit. The plant above
  shows the `inputs.py` route breaks the contract today. Add it to the checklist's 5b PR (2) items as a decision to
  take, not an edit to make.
- **N-c. The `bodies.md` §8.2 law line now reads "with a cadence in whole ticks' seconds".** That is ambiguous:
  ticks or seconds? The code and the comment at `need_files._LAW` mean "in seconds, a whole number of ticks, judged
  at registration". Suggested wording, with the same word count: "a cadence in seconds, a whole number of ticks".
- **N-d. The `fields.py::UNITS` comment says "`tests/test_fields.py` holds each to it".** That file holds only
  `FIELDS`. The formats, catalogue and frame-quantity checks are in `tests/test_formats.py:197-204`, and the
  catalogue's is also in `test_wire.py:247`. Also, `docs/plans/next_steps/5b_code.md`'s file list (line 86) and exit
  commands (lines 141 and 145) name `items.py` and `tests/test_items.py` and not `item_types.py` or
  `test_item_types.py`. This is consistent only if PR 2 creates `items.py` and `test_items.py` for the live table,
  which is worth one clause in the plan.
