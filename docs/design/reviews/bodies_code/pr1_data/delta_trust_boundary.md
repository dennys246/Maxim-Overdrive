# Trust boundary, delta round: step 5b PR (1), the fold (d13fdff)

Lens: Trust boundary. Read `fold.diff` (9ae4edc to d13fdff), `fold.md`, `fold_message.txt` and O214. All runs are in
my copy `trust-copy/`, with probes in `trust-probes/`. I ran them with the worktree's venv python,
`PYTHONPATH=trust-copy/src` and `PYTHONDONTWRITEBYTECODE=1`. Nothing was installed. `tree/` was not touched.

**Counts: BLOCKER 0, SHOULD-FIX 0, NIT 3.** Round-1 Trust findings: 10 fixed, 2 deferred (with triggers in the tree),
0 open. One other lens's deferral (Arch N5) has no trigger in the tree (NIT 3).

## What I ran

- `trust-probes/probe1.py`: round 1's document-level probes, ported to the fold. Changes: `item_types`,
  postures as a list, and `BodyInstance.read` in place of `from_document`. Added probes: `BodyInstance.read` on raw
  values, the i32 edges (exactly 2³¹−1, −2³¹, 2³¹−1+0.4, +0.6, a null scale on a store and on an effector), the index
  at 255 and 256, cylinder edges (on the radius, at the height, 0.5 µm past the radius, −0.4 µm z, the xy corner, a
  crouch's eye above the crouch), units after the vocabulary change, and `tick_us` values.
- `trust-probes/probe2.py`: round 1's file-level probes, plus 255 type files and the index (256 entries), 256 type
  files and the index (257 entries), `x.yaml.yaml`, `a..yaml`, `Human.yaml`, `_x.yaml`, `9.yaml`, an index symlinked
  to a system file, and a type symlinked to a sibling.
- Fuzz: round 1's Hypothesis test, ported, run under the root conftest profile (derandomized). It ran 4,000
  examples of 1 to 3 mutations over eight valid documents, read through the Format and then the builder (the
  instance now through `BodyInstance.read`). I added 3,000 examples of `BodyInstance.read` on arbitrary JSON-like
  values with no prior Format read. **Every outcome was a coded `Refused`; nothing else was raised.** Reach: every
  document reached `ACCEPT` (human 5, need 24, torch 17, instance 16, index 8) and some cross-field refusals (human
  out_of_range 108, torch 40, need 13). The raw instance fuzz only reached `bad_shape` and `bad_version`, so it
  proves the shape gate and nothing deeper. The targeted probes cover the rest.
- Plants, each restored by copy and checked with `diff -r` against `tree/src`:
  - `_inside_the_cylinder` call removed: 4 failures in `test_body_spec.py`.
  - The height bound removed: 1 failure (`at_m3`).
  - The i32 check disabled: 2 failures in `test_needs.py`.
  - The i32 check holding only `hi`: still 2 failures, so the test holds the low end too.
  - `BodyInstance.read` skipping its Format: 3 failures.
- `test_body_spec.py`, `test_needs.py`, `test_item_types.py`, `test_converters.py`: 191 passed.
  `lint_gates.check_gates` over src, scripts and tests: no problems.

## Fold status of round-1 findings (set from the tree)

| Finding | Status | Evidence |
|---|---|---|
| S1, builders marked "meets" | **fixed** | `BodyInstance.from_document` is gone. `BodyInstance.read(raw)` calls `BODY_INSTANCE.read` itself, and its row is the one "meets" row. On round 1's raw document (`l: 1e300`, `a: "x"`, NaN value, `a:b` need) it now gives `bad_version`. Fixed with a version: NaN gives `not_finite`, `a:b` gives `bad_identity_key`, 65 stores give `over_budget`, a bool or float LAB gives `not_int`, an int key gives `unknown_field`. `Archetype`/`NeedFile`/`CouplingFile`/`ItemType`.`from_document` are "no input", as `RigProfile.from_document`'s row is. They still crash on raw documents (`ValueError` for NaN radius, for `"big"`), which "no input" now states truthfully. `ItemTypes.build` and `type_numbers` stay "meets", as cross-field rules over a format-read document, the same as `fuel_closure::atoms_close`. The planted Format skip goes red. See NIT 1 for the constructor. |
| S2, u16 vs §7.1's u8 | **fixed** | `MAX_ITEM_TYPES = 2**8 - 1`, and the comment cites §7.1's u8 correctly. An index of 255 names loads (`extinguisher: 255`). A 256th line gives `over_budget`, and 256 type files plus the index give `over_budget` before the index is read. |
| S3, wire-scale i32 overflow | **fixed** | `need_files.py::_scale`. Round 1's store and effector cases now give `out_of_range (wire_scale)`. `[0, 2³¹−1]` at 1/1 loads. Both ends are held, and the plant that checks only `hi` stays red. It is conservative at the edge: −2³¹ and 2³¹−1+0.4 are refused although they would round to fit, which is safe. A store with a null scale loads, an effector's null scale is refused `bad_shape`, and both match the schema. |
| S4, `Refused.field` carried input | **fixed** | The index's repeat gives `field="types"`. A type the index lacks gives `field=None`, with `'Lamp.v2'` in the message only. `test_item_types.py` lines 77 and 103 now pin the right fields. |
| S5, repeat refused `out_of_range` | **fixed** | `_initial` is split, so a repeat gives `duplicate_key (initial)` for a store and an effector, and an out-of-bounds value gives `out_of_range (initial)`. |
| S6, instance stores not held to the registry | **deferred** | `checklists.md` "Step 5b", from PR 1's review, says: "a join's initial stores held to the registered needs' stores and bounds, refused at stage 2 (Trust S6; PR 3's registry)". It is named, with a trigger and a stage. I agree: the registry doesn't exist before PR 3. |
| N1, refusals without a field | **fixed** | Each one now names its field: `acts`, `poses`, `normal`, `yaw_rad`/`pitch_rad`, `bounds`/`range`, `margin`, `store`, `plant_inputs`, `postures`. Probed and pinned in the tests. |
| N2, `_stem`'s name rule | **fixed** | `_stem` holds single files to `_DATA_FILE`, so `..yaml`, `-x.yaml`, `a b.yaml`, `café.yaml`, a U+202E name and a NUL path give `bad_name`. Names like `x.y`, `x.yaml`, `a.` and `Human` load in both single files and directories, so there is now one rule. Round 1's aside, that `Torch.yaml` and `torch.yaml` collide on a case-insensitive checkout, is still unaddressed. I raise nothing new on it, but nothing in the tree tracks it. |
| N3, radius message | **fixed** | `0.0005` gives "rounds to under 1 mm", with `field="radius_m"`. |
| N4, points outside the cylinder | **fixed** | `archetype.py::_inside_the_cylinder`: a point outside the radius, above the height or below the floor gives `out_of_range (at_m)`, and so does a crouch's eye above the crouch. Points on the radius and at the height are accepted. 0.5 µm past the radius rounds half to even to the radius, which is the µm quantum, so that is not a defect. Two plants go red. |
| N5, cadence not whole ticks | **deferred** | Checklist "Step 5b": "a law's `cadence_s` a whole number of ticks, refused at registration (Trust N5; PR 3)". `1e-300` still loads, as the deferral expects. |
| N6, `tick_us` unchecked | **fixed** | 0, −1, 2.5 and `True` raise `ValueError` naming the tick, not `speed_m_s`. This is a caller's bug, not file input, so `ValueError` rather than `Refused` is right. A huge `tick_us` (10³⁰) is still refused as `speed_m_s`. It comes from the caller (`SimConfig`), so I raise nothing. |

Other lenses' findings in my scope:
- Exec N4 / Wire N3 (list and count before the index is read) is **fixed**. 257 entries give `over_budget` before
  the index is parsed. A missing index is still a `FileNotFoundError`, as the docstring says.
- Wire S4 is not mine. Its deferral and trigger are in the checklist.

## New findings

**NIT 1. `core/body/archetype.py::BodyInstance.read` (its docstring): "so no caller can build one from a document
the format never read" overstates it.** The read is enforced only for callers who call `.read`. The frozen dataclass
has no `__post_init__`, and its constructor still accepts anything. I measured
`BodyInstance(skin_lab=(1e300, "x", None), clothing_lab=(), initial_stores={})` and it is accepted. The registry is
now honest (`BodyInstance` is "no input"), so this is a NIT, not a should-fix. Failure scenario: PR 2's join reader
builds `BodyInstance(skin_lab=tuple(entry["skin_lab"].values()), ...)` straight from the log line. Its reviewers rely
on this docstring's claim that the type enforces the read, and NaN or non-identity stores reach the store. Possible
fixes, both *unverified*: word it "read by `BODY_INSTANCE` here; the join reader must build it only through `read`",
or have the join reader's test pin that a raw join line reaches `read`. Trigger: PR 2's join reader.

**NIT 2. `core/body/archetype.py::BodyInstance.read`: the repeated-store message hard-codes `"body instance:"` and
ignores `what`.** Every other refusal from the same call is prefixed with the caller's `what` (by the Format). When a
join reader passes `what="join line 412 body"`, the Format's refusals name line 412 but the duplicate refusal does
not. This is a one-word change, *unverified*.

**NIT 3. `core/fields.py::UNITS`, `core/converters.py::Unit` (Arch N5's deferral, from this lens's side): the fold
widened the admissible units from 31 to 51, and Arch N5's "deferred to the registering module (PR 3)" has no trigger
in the tree and does not cover item types.** Measured: an item consumable loads with unit `-`, `K, quantity`,
`characters`, `bool` or `id`. A need store loads with `-` or `characters`. Before the fold, `characters`,
`K, quantity`, `bool` and `id` were refused. `fold.md` marks Arch N5 "deferred". But the "From PR 1's review" list in
checklist "Step 5b" doesn't name it, and no need module registers an item type, so no PR 3 registration would ever
check a consumable's unit. Failure scenario: `content/items/lamp.yaml` declares a consumable `{unit: "K, quantity",
capacity: 100, per_act: 1}` and loads. The held-item rows and `welcome` then carry a charge in a unit meaning "a
ramp's points". Arch sets N5's status. From this lens it is **open** until a checklist row names who refuses a
non-quantity unit for a consumable and for a store, with its trigger. A per-use subset (for example a `Unit(kinds=...)`
that rejects `-`, `id`, `K, quantity` and the count units for a charge) is one option, *unverified*.

## Held, with evidence

- Every new or changed Format still refuses unknown and reserved keys (`scars` gives `unknown_field (scars)`), old
  and missing versions, bool versions, non-finite numbers, huge integers (bounded echo), and lists or maps past their
  counts. Postures are a list, and a map is refused `bad_shape`. A posture named twice gives `duplicate_key
  (postures)`.
- The file gates refuse: a FIFO, a directory named `.yaml`, a broken link, a dotfile, a subdirectory, an index that
  is a directory, an index symlinked to a non-YAML file (`bad_shape`, not valid YAML), and a file passed as the
  directory. A type symlinked to a sibling loads as its own type. That is the same as before the fold and is not a
  new boundary.
- `Unit` refuses `degC`, `kelvin` and `7` with `unknown_kind`.
