**Executor lens: slice week 4, `git diff origin/main...HEAD` at 12d3159**

**What I checked and found clean**

- **Slice suite:** `.venv/bin/pytest spikes/slice/tests -q -p no:cacheprovider` gives 180 passed in 17.2 s.
- **Brief's exit test:** passes on the tree.
  - The verdict is 998 words, under the 1,000 limit.
  - It has 3 lines reading `replay MATCHES the recorded end`.
  - The coverage regex matches.
  - `scripts/lint_standards.py` exits 0.
  - I did not run prepush or check CI.
- **Mutation proofs:** each run on a copy under the scratch dir, `review-exec/m*`.
  - **m1:** `sim.py` put back to "Overdrive needs moving" (both sites). 5 tests go red: the new `test_sim` test, the metrics Overdrive-seconds test (20 ≠ 30), and the 3 replay-fixture tests. The commit's red-first claim holds.
  - **m2:** `server._handle` put back to `heard()` only. The new server test goes red.
  - **m3:** `Voice.answer` queues with `reply=False`. All 3 new voice tests and the new server test go red.
  - **m4:** `"reply"` dropped from `_send_line`'s message. Both server line tests go red with a KeyError.
  - The `replies` count in `line_numbers` is asserted directly.
- **Fixture rebuild is deliberate and reproducible.**
  - Only the `end.digest` line changed.
  - Commit 0e0febb says so and names the cost: session 1 replays only on a147467.
  - Rerunning `_build_fixture` in a scratch copy gives a file byte-identical to the committed one.
- **`test_sim` heat bar:**
  - The added heat is 1200 W × 5 s / 1500 J/K = 4.0 C.
  - The convection bound hA·added·t/C = 4.5 × 4 × 5 / 1500 = 0.06 C, which is 1.5%, as the comment says.
  - The 0.95 bar sits outside that bound.
- **Concurrency in `voice.py`:**
  - `_heard` is only changed and read on the server thread, and the prompt is built before `submit`.
  - `_turn` is changed by `_fallback` either on the worker (model present) or on the caller (no model, no pool), never both.
  - Ordering through `ready()` is unchanged.
  - Every vendor state the sim can enter (`_vendor_becomes`) has a canned list, so `_fallback` can't raise KeyError on `vendor_state`.
- **`main.gd`:**
  - The tilt never reaches the server.
  - The drag changes `_orbit_deg`, which camera-relative WASD reads by design. The header comment ("the move intent reads the orbit as Q/E set it") is accurate, if loosely worded.
  - `_track_core_rate` runs after `_server_tick` is set for the same state.
  - The rate guard `_server_tick > _core_tick` survives a server restart, where the tick resets.
- **Coverage claim:**
  - The measurement was at 03c465b. The merge since then (b9dcd03) changed `src/simcore/adapters/loaders.py` (`read_yaml_text`, +25/−11).
  - I ran `tests/test_validation.py` and `tests/test_records.py` (no slice tests) with `--cov=simcore.adapters.loaders --cov-branch`. Every line the merge changed is covered.
  - The one missed line, 107, is in `_no_duplicate_keys`, which the merge didn't touch; the full suite has to cover it, since `fail_under` is 100.
  - So "100% without the slice" very likely still holds, but it was not re-measured on the code handed over (NIT 4).

---

**Findings**

**1. SHOULD-FIX: `spikes/slice/slice_server/server.py::Server._answer` / `_ask_for_lines`. The state and the facts an answer is given are not tested. Status: open.**

- **Defect:** the commit and the docstring both claim that an answer is made "in the vendor's current state and told the last event it saw". Nothing tests either half of that claim.
  - The only server test answers in `idle`, with the default `_last_npc_event`.
  - The voice tests pass `state` and `facts` in by hand.
- **Proof:** two mutations survive the whole slice suite (180 passed each).
  - **m5:** deleted `self._last_npc_event = event` in `_ask_for_lines`.
  - **m6:** replaced `self.sim.vendor_state` with `"idle"` in `_answer`.
- **Failure scenario:** a refactor drops the event capture.
  - Mid-fire, the player asks "what do I do?" while the vendor is in `douse`.
  - The model is told "it is quiet and you are back at your stall", or answers with `state: "idle"` canned lines ("Noodles. Two creds.").
  - That is exactly the "words not tied to its body" failure the verdict lists, and the gate stays green.
- **Proposed fix (unverified):** a server test that drives the sim into a non-idle state, then sends a `say`. It would assert that the reply's `state` equals `sim.vendor_state`, and that its text comes from that state's canned list. A model-backed variant would capture the prompt and assert the facts text for the event.

**2. SHOULD-FIX: `docs/plans/vertical_slice_verdict.md` ("Step 10's open items" 3), `docs/roadmap.md` row 10, `docs/design/reviews/slice_week4/playtests.md` (B47 bullet). "Two wall-clock tests" is now false. Status: open.**

- **Defect:** this branch adds a third server test that waits on the wall clock: `test_server.py::test_the_vendor_answers_what_the_player_says_without_a_change_of_state`.
  - It runs `server.run(30)` at the real 0.1 s pacing and joins on it.
  - It measured 2.93 s here, 0.07 s under B47's 3 s trigger.
- **Uncounted:** the verdict, roadmap row 10 and playtests.md each still say "two" (2.92 s and 0.91 s), so the new test's time is counted nowhere.
- **Trigger wording:** the trigger as restated in row 10 ("either test passes 3 s") is worded so the new test can't fire it.
- **The bound is structural:** the time of both 30-tick tests has a floor of about 2.9 s (29 paced intervals) plus overhead. Their margin can only shrink under load; it can't grow on a faster machine.
- **B47's other trigger:** its `lands_with` says "at the latest, the first post-tag slice session". This session is that session, and none of the three documents mentions it.
- **Failure scenario:** CI on a loaded runner takes the new test past 3 s. Nobody reads that as B47's trigger, because the record says there are two tests and names their times.
- **Proposed fix (unverified):** count three tests with the new time in all three places, and say how the author trigger in B47's `lands_with` is disposed of. Alternatively, run the new test with a small `wall_tick_s`. The constructor already takes it, but I have not checked that the reply path is independent of pacing.

**3. NIT: `spikes/slice/slice_server/server.py::Server._handle` → `Voice.answer`. Every `say` now queues a model call on the one worker, ahead of later state barks. Status: open.**

- **Defect:** before this branch, a `say` only coloured the next prompt. Now each `say` submits a generation to the single-worker pool, and the queue is unbounded (`_pending`).
- **Failure scenario:**
  - The player types five lines quickly. With a cold or slow model, each can take up to `timeout_s` (2.5 s).
  - A `flee` bark raised during that time waits behind about 12 s of answers.
  - The fire warning arrives late, after its state may already have changed.
- **What is already recorded:** commit 92d83af says the queue is not bounded and that the wait shows as queueing.
- **What is not recorded:** that player chat can now delay the safety-relevant state lines is stated in no note or finding. That is the "Not bounded" point, and it belongs in the verdict's findings list for slice 2.

**4. NIT: `docs/plans/vertical_slice_verdict.md` item 1 and `docs/roadmap.md` row 10. The coverage numbers come from before the merge that changed `src`. Status: open.**

- **Defect:**
  - The verdict dates the numbers 2026-11-24.
  - Row 10 states "100.00% with and without" with no commit.
  - Both say or imply the slice can be deleted with the floor unmoved.
  - They were measured at 03c465b, before b9dcd03 merged step 4's `loaders.py` change. Elsewhere the verdict calls b9dcd03 "the code handed over".
- **My partial check:** the changed lines are covered by `tests/` alone (see above), so the conclusion probably stands. But the stated figures (3,636 statements, 784 branches) are not those of the code handed over.
- **Failure scenario:** step 10's closer deletes the slice on the strength of a number measured on different `src`.
- **Fix (unverified):** name 03c465b in row 10, or re-measure at the handed-over sha.

**5. NIT: `docs/plans/vertical_slice_verdict.md` ("The three playtests…") and `session4.md` / `playtests.md`. The three "replay MATCHES" claims can't be checked from the tree. Status: open.**

- **Defect:**
  - The session logs (`20261124T211433.jsonl`, `20261124T231031.jsonl`, `20261203T163328.jsonl`) are not committed.
  - `spikes/slice/sessions/` is empty here.
  - No checksum is recorded.
- **Consequence:**
  - The exit test counts quoted strings, not replays.
  - The table's numbers (minutes, Overdrive s/min, voice p95 0.74 s, CPU max 6.5 ms, 0 overruns) also rest on files outside the repo, on the mini.
  - Nothing here can confirm them, or catch a later change that breaks their replay.
- **Failure scenario:** the mini's copy is lost or edited. The verdict's evidence can then be neither re-run nor told apart from a typo.
- **Fix (unverified):** record each log's sha256 beside its quote, or commit the logs if the owner wants them as regression inputs.

**6. NIT: `spikes/slice/tests/test_server.py::test_the_vendor_answers_what_the_player_says_without_a_change_of_state`. It claims the answer is logged but never asserts it, and its failure mode is slow. Status: open.**

- **Defect 1:** the comment says "the answer is a line, logged". The test asserts only that `check_replay` passes. It never asserts that a `{"line": …, "reply": true}` record is in `log`.
  - Deleting `self._log_line(...)` from `_send_line` would leave the test green. I reasoned this from the code and did not run it.
- **Defect 2:** when no answer arrives (m2), the server thread finishes its 30 ticks without closing the socket. `recv` then blocks until the 10 s socket timeout and the test fails with a `TimeoutError` instead of an assertion.
  - In my run, m2's suite took 27 s against a 17 s baseline.

**7. NIT: `spikes/slice/slice_server/voice.py::facts`, as used by `Server._answer`. In `comment`, the answer is told a stale temperature. Status: open.**

- **Defect:** `_last_npc_event` holds the `player_core_c` from the moment the vendor entered `comment`. Every later answer in that state quotes that value.
- **Failure scenario:**
  - The player keeps heating up and asks "how bad is it?".
  - The model is told "overheating, at 82 C" when the core is at 110 C.
  - Its words drift from what the HUD shows. This is the same family as the verdict's "words weren't tied to its body".

---

**Summary**

- No BLOCKER.
- Two SHOULD-FIX:
  - The server-side state and facts wiring for answers has no test (two surviving mutations).
  - The B47 bookkeeping undercounts the wall-clock tests: the new one takes 2.93 s, and its trigger isn't recorded anywhere.
- The behaviour changes that the commits claim are proved (Overdrive while held, `reply` on the wire, the answer path, the `replies` metric).
- The fixture rebuild is deliberate and reproduces byte for byte.
- The brief's exit test passes.

All statuses are open.
