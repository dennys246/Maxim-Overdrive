# Architecture lens: slice week 4 (`phase1/slice-week4` at `12d3159`, against `origin/main`)

All statuses are `open`.

## SHOULD-FIX

**A1. `docs/roadmap.md::row 5b` credits the author's recommendation to the owner.**
- **Defect:** the row says "the owner's inventory and action-bar idea (owner, 2026-12-03): items as SEM entity subtrees … applied by the world, not Maxim's executor; one intent vocabulary for the player and NPCs; sense as an in-world scanner, never an NPC oracle". The owner's idea is in `session4.md:47`, marked "not a decision": joined SEM bundles, a 1-to-0 bar, and a sense bar. The other three points are the note's own "Recommendation (author's, for the owner)" (`action_bar_dive.md`, items 1 and 3).
- **Failure scenario:** 5b's design session reads the row as owner rulings. It takes "the world applies acquisition, not Maxim's executor" as settled and never reviews it. Yet the note's item 5 lists that exact point as an open upstream question for Phase 3. So a pushback-or-adopt decision about Maxim's Mechanism B gets skipped, and the Bio-faithful lens never looks at it.
- **Fix (unverified):** split the row into two parts. First, the owner's idea in its own words. Second, "the research note recommends …, not ruled".

**A2. `docs/plans/vertical_slice_verdict.md::How it departs from the plan` leaves out that the baseline vendor changed during the playtests.**
- **Defect:** the plan (`vertical_slice.md`, "Talking to it") says the player's `say` "goes into the next prompt as words", and lines come only on a change of state. `92d83af` made each `say` a turn of talk instead (`voice.py::Voice.answer`, `server.py::Server._answer`). That change landed after session 2, so sessions 3 and 4 ran on the new vendor.
- **Why it matters:** the plan calls this NPC "the comparison baseline … a number the NPC line has to beat". The verdict's headline, "fun because of the NPC", rests on sessions 3 and 4. The departures section lists only the players and the lack of YAML tuning.
- **Failure scenario:** the Phase 4 NPC line measures itself against a barks-only baseline. The vendor the owner actually enjoyed was a different one.
- **Other changes:** the Overdrive change is not a departure. It brings the code back to plan §3.4 ("`P_od` while Overdrive is held").
- **Budget:** the verdict is at 998 of 1,000 words, so adding this line means cutting words elsewhere.
- **Fix:** unverified.

**A3. A third wall-clock server test was added while the verdict, row 10 and B47 still say "two".**
- **Defect:** `spikes/slice/tests/test_server.py::test_the_vendor_answers_what_the_player_says_without_a_change_of_state` runs `server.run(30)` at the simulation's 0.1 s tick, so it is paced by real time.
- **Measured:** I ran `.venv/bin/python -m pytest -p no:cacheprovider spikes/slice/tests/test_server.py --durations=5 --no-cov`:
  - the new test: 2.96 s
  - the existing vendor-line test: 2.94 s
  - the hello deadline: 0.92 s
- **What's now wrong:**
  - The verdict's item 3 ("The two wall-clock tests took 2.92 s and 0.91 s … no trigger") and row 10's "(3) two server tests" were measured before this test existed.
  - B47's `lands_with` says "at the latest, the first post-tag slice session", which is this session.
  - The branch copies the pattern B47 tracks into a new test instead of fixing its cause. That is a fix that has to be repeated at each call site.
  - At 0.04 s under the 3 s trigger, a loaded machine flips B47's trigger.
- **Fix:** take B47's own fix (a start-after-authentication hook), or record the third test in B47, the verdict and row 10. Given `lands_with`, this is the owner's call. Unverified.

**A4. The coverage claim describes an earlier `src`.**
- **Defect:** the verdict (item 1) and row 10 state "100.00% with and without" (3,636 statements, 784 branches) as a current fact. It was measured at `03c465b` (`playtests.md:35`).
- **What changed since:** step 4's merge `b9dcd03` changed `src/simcore/adapters/loaders.py`. It added `read_yaml_text`, with new type and size refusal branches. The slice reaches that code through `config.py::read_yaml`. I verified this with `git diff 03c465b b9dcd03 -- src`.
- **Failure scenario:** "Deleting the slice leaves the floor where it is" is unproven for the tree being handed over. Step 10's close relies on it.
- **Fix (unverified):** rerun both coverage runs at the hand-off sha, or name `03c465b` and say that `src` changed since.

**A5. Record edits owed after step 4 are missing, and they fall outside this round's scope.**
- **Defect:** step 4 merged into this branch at `b9dcd03`. The brief then requires lesson 46, B47's update and B58 to B60 (as needed), written as the last commits.
- **Already promised:** `playtests.md:89` promises a decision record for the departure from plan §7 ("waits for step 4"). The brief reserves no decision ids, so that record needs ids named by the owner.
- **Lessons:** findings that qualify as lessons exist only in notes ("its words weren't tied to its body", "a bark only on change of state misses a turn of talk"). CLAUDE.md asks for a lesson in the same commit as the work that taught it.
- **Failure scenario:** written after this round, these edits either reach the PR unreviewed or need a round the stop rule doesn't provide for.
- **Fix (unverified):** write them before the folds, so the delta round reads them as part of a fold.

**A6. `vertical_slice_verdict.md::Findings, not fixed` has no owner or trigger.**
- **Defect:** five findings are filed "for slice 2 and step 5b": a player `douse`, a voice that knows its affordances, hysteresis on flee, multiple charges, and logging the client leaving. None of them appears in a roadmap row. Row 5b names only the action-bar idea.
- **Rule:** the step rules say anything found is "an open item for the roadmap, with an owner and a trigger".
- **Failure scenario:** the slice is deleted at step 10's close, 5b's design starts from its row, and the five findings exist only in a verdict nobody rereads.
- **Fix (unverified):** list them in row 5b or row 10 with a trigger, or in slice 2's plan state.

## NIT

**A7. `action_bar_dive.md::What already exists` overstates the frozen-type cost.**
- **Defect:** it says "a sequence field on `AffordanceSchema` would touch a SHAPE-FROZEN type".
- **What Maxim says:** at `22195a68`, `src/maxim/embodiment/sem.py:107-116` says "All fields have defaults, so additive fields appended at the end stay non-breaking". Only a *required* field needs a major version bump. Verified with `git show 22195a68:src/maxim/embodiment/sem.py`.
- **Failure scenario:** a Phase 3 proposal treats chaining as a breaking change and drops it.

**A8. `action_bar_dive.md` presents an inference as cited fact.**
- **Defect:** "a composite tool … inherits none of its parts' learning" cites `sem_motor_binding.md:12`. That line is about a renamed `turn_body` learning identity, not composite tools.
- **Assessment:** the inference holds (NAc is exact-match on `tool_signature`), but the note should say it is the author's inference.

**A9. `action_bar_dive.md`: the "searched, nothing found" on speech misses a related plan.**
- **Defect:** Maxim's `docs/plans/deferred/sense_tool_registry.md:142` (Phase 2, "grayscale visibility in `tools_block` … not hallucinating they're invokable") is the plan nearest to Rao's second fix, "offer only the functions the persona has".
- **Why it matters:** the Phase 3 question should cite it (B22).

**A10. The branch is behind main.**
- **Dangling citation:** the note cites `docs/plans/slice2.md:70`, which isn't in this branch's tree. It is on `origin/main`.
- **Likely conflict:** `origin/main` (`a45ffed`) adds the `K1, K2` row directly after row 10, next to this branch's row-10 edit, so a textual conflict is likely.
- **What I checked:** `src` and the slice are unchanged between the merge base and `origin/main`, so neither the replays nor the coverage move with the merge. The brief requires merging main in and rechecking.

**A11. `main.gd::_unhandled_input`'s comment is wrong.**
- **Defect:** the comment says "The camera is drawn only: the move intent reads the orbit as Q/E set it". But the drag writes `_orbit_deg`, and `_send_move` reads that for camera-relative WASD, so the drag does steer the move intent.
- **Assessment:** the behaviour is correct. It is input mapping, not the client computing world state. The comment misleads anyone auditing the rule that the client feeds nothing back into the world.

**A12. `main.gd::_on_say` restates `intents.py::MAX_SAY` as a literal 200.**
- **Status:** this predates the branch. The new comment admits it is a copy.
- **Trigger:** when the slice's wire moves into `simcore.protocol`, `welcome` could carry the limit.

**A13. `vertical_slice_verdict.md` says "replayed on `b9dcd03`, the code handed over".**
- **Defect:** the sha handed over will differ after folds and the main merge.
- **What I checked:** `git diff b9dcd03 HEAD -- spikes src` is empty.
- **Fix:** say "the slice's code is unchanged since", or replay again at hand-off.

**A14. `voice.py::Voice.answer`: every `say` queues a model call on the one worker, with no bound.**
- **Defect:** the only place this is recorded is `92d83af`'s commit message.
- **Failure scenario:** a burst of player lines delays the vendor's flee and douse barks by up to 2.5 s each.
- **Trigger:** item 2's (the voice leaves the spike).

**A15. `server.py::Server._answer` can give stale facts.**
- **Defect:** it passes `facts(self._last_npc_event)`. In the `comment` state, that event's `player_core_c` is frozen at the moment the state changed, so an answer minutes later states the old temperature.

## Checked and clean

- **No `src/` change on the branch.**
- **simcore imports:** the slice's imports are unchanged, and the diff adds no write path.
- **Client additions are display only:** the echo, the trend computed by differencing, the steam threshold, the puddle label and the pitch.
- **Overdrive rule change:** it matches the plan, and the fixture rebuild follows `FIXTURE`'s comment, with the reason given in `0e0febb`.
- **Python changes:** they respect the size limits, and `_queue`, `_prompt_head` and `_answer` each do one job.
- **The `reply` field:** it is additive, and `metrics.py` tolerates old logs that lack it.
- **Budgets:** the verdict is 998 words (`wc -w`). The review record and notes are under 3,000. No existing design document grew.
- **Note citations in Maxim at `22195a68`** match: `tool_bridge.py:972-990`, `executor.py:818-850`, `discovery.py:328-345` and `tool_refinement_plan.md:278`.
- **Citations in our tree** resolve: `tile_and_client.md` lines 142, 194-195 and 232-234, `boundaries.md` §4.4, and lesson 24. The only drift: `fire_model.md:237-238` is cited for "kindle takes its power from the held item", but that sentence is at line 232.
- **The 5b edit outside the brief:** it was made on the owner's instruction, as the scope note says.
