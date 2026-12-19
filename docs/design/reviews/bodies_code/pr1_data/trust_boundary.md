# Trust boundary review: step 5b PR (1), data and loaders

Lens: Trust boundary. Diff read: `pr1.diff` against base dc460e1 (frozen tree `tree/`; all runs in my copy
`trust-copy/`, probes in `trust-probes/`).

**Counts: BLOCKER 0, SHOULD-FIX 6, NIT 6.**

## What I ran

- `trust-probes/probe1.py`: about 70 document-level attacks on `ARCHETYPE`, `BODY_INSTANCE`, `NEED_FILE`,
  `COUPLING_FILE`, `ITEM_TYPE`, `ITEM_TYPE_INDEX` and their builders, plus the builders called on raw documents.
- `trust-probes/probe2.py`: file-level attacks on `load_archetype`, `load_need_file`, `load_coupling_file`,
  `load_item_types` (file names, NUL, FIFO, directory named `.yaml`, broken link, dotfile, subdirectory, missing or
  directory index, index past 255 names, empty or list documents).
- `trust-probes/test_zz_trust_fuzz.py`: a Hypothesis test under the root conftest profile (derandomized), 4,000
  examples, each mutating 1 to 3 random paths (set to a value from a nasty pool, delete, or add a key) in one of eight
  valid documents (probe and human archetypes, instance, need, coupling, torch, extinguisher, index), then reading
  through the Format and the builder. **No exception other than `Refused`.** Reach: every format reached both
  `ACCEPT` and cross-field refusals (`out_of_range`, `duplicate_key`, `unknown_kind`), e.g. human 56 out_of_range,
  torch 43, ext 41; the need file reached only 7 out_of_range and 2 accepts, so its cross-field rules are mostly
  held by the targeted probes, not the fuzz.
- Branch coverage of the three new test modules plus `test_human_archetype.py`: `core/items.py` and
  `core/body/spec.py` 100%; the new loader lines in `loaders.py` (268-316) all run.

Through the file gates every probe ended in a coded `Refused` or the documented `FileNotFoundError`: `.yaml`, `x.YAML`,
a NUL in the path, a FIFO, a directory named `d.yaml`, a broken link, `.DS_Store`, a subdirectory, an empty file, a
list document, a missing index, an index that is a directory, a file passed as the directory. Huge ints are refused
with a bounded echo. The format path is sound. The findings are about the parts that sit beside it.

## SHOULD-FIX

**S1. `scripts/gate_rows.py` (rows for `items.py::ItemType`, `ItemType.from_document`, `ItemTypes`, `ItemTypes.build`;
`body/spec.py::Archetype`, `Archetype.from_document`, `BodyInstance`, `BodyInstance.from_document`, `NeedFile`,
`NeedFile.from_document`, `CouplingFile`, `CouplingFile.from_document`): the rows say "meets", but none of these
validates anything.** Each `from_document` trusts that its Format has already read the document (`# type: ignore`),
and the frozen dataclasses have no `__post_init__`. What I measured:
- `BodyInstance.from_document({"skin_lab": {"l": 1e300, "a": "x", "b": None}, "clothing_lab": {"l": -5, ...},
  "initial_stores": [{"need": "a:b", "store": 7, "value": nan}]})` is accepted, giving `skin_lab=(1e300, 'x', None)`
  and `initial_stores={('a:b', '7'): nan}`.
- `BodyInstance(skin_lab=(1e300, "x", None), clothing_lab=(), initial_stores={})` and
  `ItemType(number=-1, name="a:b", radius_mm=-5, mass_kg=nan, acts={}, consumable=None)` are both accepted.
- `ItemTypes.build({"t": 1}, {"t": {"radius_m": nan, ...}})` crashes with `ValueError: cannot convert float NaN to
  integer`, not `Refused`. `ItemTypes.build({"t": 0, "u": 0}, {})` is accepted, with two names on number 0 ("none").
- `Archetype.from_document({**probe, "radius_m": "big"}, ...)` crashes with `ValueError: could not convert string to
  float`. `CouplingFile.from_document({"law": object(), "params": 5}, name="a:b")` is accepted.

The registry's own precedent (gate_rows.py line 136: "builders from a document their Format has already read: the
Format is the gate") marks these "no input": `RigProfile.from_document`, `MaterialTable.from_document`,
`ActionLimits.from_document`. The cost is highest for the body instance. It is `held_by_others` and will arrive inline
in a join line (boundaries.md §6.2, "read through its `Format`"). The first reader that hands the log's object straight
to `BodyInstance.from_document` gets NaN stores and a non-identity need name, and the registry reports that path as
"meets". Two ways to fix it: mark the rows "no input" as the precedent does, or let the held-by-others builder take the
raw document and call `BODY_INSTANCE.read` itself, so the type enforces the read (*unverified*). Either choice should
be made before the join reader lands. If the rows still say "meets" then, this becomes a BLOCKER.

**S2. `core/items.py::MAX_ITEM_TYPES`: the type number's width contradicts the contract it cites.** The code says "a
type number is a u16 on the wire (bodies.md §7.1)" and allows 65,535 index lines. bodies.md §7.1 says the opposite:
"`item` (u8, the type's number, §5.1; `welcome`'s item list keyed by it)". Scenario: an index with 300 retired or
placeholder names, then `torch` and `extinguisher`, loads without complaint as `{'torch': 301, 'extinguisher': 302}`
(probe2, "items index past 255"). The items table's `item` column can't carry 301, so the bodies encoder (step 7) must
either truncate it or fail on content the gate accepted. Either the loader is held to 255 or the design changes; this
review doesn't pick one, but the false citation has to go either way.

**S3. `core/body/spec.py::_store` (and the effector schema): a store or effector whose bounds times its wire scale
can't fit the wire integer is accepted.** bodies.md §7.1 sends a needs row's `value` as i32 "at the store's wire
scale". The loader has both numbers in one file and checks neither against the other. Scenario: `bounds: [-1e12,
1e12]`, `wire_scale: {num: 2147483647, den: 1}` is accepted (probe1, "need bounds*scale overflow"), so a store at its
bound encodes as about 2.1e21. The same goes for an effector's `range` with its scale. The checklist's §7.1 item
tests only the decoders, at i32's extremes. Nothing named refuses the input, so an encoder gets values it can't
represent from data the gate accepted.

**S4. `core/items.py::type_numbers` and `ItemTypes.build`: `Refused.field` carries input.** `refusals.py::Refused`
states that `field` "is a name we wrote (a schema field, or a call key ...), never input, so `agent_text` stays inside
the closed vocabulary". `type_numbers` passes `field=n`, the listed name, and `ItemTypes.build` passes `field=name`,
the file's stem. With raw input that gives `agent_text == "duplicate_key (7)"`; through the loader it gives
`unknown_kind (Lamp.v2)` (probe2). `test_items.py::test_a_type_the_index_lacks_is_refused...` pins
`error.field == "lamp"`, so the test locks the violation in. The fields that fit are `"types"` (or `"name"`) for the
index and none for the directory; the name belongs in the message.

**S5. `core/body/spec.py::_store`: a repeated initial archetype is refused `out_of_range`.** The message says
"repeated or outside the bounds". Every other repeat in this PR is `duplicate_key`: `BodyInstance` initial stores,
`type_numbers`, `_ids`, `_acts`, plant inputs. Scenario: `initial: [{archetype: human, value: 1.0}, {archetype: human,
value: 2.0}]` gives `out_of_range (initial)` (probe1), and
`test_needs.py::test_an_initial_value_outside_the_bounds_or_given_twice_is_refused` pins that wrong code for the
duplicate case. The fix is to split the two checks.

**S6. `core/body/spec.py::BodyInstance`: no tracked check holds an instance's initial stores to the registry.**
`BODY_INSTANCE` accepts any identity-key need and store with any value in ±1e12 (probe1: `{need: p, store: s, value:
1e12}` accepted). The instance is held by others, carried in a join, and its values override the need file's.
bodies.md §8.2 says "a value outside the bounds after a law step is an engine error and fails loudly". So a logged
join with `initial_stores: [{need: warmth, store: core, value: -1e12}]`, or a need name that isn't registered, passes
every gate in this PR. With nothing to refuse it, it surfaces as an engine failure instead of a join refusal. No row
in checklist "Step 5b" (nor `5b_code.md`) names this refusal. It needs a test to write at the join's stage 2 (or at
registration), with its refusal code, recorded as a deferral with that trigger.

## NIT

**N1. Refusals in the new code that don't name their field** (the brief asks that every refusal name it):
`items.py::_acts` (no act, act offered twice: should be `acts`), `spec.py::_poses` (`bad_shape` with no field: should
be `poses`), `_pose` (normal not unit length: `normal`), `_range_mrad` (`yaw_rad`/`pitch_rad`), `_range` (bounds,
effector range, band range), and the plant input named twice (`plant_inputs`).
`test_needs.py::test_a_band_needs...` pins `field is None` for an upside-down band range.

**N2. `adapters/loaders.py::_stem`: single-file loaders accept names the item directory refuses.** `load_archetype`
on `..yaml` gives an archetype named `.`, and `-x.yaml`, `a b.yaml` and `café.yaml` also load (probe2).
`_DATA_FILE` refuses all of these in a directory. Archetype names reach the join line and `welcome`, so one name rule
for both would be consistent. Relatedly, on a case-insensitive checkout (macOS, Windows) an index listing `torch` and
`Torch` with both files present on Linux silently loads only one.

**N3. `items.py::ItemType.from_document`: the radius message is wrong at the edge.** `radius_m: 0.0005` (exactly half
a millimetre, which rounds half-to-even to 0) is refused "under half a millimetre".

**N4. `spec.py::_posture`/`_pose`: site points aren't held to their posture's cylinder.** An eye at z = 1.65 m in a
posture with `height_m: 0.2`, a point at (3, 3, −3) below the floor, and a point 2.9 m out on a 1.0 m radius are all
accepted (probe1). The contract doesn't state this rule, so I'm raising it as a question, not a defect. The concrete
failure: sensors sample above a crouched cylinder that fits under a 1.3 m ceiling.

**N5. `spec.py::_LAW.cadence_s`: a cadence of `1e-300` s is accepted.** The comment says it is "judged where the tick
is", but the checklist's registration item names an unknown law and an effector write, not a cadence that isn't a
whole number of ticks. That test needs naming there.

**N6. `spec.py::_posture`: `tick_us` isn't checked.** With `tick_us` 0, −1, 2.5 or `True`, the refusal blames
`speed_m_s` with "a step of 0 mm". The value comes from the caller, not the file, but the refusal points at the wrong
input.

## Held, with evidence

- Every new Format refuses unknown keys, reserved keys (`scars`, `regulation` give `unknown_field` naming them), old
  versions, non-finite numbers, bools as ints and huge ints, and counts every list or map before reading it (acts 3,
  points 256, postures 16, entries 64, index 65,535).
- Cross-field rules do fire with their codes: shoulders missing, no posture, a repeated point, posture points
  differing, first-posture reach at shoulder height, a step not below the radius, depths not rising, a non-unit
  normal (including zero), a gaze range that rounds to 0, bounds upside down or equal, a band outside its store or
  with too large a margin, a dangling band store, `per_act` above capacity, a type the index lacks.
