**Delta round, Executor and Wire integrity lenses: slice week 4, `git diff 8576387 9ab36e4`**

**What I ran**
- **Slice suite at head:** `.venv/bin/pytest spikes/slice/tests -q -p no:cacheprovider --no-cov` gives 195 passed in 7.9 s. The slowest server or metrics test takes 0.10 s.
- **Mutations:** 13, each on a copy under `<scratchpad>/delta-ew/` (`base`, `m1`…`m13`).
- **Reproductions:** two scripts, `<scratchpad>/delta-ew/repro.py` and `repro2.py`.
- **Code between the folds and head:** `git diff 6e105cc 9ab36e4 -- src spikes` is empty. `git diff 8576387 6e105cc -- src` is empty too.
- **The committed fixture:** `session_slice-log-2.jsonl` has no `rules` key and no `client` records. It is still read and replays (`test_the_committed_session_log_still_replays` passes).

## Status of the round-1 findings (set from the tree)

| Finding | Status | Evidence |
|---|---|---|
| Executor S1 (an answer's state and facts untested) | **fixed** | Two new tests. Mutation m9 (event capture deleted) goes red, and so does m11 (`vendor_state` replaced with `"idle"`). |
| Executor S2 (third wall-clock test, B47 undercount) | **fixed** | The server tests run at `FAST_S` or on a `FakeClock`, the slowest at 0.10 s. The B47 record, verdict item 3 and `playtests.md` now name the third test. m13 (guard disabled) turns `test_a_test_cannot_build_a_server_at_the_real_pacing` red. See new finding S1: the guard has a cost. |
| Executor N3 (chat delays state barks) | **fixed** | One answer in flight. m5 (the in-flight check disabled) goes red. |
| Executor N4 (coverage measured before the merge) | **fixed** | Re-measured at 6e105cc, and nothing in `src/` or `spikes/` changed between 6e105cc and head. I did not re-run coverage myself; the figures (3,641 statements, 788 branches) are the author's. |
| Executor N5 (logs can't be checked from the tree) | **fixed** | SHA-256 for each log in `session4.md`. The logs are not in the tree, so I can't check the hashes or the MATCH-on-6e105cc claim. Only that claim's precondition can be checked: the simulation's arithmetic is unchanged across the folds. The one change, extracting `heat_debt._evaporated_kg_s`, gives the same expression. |
| Executor N6 (answer not asserted as logged; slow failure) | **fixed** | m10 (line log deleted) turns two tests red. The answer tests now run the server to completion before reading, so a missing answer fails fast, not on a 10 s timeout. |
| Executor N7 (stale temperature in `comment`) | **fixed** | m4 goes red. |
| Wire S1 (old-rule log mismatch unexplained, "the session cleanly") | **fixed** | The header carries `rules`, and `_why_not` gives the reason per case. m6 (the rules branch disabled) goes red. The clean case's wording is tested. See new NIT N3 for one ordering gap. |
| Wire S2 (no join or leave records; metrics count time after the leave) | **fixed** for the stated scenario (session 4: the player leaves and the server runs on). m2 and m3 go red. The fold also introduced S2 below, which is new, and N1 and N2. |
| Wire S3 (unbounded answer queue) | **fixed** | One in flight, merged words go to the next prompt, and `said` is reported beside `replies`. `Voice.merged` itself has no reader (N4). |
| Wire N4 (plan §3.5 and §3.7 stale) | **fixed** | Reworded in place. |
| Wire N5 (client ignores `reply`) | **fixed** | `main.gd` labels answers `vendor -> you`. |
| Architecture N15 (= Executor N7) | **fixed** | m4. |
| Client S1 (steam guessed on the client) | **fixed** (wire side) | `heat.boiling_w` is in the state. Two things hold it: a test that the step books exactly that power, and a view test. m7 (the field forced to 0) goes red. The heat step's `dt` equals `sim.tick_s` (`sim.py:159`), so the view and the step agree. |

## New findings

### SHOULD-FIX S1: `spikes/slice/tests/conftest.py::_no_real_pacing` together with `slice_server/__main__.py::serve`. The shipped play configuration has lost its tests, and the guard blocks the B47-compliant way to restore them.
- **What the fold removed:** the only test that exercised the default pacing. `test_the_wall_pacing_never_changes_the_world` used `wall_tick_s=None`; it now uses `FAST_S` and `FAST_S/10`.
- **Why it can't come back:** the guard refuses every `Server` built with `wall_tick_s=None`, even one built with an injected `FakeClock`. That is exactly the test B47 allows. The guard keys on the pacing, not on whether the real clock is in use.
- **The second gap:** every `serve(...)` call in the tests passes `start_after_auth=False`. So `serve`'s shipped default of `True` is untested.
- **Proof:**
  - m1 changes `sim.tick_s if wall_tick_s is None` to `1.0 if …`, which paces play at 1 s per tick: 195 passed.
  - m12 flips `serve`'s default to `start_after_auth: bool = False`: 195 passed.
- **Failure scenario:** a refactor changes the default pacing, or `serve`'s default, which is what "a session's minutes are its player's" rests on. The world then runs at the wrong wall rate, or starts before the hello, and the gate stays green. The verdict's play minutes would be wrong without a sign.
- **The guard's other blind spot:** it does not catch a test that waits on the real clock through `hello_s`.
- **Proposed fix (unverified):**
  - Key the guard on `clock is time.monotonic` rather than on the pacing.
  - Add a `FakeClock` test at `wall_tick_s=None` that asserts ticks against clock advances.
  - Add a `serve` test with a client that relies on the default.

### SHOULD-FIX S2: `slice_server/metrics.py::session_metrics`. A cut-off log with a `left` record crashes `metrics` with `IndexError`.
- **Defect:** `counted = range(joined or 0, … parts.left)` is not bounded by `len(parts.ticks)`. For a log with no end record, `_parts` sizes `ticks` to the last logged intent plus one. Intents are logged only on ticks that have them. So `left` can exceed `len(ticks)`, and the `said` comprehension then indexes `parts.ticks[t]` out of range.
- **Why it escapes the CLI's handling:** the error is raised outside `read_log`, so it is not a `LogRefused`, and `main` prints a traceback instead of exit code 2.
- **Reproduced:** `repro.py` builds a session where the player leaves, then the server is killed without `close()`. Result: `cut: RAISED IndexError list index out of range`.
- **Failure scenario:**
  - The client is closed and the server is later SIGKILLed or the machine sleeps. That is the "cut off" case the reader explicitly supports.
  - `python -m slice_server metrics` crashes on the log the playtest kit is meant to read.
  - Before this fold the same log produced numbers.
- **Proposed fix (verified):** clamp `stop` with `min(parts.left, len(parts.ticks))`. In `<scratchpad>/delta-ew/fixclamp`, the reproduction gives `cut: [0, 1] 1` and the suite passes, 195 tests. A test reproducing the crash should come first.

### NIT N1: `metrics.py::_parts` (`joined` first, `left` last). A rejoin counts the gap as play, silently.
- **Defect:** `_parts` takes the first `joined` and the last `left`.
- **Reproduced:** in `repro.py` the player plays ticks 0–5, is away for ticks 5–11, then rejoins until close. The records are `[('joined',0),('left',5),('joined',11),('left',40)]`, and the metrics give `player_ticks [0, 40]`.
- **Why it is silent:** `_window` prints nothing, because the window equals the whole log. A relaunched Godot client against the same server produces exactly this.
- **Fix (unverified):** count the union of joined-to-left intervals, or at least say "rejoined N times" in the report.

### NIT N2: `server.py::_drop` and `metrics.py::session_metrics`. Off by one at the leave: the player's last intents fall outside the counted window.
- **Defect:** `_drop` does not clear `_pending`, so intents received before the drop are applied, and logged, at tick `left`. `range(..., left)` excludes that tick.
- **Reproduced:** `repro2.py` sends a `say`, then closes. The log has `{"client":"left","tick":3}` followed by `{"tick":3,"intents":[say]}`. The report prints `1 answering the player (of 0 said)`.
- **Related:** `line_numbers`, `replies` and the budget stats are not windowed at all, while `said` and the replayed counts are. The report's lines therefore cover different spans, and only the `play:` line says so.
- **Fix (unverified):** count through tick `left` inclusive, or window the line and stat records by their `tick` too.

### NIT N3: `metrics.py::_why_not`. A rules mismatch outranks "crashed" or "cut off".
- **Defect:** for an old log (no `rules` key) that crashed or was cut off, `digest` is `None`, so the replay can never match whatever the rules. The warning still reads "recorded under rules from before they were logged … replay it on the code it was recorded on".
- **Failure scenario:** someone does that, and it still mismatches.
- **Fix (unverified):** check `ended != "cleanly"` first.

### NIT N4: `voice.py::Voice.merged`. A counter with no reader.
- **Defect:** `merged` is neither logged nor reported. Only `test_voice` reads it. The report infers merges from `said` minus `replies`, which N2 shows can be skewed.
- **Fix:** either log `merged` (on `close`, or in the stats record) or drop it.

### NIT N5: `server.py::Server.run` and `serve`. With `ticks` set and `start_after_auth` left at its default `True`, `serve` waits forever for a client.
- **Today:** only tests pass `ticks`, and all of them pass `False`.
- **Failure scenario:** a future smoke command (`serve(..., ticks=N)`) hangs instead of finishing.
- **Fix:** document this in the docstring, or make `start_after_auth` default to `ticks is None`. This is a judgement call.

## Checked and clean
- **`Server.run` waiting loop:**
  - It is not a busy loop: `select` times out at `wall_tick_s`, which is 0.1 s in play.
  - `stop()` while waiting ends the loop at tick 0 (tested; m8 turns five tests red).
  - The hello deadline is enforced while waiting.
  - The first tick runs immediately after the hello (`deadline = clock()`).
  - A join followed by a drop at tick 0 keeps waiting.
  - Overrun counting is unchanged outside the wait.
  - `Client.accepted_at` comes from the injected clock.
- **`joined` and `left` records:**
  - `left` is written only for an authenticated client, including on `close()`, after `end`. Replay ignores both records (tested with `check_replay`).
  - Logs without them count every tick, as before.
- **`RULES_VERSION`:** the header records it. Old logs read as `None`. `LOG_VERSION` is correctly unchanged for additive keys.
- **One answer in flight:**
  - Ordering is FIFO on the single worker, so a completed answer implies every earlier bark completed.
  - The no-model path never sets `_answering`, so each `say` gets its canned answer at once.
  - Merged words reach the next prompt (tested).
- **The conftest guard:** `Server`'s parameters after `sim` are keyword-only, so it can't be bypassed positionally. It is installed per test (autouse), and it lets the `ValueError` tests for non-positive pacing through.
- **Verdict and notes:** the claims match the tree. These are the third test (2.93–2.96 s), the server tests now under 0.15 s (measured at most 0.10 s), coverage at 6e105cc with no later code change, and the vendor change after session 2.

**Summary:** no BLOCKER. Two new SHOULD-FIX: the shipped defaults (real pacing, and `serve` starting after the hello) are untested, and the guard prevents a compliant test. A cut-off log with a `left` record crashes `metrics`. Five new NITs. Every round-1 finding in these lenses is fixed on the tree; the mutation proofs are above.
