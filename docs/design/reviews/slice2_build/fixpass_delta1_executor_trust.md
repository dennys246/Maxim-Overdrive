# Slice 2, O199 fix pass, delta round 1: Executor and Trust boundary

Reader: one independent reviewer, lenses Executor and Trust boundary (`docs/code_review.md`). Diff: 302b0c1..25045a6
(`<scratchpad>/delta1.diff`), read against 25045a6's commit message. Tree: `<export>`, a `git archive` of 25045a6 with
the sealed set excluded at archive time.

Method: `slice2_server.__file__` and `slice_server.__file__` resolve inside `<export>` from its root (the slice
conftests put their own `spikes/` directory first). A pristine copy of the export was taken before any plant. Every
plant was one exact replacement, run on the fast tier with `-x`, then restored from the pristine copy and compared
with `cmp` (all identical). At the end `diff -rq` of the export against the pristine copy shows only a `.hypothesis`
directory the test runs made. `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`, HOME and XDG under `<scratchpad>`.
Nothing was written to the worktree. Note for the author: the worktree had uncommitted changes when I looked
(`server.py`, `__init__.py`, `test_slice2_sim_vendor.py`, `slice/intents.py`, docs). They were not mine, and this round
did not review them.

Suite, as instructed (`MAXIM_OVERDRIVE_ALL_TIERS=1`, `-n 4`, `spikes/slice/tests spikes/slice2/tests
tests/test_playtest_logs.py`): **1028 passed, 1 xfailed** in 60 s.

**Counts: 0 BLOCKER, 1 SHOULD-FIX, 2 NIT (new).**

## Round-1 findings: status read from the tree

| Finding | Status | Evidence |
|---|---|---|
| EX1 | **fixed** | `Sim.__init__` now asks `Nav.reaches(stall, Goal(point=spot))` for each spot. `test_a_vendor_spot_with_no_route_is_refused` has five cases: stall_y 3.25 (my probe), each refuge at (1.225, 3.225), and each refuge inside a solid. Each free-point case checks its precondition (`blocked` is false). Plants: route check removed RED (stall and far-spot cases); route check for the stall only RED (both refuge cases); `reaches` always true RED; solid check removed RED. Caveat: see NIT N2. |
| EX2 | **fixed** | `test_words_out_of_earshot_are_counted_said_and_not_heard` (new in this fold; the message's "which the reviewer's 302b0c1 lacked" means that). M11 replanted, every say counted as heard: RED. |
| EX3 | **fixed** | Replanted: M5 RED (`test_the_fire_it_walks_to_douse_does_not_push_its_route_off`, whose precondition is that the band changes the step), M7, M8, M9, M15 RED (`test_the_field_and_the_steering_are_pinned`), M10 RED (`test_each_walk_of_the_vendor_is_pinned[stall]`), M3 RED (the new equal-hold refusal case). These guards are digests, so they see a change but don't say which mechanism broke. The pins' comments say so and give the repin procedure, which is enough for a NIT. |
| TB1 | **fixed** | `intents.check_order` is called from both slices' `logbook._check_intents`. Slice 1's version is a no-op by design: it logs no pairs. Its rule (each heard say to the AI is followed at once by an ask, and an ask follows nothing else) is exactly what `hearing.record` and `server._hear` write, both appended contiguously to `_pending`. The crash path and the dropped-at-close path keep or drop whole ticks, so they never split a pair. Plants: no refusal RED; ask without a heard say allowed RED; heard say without an ask allowed RED; `heard` ignored RED; `to` ignored RED; slice 2's reader not calling it RED (also caught by the B68 copies test); slice 1's reader not calling it RED (copies test); the writer putting the ask first RED (`test_words_under_the_camera_reach_the_ai_...`, so writer and reader are held to agree). The refusal text is a fixed string and echoes no input. The act is not checked against the words, and the reason holds: redaction blanks them. |
| TB2 | **rejected** (the author's reason accepted) | Every intent is logged as the client sent it (`server._tick` logs `raw` for each pending intent), and the reader re-parses each one with the same `parse`. `parse_client` has already held a say to exactly `{type, text, to}`. A say-only writer would make the say the one exception to the pattern. No defect is left: the logged copy is never trusted unparsed. |

## New findings

### N1 SHOULD-FIX `spikes/slice2/tests/test_slice2_sim_vendor.py::test_a_flame_over_the_stall_still_reaches_the_vendor`: the strict red gate's preconditions raise its own `raises=` type

The gate is `xfail(strict=True, raises=AssertionError)`, but its preconditions are plain `assert`s:
`assert sim.fire.kindle("dumpster") is None` and `assert ...power_w() > 400e3, "a precondition: a grown fire"`. Each
of them raises `AssertionError`. CLAUDE.md (red gates, B34) says "a precondition the gate needs raises something other
than its `raises=` type". The way it fails here: a change to the fire's growth, the kindle, or `burning_s` stops the
dumpster reaching 400 kW. The gate then fails at the precondition, counts as the expected failure, and stays green.
It never reaches the flux bar it names, and the AR1 gap it holds for the verdict quietly stops being measured.

Proved: plant X1 (the `burning_s = 1e6` line removed, so the fire never grows) gives **1 xfailed**, green. Fix
(**verified**): make each precondition `if not ...: raise RuntimeError("a precondition: ...")`. With plant X1 in place
that gives **1 failed** (X2). Unplanted it is still **1 xfailed** (X3). Apply the same change to the kindle assert.

### N2 NIT `spikes/slice2/slice2_server/nav.py::Nav.reaches`: the "from its stall" half has no case

`reaches` makes two checks: the goal's square is standable, and the stall's square is connected to it. Plant N5
replaces the start with the goal point, which reduces it to "the goal square is standable". It stays **green** on the
whole fast tier (629 passed). The shipped alley has no isolated standable pocket
(`test_every_standable_square_reaches_each_place_the_vendor_goes` proves that), so no case can reach the second half
without its own cells. That half is what the refusal message claims ("has no route from its stall"), and a solid
added later could make a pocket. Fix (unverified): one `Nav` case on synthetic `Cells` with a walled-off standable
pocket, asserting `reaches` is false from outside it and true from inside.

### N3 NIT `spikes/slice2/slice2_server/npc.py::decide`: nothing shows `danger_steps` is read from the data

The fold moved `danger_steps` into `npc.yaml` so that "a session's log carries them and replays on them" (`nav`'s
docstring, DR1). Plant N2, `decide` hard-coding `6` in place of `int(p.danger_steps)`: **green** (629 passed).
Every pin runs at the shipped value of 6. Plant N3 (hard-coding `1`) is red, so the pins hold the value but not where
it comes from. The way it fails: session 2 tunes `danger_steps` in `npc.yaml`, the log records the new value, and the
vendor walks exactly as before, so the tuning log is wrong without anyone seeing it. Fix (unverified): one `decide`
case at a non-shipped `danger_steps`, for example `NpcParams` replaced with 1, from the same place as
`test_the_fire_it_walks_to_douse...`, asserting the command differs from the one at 6.

## Other checks that held

- The message's claims: four damaged-log cases, each refused by name; the ask-stripped log is refused, where before
  it only mismatched; the equal warn hold is refused; `danger_steps` must be a whole number (plant: check removed,
  RED). `danger_steps * STRAIGHT` with the scale dropped is RED (field pin). All hold.
- The B68 pair: `logbook.py` in the two slices is still one reader once the names are folded, and a change to either
  copy alone turns `test_slice2_copies.py` red, as shown above.
- `Sim.__init__`'s spot checks against hostile data: points off the grid or at its edges (0, 0), (0.01, 2), (13.9, 2),
  (30, 2), (0.8, 30) are all refused by the solid check before `_square`'s clamp is reached. `reaches` builds its
  fire-free field once, in a cache keyed apart from the walking fields. That cache is not in the digest.
- Cross-platform note, not a finding: `TRACKS` hashes 300 ticks of the vendor's doubles, with the fire's flux on the
  path. The committed-log replay MATCH tests already depend on that being bit-identical on CI's Linux. Read the
  macOS and Linux prepush jobs after the push before calling this ready.

## Plants (fast tier, each restored and checked with `cmp`)

| # | Plant | Result |
|---|---|---|
| EX1a–d | no route check / stall only / no solid check / `reaches` always true | RED ×4 |
| EX2 | every say heard | RED |
| TB1a–h | no refusal / either direction allowed / `heard` ignored / `to` ignored / slice 2 or slice 1 reader skips it / writer puts the ask first | RED ×8 |
| M5, M7, M8, M9, M10, M15, M3 | round 1's EX3 set | RED ×7 |
| N1 | danger steps not scaled by `STRAIGHT` | RED |
| N2 | `decide` hard-codes 6 | **GREEN** (N3) |
| N3 | `decide` hard-codes 1 | RED |
| N4 | no whole-number check | RED |
| N5 | `reaches` ignores its start | **GREEN** (N2) |
| X1 | the red gate's fire never grows | **GREEN, xfailed** (N1) |
| X2 | X1 with the proposed fix | RED (fails, not xfails) |
| X3 | the fix alone | xfailed, as it should be |
