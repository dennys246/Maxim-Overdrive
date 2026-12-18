# Wire integrity, delta round: step 5b PR (1)'s fold (d13fdff)

Read: `fold.diff` (9ae4edc → d13fdff), `fold_message.txt`, `fold.md`, O214, round 1's `wire_integrity.md`, and the
tree. All runs in my own copy (`<scratchpad>/review-pr1-delta/wire-copy/`, a `git init` of `tree/` so the `ls-files`
tests run; `wire-base/` is a `git archive` of 9ae4edc's `src` and `data`) with the bodies-data venv,
`PYTHONDONTWRITEBYTECODE=1`.

**Counts: BLOCKER 2, SHOULD-FIX 0, NIT 3.** Round-1 Wire findings: 9 fixed, 1 deferred (accepted), 1 open (partial).

## Fold status (set from the tree)

| Finding | Status | Evidence |
|---|---|---|
| B1 `fields.md` stale | fixed | regenerated; `test_fields.py` passes in my run (part of 4,565 passed) |
| S1 `celsius` missing; a unit is a change to four formats | fixed | `celsius` in `fields.UNITS`; `converters.py::Unit` replaces `Choice(tuple(UNITS))`, so `schemas.txt` prints `Unit Unit()` and a new word moves no format line. But see W2 (`flag` was removed in the same move) and N2 |
| S2 three other unit lists | fixed | `test_formats.py::test_every_unit_a_format_annotates_is_in_the_one_vocabulary` (every `Field.units` of every declared format), `test_the_wire_and_the_frames_take_their_units_from_the_one_vocabulary` (`catalogue.UNITS ⊆ UNITS`, `frames.QUANTITIES ⊆ UNITS`), `test_fields.py` for `FIELDS`. `catalogue.UNITS` stays a tuple of its own, now held as a subset: correct, it is the wire's closed list the client mirrors. How the vocabulary was closed raises N1 |
| S3 posture order not digested | fixed | `postures` is `ListOf(Nested(_POSTURE))` with `name` and a `duplicate_key` refusal. Probe (`wire_probe.py`): reversing `human.yaml`'s two postures now gives **different** c14n-1 digests, and so does swapping postures 2 and 3 of a three-posture copy. The digest the log header will take is of the read document (`inputs.py::_entry`, `digest(read)`), which keeps the list; the typed `Archetype.postures` is a mapping and would lose order, so PR 2 must keep digesting documents, not built types (already 6c's pattern) |
| S4 two version sources for the inline instance | deferred, accepted | checklist "Step 5b", "From PR 1's review": "a join's body instance at the header's version, not an inline one, settled before join lines are golden-fixtured (Wire S4; PR 2)". Named, reason, trigger. The false docstring claim is gone. Note for PR 2: `BodyInstance.read` (new, Trust S1) takes the version from the document, so settling S4 changes its signature; `test_formats.py::SAMPLES["body instance"]` rebuilds with a hard-coded `{"version": 1, **d}` that will need the same change |
| S5 `items` on the core surface vs §7.3 | fixed | module is `simcore.core.item_types`; `sem_stimuli.md` §7.3's row names `item_types` (O214 R4) |
| S6 `content/` loaded in no test | fixed | `test_validation.py::test_every_shipped_body_and_item_file_loads_at_its_formats_current_version` walks `git ls-files content/bodies content/items`, checks versions, loads each archetype and the item directory. Ran: passes |
| N1 fuzz omits the new loaders | open (partial) | `_DATA_FILES` now has `_archetype`, `load_need_file`, `load_coupling_file`; `load_item_types` (directory-shaped) is in neither property test. Trust boundary may own the call; nothing keeps the item loader crash-free on arbitrary leaves |
| N2 "a item type" | fixed | `_yaml_files` picks the article |
| N3 `MAX_RECIPES` caps items | fixed | `load_item_types` lists with `most=MAX_ITEM_TYPES + 1` (255 types and the index) |
| N4 index read first; `p.stem` | fixed | listed and budgeted before the index is read; types named by `_stem` |

Arch A5 / Trust S2 (u8), in my scope: **fixed.** `item_types.MAX_ITEM_TYPES = 2**8 - 1`, the index format's
`ListOf` max 255 (`schemas.txt` moved 65535 → 255), 0 reserved for none, matching `bodies.md` §7.1's `item` (u8).
The golden `type_index_golden.txt` did not move.

## What did and did not move on the wire and in the logs

- **Wire catalogue hash:** unchanged. No file under `src/simcore/protocol/`, `client/` or `client/tests/fixtures/wire/`
  is in the diff; `catalogue.py` imports nothing from `fields`; `encoding.snapshot` reads `fields.cell_fields()`
  for names only, never units.
- **Replay and log-header fixtures** (`tests/fixtures/replay/`, `tests/fixtures/formats/v*/intent_log_header.json`):
  not in the diff, and `test_inputs`, `test_formats` pass.
- **Chemistry `C` → `celsius` without a bump:** acceptable on the evidence. `Field.units` is an annotation, never
  read from or written to a document. Ran `wire_probe2.py`: `CHEMISTRY.read(data/materials/chemistry.yaml)` digests
  to `sha256/c14n-1:7559a8cc…78f64` at both 9ae4edc and d13fdff, and the canonical form contains neither `C` nor
  `celsius`. Every chemistry v1 document reads the same, so a header naming chemistry v1 and that digest still
  matches. The one thing that does not hold is the snapshot rule's own text (N2). The cost of the change landed
  elsewhere: W1.

## New findings

### W1. BLOCKER: `tests/test_chemistry.py::test_every_temperature_the_chemistry_file_holds_carries_its_closed_provenance` is red at d13fdff and at HEAD

The test selects chemistry's temperature fields with `f.units in ("K", "C")` and expects
`["ambient_cap_c", "heat_reference_k", "margin_k", "t_cut_k", "t_k"]`. The fold changed `ambient_cap_c`'s units to
`celsius` and did not touch this file, so the selection drops it:

```
E  At index 0 diff: 'heat_reference_k' != 'ambient_cap_c'
tests/test_chemistry.py:455: AssertionError
```

Ran it in my copy of `tree/` (d13fdff); `git show aa3f405:tests/test_chemistry.py` has the same line, so the
branch head is red too. `prepush.sh` cannot print PASS. The commit message lists "chemistry's units back to 'C'" as a
plant that went red; that plant was run against `test_formats.py` only, and the restored state was never run
against the rest of the suite. It also matters as a guard: had someone "fixed" it by dropping `ambient_cap_c` from
the expected list, the closed-provenance check would silently stop covering the one Celsius threshold. Fix (verified:
the test passes): `f.units in ("K", "celsius")` on both lines. I grepped `src`, `tests`, `scripts`, `client` for
other comparisons against a unit string (`units ==`, `.units in`, `unit == "`); this is the only one.

### W2. BLOCKER: `fields.py::UNITS` drops `flag`, which O175 and `sem_stimuli.md` §2.2 name, without a ruling

The fold replaces `"flag": "0 or 1"` with `"bool"` ("flag gives way to the bridge's bool", fold message). O214 R3
rules only that "`degC` and `C` become `celsius`"; it says nothing about `flag`. O175 (owner, 2026-12-14) rules the
held-thing rows "take `index` and `flag` units: `held_type` is `index`, `held_charged` is `flag`", and
`sem_stimuli.md` §2.2 (the frozen v1 rows' owner) still says, line 37, "units from `sim_core.md` §6's one vocabulary
(O175 adds `index`, `flag`)" and, line 52, "`held_charged`, `flag`". `docs/plans/checklists.md` line 405 marks the
vocabulary done while listing `flag` among what `fields.UNITS` holds.

Failure scenario: `phase1/agents` builds §2.2's rows as written; `held_charged`'s row names `flag`, which
`Unit().convert` and the vocabulary tests refuse. The author then either edits a frozen v1 stimulus row without the
owner (renaming a unit that crosses the membrane to Maxim) or re-adds `flag` beside `bool`, two words for one
meaning in "one closed vocabulary". Either way an owner ruling and its owner section now disagree with the code,
which is the one-owner rule's failure case. Fix options (unverified): keep `flag` and rename `frames.QUANTITIES`'
`breached` unit to `flag` (`frames` is internal; `catalogue.UNITS` has no `bool`, so no wire or client fixture
moves), or ask the owner to rule `flag` → `bool` and edit §2.2, O175's note and the checklist line in this branch.

### N1. NIT: `fields.py::UNITS` closes the vocabulary by admitting annotation strings that are not units

To make every existing `Field.units` pass, the fold added `"K, quantity"` (a ramp's point pair), `"J/kg reactant"`,
`"kg/kg reactant"`, `"kg/m3 of bulk"` (qualified duplicates of `J/kg`, `kg/kg`, `kg/m3`) and six counts (`atoms`,
`characters`, …). They are now units every document-facing `Unit()` field accepts: a need file's store, effector or
param, an item's consumable, an archetype param, and later a stimulus row that crosses to Maxim. Scenario: a need
file declaring a store in `"K, quantity"` or `"J/kg reactant"` loads; ran nothing to prove it beyond reading `Unit`,
which checks membership only. Narrow fix (unverified): keep annotations' qualifiers out of the vocabulary (annotate
`units="J/kg"` and say "of reactant" in the field name or a comment), or a separate annotation list held to a
documented relation with `UNITS`. The owner ruled the closure, not this shape of it.

### N2. NIT: `tests/test_formats.py`'s snapshot rule no longer matches what the snapshot can see

The comment above `SNAPSHOT` says a change to `schemas.txt` is "made with the version bump and the refusal test it
needs". This fold changes chemistry v1's line (`units C` → `units celsius`) without a bump, correctly, since no
document reads differently (above). And with `Unit()`, the opposite change is now invisible to the snapshot:
removing a word from `UNITS` (as this fold removed `flag` and `degC`) narrows what four formats accept while
`schemas.txt` does not move; only the byte-compared `docs/generated/fields.md` and the shipped-file tests notice,
and the latter only for shipped files. State the rule as "a change to which documents read needs a bump;
annotation-only changes don't", and say that `UNITS` only grows (or that removing a word is a format change of every
`Unit()` format), next to the snapshot rule.

### N3. NIT: `fields.py::UNITS`' comment names the wrong holder

"`tests/test_fields.py` holds each to it": `test_fields.py` holds only `FIELDS`; the formats, the catalogue and the
frame quantities are held in `test_formats.py`, consumables and need files by `test_item_types.py` and
`test_needs.py`.

## What I ran

- `pytest` on `test_fields`, `test_formats`, `test_converters`, `test_item_types`, `test_body_spec`, `test_needs`,
  `test_wire`, `test_validation`, `test_human_archetype`, `test_inputs`, `test_fuel_catalogue`, `test_chemistry`:
  4,565 passed, 1 skipped, 3 failed. Two were my copy's missing `.git`; after `git init` they pass. The third is W1.
- W1's one-line fix: the test passes.
- `wire_probe.py`: posture-order digests (S3). `wire_probe2.py`: chemistry's digest at 9ae4edc and d13fdff (equal).
- Greps: unit-string comparisons across `src`, `tests`, `scripts`, `client`; `flag`/`degC` across the design docs
  and checklist (W2); importers of `Unit`; what `catalogue`, `encoding` and `intent_log` import.
