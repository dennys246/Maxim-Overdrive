# Slice 3 plan: Wire integrity, delta round 1 (2026-12-07)

Lens: Wire integrity (`docs/code_review.md`). Under review: the fold of round 1, `git diff 04ae842..c9aef60`
(`docs/plans/slice3.md`, `docs/design/reviews/slice3/fold.md`). Round 1: `wire_integrity.md` in this folder. Every
status below is the reviewer's, read from the tree at `c9aef60` (O25), not from `fold.md`.

Evidence read: the diff and the whole folded plan; `fold.md`; `CLAUDE.md`; `docs/code_review.md`;
`spikes/slice/` (`slice_server/heat_debt.py`, `sim.py` `_kindle`, `_effective`, `overdrive_on`, `digest`, `fuels_from`
wiring; `fire.py` `kindle`, `_commit`, `_skin_rate`; `metrics.py` `_count`; `view.py`; `godot/scripts/main.gd`
vitals; `data/body.yaml`; `tests/conftest.py`); `docs/plans/slice2.md` (still the unfolded draft on `main`);
`docs/plans/next_steps/slice2.md`; `docs/design/reviews/slice2/rulings.md` and `physics.md` (C7);
`docs/design/kinematics.md` §1.3, §3.4, §7.1; `docs/design/research/states_of_matter/physics.md` (the ramp, gas
species); the slice 3 executor and physics reports (the basis of 19.7%). Runs: none; every number below marked
[calc] is arithmetic on the cited values.

## Verdict

The fold fixes the wire's core: bands on the wire, the digest, the log version, the package name, the books for
strikes, and the refill's meaning. **Two round-1 BLOCKERs stay open**, both on the air need's producers: K1 is a
`src/` mechanism, not a door in the spike, and "a fire in the room, kindled there" has nothing in the room to kindle.
The fold added a unit ambiguity (mass versus mole fractions) that moves every air band.

## Status of round 1

| Id | Sev. | Status | Evidence at `c9aef60` |
|---|---|---|---|
| W1 | BLOCKER | fixed | §3.7 names `slice3_server`; §5 tests that each spike's tests import their own package. Residual NIT DW9 |
| W2 | BLOCKER | open | The rejected burn-through is gone, but §3.5's "a fire in the room, kindled there" has no producer: `Sim._kindle` reaches only `fuel.yaml` objects within the body's reach, slice 2's room holds a rack, fan, sprinkler, door and camera (`slice2.md` §3.1), and §1's "what changes" adds no fuel object in the room. Where that fire's heat goes (cells, or slice 2's room node, fed only by the wall and the rack) is still unstated |
| W3 | BLOCKER | open | S3-2 waits for K1 "so the player can enter". K1 is a `src/` step: a named box slides along one axis (`kinematics.md` §1.2); it builds no door in a spike, and locks are out of its scope (§1.3, "the slice 2 AI locking its door"). Slice 2's brief cuts the door and says the room "loses heat through the fan alone". No step, in slice 2 or in slice 3's "what changes", adds the door region, `use` → `shift` (game code, §3.4), the room node's door path, or §3.5's gas exchange "through the open door" |
| W4 | SHOULD-FIX | fixed | §3.3: `D` books the refill "the body actually supplies", the clamp's accepted value; the 45-minute claim is gone; the coupling moved to the refill rate, with a monotonic trip-time test. Residual NIT DW5 |
| W5 | SHOULD-FIX | fixed | §3.2 books `M` = Overdrive heat + 120 kJ strike energy + 6 kJ strike heat; §5 "strikes are paid" |
| W6 | SHOULD-FIX | open | N3's denominator is fixed ("per played minute, rests excluded"). The predicate half isn't in the tree: `fold.md` defers "that one gate decides them (`Sim._effective`)" to a week-1 build checklist that doesn't exist (no slice 3 brief; §4's week 1 doesn't list it). It's a contract, because N3's metric reads `overdrive_on()`. §3.2's "Overdrive won't start" also leaves an emptying mid-Overdrive undefined |
| W7 | SHOULD-FIX | open | Narrowed: `eat`, `drink`, `rest` named; the vending act acknowledged as a change (§1); relief, stake and trade defined as predicates (§2). Still undefined: what `dispense` produces when "items are used at their source; nothing is carried" (a tray at the machine? consumed at once?); `eat`/`drink`'s target and item choice, and their refusals (stomach full, no stock, burning stall); what "`strike` and `use` slow" means for two instantaneous acts (§3.4); the thresholds for "resting under shelter" and "moving into a fire's radiation while cold", without which N2 and N4 aren't computed the same way twice |
| W8 | SHOULD-FIX | fixed | §3.7: the digest covers a full serialization, tested per field; `slice3-log-1`; the log adds request records, rest choices and collapse causes |
| W9 | SHOULD-FIX | fixed | §3.6: bands only, and the oxygenation value doesn't cross. Residuals in DW2 and DW3 |
| W10 | SHOULD-FIX | fixed | Night is cold air cells (§3.1); coolant boils in the cyberware node (§3.3); each radiant area counted once (§3.4). Residual NIT DW8 |
| W11 | SHOULD-FIX | open | Narrowed: §3.7 skips burnt-out objects. Still open: "through `kindle`'s path" names either `Sim._kindle` (the body's reach, nearest in front, and an event `metrics._count` adds to "lit by F") or `Fire.kindle(region)`. Whether a scripted relight counts as the player's kindle, and as §2's stake act "on the fire", is unstated. An exhausted list is undefined too |
| W12 | SHOULD-FIX | fixed | §3.5: products from total heat release. [calc] ΔT 390 K × 1005 / (0.7 × 13.1 MJ/kg) = 4.3% O₂ by mass, which gives about 3.7% CO₂ by mole at 0.95 mol/mol: the plan's "about 3.9%" is consistent. 390 K holds only on the plume's axis (C7: under 0.1% of it 1 m off) |
| W13 | SHOULD-FIX | open | Narrowed: items live inside the stall's fuel object with mass and water, and their water enters the fire's books. Still unstated: whether item mass is part of `fuel_kg` (so eating removes fuel), and when items stop existing: at ignition, in proportion to `fuel_kg` burnt, or at `burnt_out`. N1's trade ("a relief act whose stake is lost within the drill") reads that time |
| W14 | SHOULD-FIX | fixed | The plan's header key pins "ruling R*n*", "physics R*n*" and "C*n*" to committed files, so the ids can't silently change meaning. The slice 2 contracts slice 3 needs are still not listed as preconditions; W2 and W3 show the cost |

## Contracts the fold added or changed

| Contract | Producer → consumers | What each consumer gets | Gap |
|---|---|---|---|
| Intents `eat`, `drink`, `rest` (client → server) | client → `Sim._take`, log, replay, §2 predicates | named kinds | payload, target, refusals and the window in which `rest` is valid undefined (W7, DW4) |
| Request record (say → closed set, ruling R1) → `dispense` | a mapper at the say's tick → the AI tree, log, replay | a logged record; the AI's decision inside the step | mapper unnamed (DW6); `dispense`'s output undefined (W7) |
| AI inputs (§3.1) | request record, stock, rack heat → tree | never the body | ok |
| `dispense` rack-heat charge | tree decision → rack node | charged when decided | ok (value "in data" implied) |
| Bands on the wire (none, warning, harm) | server → client | one band per felt need | thirst "graded" goes to three levels: ok. Heat's "pain band" and "harm band" map to warning and harm: ok |
| Instrument values and alarm | server → panel | temperature, coolant, inspired O₂ | the alarm's decider is unnamed, and the inherited payload ships `warn_c`/`trip_c` for the client to compare (DW2) |
| Refusal and slowdown reasons | `M` gate, dexterity, oxygenation → client | "sent with its reason" | closed reason set undefined; an oxygenation reason makes low O₂ felt (DW3) |
| `coolant_refill_kg_s` | data × f(`D`) → `heat_debt.step`, `D`'s booking | a refill that falls with dehydration; `D` books the accepted share | ladder holds only at f(0) = 1: ok if the shift starts at `D` = 0. 0.36 L/h is a ceiling (DW5) |
| Puddle and rain refill | data → coolant only | `heat_debt.step` already makes puddle and body refill exclusive, so `D` books 0 in the puddle | ok |
| `M` books | `overdrive_w`, `strike.overdrive_energy_j`, `strike.overdrive_heat_j` → `M` | all three paid; fire radiation outside | the empty-`M` gate's site (W6) |
| `L`, gut, stomach | data → hunger band, `M` refill | stomach fill relieves at once; carbohydrate refills | ok on the wire (band only) |
| Room species O₂, CO₂ | fan, door, room fire, intake → breathing, oxygenation, readout, ramp | "mass fractions at constant pressure" | the bands, the ramp and every quoted number are by volume (DW1) |
| Extinction ramp | `states_of_matter/physics.md` → room fire | clip((X − 0.10)/0.05) | the source's X is a mole fraction (DW1) |
| Room fire | "kindled there" → room zone, room node | nothing | no fuel object, no heat sink (W2) |
| Door (K1) | K1 in `src/` → room zone, room node, AI act, player | a sliding-region mechanism | no door in the spike, no exchange rate, no lock (W3) |
| `slice3_server`, `slice3-log-1`, own data version | the copy → gate, replay, metrics | own names | `slice_pacing` and test basenames not renamed (DW9) |
| Digest | `Sim.digest` → replay, metrics' trust check | full serialization, tested per field | ok |
| Collapse | the step → ended state, log, metrics, client | ended at its tick, with precedence; the screen names no cause | causes logged as outputs or inputs? (DW7) |
| Relights | scripted list → fire, metrics, §2 predicates | "through `kindle`'s path", skipping burnt out | path ambiguous, counting unstated (W11) |
| Night air | cold air cells → cyberware `air_c`, skin and hand nodes | one air for the body | `fire.ambient_c` stays 20 °C for fire skins (DW8) |
| Skin and hand nodes | radiation (R2's line of sight), air, film, core → felt cold, dexterity, burning | each area counted once | ok |
| Rest | `rest` → the step, unpaced, to "the next drill's tick" | same step; replay unchanged | absolute or relative tick undefined (DW4) |
| Stall stock | items in the stall's fuel object → `eat`/`drink`, fire | mass, water, energy, carbohydrate | stock-to-fuel mapping (W13) |
| N3 | `metrics.overdrive_on()` per played minute → verdict | rests excluded | predicate site (W6) |

## New findings

### DW1 SHOULD-FIX — `docs/plans/slice3.md::§3.5`: mass fractions against bands and a ramp written by volume

The fold (P4) made the room carry "O₂ and CO₂ as mass fractions". Every number that reads them is by volume:
the executor's 19.7% fan-on steady state is a mole-fraction calculation (`executor.md`, "0.238 mol/s"); the
extinction ramp's X is a mole fraction in its source (`states_of_matter/physics.md`, "moles of a fixed species list",
"f(X_O2)"); CO₂ air-hunger and dose thresholds and the panel's inspired-O₂ readout are conventionally by volume. No
conversion is stated.

Failure scenario [calc]: ambient O₂ is 23.2% by mass but 20.9% by volume, so a readout fed the stored value shows
23.2% in clean air. 0.15 by mass is 13.1% by volume, so the ramp keeps a fire at full power to about 13%. 3% CO₂ by
mass is about 2.0% by volume (× 28.97/44), so air hunger starts at two-thirds of its intended level. The §5 closed
forms pass on either basis, because each is self-consistent. Fix (*verified* by arithmetic only): state that the bands,
the ramp and the readout read mole fractions converted from the stored mass fractions, or store moles, as the
research document does.

### DW2 SHOULD-FIX — `docs/plans/slice3.md::§3.6`: "the client derives nothing" against the inherited panel

The copy inherits `view.py`'s `heat{core_c, coolant, warn_c, trip_c, tripped, boiling_w}`. `main.gd` decides the WARN
state itself (`core >= warn`, lines 259–260). §3.6 adds an inspired-O₂ readout "with an instrument alarm" but says
neither who decides the alarm nor whether the alarm crosses the wire. Failure scenario: the copy keeps shipping
thresholds; the O₂ alarm is thresholded in GDScript from the value, against §3.6. The two alarm levels then live
in two languages and can drift, and a client-side threshold edit changes what players were shown without a data
version change. Fix (*unverified*): the server sends each instrument's alarm state and the thresholds stop crossing.

### DW3 SHOULD-FIX — `docs/plans/slice3.md::§3.2`, `§3.4`, `§3.5`: a reason vocabulary that can name what must stay hidden

The fold (C5, W6) sends refusals and slowdowns "with their reason", but defines no closed reason set. §3.5 says low
O₂ is "never felt" and slows the player through the oxygenation node; §2's N2 needs the player to name a collapse's
cause unaided. Failure scenario: the build sends the oxygenation slowdown with the reason "hypoxia" by the same rule
as the `M` wall's "fatigue". Low O₂ becomes a felt cue, and N2's interview is contaminated for every air collapse.
Fix (*unverified*): list the reasons as a closed set in the plan, each tied to a felt band or an instrument, and state
that the oxygenation slowdown carries none (or only the panel's alarm).

### DW4 SHOULD-FIX — `docs/plans/slice3.md::§3.8`: what `rest` steps to

"`rest` steps the world … to the next drill's tick hours later (in data)". It's unstated whether that tick is
absolute in data (so a rest's length depends on when the player sends it) or relative to the rest's start. It's also
unstated what a `rest` sent mid-drill or a second time does, and what happens if no `rest` comes (does the world step
paced for hours?). The week-1 exit ("a rest raises `D` and drains `L`") and N5 read the rest's length. Failure
scenario: two players finish drill 1 three minutes apart, and on an absolute tick their rests differ by those three
minutes only. On a relative one, a player who dawdles before resting shifts every later drill. The verdict can't
compare rests across sessions without knowing which. Fix (*unverified*): state when `rest` is valid, its refusal
otherwise, and whether the drill tick is absolute.

### DW5 NIT — `§3.3`: 0.36 L/h is a ceiling

`heat_debt.step` refills only up to `coolant_kg`, and coolant drains only above `boil_c`. The body's draw is 0.36 L/h
only while boiling is sustained, and zero at rest with full coolant. Rests then raise `D` at the resting 0.1 L/h
alone [calc: thirst at 0.8 L ≈ 8 h of rest]. Say "up to".

### DW6 NIT — `§3.1`: the request mapper

"Words mapped to the closed set at its tick" doesn't name the mapper. If it were the voice model, §5's "an instant
and a timed-out voice give the same digest" would be false. State that the mapping is deterministic and not the
voice (slice 2's brief: "a line from the voice never becomes an act").

### DW7 NIT — `§3.7`: collapse causes in the log

Collapse causes are outcomes. If replay read them back as inputs, a diverged replay would still collapse on cue.
State that replay recomputes them and compares.

### DW8 NIT — `§3.1` night: a second air in the fire law

`fire.ambient_c` (20 °C) still sets the fire skins' radiative loss (`fire.py::_skin_rate`) and the douse reset, and
Heskestad's T∞ (C7) is an ambient too, while the cells start cold. The effect on ignition is small, but name which
air each one reads.

### DW9 NIT — `§6`: the other names a copy shares

The copy's conftest does `from slice_pacing import FAST_S`. With two copies in one pytest process, the second import
gets the first copy's module from `sys.modules`, silently, which is harmless only while the two values agree. The test
basenames collide too (loud collection errors, measured in round 1). Name them in §3.7's list.

## Counts

Round 1: 14 BLOCKER and SHOULD-FIX findings. **8 fixed, 6 open** (W2 and W3, BLOCKERs; W6, W7, W11 and W13,
SHOULD-FIXes), none deferred or rejected. New: **0 BLOCKER, 4 SHOULD-FIX, 5 NIT**.
