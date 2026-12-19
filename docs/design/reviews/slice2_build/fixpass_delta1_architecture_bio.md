# Slice 2 build, O199 fix pass, delta 1: Architecture and Bio-faithful integration

Reader: the round-1 Architecture + Bio-faithful reviewer, on the fold `302b0c1..25045a6`. Statuses below are read from
the tree at 25045a6, not from the commit message.

Method: an export of 25045a6 (`git archive`, sealed paths excluded) at `<export>`. I read the diff and the files it
touches. I ran `test_slice2_{sim_vendor,metrics,copies,nav}.py` there with the worktree's `.venv`,
`PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider` and HOME moved into the scratchpad: 85 passed, 4 skipped (tier-gated),
1 xfailed. Two probe scripts ran against the export: the xfail's set-up, and every fuel's douse goal through
`Nav.reaches`. I read Maxim at `fb34a4b0d` with `git show` only, and fetched nothing.

**Counts: 0 BLOCKER, 1 SHOULD-FIX (D1), 2 NIT (D2, D3).**

## Round-1 statuses

| Id | Status | Read from the tree |
|---|---|---|
| AR1 | **fixed** | The `[dumpster]` case now says it passes for the wrong reason and names its gate (`test_slice2_sim_vendor.py`, a comment above the flux assert). `test_a_flame_over_the_stall_still_reaches_the_vendor` is strict, with `raises=AssertionError` and a reason naming the verdict. Probe: power is 428 kW, the flux at (4.82, 2.83, chest) is 0.0 W/m² and the bar is 1000 W/m², so today the gate fails on its bar. Its preconditions are D1. |
| AR2 | **fixed** (via TB1) | `slice2_server/intents.py::check_order` refuses a heard say to the AI that has no ask straight after it, and an ask that has no such say before it. `logbook._check_intents` calls it, and `metrics.read_log` reads only through `logbook.read`, so the two counts can't disagree on a log that gets read. Four damaged-log cases in `test_slice2_metrics.py` and one in `test_slice2_redact.py` cover it. |
| AR3 | **fixed** | O196's record and its index row now say the display moved to the `heard` message. `main.gd::_on_message` drops the `ai_heard` event from the event list. |
| AR4 | **fixed** | `DANGER_COST` is gone. It is now `danger_steps` in `npc.yaml`, bounded in `config.BOUNDS` and required to be a whole number. `nav.Danger` carries it. `LOOKAHEAD` stays in code. I accept that as mechanism, not a tunable: `FIELDS_AND_WAYS` and `TRACKS` pin it, and their comments demand a rules bump when it changes. |
| AR5 | **fixed** (via EX1) | `Sim.__init__` refuses a stall or refuge that has no route from the stall (`Nav.reaches`), and five parametrised cases test it. Probe: each of the five fuels' douse goals (`Goal(rect, douse_reach_m)`) is reachable from the stall, with 142 to 162 goal squares each. So on the shipped path the silent `_straight` fallback runs only from a goal square. The fallback still emits nothing. That is acceptable while nothing adds solids at runtime. |
| AR6 | **open** (half folded, NIT) | `Perception.state`'s comment now says it is memory, not a sense. `server.py::Server._hear` still branches on `heard.heard and heard.ask is None` to mean "the vendor heard". The diff touches only `_hear`'s docstring. The branch is correct today, because `hearing.hear` always gives a heard AI an ask. But the role stays implicit. A one-word fix: branch on `said.to == "vendor"`. |
| BF1 | **fixed** | `hearing.py`'s docstring calls the addressed say a slice simplification. It cites `npcs_and_sem.md` §5.2 and `boundaries.md` §4.4 B-13, and says nothing decides being addressed yet. Plan §3.4 says "a slice simplification of speech heard by all in earshot". playtests.md routes the open question to lesson 79. Residue in D3. |
| BF2 | **fixed** | `session1_forensics.md`, `session1_talk_pipeline.md` and `session1_maxim_search.md` are committed under `docs/design/reviews/slice2_build/`, and O199 cites them. The Maxim search names its commit and its terms. It reads `loop_perception.py::ADDRESSED_SOURCES`, `perception_agent.publish_arrival` (#1928) and `audio_localization.py`. It says it did not read `embodiment/percepts.py`. I checked that file at fb34a4b0d (`git show … \| grep -i "address\|speaker\|listener\|utter\|speech"`): the hits are naming utterances (Roy-5b) only, with no addressee. Lesson 79's "no addressee model in `src/`" therefore holds. |
| BF3 | **fixed** | Lesson 79 is 279 words, under the 500-word lesson budget. It carries the session 1 evidence, the Maxim finding at fb34a4b0d and the design's gap, and the generated index is updated. |
| BF4 | **fixed** | `npc.py`'s module docstring now lists the floor map, every fire's footprint and the refuge choice as oracle reads that the vendor doesn't perceive. |

## New findings

### D1 SHOULD-FIX `spikes/slice2/tests/test_slice2_sim_vendor.py::test_a_flame_over_the_stall_still_reaches_the_vendor`: the red gate's preconditions raise its own `raises=` type

The gate is `xfail(strict=True, raises=AssertionError)`, and two of its preconditions are bare `assert`s:
`assert sim.fire.kindle("dumpster") is None` and `assert … power_w() > 400e3, "a precondition: a grown fire"`. CLAUDE.md
("Known-broken behaviour gets a strict red gate") says: "a precondition the gate needs raises something other than its
`raises=` type". B34 tracks the same point.

Failure scenario: someone tunes `fuel.yaml` during week 3, say the dumpster's load or `growth_s`, so the forced fire
peaks under 400 kW. Or a change makes `kindle` refuse the dumpster. The precondition's `AssertionError` is then taken as
the expected failure, so the gate stays xfailed and green. It never reaches the flux bar. If the radiation fix then
lands, the gate does not flip, and the shielding defect looks held when nothing holds it.

The flee test's `[dumpster]` case has the same structure (`assert sim.fire.fuels[fuel].burning, "a precondition…"`),
but that test is not an xfail, so there it is harmless.

Fix (unverified): raise a type other than `AssertionError` for the two preconditions in the gate, for example
`if …: raise RuntimeError("a precondition: …")` or `pytest.fail(...)`. `pytest.fail` raises `Failed`, a
`BaseException`, which `raises=AssertionError` does not match. Then prove the gate by planting a 300 kW dumpster: the
gate should go red as a failure, not xfail.

### D2 NIT `spikes/slice/slice_server/intents.py::check_order`: a no-op that exists to keep the copied reader byte-equal

Slice 1's `check_order` is `del parsed`. It exists so the two `logbook.py` copies stay byte for byte equal, which
`test_slice2_copies.py` holds (B68), and `test_slice2_copies` passes. This is a deliberate choice, in line with B68's
earlier "keep one reader" decision, so it is not a band-aid. Two small costs remain:
- The docstring describes slice 2's rule ("Slice 2's pairs a say with its ask") inside slice 1's package.
- B68's record doesn't mention the new parser hook. A later fold that adds a slice 1 pairing rule to `parse` instead
  would get no warning from the equality test.

Fix (unverified): add one line to B68's "still open" paragraph saying that `intents.check_order` joins
`config.parse` and `intents.parse` as per-slice code that every committed log reads.

### D3 NIT `docs/plans/slice2.md` §3.4, `docs/lessons/79-*.md`: only the Maxim half of the addressee question is routed, and the plan line has no pointer

Lesson 79's consequence names two halves. The game needs a contract for who decides "addressed to me", and that
contract's owner would be `npcs_and_sem.md` §5.2. Maxim needs the listener's half. The lesson then says the verdict
carries only "a Phase 3 question to Maxim's `addressed=` (#1928) and floor-holding (C5) owners". playtests.md says
"still open … lesson 79". No playtests line, backlog row or roadmap row carries the game-side half to §5.2's owner. A
verdict written from playtests.md could file the Maxim ask and leave Overdrive's own `speak` contract silent, which is
round-1 BF1's failure scenario, one step later.

Two smaller points:
- Plan §3.4 says "a slice simplification of speech heard by all in earshot" with no link to §5.2 or B-13, so a reader
  of the plan can't find the contract it simplifies.
- The edited line runs to 175 characters, where the file's other lines wrap at 120.

Fix (unverified): one clause in playtests.md's open-question bullet naming both halves (the `speak` contract in
`npcs_and_sem.md` §5.2, and the Maxim ask). Add "(`npcs_and_sem.md` §5.2)" to plan §3.4 and rewrap the line. The plan
is at 2,228 words, so it has room for both.

## Checked, no finding

- **One owner for the pairing rule.** The rule is stated once, in `slice2_server/intents.py::check_order`'s docstring.
  The writer, `hearing.record`, holds it in code, and the reader enforces it. Slice 1's docstring points to it and
  doesn't restate it. The plan, lesson 79, playtests.md and O199 don't restate it. `check_order` belongs in `intents`:
  it is a judgment over parsed intents, and `logbook` stays the one reader that calls it.
- **Docs restating contracts.** `hearing.py`, plan §3.4 and lesson 79 each paraphrase §5.2/B-13 in one clause and cite
  it. That is a pointer, not a second copy of the contract. O196's edit is one parenthesis. O199 gained one citation.
- **Word budgets.** Plan 2,228 words (budget 2,500). Lesson 79: 279 (500). O199: 367 and O196: 294 (400 each). The three
  session 1 reports run 1,234 to 1,363 words and playtests.md 1,382, all under 3,000.
- **Separation of concerns.** `nav.Danger` bundles fires, distance and cost into one frozen key. That removes the
  parallel-argument lists and makes the field cache key exact. `Nav.reaches` reuses `field_for`. The checks in
  `Sim.__init__` stay at construction. Hysteresis `>` for the warn hold is a loader check (`config._check_hysteresis`).
- **Pins.** `TRACKS` and `FIELDS_AND_WAYS` are process guards against a silent rules change, and their comments name
  the bump procedure. They are not outcome bars, so B30 doesn't apply.
- **Bio-faithful framing.** The slice now says plainly that the player addressing speech is a simplification. Its
  oracle reads are listed. Lesson 79 records the evidence that a later pushback to Maxim needs, and its Maxim claim
  checks out at fb34a4b0d (BF2 row).
