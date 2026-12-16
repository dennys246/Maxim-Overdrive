# Round 1, Wire integrity: the third planning session's draft

**Tree:** `65502c6811b37c3f0844f3c8daa49abcef87c280` (staged, uncommitted) on `origin/main` `91120b1`. **Date:**
2026-12-12. **Reader:** Wire integrity (`docs/code_review.md`). **Read:** the full staged diff (the roadmap, the
README, the 14 briefs), `rules.md`, and the producers and consumers outside the diff named below. The 5b design was
read only at `.worktrees/bodies-design` (`reviews/bodies/README.md`, `bodies.md` §6.1, §7.3, §8), never edited.

## Contracts the diff touches

The diff changes no code. Its contracts are the claims briefs make about the tree and the format versions each
brief bumps; each row says what was checked.

| Contract | Producers | Consumers | Checked against |
|---|---|---|---|
| Wire protocol version (`messages.PROTOCOL = 0`) | 5b (if Q4 binary), K1 (frame `pose_um`, "carrier and version decided here"), step 7 | `replies.welcome`, `intent_log` header `protocol` (a `WORLD_KEYS` entry, checked by name at `Header.read`), `NetSession.PROTOCOL` in GDScript, `client/tests/fixtures/wire/` (all `"protocol":0`) | W-S2, W-S3 |
| Intent-log format version (`INTENT_LOG` v0, held by others) | SEM 5a half (per-lane typing), 5b (`bodies.md` §14: "intent log v1"), 6.0b (spec version in header), budget step under Q5 (b) | `Header.read`, `replay`, `tests/fixtures/replay/v0/alley.log` | W-S5, W-S6 |
| Record vocabulary (`intent_log.VOCABULARY = 0`, "the record kinds log v0 carries") | SEM 5a half (`agent_ready`, `agent_failed`), 5b (v1: `kindle`, `join`, `leave`), K1 (`shift`, "v2" in `kinematics.md` §3.4) | `Header.read` (exact equality) | W-S5 |
| Tick digest scheme (`tick_digest.SCHEME = "sha256/raw-1"`) | 5b (`bodies.md` §8: `sha256/raw-2`), content store ("a new scheme name") | header `tick_digest`, replay | W-S7 |
| Scene format (v1) | 5b (v2, items), K1, 6.0b, S1 | every repo scene, the golden's header `scene` entry | W-S6 |
| `actions.yaml` (v0) | 5b (v1), budget step (Q5 (a)), K1 | `ActionLimits`, header `content` | consistent: each brief says "take the next after whatever merged first" |
| `data/server/` (does not exist at base) | step 7 | the host's caps | W-S4 |
| Imagination budget (`imagination.DEFAULT_BUDGET`) | budget step | `applier.py:104`, `simulation.py:194`, `imagination.validate`'s default (`imagination.py:274`), `spikes/specgen/burn.py`, `score.py`, `spikes/specgen1c/parts.py` and two of its tests | W-S9 |
| Fuel view on the wire (`fire_solid.md` §5.6: "Step 7, after 6.0b") | step 7 | `client_objects.md` §3's decoders | W-S1 |
| Exit tests (claims about what is built) | each brief | the step session, the owner | W-S7, W-S8 |
| Brief claims about `src/` | the briefs | — | held: `Simulation.from_documents`, `NetClient.token_from_environment` (env var or the file it names), `environment._blas`, `Simulation.identity["budget"]`, `Recorder` absent from `server.py`, the `"glow"` key in `encoding.py`, `EMPTY_SEM` compared in `replay.py:63`, `_new_region` in `grid.py`, the bounds gate on `test_an_object_partly_outside_the_world_is_refused` (one `xfail` in the 12 lines above it), the 6.1b `ignite` red gate's test name, every refusal code the 6.0b and K1 exit tests name absent today, six CI jobs (`test.yml` 2×2 matrix, `golden`, `windows-shaders`), the merge shas of #110, #111, #112, #114, #117, #120 |

## Findings

### W-S1 SHOULD-FIX: step 7 can start before 6.0b, but its item 5 needs the fuel store

`docs/plans/next_steps/7_protocol.md::Start` and `docs/design/reviews/planning_3/README.md::The step order` (row
12), and the roadmap's step 7 row.

**Defect.** Step 7's trigger is "5b's code, the content store and the imagination budget step have merged". Its
scope item 5 builds the fuel tables and fuel view, which `fire_solid.md` §5.6 says "Step 7, after 6.0b, builds", and
the join cap "counting fuel" needs 6.0b's world limits. 6.0b and the content store both start after 5b's code and
run beside each other (question 6), so the content store can merge first and fire step 7's trigger with no
`FuelStore` in the tree.

**Failure scenario.** The content store merges; step 7 starts and reaches item 5. Either it stops mid-step, or it
encodes fuel tables from a reserved, empty store (6.0a's reserved tables), shipping a wire format no producer fills:
capability, not a caller (CLAUDE.md, "A fix ships with a caller"). The README's "critical path" text then holds
only by luck of merge order.

**Fix (unverified).** Add 6.0b to step 7's trigger in the brief, the README row and the roadmap row, or state that
item 5 (or part 7c of the suggested cut) waits on 6.0b.

### W-S2 SHOULD-FIX: K1 may bump the protocol, but no brief owns that bump end to end

`docs/plans/next_steps/k1_shift.md::Scope` item 4, `::Files you may touch` and `::Version collisions`;
`7_protocol.md::What depends on the 5b design's question 4`.

**Defect.** K1 decides the frame's `pose_um` "carrier and version" (`kinematics.md` §6). If that is a wire change,
it is a protocol bump. K1's files include `src/simcore/protocol/` but not `client/addons/engine/net/` (where
`NetSession.PROTOCOL` and the decoders live), `client/tests/fixtures/wire/`, or `scripts/wire_fixtures.py`. Its
"Version collisions to expect" lists scene, `actions.yaml` and vocabulary, not the protocol. Step 7's second branch
says "yours is the one protocol bump", which is false if K1 bumped first.

**Failure scenario.** K1 adds `pose_um` to the frame and bumps `PROTOCOL` to 1 in Python. The Godot client still
sends and expects protocol 0, `hello` is refused `bad_version`, and the Python and GDScript decoders of the same
bytes diverge (a Mirror contract). Or K1, unable to touch `client/`, puts the pose in a JSON side field without a
bump, and the client meets an unknown key. Step 7 then builds on "the one bump" and takes a number already used.

**Fix (unverified).** In K1's brief, either add the client's net files, wire fixtures and `wire_fixtures.py` to its
files and the protocol to its collision list, or say the carrier goes on step 7's `tick` and K1 changes no wire.
Step 7's branch text then reads "take the next protocol version after whatever merged".

### W-S3 SHOULD-FIX: step 7's protocol bump breaks the committed replay golden and the v0 wire fixtures, unsaid

`7_protocol.md::Scope` item 3 and `::Files you may touch`.

**Defect.** The intent log header records `protocol` (`intent_log.py:203`), it is a world key (`WORLD_KEYS`), and
`Header.read` refuses any other value by name (`intent_log.py:167`). So any protocol bump makes
`tests/fixtures/replay/v0/alley.log` unreadable, and `tests/test_replay.py::test_the_golden_is_the_scripted_session_recorded_on_linux`
requires its re-record on CI's Linux image (O152 (4)). The budget, chemistry, content store and K1 briefs each say
this for their own header change; step 7's doesn't. Nor does it say that `client/tests/fixtures/wire/` (every
fixture `"protocol":0`) stays committed as the refused old version (CLAUDE.md, "Old fixtures stay committed").

**Failure scenario.** Step 7 bumps the protocol, re-records the golden on a Mac to make the replay tests green, and
`test_the_golden_is_the_scripted_session_recorded_on_linux` fails on CI; or the session regenerates the wire
fixtures in place and loses the protocol-0 refusal fixture, so a v0 client is no longer proved refused.

**Fix (unverified).** Add to item 3: the replay golden re-recorded on CI's Linux image with the break named
(`sim_core.md` §12), and the protocol-0 wire fixtures kept and refused by version, with a test.

### W-S4 SHOULD-FIX: step 7 reads a new data directory with no file gate in its files

`7_protocol.md::Scope` item 2 and `::Files you may touch`.

**Defect.** Item 2 reads session and guest caps from `data/server/`, which doesn't exist at base. Only the file
gates read input (`scripts/lint_inputs.py::INPUT_GATES`: `adapters/loaders.py` and `host/server.py`). The files list
omits `src/simcore/adapters/loaders.py` and `scripts/lint_inputs.py`, and the brief names no format, version,
golden fixture or gate row for the new file, all of which CLAUDE.md requires of every data file.

**Failure scenario.** The session writes a YAML read in `simcore/host/` or `maxim_overdrive/`; `check_inputs` fails,
and the only in-scope fix is outside its files, so it stops or reads the caps unversioned.

**Fix (unverified).** Add `adapters/loaders.py` (and, if a new gate, `scripts/lint_inputs.py`) to the files, and to
item 2: "a versioned `Format` for `data/server/`, with a gate row, a refusal test and golden fixtures under
`tests/fixtures/formats/`".

### W-S5 SHOULD-FIX: the SEM 5a half bumps two version numbers other documents already spend

`sem_5a_half.md::Scope` items 2 and 6; `k1_shift.md::Scope` item 4.

**Defect.** `intent_log.VOCABULARY` counts "the record kinds" a log carries (`intent_log.py:58`). Item 6 adds two
record kinds (`agent_ready`, `agent_failed`), which is a vocabulary bump, and item 2 an `intent_log` version bump.
The 5b design states "vocabulary v1 … and `intent log` v1" with a fixture at "intent log v1 whose only difference …
is `vocabulary: 0`" (`bodies.md` §6.1, §14), and `kinematics.md` §3.4 makes `shift` vocabulary v2. The SEM half
lands before 5b's code (question 3), so it takes v1 of both, yet the brief says only "refused in a v0 log by
version", not which version, nor that 5b's and K1's numbers move. K1's brief hardcodes "vocabulary v2".

**Failure scenario.** The SEM half ships vocabulary 1 = v0 + agent records. 5b's code builds `bodies.md` as written:
vocabulary 1 = v0 + `kindle`, `join`, `leave`. A log from the SEM build and a log from the 5b build both say
`vocabulary: 1` with different record sets; and K1 writes v2 when the next free number is v3.

**Fix (unverified).** The SEM brief names the vocabulary bump and both versions it takes, and tells the 5b design
session (it is open) that its v1s become v2s; K1 says "the next vocabulary version", not "v2".

### W-S6 SHOULD-FIX: 6.0b says the replay goldens stay unchanged while bumping two header entries

`6_0b_fuel_objects.md::Scope` items 4, 5 and 7.

**Defect.** Item 7 carries `fire_solid.md` §6's "No fuel → 5a's replay goldens unchanged". Items 4 and 5 bump the
`intent_log` version and the scene version (repo-only: every scene rewritten, the old refused). The scene's
version and digest are a world key of the golden's header, so the golden can't stay unchanged. The brief never says
re-record on Linux and name the break, as the K1, budget, chemistry and content store briefs do.

**Failure scenario.** The session reads item 7 literally, finds the golden refused as a content mismatch, and either
treats it as its bug or keeps the old scene version for the golden; or it re-records off CI.

**Fix (unverified).** State item 7 as "the per-tick digests of a fuel-free run are unchanged" and add: "the replay
golden's header changes (scene, log version); re-record it on CI's Linux image (O152 (4)) and name the break".

### W-S7 SHOULD-FIX: exit-test lines that pass at base or at the step's own trigger

`6_1b_torch_pilot.md::Exit test`, `7_protocol.md::Exit test`, `content_store.md::Exit test`, and the `-k` lines of
`6_0b_fuel_objects.md`, `6_1_solid.md`, `k1_shift.md`, `sem_5a_half.md`, `content_store.md`, `8_tile.md`.

**Defect and evidence.**
- 6.1b line 3, `! grep -rn 'xfail' tests/test_act_validation.py | grep -qi 'ignite'`: `grep -rn 'xfail'` prints only
  the `@pytest.mark.xfail(` lines (320, 369, 853); the reasons are on later lines, so `ignite` never matches.
  **Verified:** I ran it at base; it passes with all three red gates in place.
- Step 7 line 1, `grep -rqn 'intent_result' src/simcore/protocol/`: matches `messages.py:13` and `:54` (comments)
  today.
- Content store line 2, `t.SCHEME != "sha256/raw-1"`: the step starts after 5b's code, and `bodies.md` §8 moves the
  scheme to `sha256/raw-2`, so it is true before the store writes a line.
- `-k` filters match module names too: `fuel` selects `tests/test_fuel_catalogue.py`, `solid` and `shift`, `lane`,
  `provenance` and `leak`, `golden` all select existing passing tests (for example
  `test_a_slight_shift_everywhere_passes_and_a_larger_one_fails_the_mean`,
  `test_the_network_lane_contract_keeps_the_server_off_the_world`, `test_a_value_without_its_provenance_is_refused`,
  `test_the_golden_image_pins_every_input`). Found by `grep -rhoE 'def test_…' tests/`.

**Failure scenario.** A step that skips the work its exit test names (the content store's scheme, the protocol's
`intent_result`, every new `-k` test) prints a green exit test in its PR body, which `rules.md` ("Hand-off") makes
the evidence the owner reads.

**Fix (unverified).** Replace each with a check that fails today and at the trigger: 6.1b,
`! grep -n -A4 'mark.xfail' tests/test_act_validation.py | grep -qi 'ignite'` (or name the gates); step 7, a grep
for the message's encoder or registry entry; the store, `SCHEME` against the scheme on `main` at the step's base;
each `-k` line with a named test file or node ids, or a count check against the base.

### W-S8 SHOULD-FIX: Phase 1's exit test doesn't measure the exit script

`8_tile.md::Exit test`.

**Defect.** The exit test checks that something under `client/` mentions `NetClient`, that an `update_goldens.sh`
exists, `godot_check`, and `-k 'exit or golden or cutaway'`, which already selects passing golden tests at base
(W-S7). Nothing checks that the exit script exists, that it drives the host over the socket (the shipped path,
scope items 1, 2 and 4), or that `main.tscn` calls `NetClient.open` with the host's address.

**Failure scenario.** A part cut as 8a ships `main.tscn` with a `NetClient` node and the update script; the exit test
passes; the roadmap's Phase 1 exit row reads as met on a branch with no exit script.

**Fix (unverified).** Name the exit script's test file and require it in the pytest line; grep `NetClient.open` (or
the launcher's call) in the game scene; run the exit script once under `MAXIM_OVERDRIVE_GODOT=1` against a launched
host.

### W-S9 SHOULD-FIX: the budget step leaves two readers of the code constant

`imagination_budget.md::Scope` items 3 and 4 and `::Exit test`.

**Defect.** `imagination.validate`, the spec generator's validator, defaults `budget: Budget = DEFAULT_BUDGET`
(`imagination.py:274`). The exit test greps only `applier.py` and `simulation.py`, so this `src/` reader survives,
against item 3's "no `src/` reader" and the one-job sentence ("the one value … the spec generator's validator all
read"). Item 4 lists three spike files; `spikes/specgen1c/tests/test_specgen1c_view.py` and
`test_specgen1c_parts.py` import it too, the latter asserting `DEFAULT_BUDGET.max_primitives == 32`.

**Failure scenario.** A spike calling `validate(grid, spec, origin)` keeps judging against the code value after the
data file changes; the corpus test still passes because the values are equal today, so the split shows only when the
data moves. The two unlisted test files turn the exit test's `spikes/` grep red mid-step, inside files stage 1c (#128)
is still running.

**Fix (unverified).** Add `imagination.py`'s default to item 3 and `src/simcore/core/imagination.py` to the exit
grep; list the two test files in item 4 and in the "tell both sessions" sentence.

### W-N1 NIT: step 7 assigns TP11's tick refusal, which the 5b design doesn't tie to Q4

`7_protocol.md::What depends on the 5b design's question 4`.

**Defect.** Under "5b waited for `tick`", the brief gives step 7 "the refusal of a tick past 2³² − 1". `bodies.md`
§7.3 states that refusal unconditionally (`Simulation.step` refuses), outside the "open (review Q4)" line. The
brief decides part of an answer the design doesn't make conditional.

**Failure scenario.** 5b builds the refusal under either answer, and step 7 builds it again in another layer.

**Fix (unverified).** "TP11's tick refusal: as the 5b design leaves it" in both branches.

### W-N2 NIT: step 9 doesn't say whether a segment's header names its save

`9_save_v0.md::Scope` item 7 and `::Files you may touch`.

**Defect.** The header carries `root_id` and `segment` (`intent_log.py:146`) but nothing naming the save a segment
opens from; the brief's files omit `intent_log.py`. If the save's digest must be in the header, that is a log
version bump the brief doesn't list.

**Failure scenario.** Segment k+1 is replayed against the wrong save, caught only at its first tick digest
(`checklists.md` line 561), and the report can't say which save was meant.

**Fix (unverified).** Say in item 7 whether the header gains a save reference; if so, add `intent_log.py` and the bump.

### W-N3 NIT: the SEM half's exit test checks replay's spelling, not the recorder's slots

`sem_5a_half.md::Exit test`.

**Defect.** `! grep -n 'EMPTY_SEM)' replay.py` passes with any respelling; `recorder.py:49` writes
`dict(EMPTY_SEM)`, and item 4's filled slots aren't checked on the writer.

**Failure scenario.** Replay compares against the world's slots, the recorder still logs nulls, and every replay
reports a difference the test then treats as expected.

**Fix (unverified).** Add a test that a recorded header's SEM slots are non-null and equal the replaying world's.

## The 5b dependency

Each of the 6.0b, step 7 and step 8 briefs states both answers to the 5b design's Q1 and Q4 without choosing, and the
README's question 2 gives no recommendation, matching `reviews/bodies/README.md`. The one place a branch decides more
than the design does is W-N1.

## Counts

BLOCKER 0, SHOULD-FIX 9 (W-S1 to W-S9), NIT 3 (W-N1 to W-N3).
