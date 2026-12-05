# Round 1, Architecture

Reviewer: Architecture lens. I read the worktree `phase1/planning-step6` against `origin/main` `ff80d15` and did not change any file. I checked claims against the tree with `git diff`, `git grep`, `git merge-base` and `git log --merges --first-parent origin/main`. `scripts/check_plan.py` printed PASS (0 findings). `scripts/lint_standards.py` printed PASS (0 findings).

## BLOCKER

**A1. `docs/plans/next_steps/6b_imagine_intent.md` "Exit test": 6b can't pass its exit test unless 6a merges first, yet the brief says it runs beside 6a.**
- The test's first line is `! grep -rn 'TEMPORARY(phase1/sim-clock)' src/`.
- That grep covers all of `src/`, so it also matches `src/simcore/core/simulation.py:98`. That marker is 6a's to remove (6a scope 3), not 6b's.
- O113, the roadmap's 5a row and both briefs say 6b "may run beside 6a".
- Failure scenario: 6b finishes before 6a merges, as the plan allows. Its exit test stays red on a marker it may not touch, because `simulation.py`'s marker is 6a's. The session then either stops, or edits outside its scope to make the test pass.
- Fix (unverified): narrow the grep to `src/simcore/core/imagination.py`.

**A2. `6c_intent_log.md` scope 7: the refusal classes become a contract with two owners.**
- The brief puts the stage, reply and logging classes of the 13 codes produced today "beside the codes in `refusals.py`, with §3.4 linking there".
- `tile_and_client.md` §3.4 already owns the class table (Stage, Reply, Logged) for the other codes, and `docs/design/contracts.md` registers `refusal.codes` to §3.4.
- The result is one contract (each code's class) stated in two places, one of them code. CLAUDE.md says a contract "is stated in exactly one section of one design document". When a contract is in two places, it moves to one owner in the same branch.
- `lint_contracts.py` scans only designs, plans, the roadmap and `architecture.md`, so the split would pass the lint unseen.
- Precedent: a code-primary owner with a generated artifact already exists (`fields.py` and `docs/generated/fields.md`). That precedent moves a whole table, not part of one.
- No decision record covers this choice. The audit (§3, "Tile §3.4 would need 13 new refusal rows") names the problem, and the brief settles it without a ruling.
- Failure scenario: 6c builds the classes for the 13 codes in `refusals.py`. Step 7 or 6.1 later adds or changes a §3.4 row. Two tables now say how codes are classed, and a reviewer reading §3.4 sees only part of the vocabulary.
- Fix (unverified): ask the owner to rule. Either move the whole class table to one owner (for example, code-primary with a generated artifact, as `fields.py` does), or cut §3.4 elsewhere to make room. Record the ruling as a decision.

## SHOULD-FIX

**A3. Splitting PR 4b into 6a, 6b and 6c leaves three PR 4b items with no owner.**
- (a) Checklist §6 (`checklists.md:162-165`): "a planted field appears in storage, the snapshot and the digest".
  - `fields.py:7-9` defers "the snapshot, digest and save columns' readers (PR 4b)".
  - The snapshot reader is `src/simcore/protocol/encoding.py::snapshot`, and it doesn't read the registry today.
  - No brief names this item: 6a item 4 lists §2, §3, §7, §9, line 236 and one PR 4a deferral. No brief's file list includes `src/simcore/protocol/`.
- (b) The SEM fold rows that 5a settles (`checklists.md:113-115`): "5a's reviewers set each status". The audit marks them "Unclear", and no brief or roadmap row assigns them.
- (c) Checklist §13 says "three" `TEMPORARY(phase1/sim-clock)` markers, but the audit found two. Neither brief corrects the line. This one is minor.
- 6c item 8 ("the checklist's remaining PR 4b items, as state") records state; it doesn't assign the build.
- Failure scenario: 6c closes and the 5a row is marked done, while the registry's snapshot reader is still unbuilt and the SEM fold rows have no status.

**A4. Order and double ownership: 5b's code depends on the SEM 5a half, but nothing orders the two.**
- The roadmap gives 5b's code the trigger "6c merged", and the SEM 5a half "6c merged, before `phase1/agents`". Nothing puts the SEM half before 5b.
- The checklist's SEM 5a half (`checklists.md:210-217`) reserves the `body_points` container and the `join`, `leave`, `agent_ready` and `agent_failed` records. Step 5b's checklist (`:286`, `:305-306`) has `store.py` implement `body_points`, and `join` carry `body_key`.
- The roadmap 5b row says "vocabulary v1 and `join` records extend 6c's log", which gives `join` to 5b, while the checklist gives its reservation to the SEM half. That makes `join` owned twice, or unordered.
- O113 and the roadmap name only "lane chains, per-NPC lanes and toy-row digest plants" as the SEM half's step. They leave out the records, the per-tick law slot, `body_points`, `radiant_emitters` and the `_core_modules` / `as_packages` equality test.
- Failure scenario: 5b starts right after 6c and finds no `body_points` container and no `join` kind reserved. It then builds the SEM half's reservations itself, outside its brief, or stalls.

**A5. `6c_intent_log.md` scope 2 takes on a 5b checklist item, which leaves it owned twice.**
- The brief says: "A non-null `invocation` is refused with a typed code, tested with a uuid string, an executor-style `invocation_id` and another value."
- That is checklist "Step 5b" `:290-293`, word for word.
- 6c may edit only the checklist's "Step 5a" section, so 5b's copy stays.
- Failure scenario: 5b's session builds and tests the same refusal again, or the two copies drift apart.

**A6. O114 changes an order that `sim_core.md` §12 and the checklist still state the old way, and the fix waits for 6c.**
- `sim_core.md:282-283` says "6.0a regenerates it".
- `checklists.md:191` says "regenerated in 6.0a". `:208-209` says "before the first golden is regenerated".
- CLAUDE.md: "When a change touches a contract stated in two places, move it to one owner in the same branch." This branch makes the ruling and leaves both copies contradicting it until 6c, which runs after 6.0a.
- Failure scenario: the 6.0a session or its reviewers read §12 and the checklist, and expect to regenerate a golden that doesn't exist yet. Or a reviewer flags 6.0a for skipping "its" regeneration.
- Fix (unverified): correct §12's sentence and the two checklist lines in place, in this PR.

**A7. Every brief that reserves ids leaves the record directories out of its file list, while `rules.md` tells sessions to write records and to touch only the files their brief lists.**
- 6a, 6b, 6c, 6.0a and slice 2 reserve O-, lesson and B-ids under O116, but none lists `docs/design/decisions/`, `docs/lessons/`, `docs/standards_backlog/` or the generated indexes.
- `rules.md` "Records" says to regenerate the indexes with `scripts/records.py index`. `rules.md` "Scope" says "touch only the files your brief lists".
- 6c must record the owner's header ruling "as one of your ids".
- 6a's Known gap edit (scope 2) also needs `docs/known_gaps.md` regenerated, and that file isn't listed either.
- Only 5b's brief lists "the decision log your rulings go in".
- Failure scenario: a careful session either breaks its scope or skips the record its brief requires.

**A8. `6b_imagine_intent.md` scope 4 misdescribes the spike callers, and the file list is short.**
- Two of the four `spikes/specgen/` callers don't use `place` as a validator:
  - `burn.py:48` places into a world that is then stepped and burned.
  - `m5_golden_recorder.py:56` does the same.
- A "write-free validation path" can't serve those two. They need the record path through `step`, or construction.
- New code paths missing from the file list:
  - the `imagine` stage-1 parser is a new trust-boundary gate and needs a row in `scripts/lint_gates.py` (`:246` registers `imagination.py::place` today). That file isn't listed.
  - moving `place`'s writer role may change `fields.py` and `docs/generated/fields.md`. Neither is listed, yet the 6a brief says "both of you touch `topology.py` and `fields.py`".
- Wrong path: the brief lists `scripts/lint_contracts.py` "registration" for `record.kinds`. The registry is `docs/design/contracts.md:22`, and the members sit in the marker at `boundaries.md:380`, so `lint_contracts.py` needs no change.
- One validator: the brief keeps `place` as "the one validator" and also adds a separate write-free path. It doesn't require both to share one validation function. Two validators that are held equal only on two corpora would turn a single owner into two.
- Failure scenario: 6b moves `burn.py` to the validator and the burn spike stops placing anything. Or 6b adds the stage-1 gate, and `check_gates` fails on a file it may not edit.

**A9. `6c_intent_log.md` "Files you may touch" leaves out `src/simcore/core/applier.py`.**
- Scope 4 puts "a receipt id on each outcome".
- `Outcome` is `applier.py:29`, and `applier.py` isn't in 6c's list.
- Failure scenario: 6c can't add the receipt id without leaving its scope.

**A10. `records_converter_cleanup.md` "Files you may touch" is incomplete.**
- These files reference the converter and aren't listed:
  - `tests/test_records_branches.py` imports `migrate as rmigrate` from `tests/_records.py` (`:32-33`). If the converter-only parts of `_records.py` are deleted, this test breaks.
  - `scripts/records.py:19` documents `migrate` and `migrate-branch`.
  - `scripts/lint_records.py:14` and `:161` tell users to run `migrate-branch`.
- The brief ends with "nothing else". Its exit test runs only `tests/test_records.py`, so the broken import would first show in the full gate.
- I verified the trigger: of the unmerged branches, only `phase6/specgen-spike` lacks `fcbecf7` (`git merge-base --is-ancestor`). So the trigger claim holds.

**A11. O115 and O117 record rulings as `who: owner` that the records themselves say were inferred or relayed.**
- O115 says: "The second planning session read the owner's choice of the deletion as that ruling."
- O117 says the owner ruled "as relayed to this session by the other session".
- A peer session's relay is not the owner's ruling.
- Under O25's spirit and CLAUDE.md, a status the author sets is marked as the author's.
- Failure scenario: the converter is deleted on an inferred "never merges" ruling, and session -18 later needs `migrate-branch` for `phase6/specgen-spike`. That branch exists, lacks the migration, and has a live worktree.
- Fix (unverified): confirm both rulings with the owner directly before this merges, or mark them as the author's reading.

## NIT

**A12. Overlaps the briefs don't name.**
- 6a, 6b and 6.0a all edit `fields.py` (6.0a adds provenance and reserved fuel-table entries), and the regenerated `docs/generated/fields.md`.
- 6a and 6b both edit `simulation.py`.
- Only `topology.py` and `fields.py` between 6a and 6b are named, and 6.0a's brief names no overlap.
- Also: `FieldSpec` already has `units` (`fields.py:39`). What 6.0a item 4 still owes is provenance, and units on `schema.Field`.

**A13. The roadmap's new premise section and its Phase 5 and Phase 8 bullets copy `slice2.md` §9.1, §9.3 and §9.5 nearly word for word.**
- `slice2.md` keeps §9, and the slice 2 brief doesn't cut it.
- §9.1 also asks for an entry in `docs/book_to_world.md`'s hand-off, which nobody does. R9 gives 9.1 to the planning session.

**A14. Stale or run-on roadmap rows.**
- "Off the path" keeps the trigger "5a PR 4b and 7", which is now 6c.
- Rows 6, 10 and "Off the path" join old and new text without a period ("removes the marker 6.0a runs now", "after `close()` Next:", "as tests The spec generator's", "and 7 Stage 1b's items").

**A15. `world_v2.md` §10's new sentence says "below the trip", but §10 never defines "trip".**
- The word count is unchanged (5,404 words before and after), so the document didn't grow.

**A16. `kinematics.md` §7.1 still says "5b is open and not started, and planning assigns it".**
- Planning has now scheduled 5b's design. K1's owner text is stale.

**A17. `rules.md` drops some lines from the older briefs' rules.**
- Dropped:
  - "Don't start another step".
  - "recheck budgets" when `main` moves.
  - O79's "a rerun takes the ids the owner names". This matters for slice 2, which is explicitly multi-session.
  - the named protection of `.worktrees/specgen-spike`, now only the general rule.
  - the waiter command for the local fallback gate.
- "Your base" lists O113 to O116 but leaves out O117, which the slice 2 brief depends on.

**A18. The 6a checkpoint's member list leaves out what §9's digest reads.**
- `topology_version` and the region table are not in the list.
- Followed literally, scope 3 can't meet its own exit test: digests equal on every tick after a restore.

**A19. Correct claims, checked against the tree.**
- PR and merge commits in the next-steps table: #73, #74, #76, #77, #79, #84, #86, #88, #89, #103.
- `fire_solid.md:36` against `sim_core.md:282`.
- `boundaries.md:380`, `simulation.py:98` and `imagination.py:159`.
- 29 `place(` calls in tests.
- The order of 6.0b after 5b (`fire_solid.md:39`) and K1 after 5b (`kinematics.md` §7.1) is stated correctly.
- O116's ids don't collide with any open branch's records.
