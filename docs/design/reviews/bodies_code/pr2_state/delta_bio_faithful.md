# Bio-faithful integration delta review: step 5b PR (2), the fold

## What I read and ran

Read: `BRIEF.md`; my first-round report (`tree/docs/design/reviews/bodies_code/pr2_state/bio_faithful.md`); the
author's `fold.md`; O224 (R1 to R10); `fold.diff` for `sem_stimuli.md` §4.5, `tile_and_client.md` §2.3, §3.1, §3.2,
the new known gap `a-body-reaches-through-a-wall.md`, `applier.py`, `body/held.py`, `body/stage2.py`,
`body/motion.py`, `body/store.py`, `body/world.py`, `body/digest_rows.py`, the new tests in `tests/test_bodies.py`
and the re-recorded `tests/fixtures/replay/v2/alley.log`. In `tree/`: `acts.V1_ACTS`, `Applier.apply_record` and
`_region_act`, `stage2.leave`, every `Event(` site in `src/simcore/core`, tile §8 and §10, roadmap row OD-C11,
`bodies.md`'s ANALOG tags. Maxim not fetched or run (as briefed); nothing here needed it.

Ran, in my own copy (`<scratchpad>/review-pr2-delta/bio_faithful-copy`; `simcore.__file__` confirmed as the copy's
`src`; `PYTHONDONTWRITEBYTECODE=1`), `tests/test_bodies.py` plus `tests/test_bodies_guards.py` (100 passed, 1
xfailed unplanted) under five plants, each restored and `diff -q`-checked afterwards:

| Plant | Result |
|---|---|
| P1 `held.douse`: `pilot_ended` carries the pilot's own `(actor_id, seq)` again (the pre-fold code) | red: `test_a_douse_that_puts_out_a_pilot_ends_it_with_the_douse_as_its_cause` |
| P2 `held.douse`: `pilot_ended` carries `(owner, cause[1])`, the douse's seq under the pilot owner's actor id | **green** (100 passed) |
| P3 `Applier._body_act`: the `stage2.acting` call removed | red: `test_a_failed_agent_s_body_halts_and_its_acts_are_refused_until_it_readies` |
| P4 `stage2.lifecycle`: `agent_failed` only sets `failed=True` (no halt) | red: same test |
| P5 `stage2.lifecycle`: `agent_ready` doesn't clear `failed` | red: same test |

Probes (a throwaway test file in the copy, deleted after):

- Two actors: A (1) kindles at seq 2; B (2) fetches the extinguisher and douses A's pilot at seq 9. The tick's events
  are `(Event('pilot_ended', actor_id=1, cause=(2, 9)),)`: the exafferent case now names B's act.
- A `move_to` in progress, then `agent_failed(crashed)`: the actor row goes `motion 2 → 0`, `path_state 1 → 0`, the
  position holds, no event is emitted.
- `agent_failed(crashed)` for actor 1, then a logged `strike` record from actor 1 on `wall_south`: outcome
  `('strike', True, None, (1, 1))`, applied.

## Status of my first-round findings

| Finding | Status (mine) | Evidence |
|---|---|---|
| SF-1: a douse's event carries the kindle's id | **fixed** | `held.douse` takes `(actor, seq)` and stamps it on each `pilot_ended`; tile §3.1 states R5; plant P1 red; my two-actor probe gives `cause=(2, 9)`. Expiry (`motion.py:32`) and leave (`stage2.py:104`) keep the pilot's own id and `path_blocked` keeps the move's, as R5 rules. The test guards the seq but not the actor (new SF-B). |
| SF-2 (a): a failed agent's held motion goes on | **fixed** | `stage2.lifecycle` clears path and direction; `sem_stimuli.md` §4.5's row states it; plants P4, P5 red; probe above. |
| SF-2 (b): a failed agent's intents apply | **fixed for body acts only** | `stage2.acting` refuses the nine v1 body acts `agent_down`; plant P3 red. A logged `strike` (and by the same path `imagine`) from the failed actor is applied: new SF-A. |
| SF-2 (c): a joined, not-yet-ready body is "inert" in §4.5 but its acts apply | **open** | Not addressed and not in R2's text; §4.5's "inert" row is unchanged and nothing in the code distinguishes a not-yet-ready body. Low weight: only a host that forwards intents for an agent it hasn't readied can hit it, and a player body never sends `agent_ready`, so the fix is a ruling on what "inert" means, not a flag. I'd accept it deferred with a trigger at `phase1/agents` (which builds the host's ready gate), but no deferral is recorded. |
| SF-3: reach passes through walls | **deferred, trigger not real** | Known gap `a-body-reaches-through-a-wall` exists with a measurement (0.4 m of concrete). Its `closes_at` names "line of sight (tile §10, Phase 4/5; OD-C11)": OD-C11 is egocentric locomotion (`move {forward, turn}`), unrelated to reach, and tile §10's "line of sight" is a perception item with no row that says reach gains an occlusion check. New SF-C. |
| NIT 1: gaze turning with the body is an untagged divergence | deferred (weak trigger) | `bodies.md` §3.3 untouched and untagged; the trigger "§3.3's next edit" is recorded only in `fold.md`, which the next editor of `bodies.md` won't read. Acceptable for a NIT; a one-clause tag now would cost less than tracking it. |
| NIT 2: no NPC fire act until `phase1/agents` | deferred to the hand-off | Not checkable from the tree; the hand-off isn't written yet. |

Statuses that differ from the author's claim: SF-2 is claimed `fixed` whole; it is fixed for the halt and the body
acts, not for logged region acts (SF-A), and its not-yet-ready half is open. SF-3's deferral is real as a known gap
but its trigger points at the wrong item.

## New findings

BLOCKER 0, SHOULD-FIX 3, NIT 3.

### SHOULD-FIX A: a failed agent's `strike` and `imagine` still apply

`src/simcore/core/applier.py::Applier.apply_record` (`_region_act` never calls `stage2.acting`).

O224 R2: "that actor's acts are refused with a stage-2 code ... until a later `agent_ready`"; `sem_stimuli.md` §4.5
now reads "acts `agent_down` until `agent_ready`". Vocabulary v1 (tile §3.3's `intent.kinds`) includes `strike` and
`imagine`, logged with the actor's id, but `apply_record` routes only `acts.V1_ACTS` through `_body_act`, the one
place `acting` is called. Failure scenario (run, above): an NPC whose worker crashed has a `strike` in flight; the
host logs it after `agent_failed`, and the world applies it, destroying a wall on behalf of an agent the world has
declared down. A hung agent's queued `imagine` likewise places an object. In replay this is the record of a body
acting after its controller died, exactly the state R2 was ruled to forbid, and it lands in every digest.

Proposed fix (*unverified*): apply the `agent_down` check in `apply_record` for every `LogRecord` whose actor has a
body (before the split between body and region acts), so a bodiless admin or player-tool actor is unaffected; test
with a planted `strike` after `agent_failed`. If the owner means R2 to cover body acts only, say so in §4.5 ("its
body acts"), because the text as written covers these.

### SHOULD-FIX B: the douse-cause test can't tell the douser from the pilot's owner

`tests/test_bodies.py::test_a_douse_that_puts_out_a_pilot_ends_it_with_the_douse_as_its_cause`.

The test is single-actor: the owner and the douser are both actor 1, so it guards the `seq` half of the cause but
not the actor half. Plant P2 (`Event("pilot_ended", owner, (owner, cause[1]))`) stays green. That planted code is
the exafferent-as-reafferent bug my SF-1 named: B douses A's pilot and A receives an event that names A's own actor
as its cause, so A's adapter would map it to one of A's own invocations. The test guards the less important half of
R5.

Proposed fix (*verified*: the scenario below passed on the tree and gives `cause=(2, 9)`): add a two-actor test.
Join actor 2 (`key="runner_b"`); actor 1 walks to (1500, 900) and kindles `WALL_POINT` at seq 2; actor 2 walks to
(2600, 1300), crouches, drops its torch at (2700, 1500, 600), grabs the extinguisher at (3000, 1200, 470), stands,
walks to (1500, 900) and douses `WALL_POINT` at seq 9; assert `Event("pilot_ended", 1, (2, 9))` is in the tick's
events. Under P2 it would give `(1, 9)` and go red (not run under P2: I ran the scenario only unplanted).

### SHOULD-FIX C: the reach-through-walls gap's trigger names the wrong item, so nothing closes it

`docs/known_gaps/a-body-reaches-through-a-wall.md` (front matter `closes_at`, `gate`).

`closes_at: 'line of sight (tile_and_client.md §10, Phase 4/5; OD-C11)'`. OD-C11 (roadmap) is egocentric locomotion
and target-by-percept-id; it has nothing to do with whether an arm's line is clear. Tile §10's "line of sight" sits
in a list of Phase 4/5 perception items (receptors, pain, metabolism) and no row, checklist item or design section
says reach gains an occlusion test when it lands. Failure scenario: Phase 4 builds line of sight for vision, closes
nothing here because no one connects the two, and NPCs keep lighting, grabbing and dousing through partitions while
Maxim learns reach from those effects (my SF-3's harm). With `gate: none`, no test flips either. For a validation
gap the rules don't demand a red gate, but the deferral rule (O25) does demand a real trigger.

Proposed fix (*unverified*): point `closes_at` at a step that owns reach (the moving arm the human-archetype gap
already names, or 6.1b if the pilot's face-aimed flux brings a shoulder-to-face test), drop OD-C11, and add a
one-line pin test (the kindle through `wall_south` applies) so the closing step sees it flip. The gap's text could
also state the bound: reach crosses up to the reach radius of solid, not only "a thin partition".

### NIT A: a halted body keeps the dead intent as its `cause`

`src/simcore/core/body/stage2.py::lifecycle`. `agent_failed` sets `motion=IDLE` and clears the path but leaves
`Body.cause` holding the cancelled `move`/`move_to`'s id, and member 7 digests it. The row then says an intent
drives a body that its own controller's failure stopped. Nothing reads it in Phase 1 (the frame's actor row
doesn't carry `cause`), but step 7 freezes `cause` and an adapter that reads it would attribute the stop to the
move. Clearing it (`cause=None`) matches R5's spirit; the golden moves only if the golden's failed actor was moving
(actor 2 wasn't).

### NIT B: tile §3.1's cause sentence is garbled and drops the actor row

`docs/design/tile_and_client.md` §3.1. The fold rewrote "each bodies-part event and pilots row also carries it as
`cause`" to "each bodies-part pilots row carries it as `cause`; an event, the intent whose stage 2 produced it, else
its owner's". "Bodies-part pilots row" reads as one noun, the actor row's `cause` (`Body.cause`, whose comment cites
this section) is no longer stated, and "its owner's" doesn't say which of the owner's intents (the pilot's kindle,
the path's move). R5 is clearer than the owner section that holds it. Proposed: "Each pilots row and the actor row
carry the id of the intent driving them as `cause`; an event carries the intent whose stage 2 produced it, else the
intent that owns the ended pilot or path (O224 R5)."

### NIT C: no lesson for the cause reversal

The fold reverses what an event's `cause` names, from the effect's original intent to the intent that produced the
change, because Maxim's join rule (`thalamic_relay.md` §5.2: own pid plus `caused_by`) makes the first choice
mislabel exafferent events as reafferent. That is a design reversal about putting Maxim into a game, which
CLAUDE.md asks to record in `docs/lessons/` in the same commit; no lesson file is in the fold. If the author judges
it covered by an existing lesson, cite it in `fold.md`.

## Upstream

No pushback to Maxim is owed. R5 mirrors Maxim's existing two-slot attribution rather than asking for a change, R2's
halt is game-side lifecycle, and reach through solids is this world's defect. Nothing found needs a Phase 3 item.
