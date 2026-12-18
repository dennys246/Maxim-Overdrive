# Design review round 1: Wire integrity (W)

**Under review:** `docs/design/deferred_extent.md`, the fire_solid/fire_model diff, O194, `docs/plans/deferred_extent_note.md`, at dd2ff9d.

## Summary

**1 BLOCKER, 11 SHOULD-FIX, 4 NIT.**

The design adds or re-types about ten contracts. For most of them it names the consumer but not what the consumer
has to change. Two documents that 6.1 reads still state the retired law: `fire_solid.md` §6's test table and 6.1's
brief. The chemistry v2 bump and the new world limit each move a header entry that the committed replay golden
pins, and no step owns re-recording it. The new stored thresholds are not representable in the stated width. The
ledger gains a storage term that has no flow, so it can't balance. The refusal-class test fails the moment
`cutoff_truncates` stops being produced.

### Contract table

| Contract (owner) | Producers before → after | Consumers before → after | What each consumer gets |
|---|---|---|---|
| Chemistry format (`chemistry.py::CHEMISTRY`, fire_solid §5.1) | v1 → v2 adds `t_valid_k` per reaction (design §6) | `loaders`, `inputs.build`, `Feeds.of`, `FuelCatalogue`, `test_formats` snapshot (`schemas.txt`), `tests/fixtures/fire/chemistry.yaml`, `data/materials/chemistry.yaml` → same, plus the solid reads `t_valid_k` | The header's `chemistry` entry moves from version 1 to 2. `alley.log` and `intent_log_header.json` no longer match it (W3). The meaning of `t_valid_k > t_cut_k` is ambiguous (W13) |
| Intent-log header content entries (boundaries §6.3) | unchanged code; moved values | replay golden `tests/fixtures/replay/v0/alley.log`, format golden `tests/fixtures/formats/v0/intent_log_header.json` | Refused with `content_mismatch` until re-recorded in CI's Linux image. Not mentioned (W3, W9) |
| `FuelStore` tables (fire_solid §1.1, `fields.py` fuel_* reserved) | 5 tables → + D, thresholds, wake bookkeeping, sleep records (design §6 only) | digest §5.4, save §5.5, checkpoint (sim_core §9), field registry, the `registry` digest in the header | Not said whether these are columns or a new table. §1.1 is unchanged (W4) |
| Wake thresholds D_m, w_r, W (design §3) | new | the solid, digest, save | D_m doesn't fit int64; W's "fixed when φ changed" conflicts with "at current T" (W5, N1) |
| Save v0 requirements (fire_solid §5.5, `9_save_v0.md`) | + "deferred extent's state" | step 9's reader (strictest gate, F14) | Members to save, but no load checks; "a load re-derives nothing" (W6) |
| Ledger (fire_solid §5.4) | + Δ(deferred heat) storage | the ledger test (design §8) | A storage term with no flow counterpart, never defined (W7) |
| Refusal classes (`refusals.py`, O118; `generated/refusals.md`) | `cutoff_truncates` built → no producer | `test_a_built_code_has_a_producer_in_src_and_a_planned_one_has_none` | Red. There is no "retired" class (W8) |
| World limits format (`limits.py::WORLD_LIMITS` v0, fire_solid §1.3) | + reactions carried per recipe ("when it is set") | catalogue, scene build, `imagine`, the header | No version bump, check site or refusal code named (W9) |
| Budget (fire_solid §1.1 copy cost, fire_model §8.3) | + 11.5 MB | B5, the copy-on-first-write cost | Understated by about 3× (W10) |
| Field registry writers (sim_core §5.1) | the solid applies D | applier and topology (forced wake) | No writer named for a forced wake (W11) |
| Work counters (fire_model §8.3; fire_solid §6 row) | + deferred steps, applications, wakes | the counters test | §8.3 not edited; a third list (N4) |
| Known gaps, roadmap, 6.1 brief | edited | `scripts/records.py`, 6.1's builder | Stale closes_at fields, a false commit claim (W12); the brief contradicts the design (W2) |
| `Reaction.rate_per_s` (gate row in `scripts/gate_rows.py`) | zero below `t_cut_k` → k(T) down to T_valid, zero below it | `_cuts_negligible` (retires), the solid | Missing from §5's retire-or-change list (N3) |

## Findings

### W1 BLOCKER. docs/design/fire_solid.md::§6 (Tests): the owner section still requires the retired zero rate

Rows 428 and 429 of §6's table still read "Delta-form equilibrium, 200 steps at T∞ ≤ T_cut − δ: no drift" and
"Rates exactly zero at T_cut − δ". The diff edited §4.2, §5.1, §5.4 and §5.5, but not §6. 6.1's brief item 7 tells
the builder to build "§6's tests that belong to 6.1 (... equilibrium, the cutoff and positivity ...)".

**Failure scenario:** 6.1 builds the test "rates exactly zero at T_cut − δ", which forces k = 0 in the deferred
regime. That is the truncation O194 R1 retired. Alternatively it builds deferral and the §6 row goes red. Either way
two contract statements disagree inside the owner document.

The equilibrium row can also fail under the new law. At 25 °C, `PMMA1` accumulates k·Δt = 9.4×10⁻⁸ of extent per
step. As 3.5% of a node, over 200 steps, the wake predicate may or may not fire, depending on the node's c and ΔH.
So "no drift" needs restating as "no change but D's integers until a wake".

**Fix (unverified):** in this branch, rewrite rows 428 and 429 as links to `deferred_extent.md` §8. Below T_valid
the rate is exactly zero; between T_valid and T_cut only D moves.

### W2 SHOULD-FIX. docs/plans/next_steps/6_1_solid.md::Scope items 2, 7, 11: the brief contradicts the design's build scope

The brief says "6.1 runs awake (D1-S2): no sleeping objects; whether quiescence later allows sleep is 6.2's" and
"Kinetics (§4.2) as the owner's D2 ruling left it". Design §0 says "Built in 6.1", and §8 owes 6.1 "Sleep on against
sleep off ... over a cold object for 10⁶ steps; wake at s* exactly". The roadmap's 6.1 row was edited, but the brief
was not. The brief's "Files you may touch" also omits `tests/fixtures/formats/` (W3), `limits.py`,
`data/world/limits.yaml` (W9) and `tick_digest.py`/`checkpoint.py` (W4).

**Failure scenario:** 6.1 follows its brief and builds no sleep, so §4's records, s* and forced wake have no
builder. Or it builds them outside its allowed files and fails its own review.

**Fix (unverified):** in this branch, either revise the brief to point at the design, or have the design name which
step builds §4.

### W3 SHOULD-FIX. deferred_extent.md::§6 "Chemistry v2": the bump breaks committed goldens the design doesn't name

The design only says "its v1 golden stays committed". The bump forces these changes:

- `data/materials/chemistry.yaml` must move to `version: 2`
  (`test_every_shipped_data_file_is_at_its_formats_current_version`).
- That moves the header's content entry `{"name":"chemistry","version":1,...}` in
  `tests/fixtures/replay/v0/alley.log` and `tests/fixtures/formats/v0/intent_log_header.json`. The golden then
  replays as `content_mismatch`.
- The golden can be re-recorded only in CI's Linux image (O152, O153). Chemistry v1 needed exactly this: commit
  2f251dd "re-record the replay and header goldens for chemistry v1".
- `schemas.txt` changes (`old={0: 'refused'}` → `{0, 1}`), and `tests/fixtures/fire/chemistry.yaml` needs
  `t_valid_k` on every reaction.

The design also gives the bump no owning step: "a catalogue change beside it" has no roadmap row, and 6.1's brief
doesn't list `tests/fixtures/formats/`.

Separately, the note's §3.5 still says "The chemistry format does not change" (see N2).

**Fix (unverified):** in §6, name the step that bumps the format, and say that it re-records both header goldens
in the golden image, in that step's commit.

### W4 SHOULD-FIX. deferred_extent.md::§6 "Where it lives" against fire_solid.md::§1.1, §5.4, §5.5: the store layout is in two places and ambiguous

§1.1 still lists `nodes` as "T; per-component density; thickness" and `objects` without sleep records. The design
says "the fuel node table (fire_solid §1.1) gains D ...". Meanwhile the §5.4 and §5.5 diffs list "deferred extent's
state" *beside* "every `FuelStore` table", which reads as a separate member.

These two readings break different things:
- **Columns of `fuel_nodes`/`fuel_objects`:** the registry (`fields.py`) is unchanged, and §5.4/§5.5 double-list
  the state.
- **A new table:** it needs a registry entry, `generated/fields.md` changes, and the header's `registry` digest
  moves.

Several other things are unstated:
- Where the sleep records live, and in which unit: ticks or physics steps (`physics_every` = 5 in the golden). For
  example, is `D + m·(steps asleep)` counted in steps?
- What "wake bookkeeping" is.
- Whether thresholds are stored or recomputed.

**Fix (unverified):** state the columns in §1.1, their owner, and link to the design for meaning only. Drop the
separate listing in §5.4 and §5.5, or name the table.

### W5 SHOULD-FIX. deferred_extent.md::§3 "Mass": the stored threshold D_m isn't representable

D_m = ⌈ε_m·φ^(1−n)/q⌉ is "fixed with φ", so it is digested and saved. Computed with ε_m = 2.87×10⁻⁵ and q = 2⁻⁶⁴:

| n | φ | D_m |
|---|---|---|
| 10 | 0.1 | 5.3×10²³ |
| 10 | 10⁻³ | 5.3×10⁴¹ |
| 2 | 10⁻⁹ | 5.3×10²³ |

All of these are past int64's 9.2×10¹⁸. At φ = 0 with n > 1, Python raises `ZeroDivisionError`. §2 handles D's
overflow with the capacity wake, but not the threshold's.

**Failure scenario:** int64 storage wraps D_m negative, so the mass wake fires every step. Float storage makes the
integer predicate a float comparison, which breaks §3's "one fixed expression of the integers".

**Fix (unverified):** state D_m = min(⌈…⌉, 2⁶²) and its type, with depleted φ = 0 mapped to 2⁶². Verified only the
arithmetic (`<scratchpad>/dx1/wire_integrity/calc.py`).

### W6 SHOULD-FIX. deferred_extent.md::§6 "Save" and fire_solid.md::§5.5: save carries trusted schedule state with no load checks

"A load re-derives nothing a sleeping object scheduled", yet §5.5's check list (offsets, counts, thicknesses,
counter) gains nothing for D, D_m, w_r, W, entry step or s*. Save v0 is held by others and is "the strictest gate"
(world_model F14; `9_save_v0.md` item 2).

**Failure scenario:** a stranger's save with D_m = 2⁶² − 1, or s* far in the future, keeps an object asleep forever
with its pending extent unapplied. A negative D runs the exact update backwards and adds mass. A load all or nothing
accepts all three.

**Fix (unverified):** in §5.5, require 0 ≤ D < 2⁶² and an entry step ≤ the save's tick. Also require that the
thresholds and s* equal their re-derivation from the saved φ, T and m, refused otherwise. "Re-derives nothing" then
becomes "re-derives and compares".

### W7 SHOULD-FIX. fire_solid.md::§5.4 "storage: ... Δ(deferred heat)" and deferred_extent.md::§3: the new ledger term has no counterpart

Until applied, deferral changes no node density and no enthalpy. Nothing has happened in the model's state, so the
ledger already balances. Adding Δ(deferred heat) as storage, with no matching flow term, unbalances it by that delta
every cold step.

The quantity is also undefined. w_r·D_r is a bound ("the most heat its pending extent can carry"), not the heat. For
n ≠ 1, the exact heat of applying X depends on φ.

§3 states both "the heat lands in the same step its mass leaves" and "books pending heat as a store, so it balances
at every step". §8's test "the ledger balances every step with pending heat booked" inherits that contradiction.

**Failure scenario:** 6.1 writes the ledger test as §5.4 says, and it fails by Σ pending heat. Or the builder
defines "pending heat" ad hoc to make it pass.

**Fix (unverified):** drop the term. Otherwise define it exactly, together with the matching pending-mass term.

### W8 SHOULD-FIX. deferred_extent.md::§5 "Retires": `cutoff_truncates` can't be unproduced under today's class contract

`refusals.py` classes each code `BUILT` (it must have a producer in `src/`) or planned (it must have none).
`tests/test_refusals.py::test_a_built_code_has_a_producer_in_src_and_a_planned_one_has_none` fails once
`fuel_catalogue._truncated` goes. `generated/refusals.md` would still show `cutoff_truncates | load | built`.

**Failure scenario:** the build step deletes the producer, and the gate goes red. Or the builder re-classes it as
"planned", which is false.

**Fix (unverified):** the design names a retired class (a third producer state, owned by `refusals.py`, O118) and
its rendering.

### W9 SHOULD-FIX. deferred_extent.md::§6 "Budget": the world limit on carried reactions has no format, check site or code

`WORLD_LIMITS` is at v0 (`data/world/limits.yaml`, owner fire_solid §1.3's table). A new required key is a format
change: a v1 with v0 refused, which again moves the header's `world limits` entry and the goldens (W3). The design
says only "enters the world limits file when it is set". It names neither the check (which reads `Feeds` at the
catalogue), nor the refusal code (`range_exceeds_limits`?), nor that §1.3's table changes.

**Failure scenario:** 6.1 sets the limit, and the shipped-data and golden tests go red. Or it adds the limit as an
optional key defaulting to unlimited. A cyclic feed graph then carries every reaction (`Feeds.largest` gives 1 on a
cycle), up to `MAX_ENTRIES` reactions per node.

**Fix (unverified):** name the format bump, the check, the code and the owner row.

### W10 SHOULD-FIX. deferred_extent.md::§6 "Budget": 11.5 MB counts D only

Per node and per reaction the state is D (int64), D_m (int64, W5) and w_r (f64). Per node it adds W (f64) and the
bookkeeping. At 4.8×10⁵ nodes and three reactions, D alone is 11.5 MB. With D_m, w_r and W it is at least 38.4 MB,
against today's node table of 19.2 MB (T, three densities, thickness). Computed in `calc.py`.

The width is also padded to the world limit (column-major tables), not three. §1.1's measured copy cost (1.2 ms for
19 MB) scales with it.

**Fix (unverified):** state the per-node bytes for every stored member, at the limit.

### W11 SHOULD-FIX. deferred_extent.md::§4 "Wake": no declared writer for a forced wake

"When anything forces it (contact, flux, an `imagine` or an action touching it), each D becomes D + m·(steps
asleep)". The applier writes no outcome field (`test_the_applier_writes_no_outcome_field`), and Topology owns only
world edits (sim_core §5.1). The design names the solid as the applying writer, but not who writes D's fast-forward
at a forced wake, nor at which step: the record's tick, or the solid's next step.

**Failure scenario:** the wake is placed in the applier, which breaks ownership. Or it is placed in the solid's next
step, and "steps asleep" counts one more or one less than stepping would. Sleep on and sleep off then differ in D's
bits, which breaks §6's identical-bits test.

**Fix (unverified):** a forced wake is a request the solid applies at its own next step, and the count includes that
step.

### W12 SHOULD-FIX. docs/known_gaps/: stale closing conditions and a false commit claim

- `fire-s-cutoff-rests-on-unvalidated-room-temperature-kinetics`: its closes_at reads "the owner's ruling on
  deferred_extent.md §9 ..., before deferred extent is built". O194 R4 already gave that ruling, so the gap is open
  with its closing condition met. Its gate field still cites "`FuelCatalogue` bounds the truncation over 1,500 s",
  which retires. Commit dd2ff9d says this gap is "now asking for T_valid's citations", and design §5 says the same.
  The gap text asks nothing of the kind (grep for `valid` finds only "not validated").
- `cutoff-heat-bound-is-per-kilogram-of-the-object`: its closes_at is "the roadmap's Extent row", a paper step. The
  bound's code runs until 6.1, so the gap would close while the defect still ships.
- `hess-admission-near-its-bounds-depends-on-the-machine`, which design §7 cites, still says the truncation bounds
  read LAPACK's SVD.

**Fix (unverified):** retarget each closes_at to the build step. Make the first gap's text ask for T_valid's
citation, as claimed.

### W13 SHOULD-FIX. deferred_extent.md::§1 and §6 "Chemistry v2": `t_valid_k > t_cut_k` has two meanings

§6 says "any value is legal". §1 makes T < T_valid inert and T ≥ T_cut stepped, so for T_cut ≤ T < T_valid both
apply. "No deferred regime" doesn't say which one wins.

**Failure scenario:** two implementations of the format disagree on whether a reaction runs in that band. On
`PMMA1`, T_valid could be the bottom of a gasification fit, hundreds of kelvin above T_cut, so the choice decides
whether the solid reacts there at all.

**Fix (unverified):** state the precedence, or refuse T_valid > T_cut at load.

### N1 NIT. deferred_extent.md::§3 "Heat": W is "fixed when φ last changed" but "at its current mass and T"

Awake in the deferred regime, T changes while φ doesn't. Stored or recomputed changes what is digested and saved.

### N2 NIT. docs/plans/deferred_extent_note.md::§2, §3.5: the ruled note keeps contradicted contract text

"The chemistry format does not change"; "the two known gaps it owns" (one stays). The status line defers to the
design, but O194 R1 cites "the note's §2".

### N3 NIT. deferred_extent.md::§5: changed symbols aren't all listed

`Reaction.rate_per_s` is a gate row (`scripts/gate_rows.py`), and its docstring is "exactly 0 below the cutoff ...
which the truncation bound reads". Its meaning changes; it isn't in "Retires". The design also says "cut reaction"
(§2, §6) and "carried reaction" (§6) for what seems to be one set.

### N4 NIT. deferred_extent.md::§6 "Work counters": a third list of counters

fire_model §8.3 (the owner) and fire_solid §6's counters row both list counters. Neither was edited, and the design
adds its own.

## What I checked

- Read `deferred_extent.md`, the note, O194 and the full branch diff (`git diff origin/main...dd2ff9d`), and checked
  the three commit messages' claims against the tree.
- Traced every chemistry reader with grep over `src`, `scripts` and `tests`.
- Read `inputs.build` and the header entries in `alley.log` and `intent_log_header.json` (chemistry v1, world limits
  v0). Read `test_replay`'s golden tests, `schemas.txt`, and commit 2f251dd as precedent for re-recording.
- Read `refusals.py`'s class contract and `test_refusals`.
- Read `fields.py`'s reserved fuel tables, fire_solid §1.1, §5.4, §5.5 and §6, fire_model §8.2 and §8.3,
  `data/world/limits.yaml`, `fuel_feeds.Feeds`, `chemistry.py`'s schema and `rate_per_s`, `fuel_catalogue`'s
  truncation code, the 6.1 and step 9 briefs, and the three known gaps.
- Computed, in `<scratchpad>/dx1/wire_integrity/calc.py`: the rounding loss (2.71×10⁻²⁰ per step; 2.71×10⁻¹¹ over
  10⁹ steps, 15.8 years; matches §2), the capacity (0.5 and 0.25; matches), D_m's range (W5) and the state budget
  (W10).
- Word counts: fire_solid went from 5,956 to 5,917 and fire_model from 5,417 to 5,416 by `wc -w`, matching the
  commit's claim.
