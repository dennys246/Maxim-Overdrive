# Round 1, Architecture lens: the third planning session's draft

**Tree:** staged snapshot `65502c6811b37c3f0844f3c8daa49abcef87c280` on `origin/main` `91120b1`. **Date:** 2026-12-12.
**Read:** `docs/code_review.md`, `docs/plans/next_steps/rules.md`, CLAUDE.md, the diff (roadmap, README, 14 briefs),
and the owner sections the briefs cite (`torch_pilot.md` §9–§10, `kinematics.md` §10, `boundaries.md` §6.3 and §10,
`sim_core.md` §9 and §14), plus the 5b design's open questions (read-only: `.worktrees/bodies-design`,
`reviews/bodies/README.md` and `bodies.md` §14). Statuses are `open` until a reviewer reads the fold.

## BLOCKER

**A-B1. `docs/plans/next_steps/6_1b_torch_pilot.md::Scope, Files you may touch`: the brief leaves out the retirement
its own design assigns to 6.1b, and its file list forbids it.** `torch_pilot.md` §9.4 and §10 say that at 6.1b "the
sphere deposit, its last producer, goes, and with it `HeatSource`, `sources`, `source_exposure` and `Deposit`: one
recorded digest break", that the four `ignite` gates and their Known gaps "close by that deletion", and that 6.1b
edits `sim_core.md` §1, §3, §6, §9 and `boundaries.md` §5's writer table, bumps `content/items/torch.yaml` (the
version after 5b's sphere-era file), and has Phase 2 list `core/solid.py` for the `TEMPORARY(phase2/6.2)` markers.
The brief's scope item 4 names only "5b's interim sphere-overlap `kindle` deposit"; its file list has no
`deposit.py`, `exposure.py`, `world.py`, `simulation.py`, `checkpoint.py` or `physics.py`, none of those design
sections, no `content/items/torch.yaml` (it offers a `data/world/torch.yaml` the design doesn't name), and only
"the Phase 1 bullets" of the roadmap.
**Failure scenario:** the 6.1b session follows `rules.md` ("touch only the files your brief lists"). It cannot
delete `Deposit` or the `sources` member, so the `ignite` gates can't close by deletion as §9.4 requires; to meet
the exit test (`! grep … test_the_fiercest_allowed_fire…`) it deletes or rehomes the tests while their subject
still exists, which is closing a red gate without its fix. Or it adds the `TEMPORARY(phase2/6.2)` markers and
`lint_markers` fails because Phase 2 doesn't list `solid.py` and the brief doesn't let it edit Phase 2. Either way
the step forces a band-aid or a stop, and the torch's item file lands at a path the design doesn't own.
**Proposed fix (unverified):** scope gains "retire `HeatSource`, `sources`, `source_exposure` and `Deposit`, one
named digest break (§9.4, TP6)", and the file list takes `torch_pilot.md` §10's non-† rows as written, by link
("the rows of `torch_pilot.md` §10 not marked †"), rather than a hand copy.

## SHOULD-FIX

**A-S1. `docs/roadmap.md::Phase 1 at v0.1.0` and `::The next steps after v0.1.0`, `README.md::The step order`: the
step order and triggers have three to four copies and two declared owners.** The roadmap's new prose says the order,
triggers and questions "are `docs/design/reviews/planning_3/README.md`'s", while line 99 still says "O79 owns the
order"; the Phase 1 table and the next-steps table each restate every trigger, and each brief states its own "Start
when". A review record is frozen once its rounds close.
**Failure scenario:** the owner rules question 3 (a). The sweep or the SEM half updates the roadmap rows it may
touch; the README, a closed review record no later step lists in its files, keeps (b)'s order; a later session
reading "the README's order" starts 5b's code before the SEM half. This is CLAUDE.md's "one owner per contract"
failure.
**Proposed fix (unverified):** the next-steps table is the one owner of order and triggers (as O79 already says);
the README keeps the reasoning and links there; the Phase 1 table's third column links the brief instead of
restating the trigger.

**A-S2. Thirteen briefs restate the CI job count ("six since O169") and fourteen restate the id rule (`next free
… at writing time`), where `rules.md` is the one owner of how a step runs (O113).** `rules.md` still says "all five
jobs" and per-brief reservations; README correction 5 and question 9 defer that amendment to a ruling.
**Failure scenario:** a seventh required job arrives (the golden image registry step 8 builds, say); `rules.md` is
amended and thirteen briefs still say six, so a session reads six jobs and calls a PR ready with one unread. And
until question 9 is ruled, every brief's first instruction on ids contradicts the file that governs it.
**Proposed fix (unverified):** briefs say "every CI job" and "Ids: as `rules.md` says"; the count and the id rule
change only in `rules.md`, with question 9's ruling.

**A-S3. `imagination_budget.md::Scope 2, Files you may touch`: the `Budget` contract's owner is left for the
session to find, and the tree states the opposite of what the step builds.** `boundaries.md` §10 (line 761) says
"`Budget` values are engine defaults (O23)"; §12 item 4 says per-actor values are game data through a gate;
§6.3 lists "the imagination budgets" as a header document of their own, apart from the action limits. The brief
allows "the `Budget` contract's owner section in place" and nothing else in `boundaries.md`.
**Failure scenario:** the session edits one section, and §10's "engine defaults" and §6.3's separate document stay
as written, now false under answer (a): two contradicting statements of one contract, the defect one-owner
forbids, and the next reader (step 7, the agent line) follows the stale one.
**Proposed fix:** name the owner in the brief (verified by `grep -n Budget docs/design/boundaries.md`: §10 line 761,
§12 item 4, §6.3 line 459) and list §6.3 and §10 in place, with the contradiction as a correction.

**A-S4. `imagination_budget.md::Scope 4, Files you may touch`: the step edits a running session's files.**
`spikes/specgen1c/parts.py` and its two tests (`test_specgen1c_parts.py` asserts `parts.MAX_PRIMITIVES ==
DEFAULT_BUDGET.max_primitives == 32`) belong to stage 1c, whose build is running (worktree `specgen1c-build`,
`phase6/specgen1c-step4`; #128). "Tell both sessions" doesn't change who owns the files, and the exit test
`! grep -rn DEFAULT_BUDGET spikes/` fails the moment stage 1c adds a reader.
**Failure scenario:** the budget branch and stage 1c's next step both edit `parts.py`; whichever merges second
conflicts, or stage 1c's run pins a constant the budget branch moved mid-run.
**Proposed fix (unverified):** keep `spikes/specgen1c/` out; record its import as an open item for stage 1c's next
build step (as the sweep's item 3 does for `spec_id`), and scope the exit grep to `spikes/specgen/`.

**A-S5. `sem_5a_half.md::Files you may touch`, `README.md::Question 3`: recommendation (b) runs the half beside an
open 5b design that question 1 may widen onto the same sections, and the brief's guard doesn't guard.** Under (b)
the half edits `boundaries.md` §6.3 and `sem_stimuli.md` §11.1 now; the 5b design's Q1 (widened) edits the same
two sections on `phase1/bodies-design`. The brief says "merge `main` before editing it", which helps only once the
design has merged.
**Failure scenario:** the owner rules (b) and widens Q1. Both sessions rewrite §6.3's SEM-slot and header bullets
in parallel against the same base; the second to merge gets a semantic conflict in a contract both depend on, with
no rule naming which one adapts the contract (not just the text).
**Proposed fix (unverified):** question 3 states this interaction and asks it with Q1; under (b)+widened, the half
edits neither section until the design merges (contract text last), or the design leaves those two sections to the
half.

**A-S6. `sem_5a_half.md::Scope 2–3, Review`: a header contract change is decided inside a build step with no
design-before-code order and no measure-and-cut.** Item 2 says "Decide … a v1 header with per-lane entries or §5's
lane keys carried elsewhere", an `intent_log` bump that 6.0b, K1 and step 7 then build on; item 3 sets a refusal
policy. The review is a code review. Eleven items plus a format bump and a golden re-record get no audit, while
steps 7, 8 and the agent line are told to measure and cut at about 1,500 lines.
**Failure scenario:** the session builds the header shape, the code review finds a contract BLOCKER in it, and the
stop rule sends it to the owner after the code exists, the cost CLAUDE.md's "a design that changes the architecture
is reviewed before code" exists to avoid.
**Proposed fix (unverified):** first commit is the contract edit (§5, §6.3) with the owner's rulings on items 2–3,
read by the review's lenses before code; and the same measure-and-cut paragraph steps 7 and 8 carry.

**A-S7. `6_0b_fuel_objects.md::Scope 4` and `content_store.md::Scope 1`: the `SpecId` tests fall between two
briefs.** 6.0b says "if the content store hasn't merged, the `SpecId` items wait for it"; those items include the
rod's axis under the quantum, a v0 id written `v1:`, and the absent-versus-default `role` (W2, T9). The store's
brief, if 6.0b merged first, takes only "test a v0 spec's migrated id".
**Failure scenario:** question 6 runs them side by side and 6.0b merges first: 6.0b defers W2 and T9 to the store,
the store's brief doesn't list them, and no step owns them.
**Proposed fix (unverified):** one brief owns W2, T9 and the rod axis whatever the order (the store, which owns
`SpecId`), and 6.0b keeps only the header's spec version.

**A-S8. `k1_shift.md`: no dependency on the 5b design's questions, though K1 edits the sections they move, and it
decides a protocol version alone.** `kinematics.md` §10 has K1 edit `sim_core.md` §9 and §14 and `boundaries.md`
§6.3 (all in Q1's widened list); scope item 4 decides "the frame's `pose_um` (carrier and version)" with
`client_rendering.md` §4.1 (also Q1's) while Q4 decides whether 5b bumps the protocol and step 7 owns "the one
protocol bump". The version-collision paragraph lists scene, actions and vocabulary, not protocol. README question
2 says Q1 and Q4 move only 6.0b, 7 and 8.
**Failure scenario:** K1 and step 7 both start after 5b's code; K1 bumps the protocol for `pose_um`, step 7's brief
(under Q4 "waited") calls its own the one bump, and two branches mint one protocol version.
**Proposed fix (unverified):** K1 gains the same "What depends on 5b's questions" section, and protocol joins its
collision list; README question 2 names K1 (and the store, which edits §9).

**A-S9. `k1_shift.md::Files you may touch`: the scene rewrite misses slice 2's scenes.** It lists "every scene under
`tests/fixtures/` and `spikes/slice/`"; slice 2 (running, `phase1/slice2`) works in `spikes/slice2/` (present in its
worktree), and its door waits on K1.
**Failure scenario:** K1 bumps the scene format and refuses the old version; slice 2's scenes, outside K1's files,
stop loading, and the session that needs K1's door is the one it breaks.
**Proposed fix (unverified):** name `spikes/slice2/` (or "every repository scene", as §6 says) and add slice 2 to the
sessions K1 tells before pushing.

**A-S10. `9_save_v0.md::Scope 1`: the brief restates the checkpoint's members, and the list is stale at its own
trigger.** It serializes "cells, sources, `source_exposure`, …". Step 9 starts after step 8, after 6.1b, which
retires `sources` and `source_exposure` (`torch_pilot.md` §9.4) and adds the pilots member.
**Failure scenario:** the session builds a save that carries members the tree no longer has, or stops on the
contradiction; either way the save's member list has two sources (`sim_core.md` §9 and this brief).
**Proposed fix (unverified):** "the checkpoint as `sim_core.md` §9 lists its members at your base", by link.

**A-S11. `README.md::Question 2`, `6_1b_torch_pilot.md`, `8_tile.md`: the 5b design's other open questions are
dropped.** `bodies.md` §14 Q5 (no working `douse` from 6.1b to Phase 2) recommends a Known gap "unless slice 2 or
step 8's exit script needs a working `douse`; then 6.2's water sink is pulled forward, a fire step's decision".
Neither the 6.1b nor the step 8 brief carries that decision, and question 2 says only Q1 and Q4 move briefs.
**Failure scenario:** 6.1b removes the sources, `douse` becomes fruitless, and step 8's playtest finds the player
can't put the slab out. Nobody decided, because no brief held the question.
**Proposed fix (unverified):** question 2 lists §14 Q5; 6.1b records the Known gap, and step 8's measure-and-cut asks
whether the exit needs `douse`.

## NIT

- **A-N1. `imagination_budget.md::Exit test`:** `grep -qE '^imagine:' data/world/actions.yaml` hard-codes question
  5's recommendation, so the brief fails its own exit test under answers (b) or (c). Make the check follow the
  ruling. Trigger: question 5's ruling.
- **A-N2. `6_0b_fuel_objects.md::Review`:** "the audit you run first" refers to an audit the brief never asks for;
  steps 7 and 8 have a "First: measure and cut" section. The ~1,500-line threshold in three briefs has no cited
  source. Trigger: the fold.
- **A-N3. `README.md::The step order`:** "step 4 (if question 3 keeps it before 5b)": both answers keep it before
  5b's code. It is on the critical path only under (a). Trigger: the fold.
- **A-N4. `README.md::Question 2`:** "the 5b design's question 1" can mean `reviews/bodies/README.md` Q1 (scope) or
  `bodies.md` §14 Q1 (O171's readings). The briefs say "(scope)", the README heading doesn't. Trigger: the fold.
- **A-N5. `k1_shift.md::Files`:** "every scene under `tests/fixtures/`" includes `tests/fixtures/formats/v0|v1/
  scene.yaml`, committed old-version goldens that must stay ("Old fixtures stay committed"). Trigger: K1's start.
- **A-N6. `docs/roadmap.md::5b row`:** this PR rewrites the row the running bodies-design brief lists as its own
  file ("`docs/roadmap.md` (the 5b row)"). Whichever merges second adapts, but neither brief says which row text
  wins. Trigger: whichever of the two merges second.
- **A-N7. `sem_5a_half.md::Scope 10` vs `7_protocol.md::Scope 1`:** BF3 is conditional in both. The SEM half always
  precedes step 7, yet live intents exist only once step 7's host runs, so the half can't test "live" intents.
  Give BF3 to step 7. Trigger: the fold.
- **A-N8. `k2_poses.md::Exit test`:** `grep -qn 'until K2' subcell_solids.md` asserts text that scope item 2 revises
  (§3.1, §11.4 "until K2"). Trigger: K2's start.

## Counts

1 BLOCKER, 11 SHOULD-FIX, 8 NIT. All `open`.
