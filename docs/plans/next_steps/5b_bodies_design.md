# Step 5b's design: bodies and movement, on paper (`phase1/bodies-design`)

Step 5b brings bodies, movement and the first actor table (`docs/plans/checklists.md`, "Step 5b"). Its code waits
for step 6c and the SEM 5a half (5b's vocabulary v1 and `join` records extend 6c's log, and 5b implements the
`body_points` and `join` the half reserves), but its design runs now, beside step 6 (O115),
so 5b's code session starts from a reviewed contract. This is design only: no `src/`, `tests/` or `data/` change.
Follow [`rules.md`](rules.md).

**Your one job:** a composition note for step 5b, as `sim_core.md` was for 5a: what other modules and tests depend
on, reviewed before code, with every mechanism that only running can check moved to the checklist as a test.

## What already holds 5b's contract, and isn't yours to restate

`tile_and_client.md` §2 to §4 (frozen at v3: the body model, the actor table and pilots, movement in integers,
the intent door, the `Frame`), `sem_stimuli.md` v5's 5b half (§3.1, §4.5, §7.1, §7.3), and `boundaries.md` §6.2's
`invocation` rule. Link to them (CLAUDE.md, "One owner per contract"). Where an input below changes one of them,
the change is a contract edit in that section, in place, never a second statement.

## The inputs to place, each a contract line, a checklist test, or declined with a reason

1. **The body standard** (`docs/plans/body_standard_note.md`; O91 to O96): the part-level body spec as the base,
   with the skeleton as one view of it; a server-owned posture vocabulary, each posture with its own sites in
   body-local metres and a cross-tier test; gaze first among the drawn behaviours; appearance as body-instance world
   state that NPCs can perceive; scars only from damage lived through; skin tone drawn per NPC. The client's figure is
   step 8's, not yours.
2. **The owner's action-bar idea** (2026-12-03, not a ruling: `reviews/slice_week4/session4.md`): an inventory and an
   action bar, keys 1 to 0, whose items and actions are joined SEM bundles, and a sense key that opens a bar of nearby
   components, for the player and NPCs alike. The research note's recommendations (`reviews/slice_week4/
   action_bar_dive.md`) are not ruled either. Ask the owner whether it belongs in 5b, a later step or Phase 5, with
   your recommendation, before writing it in. A narrower version (owner, 2026-12-12; an idea, not a ruling): one
   held thing, discovered in range, touched and grabbed, whose two or three acts sit on fixed keys (M1, M2, a modified
   M1) for the player and are offered tools for NPCs; under the ruled model those acts are body acts the held thing
   allows (`fire_model.md` §5.4). Its Maxim half is OD-C19 (O170); left-click is `move_to` today
   (`client_rendering.md` §3). The research note's account of Maxim's pick-up is optimistic: Maxim's bug D86 finds it
   unreachable in production (OD-I14).
3. **Slice 1's four findings** (`docs/plans/vertical_slice_verdict.md`): a player `douse`; a voice that sees its
   affordances and its last action's result (lesson 46); hysteresis on the vendor's flee; more than one extinguisher
   charge. Say for each whether it is engine contract (5b), game data, or a slice 2 or agent-line concern.
4. **K1** (`kinematics.md` §7.1) lands after 5b, and needs bodies to collide with. State what K1 reads from 5b.
5. **Checklist "Step 5b"'s open questions**, including body radiation's closed forms and the core node.
6. **Needs are factored to be added** (owner, 2026-12-07; recorded with slice 3's decisions, #113). Survival needs
   are planned as a layer under the missions, and slice 3 tries energy, water and warmth, with air and nutrients cut
   for now. The body is factored so a need can be added later as a new need, never an edit to another: each need one
   store with its own data, bands, sources and log fields, registered by name, and the body law, the wire, the log
   and the SEM bindings iterate the registry and name no need. Thermal comfort is already one (`sem_stimuli.md`
   §3.1). Whether 5b builds any non-thermal store is yours to place; either way the note states the interface a need
   plugs into, checked against the two cut needs: nutrients (several stores, deficits over weeks) and air (a gas
   exchange with a lag). Its test is a checklist item: a test-only need, registered from data, reaches the wire, the
   log and replay.

## The document

`docs/design/bodies.md`, new, at most 6,000 words. Like `sim_core.md`: its status line, what 5b builds and doesn't,
the composition, the interfaces, formats and versions (vocabulary v1, `actions.yaml` v1, the pilots table's `i32`
and its protocol bump), the bars by kind (CLAUDE.md, "Every outcome bar"), and what it breaks in the replay golden
(`sim_core.md` §12). Laws stay swappable behind the contract (B32).

## Files you may touch

`docs/design/bodies.md` (new), `docs/design/tile_and_client.md` §2 to §4, `docs/design/sem_stimuli.md` §3.1, §4.5,
§7.1 and §7.3 (in place, only where an input changes them), `docs/plans/checklists.md` ("Step 5b"),
`docs/roadmap.md` (the 5b row), `docs/design/reviews/bodies/`, and the decision log your rulings go in.

## Review

A design review (`docs/code_review.md`, "Design reviews"): Executor, Architecture, Wire integrity, Physics and
resolution, Determinism and replay, Client and rendering, and Bio-faithful integration (always, for a design).
**Stop rule for paper rounds:** round 1, its fold, one delta round on the fold's diff. If the delta round finds new
BLOCKERs in text the fold added, stop: with the owner's acceptance, mechanism findings move to 5b's checklist, each
deferred by a reviewer with 5b's code step as its trigger, and contract BLOCKERs fold or go to the owner (CLAUDE.md,
"Review finds; it doesn't design").

## Reserved ids

O127 to O132, lesson numbers 56 and 57, B60 and B61 (O116).

## Exit test

```bash
set -e
D=docs/design/bodies.md
test -f $D && test "$(wc -w < $D)" -le 6000
ls docs/design/reviews/bodies/*bio* >/dev/null   # the Bio-faithful lens's report
git diff --quiet origin/main -- src tests data
.venv/bin/python scripts/lint_standards.py >/dev/null
```

Then `prepush: PASS <sha>` and all five CI jobs read.
