# Slice 3 plan: Wire integrity review (2026-12-07)

Lens: Wire integrity (`docs/code_review.md`). Document: `docs/plans/slice3.md` at `7ff3ecc` (`git diff
origin/main...HEAD`, one file). Evidence read: `CLAUDE.md`; `docs/code_review.md` (Wire integrity, Design reviews,
agents); `spikes/slice/` (`slice_server/heat_debt.py`, `sim.py`, `config.py`, `intents.py`, `alley.py`, `view.py`,
`wire.py`, `metrics.py`, `__init__.py`, `data/*.yaml`, `tests/conftest.py`, `tests/test_heat_debt.py`,
`godot/scripts/main.gd`'s vitals); `docs/plans/slice2.md` (still the unfolded 2026-11-25 draft on `main`);
`docs/plans/next_steps/slice2.md`; `docs/design/reviews/slice2/rulings.md`, `physics.md`, `wire_integrity.md`;
`pyproject.toml` (`testpaths`, per-file ignores); `scripts/prepush.sh` (ruff paths); `tests/test_determinism.py`
(`SPIKE_HOST`, `MUST_SCAN_SPIKES`, `scanned_files`); `tests/_testroots.py`; `docs/roadmap.md` (premise, economy of
needs); `docs/design/research/states_of_matter/gameplay.md` §2.

Run: one experiment in a scratch export of `7ff3ecc` (since deleted): `spikes/slice` copied to `spikes/slice2`, then
pytest over both test directories in one process (W1). The §9 Maxim citations were not checked (Bio-faithful's).

## Verdict

**Not ready to build.** The reuse contract (§6) is broken by construction: a copied spike silently runs the other
copy's code in the gate (measured). The air need's floor rests on a slice 2 ruling that was rejected and on a room
the player cannot enter. Slice 1's `coolant_refill_kg_s` changes meaning, and the plan's numbers are derived from a
different key.

**Counts: 3 BLOCKER, 11 SHOULD-FIX, 3 NIT.**

## The table

"Slice 2" below means its plan as the rulings shape it; none of it is built or folded on `main` (the brief's first
commit folds it). A contract marked *undefined* has no owner section today.

| Contract | Producers before → after | Consumers before → after | What each consumer gets, before → after |
|---|---|---|---|
| `heat.coolant_refill_kg_s` (`body.yaml`) | data, gamey 0.1 g/s from nowhere → data, now body water | `heat_debt.step`; ladder tests (`test_heat_debt.py`) → same, plus `D` | a free passive refill → a body-water draw at a gamey rate S3-4 forbids; the ladder still tunes it as coolant (W4) |
| `heat.puddle_refill_kg_s`, `alley.in_puddle` | data; `PUDDLE_XY` "rain under the awning gap" → same, plus "rain" (§3.1) and a skin film | `heat_debt.step`, `metrics` puddle counts → plus the skin node | refill → refill plus skin wetting; "rain" restated as new (W17) |
| `heat.evap_max_kg_s` | constant → a function of `D` past 2% | `_evaporated_kg_s`, `boiling_w` (client steam), ladder tests | constant cap → falling cap; plan's 45-min figure uses it as the body-water rate (W4) |
| `heat.overdrive_w` | data → data, also `E`'s draw | `heat_debt.step` → plus `E` | heat → heat plus energy; strikes' `overdrive_heat_j`/`overdrive_energy_j` drawn from nothing (W5) |
| `Sim._effective` / `overdrive_on` | tripped gate → tripped plus `E` empty (*unstated*) | heat step, `_strike`, speed, `metrics.overdrive_s_per_min` | one predicate → undefined whether all four see the `E` gate (W6) |
| N3's Overdrive s/min | `metrics.session_metrics` → same | the verdict's bar vs slice 2 | per minute of a free-play session → per minute of a shift with quiet minutes (W6) |
| Intent vocabulary (`move`, `kindle`, `strike`, `say`; slice 2 `use`) | `intents.py` → + eat, drink, dispense request (*undefined*) | `Sim._take`, metrics, replay | closed four (five) → relief acts with no intent kind; "slow" `strike`/`use` with no duration concept (W7) |
| The AI's closed act set (R1, S2-5) | slice 2's tree: fan, sprinkler, (door), talk → + vending dispense | AI tree, value table, request mapping, exposure | slice 2's set → a changed set, against S3-2's "unchanged" (W7) |
| Room zone (physics R1) | slice 2: intake plume + rack + fan; "no fire burns in the sealed room" → + O₂/CO₂, a fire inside | room node, rack, body | heat only, no inside fire → gas fractions and an inside fire input slice 2 excludes (W2) |
| Wall burn-through (physics R3) | **rejected** (rulings R3: "the wall is a barrier … burn-through waits") → cited as a source | §3.6's room fire | nothing → a dependency on a contract that does not exist (W2) |
| Player access to the room | slice 2: door cut (K1), wall a barrier, glass opaque → unchanged | body's breathing, N1's "leave the rack's room" | no path in → the air need can never act on the player (W3) |
| Intake products | none → from the plume's ΔT via Huggett (*undefined power*) | room O₂/CO₂ | — → products from the convective share only (W12) |
| Stall fuel object (physics R4) and stock | slice 1: a point (`npc.yaml` `stall_x/y`); slice 2: a fuel object → + food/drink items in its fuel | fire, vendor, body | — → stock-to-fuel coupling *undefined* (W13) |
| Fuel `burnt_out`, `kindle` | permanent; player-only ignition → "relighting" by script per drill | `fire.py`, metrics' fires lit | a burnt object never relights → scripted relights of possibly burnt objects (W11) |
| Ambient air (`fire.ambient_c`, cells at 20 °C, `air_mean_c`) | one ambient → "cold night air" (*which?*) | fire skins, cyberware `air_c`, vendor, new skin node | one air → possibly two airs; slice 2 comparison moves (W10) |
| `Sim.digest`, log (`slice-log-2`) | body, command, heat, vendor, fires, sources → + stores (*unstated*) | `replay`, `metrics` trust check, §3.9 "MATCHES" | complete → silent on every new store (W8) |
| View payload `heat{…}` → `main.gd` | core, coolant, boiling, Overdrive → + panel and felt cues (*unstated*) | Godot client | numbers → whether raw `D`, `E`, oxygenation cross the wire is undefined (W9) |
| Data version = `WIRE_VERSION` (`config._top`) | `slice-0` for data and wire → new keys need a bump | config loader, server hello, client | one string for two formats (W15) |
| Gate wiring (`testpaths`, ruff paths, `SPIKE_HOST`, `ALLOWED_SPAWNS`, `_no_real_pacing`) | slice 1 only → + `spikes/slice2`, `spikes/slice3` copies | pytest (one process), scans | slice 1's tests on slice 1's code → on whichever copy's `conftest` ran last (W1) |
| Records cited | `slice2.md` §9.3 → now `roadmap.md` (O117, R9) | S3-6 | a section that moves out at slice 2's fold (W16) |

## Findings

### W1 BLOCKER — `docs/plans/slice3.md::§6`, `spikes/slice/tests/conftest.py`: a copied spike silently runs the other copy's code

§6 wires the copy "by name as slice 2's brief lists". That list (testpaths, ruff paths, `SPIKE_HOST`,
`ALLOWED_SPAWNS`, `_no_real_pacing`) misses that every copy keeps the package name `slice_server`, the helper
`slice_pacing`, and the test basenames (`test_body.py` …), and each `conftest.py` does `sys.path.insert(0, <its
spike>)`. The gate runs every testpath in one pytest process.

*Measured* (scratch export of `7ff3ecc`, `spikes/slice` copied to `spikes/slice2`):
- as copied: `pytest spikes/slice/tests spikes/slice2/tests --collect-only` gives **13 collection errors** (duplicate
  basenames, rootless test dirs);
- with the copy's tests renamed `test_s2_*.py`, collection passes, and a probe in **`spikes/slice/tests`** asserting
  `"/slice/" in slice_server.__file__` **fails**: it imported `spikes/slice2/slice_server/__init__.py`.

Failure scenario: slice 3's copy lands; the developer renames test files to clear the errors; the gate goes green
while slice 1's (and slice 2's) tests, ladder and committed replay golden run against slice 3's server. S3-2's
promise that "slice 2's verdict still replays" is then unguarded, and a slice-3 change to `heat_debt` that breaks
slice 1 shows nowhere. This hits slice 2's copy first; slice 3 inherits it.

Fix (*unverified*): each copy gets its own package and helper names (`slice3_server`, `slice3_pacing`) and prefixed
test basenames, and a test asserts each spike's tests import their own spike's package. Raise it on slice 2's brief
now, since that copy hits it first.

### W2 BLOCKER — `§3.6`, first item: the room's fire comes from a rejected ruling and an input slice 2's zone excludes

§3.6 cites "the wall burned through, slice 2 R3". The owner's ruling R3 (`reviews/slice2/rulings.md`) accepted
physics R1, R2, R4, R5 and said "**The wall is a barrier, not fuel. Burn-through and smoke wait.**" Physics R3
(burn-through) was not taken. The physics report also scoped R1's zone: "Oxygen: no fire burns in the sealed room."
The only other source, "one the player kindles", needs a fuel object in the room (`kindle` reaches only
`fuel.yaml` `objects`) and a player in the room (W3).

Failure scenario: week 1 builds O₂/CO₂ on R1's zone; no fire can burn in the room; "room O₂ and CO₂ … under a
constant fire" (§5) passes only in a unit test that injects a fire no play path creates. The §7 floor ("air in the
room") ships as dead code, and N1's "leaving the rack's room to breathe" can't occur.

Fix (*unverified*): name the room fire's producer as a contract slice 2 actually defines, or take it as a new slice 3
addition (with its own review, since it adds an input kind to R1's zone and an inside-fire heat term R1's node never
had), or cut air to the intake path.

### W3 BLOCKER — `§3.6` "Breathing", `§2` N1, `§7` floor: the player cannot be in the room

Slice 2 as ruled: door cut until K1 (brief, "First"), the wall a barrier (R3), the window glass opaque and solid
(R5). Nothing gives the body a path into the data center. "The body reads the air of the zone it is in, or the open
alley's" then always reads the alley. Failure scenario: a shift is played; the air need never moves off baseline
for the player; N1's air example and N2's "leave the room" relief can't be logged; the floor's "air in the room"
serves only the rack. Slice 3 says it keeps slice 2's scene "unchanged" (S3-2), so it can't add a door either
without K1.

Fix (*unverified*): state how the player enters (a K1 dependency and its date, or a passage authored as open cells
in slice 2's scene), or move air's player-facing half to an outdoor source.

### W4 SHOULD-FIX — `§3.2` item 3, `§3.4`: `coolant_refill_kg_s` changes meaning; the numbers come from another key

Before: a gamey passive refill (0.1 g/s, from nowhere), tuned to the ladder ("2.8 minutes in still air"). After:
body water. Three silent consequences:
1. **Rate.** Body water leaves only through refill, so `D` rises at most at `coolant_refill_kg_s` = 0.1 g/s, not at
   `evap_max_kg_s` = 0.6 g/s as §3.4 computes. [calc] 2% of 80 kg = 1.6 L takes ≥ 16,000 s (4.4 h), not 45 min;
   thirst (0.8 L) ≥ 2.2 h; a 20-minute shift draws ≤ 0.12 L. Week 1's exit ("trips sooner when dehydrated") needs a
   scale the plan doesn't foresee.
2. **S3-4.** "Every rate runs in real time": 0.1 g/s is a tuned value, and a faithful sweat rate (about 0.3–0.6 g/s
   [memory]) would retune the ladder. The copied `test_heat_debt.py` keeps tuning the key as coolant; retuning it for
   water breaks `test_overdrive_in_still_air…` (120–240 s), or the test pins it and S3-4 is false.
3. **Clamp.** `heat_debt.step` adds `refill*dt` then clamps at `coolant_kg`, discarding overflow. A `D` that books
   the nominal refill rises 0.36 L/h at rest with full coolant; §5's "body water drawn equals coolant refilled" holds
   only if `D` books the accepted refill. Unstated.

### W5 SHOULD-FIX — `§3.2` item 1, `§3.3`, `§5` energy books: strikes are free energy

`E` is drawn "at `overdrive_w`". An Overdrive strike (`Sim._strike`) adds `overdrive_heat_j` (6 kJ) to the node by
`add_heat` and puts `overdrive_energy_j` (120 kJ, 100 s of `overdrive_w`) into the world. Failure scenario: §5's
"drawn from `E` equals heat into the cyberware node" goes red on any strike, or is written over `step` alone and
passes while strikes cost no energy. State which.

### W6 SHOULD-FIX — `§3.3` "At empty", `§2` N3: the Overdrive predicate and the N3 metric

`Sim._effective` is the one predicate behind the heat step, `_strike`'s energy, speed and `metrics`'
`overdrive_on()`. The plan doesn't say `E` empty goes through it. Failure scenario: the gate is added in the heat
step only; held Shift at `E` = 0 counts as Overdrive in N3 and strikes at 120 kJ. Also N3 compares s/min across
units: slice 2's sessions vs shifts padded with quiet minutes (§3.8), structurally lower. Name the denominator.

### W7 SHOULD-FIX — `§3.1`, `§3.3`–`§3.5`, `§2` N2/N4: acts with no vocabulary

- Eat, drink, take from the stall, ask the vending machine: no intent kind, no `use` target list (slice 2's `use`
  is itself undefined), no say-to-request mapping (R1).
- The vending dispense is a new AI act: R1's closed set and the value table change, against S3-2's "unchanged" and
  the one-variable comparison. Where does a dispensed item appear, if the machine is on the room's rack (W3)?
- "`strike` and `use` slow" when cold: both are instantaneous in slice 1; "slow" needs a duration contract.
- N2/N4 count relief acts "with its band", but leaving the room or the rain is a `move`: the classifier is undefined,
  so N2 and N4 can't be computed the same way twice.

### W8 SHOULD-FIX — `§3.9`, `§5`: digest and log scope

`Sim.digest` covers body, command, heat, vendor, fires, sources, and is "complete only because" of that list. Slice
3 adds `E`, `G`, `D`, skin, oxygenation, room O₂/CO₂, stock counts, drill index and timers, collapse. Failure
scenario: a store diverges on replay; "replay MATCHES" still prints, because the digest never read it (slice 2's
review S2 found the same). Name the digest's additions and the log version bump.

### W9 SHOULD-FIX — `§3.7`: what crosses the wire

`view.py` sends `heat{core_c, coolant, boiling_w, …}` and `main.gd` draws it. §3.7 promises felt cues "at their
bands only" and low O₂ "never as a felt cue". If the snapshot carries raw `D`, `E` or oxygenation, the promise is
client discipline. State the payload: panel numbers, band flags decided server-side, and that the oxygenation value
does not cross.

### W10 SHOULD-FIX — `§3.1` night, `§3.2` item 2, `§3.5`: which air, which skin

- "Cold night air" as cells changes `fire.ambient_c`-based ignition, the cyberware's `air_c` and the ladder: slice 2's
  scene is no longer unchanged. As a number for the skin only, there are two airs.
- §3.2 says coolant "boils at the skin"; in code it boils off the cyberware node. §3.5 adds a skin node cooled by
  evaporation. Which node does boiling coolant cool? Moving it changes the ladder (open question 5 asks only half).
- Radiation reaches the cyberware through `radiant_area_m2` (0.3 m²); the skin node needs an area too, without
  double-counting the same flux.

### W11 SHOULD-FIX — `§3.8`: relighting a burnt fire

`fire.py` makes `burnt_out` permanent, and `kindle` skips burnt objects. "Relighting slice 2's fire at a scripted
object" with "the world's damage carried over" relights an object that drill 1 may have burnt out. A scripted
ignition is also a new producer of fires; metrics' "fires lit" must say whether it counts.

### W12 SHOULD-FIX — `§3.6`, intake: which power makes products

Slice 1 gives the cells `power_w × (1 − radiant_fraction)`; C7's plume uses the convective `Q_c`. Products scale
with the total heat release. [calc] Products from the plume's ΔT via Huggett reproduce the 0.7% CO₂ at 100 K only on
the convective share; on the total they are 1/0.7 ≈ 1.4× that (about 1.0%). Name the power each consumer reads.

### W13 SHOULD-FIX — `§3.1` stall stock

The stall is a point in slice 1 and a fuel object only once slice 2's R4 builds it. "A fire that burns the stall
burns the stock" has no mapping from `fuel_kg` or `burnt_out` to item counts, and the items' combustion energy must
come out of the fuel budget or be added to it.

### W14 SHOULD-FIX — throughout: contracts cited by review-finding ids, not owners

"slice 2 R1/R2/R3/R4", "C7", "S2-5" point at review reports and rulings, not at slice 2's folded plan sections, which
don't exist yet. When slice 2 folds (and while it builds), these ids silently lose their meaning (W2 already has). Cite
`slice2.md` sections once folded, and list the slice 2 contracts slice 3 needs as preconditions of S3-2.

### W15 NIT — `config._top`, `_positive`: version and positivity

Data files must carry `version: slice-0`, the same string as the wire's hello. New keys force a bump that renames
the wire too. `_positive` refuses zero, so a drink's zero metabolizable energy or a dry night is refused.

### W16 NIT — S3-6: cites `slice2.md` §9.3

The economy of needs is owned by `docs/roadmap.md` (O117, R9); slice 2's fold shrinks §9 to pointers.

### W17 NIT — `§3.1`: "rain at the puddle's awning gap" is already slice 1's puddle

`alley.py` and `heat_debt.py` define the puddle as rain under the awning gap. Restating it as new invites a second
definition.
