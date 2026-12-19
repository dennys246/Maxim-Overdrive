# Slice 2 O199 fix pass, round 1: Wire integrity and Determinism and replay

Reader: one independent reviewer, lenses Wire integrity and Determinism and replay (`docs/code_review.md`). Diff:
`git diff 5efc895 302b0c1 -- spikes/slice2 tests/test_playtest_logs.py docs/plans/slice2.md
docs/design/reviews/slice2_build/playtests.md docs/lessons docs/design/decisions`; the merge commits in that range
bring in main and are read only at those paths. Commit messages 994de1d, f08cbfc, 93ad3ff and 302b0c1 were checked as
claims.

Method: an export of 302b0c1 (`git archive`, the sealed paths excluded) under `<scratchpad>/review-wire/export`; the
worktree's `.venv`, `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`, HOME and XDG in the scratch directory.
`spikes/slice2/tests` with `MAXIM_OVERDRIVE_ALL_TIERS=1`: **615 passed**. Probes (scripts in
`<scratchpad>/review-wire/probes/`) monkeypatched modules in-process, or edited a separate copy (`mut/`); nothing in
the worktree was written but this file. Session 1's log was replayed on an export of 994de1d (`spikes/slice2`, `src`,
`data`) with `PYTHONPATH` at that export's `src`: **MATCH** (`replayed 7139 ticks: 3db65508…`). The same log at 302b0c1:
`metrics` and `replay` both exit 2 with "line 1 is a slice2-log-5 log; this slice reads slice2-log-6 only".

**Round 1: 0 BLOCKER, 2 SHOULD-FIX, 4 NIT.**

## Wire table

Owner of each contract: the slice's plan §3.4 (who hears) and §3.7 (the log), `slice2_server/__init__.py` (the three
versions), `intents.py` (intent shapes, `LISTENERS`), `hearing.py` (the hearing rule), `npc.yaml` and `config.BOUNDS`
(the vendor's keys).

| Contract | Producers (before → after) | Consumers (before → after) | What each consumer gets, before → after |
|---|---|---|---|
| `say`, client → server | `main.gd::_on_say` `{type,text}` → `{type,text,to}`; tests | `intents.parse_client` → `_say(logged=False)`, refuses `heard`; `Server._handle` | `Say(text)` → `Say(text, to, heard=None)`; every producer found sends `to` (grep `"say"` over `spikes/slice2`, `.py` and `.gd`) |
| `say`, log record | `Server._hear` via `hearing.record(message, heard)`; the fixture builder `test_slice2_metrics::_heard` | `intents.parse` (via `logbook._check_intents`, metrics' replay, `redact`); `metrics.said_to`; `tests/test_playtest_logs.py` KEYS/WORDS | `{type,text}` → `{type,text,to,heard}`; the log reader now requires `heard` to be a bool; redact blanks `text` only, so `to` and `heard` survive as closed words |
| `heard`, server → client (new) | `Server._tell_heard` `{type,to,heard,act}`, sent when the say arrives | `main.gd::_on_message` → `_show_heard` | none → who heard, or no one, and the AI's act; was read from the `ai_heard` event |
| `ai_heard` event | `Sim._take(Ask)`, unchanged | `metrics.Observer.ai_heard` (unchanged); `main.gd` (was `_show_heard`, now only `_log_event`) | the client no longer draws from it; it still lists it as raw JSON |
| `WIRE_VERSION` `slice2-3` | `__init__.py`; 5 data files; `net.gd::VERSION`; `wire.py` docstring | `config._top` (every file), `Server._hello`, the welcome | all five data files and `net.gd` bumped; `grep slice2-2` finds only the kept log-5 fixture |
| `LOG_VERSION` `slice2-log-6` | `metrics.log_meta`; the new fixture | `logbook._check_meta`; `OLD_FIXTURES` gains log-5; `playtest_logs/README.md`, `spikes/slice2/README.md` | a log-5 log (session 1, the old fixture) is refused by name, verified |
| `RULES_VERSION` `slice2-rules-6` | meta | `metrics._why_not` | unchanged reader |
| `npc.yaml` keys `safe_end_*`, `flee_exit_flux_w_m2`, `danger_m`, `warn_hold_range_m`, `hear_range_m` | `npc.yaml`; the logged meta's `data` | `NpcParams`; `config.BOUNDS` (`hear_range_m` shares the AI's `_ALLEY_M` bound by name); `config._check_hysteresis`; `Sim.__init__` (each spot standable; also run by `logbook._check_meta`); `npc.decide`; `hearing.in_range` | every reader of `NpcParams` found (grep `NpcParams`, `npc.vendor`) reads the new fields or uses `dataclasses.replace` |
| `npc.Perception.state` | `Sim._vendor_step` (`self.vendor_state`) | `npc.decide` | the previous tick's state, which is in `Sim.digest` (`NPC_STATES.index`) |
| `npc.decide(…, nav)` | — | callers: `Sim._vendor_step`, `test_slice2_npc` | slice 1's `spikes/slice/slice_server/npc.py` is its own copy and untouched |
| `hearing.hear(sim, Say, …) -> Heard`; `ai_hears` removed | — | `Server._hear`, the fixture builder, tests | `Ask | None` → `Heard(heard, ask)`; no caller of `ai_hears` is left |
| metrics `said` | `session_metrics` | `report._said`; `__main__ metrics --json`; tests | `int` → `{listener: {said, heard}}`; no reader outside the slice (grep over `scripts/`, `tests/`, `docs/plans/`) |
| Mirror: the log allowlist | — | `tests/test_playtest_logs.py::WORDS`, `KEYS` | restates `intents.LISTENERS`, `ai.REQUESTS` and `config.LINE_STATES` as literals (WI3) |

## Determinism and replay: what was checked and held

- **Live and replay give the sim the same intents.** A probe wrapped `Sim.step` in three server sessions
  (`test_slice2_ai_server::_session`, the player under the camera, beside the vendor and at the far end, each sending
  a padded say to the vendor and two to the AI) and compared what the live sim received with `parse` of the logged
  records: equal in all three. The live `Say` is `replace(said, heard=…)`, its text stripped; `parse` strips the
  logged text the same way. The sim ignores `Say` either way.
- **Hash seed.** The three grown-fire flee scenarios of `test_slice2_sim_vendor` (300 ticks each) and a fourth run
  gave identical digests under `PYTHONHASHSEED` 0, 1 and 12345. `distances` seeds its heap from
  `sorted(set(goals))`, and every `min` over neighbours compares `(cost, (i, j))` tuples, so ties break by square.
- **Cache history.** A sim whose `Nav` was first warmed with two unrelated fields ended a 300-tick dumpster flee on
  the same digest as a fresh one. `Nav.update` recomputes the floor whenever any solid in the body's height band
  changes. `_columns` uses `blocked`'s own `k0`/`k1` arithmetic, so the cache can't keep a floor that collision
  disagrees with. `feet_z` never changes after construction (`body.py` never writes it). The nav caches stay out of
  the digest correctly: they are a pure function of the cells and the fires.
- **`Sim.digest`** covers `vendor_state`, which the hysteresis now reads on the next tick.
- **The rebuilt fixture replays**, and `test_an_older_committed_log_is_refused_by_its_version[slice2-log-5]` passes.
- **Commit claims checked:** session 1 replays on 994de1d (MATCH, above); log-5 is kept; the sim refuses a vendor
  spot inside a solid (stall, mouth, far end); `config` refuses an exit looser than its entry.

## Findings

### DR1 SHOULD-FIX `spikes/slice2/tests/test_slice2_metrics.py::_script` (the committed replay fixture): the replay gate can't see most of the new vendor rules

The fixture is the only replay in the gate. `tests/test_playtest_logs.py` checks redaction and hashes, never a replay.
Over its 4,300 ticks, `Nav.waypoint` runs **21 times** (`standable` 3 times, `distances` 4). The vendor flees twice,
for 3 ticks (926 to 929) and 9 ticks (2434 to 2443), and moves on only 49 ticks. Each mutation below was applied
in-process (`probes/mutate.py`, `probes/mutate2.py`), followed by `session_metrics(FIXTURE)["replay_matches"]`:

| Mutation | Replay |
|---|---|
| `nav.DANGER_COST` 60 → 61 | **MATCH** |
| diagonal step 14 → 15 | **MATCH** |
| shortcut ignores the danger band (`_clear(…, None)`) | **MATCH** |
| warn hold removed (`watch = warn_range_m` unless fleeing) | **MATCH** |
| flee always to the far end | **MATCH** |
| `LOOKAHEAD` 6 → 5 | NOT MATCH |
| straight steering (`waypoint` = `_straight`) | NOT MATCH |
| no flee hysteresis | NOT MATCH |
| flee always to the mouth | NOT MATCH |
| vendor effort one ulp higher in `_toward` | NOT MATCH |

So a one-quantum change to the vendor's motion does turn it red. A change to the route's costs, its fire band or the
warn hold does not.

Failure scenario: session 2 is played on `slice2-rules-6` and its redacted log is committed. A later tuning change
sets `DANGER_COST` to 80 or `danger_m` handling changes, and nobody bumps `RULES_VERSION`. The gate stays green. Session
2's log now replays NOT MATCH at head, and `_why_not` blames nondeterminism instead of naming a rules change. That is
the confusion `RULES_VERSION`'s comment says it exists to prevent, and it comes back on the session O199 makes the new
baseline.

Fix (unverified): put the new rules on a replayed path. Either extend the fixture with a grown fire that makes the
vendor flee around the dumpster with a second fire burning (this needs a log-reachable way to grow a fire; the unit
tests use `burning_s = 1e6`, which a log can't reach), or add a pinned-digest test over
`test_slice2_sim_vendor::FLEES`'s three 300-tick scenarios. The digests are deterministic across hash seeds (above), so
a pinned digest is a stable golden. Then prove it by planting `DANGER_COST` 61 and watching it go red.

### WI1 SHOULD-FIX `spikes/slice2/slice2_server/metrics.py::said_to`: the heard count is never tested on a say that wasn't heard

O199's measure is `said[to]["heard"]`: session 1's defect was words that never reached the AI. Every test of it
(`test_the_report_counts_the_words_said_to_each_listener_and_how_many_it_heard`,
`test_slice2_server::test_an_answer_is_logged_as_a_reply`) reads only logs where every say has `heard: true`. The
committed fixture's one say is to the AI and heard. It has no say to the vendor and no unheard say, so the
`heard: false` record shape has never been on a replayed or counted path.

Evidence: in a copy (`<scratchpad>/review-wire/mut/slice2`) the heard count was changed to count every say,
`"heard": sum(s.to == to for s in says)`. Result: **613 passed, 2 failed**, and both failures are
`test_slice2_copies` with `FileNotFoundError` on the missing sibling `spikes/slice`, an artefact of the copy, not
the mutation. The mutation survives.

Failure scenario: a regression makes the counter ignore `heard`, for example a refactor that reads `s.heard is not
None`, which is true for every logged say. Session 2's report then says "to the ai 8 (8 heard)" when the AI heard
none. The verdict reads that number, and the bug O199 was opened for is reported fixed. Fix (unverified): a metrics
test on a log that holds `heard: false` says to both listeners. `probes/live.py`'s far-end session produces one. Or
add an out-of-range say to the fixture script; this changes the fixture's records but not its digest, since the sim
ignores `Say`.

### WI2 NIT `spikes/slice2/tests/test_slice2_redact.py::test_a_record_it_cannot_read_is_refused_and_nothing_is_written`: two cases no longer reach the path they name

`{"type": "say", "text": 3}` and `{"type": "say", "text": "hi", "note": "SECRET6"}` have no `to` or `heard`, so the
log reader refuses them at `_keys` for the missing keys, before the bad text type and with or without the extra key.
They still pass, but they no longer show that a well-formed log say carrying an extra free-text key is refused before
redaction copies it. `_keys` is an exact-set compare today, so nothing is broken. A later loosening of `_keys` to a
superset check for logged says would stay green here. Fix (unverified): add `"to": "vendor", "heard": true` to both
cases.

### WI3 NIT `tests/test_playtest_logs.py::WORDS`, `::KEYS`: a third copy of three vocabularies, and one allowlist for every spike

`("intents", "to")`, `("intents", "act")` and `("line", "state")` restate `intents.LISTENERS`, `ai.REQUESTS` and
`config.LINE_STATES` as literals. The comments name the owners, but nothing compares them. A new listener fails safe:
committed logs go red until the literal is edited. A removed word stays allowed. `KEYS[("intents",)]` is also shared
by both spikes, so a slice 1 log holding `to`, `heard`, `act` or `answered` now passes, though slice 1's server never
writes them. This is the One-owner rule (B36) applied to a test. Fix (unverified): import the three tuples from
`slice2_server` (the test already reads the spike folders), or assert the literals equal them.

### WI4 NIT `spikes/slice2/slice2_server/intents.py::parse_client`: the docstring states the old shape

"A client's intent: any the log holds but `ask`". A client's `say` is no longer a shape the log holds. The log's
carries `heard`, which `parse_client` refuses. The code is right and the docstring that states the contract is
stale.

### DR2 NIT `spikes/slice2/slice2_server/server.py::Server._hear` and `::close`: the player can be told "heard" for words the log never records

`_tell_heard` and the voices run when a say arrives. The say and its ask reach the log only at the next `_tick`. A
clean `close` after the last tick logs `end` and drops `_pending`. Words said in the last tick's gap are shown as heard
on the client, and an AI answer is logged as a `line` with `reply: true`. Metrics then count a reply with no say
behind it, and an ask the AI took that the replay never sees. The digest stays consistent, because the ask never
reached the sim either way. The voice-answer half predates this diff, and the `heard` message adds a second claim to
the player. Fix (unverified): note it in the README's log contract, or tell the client `heard` only from `_tick`, when
the record is written.
