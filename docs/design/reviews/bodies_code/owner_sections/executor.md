# Executor lens: step 5b owner sections (origin/main b9028a9 ... 05c434f)

Read-only. Tree checked at 05c434f against origin/main b9028a9.

## Claims that checked out

- **Word counts** (`wc -w` on `git show <rev>:<file>`): bodies 5383→5383, boundaries 10644→10640, tile_and_client
  5228→5224, sem_stimuli 5887→5887, torch_pilot 5010→5010. All as the commit says; nothing grew.
- **actions.yaml v1 is taken:** origin/main `data/world/actions.yaml` has `version: 1` with the `imagine:` section;
  `limits.py::ACTION_LIMITS` is `Format("action limits", 1, ...)`; 8fd3045 (O178 Q5) took it. So v2 for 5b is right.
- **Other versions:** scene is v1 on main (`scene.py::SCENE`), so scene v2 is next; intent log is v1
  (`intent_log.py::INTENT_LOG`), so v2 is next; the tick digest is `sha256/raw-1`, so raw-2 is next. Tile §7's
  "scene v1 → v2" edit is also correct.
- **Stale "actions.yaml v1":** none left in design docs. `roadmap.md` OD row "5b's code takes action limits v2" agrees.
- **kind_rank:** it is stated only in `boundaries.md` §6.2 and mirrored in `intents.py` for today's kinds. No
  other doc gives lifecycle ranks, so ranks 2 and 3 conflict with nothing.
- **Writer table:** this is §6.4, as the commit says. `docs/generated/fields.md` names the writer as "applier", not
  ignite. `sim_core.md` §9 member 6 (pilots, "live from 5b's kindle") agrees with the row's new `pilots`.
- **O201 against the sections:** R1's "§11.1 put the laws, the plant and the stand-in with tissue_temperature"
  quotes main correctly. R2's key matches §6.2. The record's owner_section (sem §11.1, boundaries §6.2) and also_in
  match both index rows.
- **Lint:** `scripts/lint_standards.py --base origin/main` → `PASS (0 finding(s))` (run here,
  PYTHONDONTWRITEBYTECODE=1). This covers the records index, contracts and paths.

## Findings

**S1 SHOULD-FIX: `torch_pilot.md`::§10 table (the row for the writer table) and
`docs/plans/next_steps/6_1b_torch_pilot.md`::step 3 are now stale against `boundaries.md`::§6.4.**
- Both still say that at 6.1b "`ignite`'s and `douse`'s writer rows" leave the table. That row is now "the applier:
  kindle, douse | `sources`, pilots".
- Pilots outlive 6.1b; only `sources` retires. That is the contract the edit changed, so this is a second copy the
  edit missed.
- Scenario: the 6.1b session follows its brief and deletes the kindle/douse row. The applier's pilot writes are then
  undeclared, or the session hunts for an `ignite` row that no longer exists.
- torch_pilot was opened for edits on this branch.
- Fix (unverified): "the applier's kindle/douse row drops `sources`". The pre-existing "§5's writer table" should
  read §6.4.

**S2 SHOULD-FIX: `sem_stimuli.md`::§11.1, the "with `tissue_temperature`" row drops laws that no row now names.**
- The old row said "the laws, in the checklist's order (B28 first)". The new row lists only the three-layer column,
  contact, occlusion and refresh.
- Checklist "The SEM stimulus laws" also holds these items, which are now in neither §11.1 row: Immersion and plume,
  Accuracy (error-controlled substeps), Damage (Ω ≥ 1 burns), Sinks' `gas.at` convective path, and the cost table.
- O201 R1 lists the same four items, so the record has the same gap.
- Scenario: the tissue_temperature step plans from §11.1's table, which reads as exhaustive, and leaves out burn
  damage.
- What limits the harm: the line "the checklist owns the items".
- Fix (unverified): keep "the other laws, in the checklist's order".

**S3 SHOULD-FIX: `checklists.md`::"The SEM stimulus laws". The commit's claim that it "notes the move" holds for one
item only.**
- Only "The core and thermoregulation" carries the O201 note.
- The **Sinks** item is not annotated. Its radiative sink against the fixed ambient, with the exact secant
  coefficient, is the convection and radiation R1 moves to 5b. So both steps own it.
- The core item still carries tests whose step is unclear: the stand-in's idle steady state, the `bodies` ledger
  closing over one world hour, and "a cross-tier test of the plant at three grids".
- Checklist "Step 5b"'s core-node item lists only the transient.
- Scenario: 5b ships the stand-in without the ledger and steady-state tests, because they sit under the later
  heading, or both steps build them.
- Fix (unverified): note on Sinks which part is 5b's. Move the stand-in's tests into Step 5b, or say they stay.

**S4 SHOULD-FIX: `boundaries.md`::§6.2, the `join`/`leave` bullet ("lifecycle lines alike, carrying `body_key`").**
- The clause is attached to "`join` and `leave` lines are network-lane records". The next sentence describes the host
  counter, which "advances on every stamp".
- §6.1's table classes `agent_ready` and `agent_failed` as **host records**, not network-lane records.
- "Alike" does not say which `actor_id` a lifecycle line carries: the NPC's joined id, or a fresh stamp.
- Scenario: an implementer stamps `agent_ready` through the door's counter. Each restart's `agent_ready` then burns
  an id, ids no longer rise with joins only, and a replay of an older log disagrees with the checklist's
  "ids rise with `apply_tick`" tests.
- Fix (unverified): "`agent_ready` and `agent_failed` (host records, §6.1) are keyed alike with the NPC's joined
  `actor_id`, stamp no id, and carry `body_key`."

**S5 SHOULD-FIX: O201::R3 "Said plainly" leaves out pilots.**
- R3's part (2) builds "`kindle`'s interim deposit".
- Digest member 6 `pilots` already exists in raw-1, empty ("none yet", `tick_digest.py` line 168). Filling it is a
  value change, not a shape move.
- R3 says only that body and item state is undigested between (2) and (3). It never says whether (2) fills member 6
  or leaves pilot state out of the digest and the checkpoint as well.
- Scenario: (2) leaves pilots empty. A kindle's remaining duration then decides later ticks while no digest sees it,
  and the record doesn't disclose that.
- Fix: state which of the two applies.

**S6 SHOULD-FIX: an empty form for the members R3 reserves in (3) and fills in (4) is not stated in any §13 owner
section.**
- The brief (5b_code.md, "Each format's shape moves once") says: "empty in the form its owner section gives; if the
  owner section gives no empty form, ask the owner."
- `sim_core.md` §9 member 8 ("each digested `body_points` field, in registry order") gives no form for a registry
  with no such field. It doesn't say whether the member is absent, has zero bytes, or a zero count.
- It is also unclear whether adding the tissue and need fields in (4) moves the registry digest and member 8's
  shape, which (3) was supposed to fix once.
- Scenario: (3) omits member 8, and (4) adds it. That is a second shape move of raw-2 and contradicts R3's "each
  moved once".
- Fix: state the empty form in §9, or put the question to the owner as the brief says.

**N1 NIT: `checklists.md`::"Step 5b", item "From the SEM 5a half".**
- The item says the lifecycle kinds are "keyed on `body_key`". The same wording is in `sem_5a_half.md` item 6, as
  "payload keys on".
- R2 orders them by `actor_id` and carries `body_key`, so "keyed" now reads two ways.
- Suggested wording: "carrying `body_key`".

**N2 NIT: deletions the commit message doesn't list.**
- tile §3.2 lost "Limits are the ceiling intersected with the item's capability (boundaries §6.1 rule 3)". It
  restates rule 3, and Checks' `over_item_max` covers it.
- boundaries §6.2 lost "(so a tick applies its joins, then its leaves, each in `actor_id` order)" and "leaving room".
  The key implies both.
- None of these is wrong, but the message describes the tile §3.2 and §6.2 edits as version and rank edits only.

**N3 NIT: two edited lines in `boundaries.md` §6.2 (lines 404 and 427) run past the file's ~120-column wrap.**

**N4 NIT: `docs/plans/next_steps/5b_bodies_design.md` line 53 still says "`actions.yaml` v1".**
- It is a historical brief. Leave it, or note it as superseded by O178 Q5.

## Summary

BLOCKER 0, SHOULD-FIX 6, NIT 4. Every factual claim in the commit message checked out: versions, word counts and the
lint. The gaps are copies the edits missed (S1, N1), a scope split that drops items or leaves them unclear (S2, S3),
and points R2 and R3 leave open (S4–S6).
