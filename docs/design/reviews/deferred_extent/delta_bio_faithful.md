# Delta round 1, Bio-faithful integration (B): the validity floor fold

**Read at:** `<worktree>` on `phase1/exact-catchup` at 51f0861; diff `af7c00a..51f0861`. Maxim: local ref
`origin/main` 3e4e9f8df (not fetched, `git grep` only, nothing run).

**Summary:** round 1: B1 fixed; B2 open (narrowed); B3, B4, B5 rejected (the design they were about is superseded).
New: 1 BLOCKER, 1 SHOULD-FIX, 0 NITs. The fold hands nothing to an NPC directly, and with no deferral the wake
pulses, the periodic clock and the foreknowledge risk are gone. But §2's bound and §1's "cited, not chosen" can't
both hold for the one cited kinetics. The bound admits a PMMA1 floor no higher than 309.7 K (36.5 °C). That isn't
where any author's data stop, and above it the room-temperature extrapolation that R4 was ruled to stop still runs,
at 6% a day at 40 °C.

## Status of round-1 findings

| Finding | Status | Reason, from the tree |
|---|---|---|
| B1 BLOCKER: inert and stepped overlap | fixed | `validity_floor.md` §1: one temperature per reaction, zero below it, stepped at or above it; §5 tests both sides |
| B2 SHOULD-FIX: the floor's step onset, named non-approximate | open (narrowed) | The step-onset part is resolved *if* §2's bound holds. At the largest floor it admits, k(T_valid)·Δt ≤ 2.7×10⁻⁷ of the component a step, far too small for onset salience to catch. The naming part still applies: §1 calls the floor "a cited fact about the material … cited, not chosen", which §2 contradicts (DB1). No known gap records what the floor does to what an NPC can perceive |
| B3 SHOULD-FIX: wake pulses and "below any sensor" | rejected | There is no deferral and no wake. Above the floor release is continuous and stepped each tick, so there are no pulses, no period and no lockstep. The note that made the claim is marked superseded |
| B4 NIT: deferral state not perceivable | rejected | There is no deferred state, no thresholds and no schedule (§4: "no new state"). T_valid is catalogue data and has no stimulus row |
| B5 NIT: observation never forces a wake | rejected | Nothing wakes, and nothing is applied when a node is read |

## New findings

### DB1 BLOCKER. validity_floor.md::§1, §2: §2's bound forbids every floor §1 says must be cited, so a shipped floor is chosen near ambient while the design calls it a fact

§1 says T_valid is "the lowest temperature its kinetics are claimed for … where the authors' data stop being
evidence, so it is cited, not chosen". It also says PMMA1's fit comes from "data hundreds of kelvin hotter". §2
refuses any recipe whose floor drops more than Σw^min(n,1)·k(T_valid)·1,500 s > 2.87×10⁻⁵. I solved the bound for
PMMA1 (A 5.81×10⁵ s⁻¹, E 71.3 kJ/mol, from the known gap; scratchpad `dx2/bio_faithful/f.py`):

| PMMA1's share w | largest admitted T_valid | k(T_valid)·Δt |
|---|---|---|
| 0.035 (the known gap's sample) | 309.67 K (36.5 °C) | 2.7×10⁻⁷ |
| 0.25 | 289.1 K, below T∞,max + δ = 298.15 K, so no floor is legal | — |
| 1.0 | 276.2 K, so no floor is legal | — |

If the floor sat at the bottom of a TGA range (473 to 523 K), §2 would drop 0.41 to 2.3 of the object's mass, and
it would be refused. So the bound admits only a floor within about 11 K of the ambient cap, and only for a minor
component. No author's data stop there. Any floor that ships is an engineering choice made to pass the bound, which
is exactly what §1 says it is not.

**Failure scenario:** the author of 6.1's chemistry v2 cites PMMA1. A floor read from the paper is refused
`cutoff_truncates`, so they write 309 K with `engineering` provenance, which the closed record accepts. The world
now holds that PMMA is stable below 36 °C and decomposes on the extrapolated fit above it:

| Temperature | Component lost per day | Per week |
|---|---|---|
| 40 °C | 6.2% | 36% |
| 50 °C | 13.9% | 65% |
| 60 °C | 28% | 90% |

A stored object near a radiator, in a sunlit car or in a room next to a fire is warm, not ambient. In every such
case it loses mass and takes up heat on a law nobody claims below about 470 K. That is the "97% a year" defect R4
was ruled to remove, moved up by 16 K. Two things follow:
- An NPC living in the world learns "plastics waste away in warm rooms", a regularity real PMMA doesn't have.
- The design files this as a cited material fact, so no known gap carries it.

The known gap `fire-s-cutoff-rests-on-unvalidated-room-temperature-kinetics` now closes "when each shipped reaction
cites its validity floor". For PMMA1 that can't happen without either a refusal or a floor that isn't a citation, so
its `closes_at` can't be reached honestly.

This is contract (the meaning of a format field, `t_valid_k`, and its provenance), not mechanism, so it folds now.

**Fix (unverified):** say which of the two rules governs. Either:
- (a) §1 says the floor is a chosen engineering bound held near ambient by §2, provenance `engineering`, and the
  known gap records the band from the floor to the data's bottom (the per-day numbers above) as a validation miss,
  ANALOG in sem_stimuli's terms; or
- (b) the floor is the cited data bottom, and §2's bound is reworded against FDS: grade only runs whose nodes stay
  below the floor for less than the time that keeps k·t under the bound, or record FDS's sub-floor progress as an
  accepted divergence. That is Physics' call; I didn't check it against §4.6.

Either way, cut "cited, not chosen" until it is true for one shipped reaction.

### DB2 SHOULD-FIX. validity_floor.md::§1 and known gap `fire-s-cutoff-…`: "stored fuel holds still" is claimed only for below the floor, and nothing triggers a check when a pyrolysis-driven channel reaches NPCs

Whichever reading DB1 settles on, there is a temperature band, from the floor up to where data exist, in which
stored fuel changes on an extrapolated law. The fold records no number for that band. The known gap's new text says
only that "below it the material is claimed stable". Today no NPC can sense it:
- sem_stimuli §2.2 lists gas per breath as a later row;
- Phase 1's gas goes to the outside reservoir (fire_model §2);
- surface temperature, which radiance and contact read, moves by about 10⁻³ K from a 3.5% component.

The first stimulus row that reads mass, char appearance or gas makes it learnable, and nothing flags that moment.
This is round-1 B2's trigger, still missing.

**Fix (unverified):** add the band's loss rates per day at 30, 40 and 50 °C to the known gap, with this trigger:
"the first stimulus row that reads a pyrolysis-driven field (gas per breath, mass, char) checks warm storage
against the receptor's resolution."

## What I checked

- The fold's diff whole: `validity_floor.md`, O194 R5, fire_solid §4.2/§5.1/§5.4/§6, both known gaps, the note and
  the roadmap. Also `chemistry.py` (`rate_per_s`, `lowest_cut_k`) and `fuel_catalogue.py` (the 2.87×10⁻⁵ bound,
  1,500 s, w^min(n,1)·k(T_cut)·t).
- Computed with the repo venv (`dx2/bio_faithful/f.py`): the largest admitted T_valid per share, the per-step jump
  there, the mass §2 would drop at 373 to 523 K, and the fitted loss per day and week at 40 to 60 °C. My round-1
  scratch scripts are gone, so B2's earlier table wasn't rerun; its 523 K jump (0.044 s⁻¹) matches the new run.
- Nothing is handed to NPCs: the fold adds no state, no stimulus row and no perceivable field. Clocks are untouched,
  since there is no sleep schedule and 6.1 runs awake.
- Maxim (3e4e9f8df, read only): onset salience is still only planned (`docs/plans/README.md:322`). The SMELL stub I
  didn't recheck (round 1, `src/maxim/agents/modality.py`). Nothing here needs a Maxim change. DB1 and DB2 are
  world-side and not pushbacks.
