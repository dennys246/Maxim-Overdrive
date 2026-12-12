# Step 6c's review: the intent log, replay and the first golden

The step's brief is `docs/plans/next_steps/6c_intent_log.md`; the rules every step follows are
`docs/plans/next_steps/rules.md`. The diff reviewed is `phase1/intent-log` against `origin/main`.

## Lenses

Executor, Architecture, Wire integrity, Trust boundary (a log is a format other people hold), Determinism and replay,
and Bio-faithful integration (the `invocation` slot and the reserved SEM header slots). Each reads independently;
their reports are kept here verbatim, one file per lens and round.

## The stop rule (written before round 1)

- One round, then one delta, then stop (the brief's rule).
- A BLOCKER or SHOULD-FIX is folded. If a fold changes text or code, one delta round reads only that fold's diff, and
  no round follows it. A BLOCKER the delta round finds goes to the owner for a ruling, not to another round.
- A NIT is the author's call: fixed in a fold or left. Either way it is recorded here with its reviewer's trigger, and
  it becomes a backlog row only if it is a rule waiting for a check (O80).
- Reviewers, not the author, set each finding's status (O25).

## What the author flags for the reviewers

- **The header's world part comes from the simulation.** A first draft computed it in `simcore.host` from the scene
  and the law tuple, which broke the skip-layer import contract. `Simulation.identity` (spacing, truth constants, law
  tuple, digest scheme, registry and budget digests) and `scene_identity` now live in the core; replay compares the
  log's world part with the one the documents and the simulation it is handed give.
- **Two header entries the owner's proposal didn't list** (O123, marked as the author's): `dx_um` and `first_tick`.
- **`cadence` is a `WireName`, not a closed choice,** so the host doesn't import `law`; the identity comparison
  refuses any value the simulation doesn't produce.
- **No shipped caller yet.** `Recorder` and `replay` are called from tests; the host loop that records a live session
  is step 7.
- **An environment mismatch is reported, not checked.** `boundaries.md` §6.3 promises an outcome-class check on a
  mismatch; nothing measures it yet, so `Replay.exact` is false and the golden test asserts digests only on its
  recording environment. Whether the golden replays digest for digest on CI's Linux runners is unmeasured.
- **`refusal.codes` restates at 8,** up from 6, because the generated owner lists every code and `fire_solid.md`'s
  per-gate lists became visible (owner, 2026-12-07).
- **The submit-and-step defaults** (`observed_tick` = apply − 1, `issued_tick` = apply) exist so records built
  without a client's timing stay valid; the client protocol layer fills them at step 7.

## Round 1's fold (the author's claims; the delta round sets each status)

The owner ruled on the two BLOCKERs and four of the SHOULD-FIXes (O152, amending O123). Each line is what the author
claims the fold did, with the test that holds it.

- **Executor B1, Architecture A1, Determinism S4** (the world isn't bound to its documents): `simcore/core/inputs.py`
  reads each document by its format, judges the fuel tables and returns their identity; `Simulation.from_documents`
  keeps it, `restore(documents=)` refuses a checkpoint's other material table or limits (`content_mismatch`), and
  `identity` raises on a world built without them. `test_replay.py` (other documents refused, no identity),
  `test_inputs.py` (every rejection path).
- **Architecture A2, Executor N4, Determinism N2 and N3:** `build` reads every document, recipes sorted by name;
  `test_inputs.py::test_the_recipe_set_is_named_by_its_content_not_its_order`. Found while folding: the branch's
  `loaders.read_document` and `read_recipe_documents` returned documents already read (version stripped), which
  `build` refuses; `read_document` is gone and `read_recipe_documents` returns documents as parsed.
- **Determinism B1, Executor S2, Architecture A5** (the golden): recorded in ubuntu:24.04 (linux/amd64) on the locked
  stack (O152); two recordings matched byte for byte. Digests are asserted wherever every bit entry matches; on CI's
  Linux job the image's entries must match, and `cpu_features` may differ, because GitHub's runners vary their CPU.
  Measured under emulation with `NPY_DISABLE_CPU_FEATURES`: X86_V2 and X86_V3 give equal digests on all 14 ticks;
  X86_V4 is unmeasured. So on an AVX-512 runner the test reports and does not assert.
- **Architecture A3, Wire S1, S4** (budgets): `simcore/host/recorder.py` round-trips each line through its reader
  within 1 MiB and refuses a tick that could pass 64 MiB before logging or stepping anything. The reader's time on
  a hostile file is a known gap (`a-hostile-intent-log-holds-its-reader-for-minutes`, measured again after the fold).
- **Architecture A4, Bio-faithful BF1, Determinism N6, Wire N4 (half):** `engine` leaves the world part, and the SEM
  slots are a reported part (`Replay.sem`). `protocol` stays in the world part, so replay refuses another protocol.
- **Architecture A6:** the tile §3.4 references are repointed to `refusals.py` and `generated/refusals.md`.
- **Architecture A7:** checklist "Step 7" has an item to build the host's world with `from_documents` and step it only
  through `Recorder`.
- **Architecture A8, Wire N5:** sim_core §14 states the tick line's keys, the digest's text form and both budgets;
  boundaries §6.2 says `apply_us` is below `tick_us` and v0 has no audit field.
- **Architecture A10:** the header builder moved to `recorder.header_of`.
- **Architecture A11:** contracts.md is back to 666 words (main: 667).
- **Bio-faithful BF2, Executor S1:** a `host-reaches-no-maxim` import contract over the log, its writer and replay
  (indirect imports checked). An indirect plant through `strict_json` turned it red; lesson 54 records why the
  run-time block alone can't hold the claim.
- **Bio-faithful BF5, BF6:** checklist "Step 5a" names the reserved slots; lesson 54 is used.
- **Determinism S1, Executor N2:** `Replay.exact` is false while any tick is unchecked.
- **Determinism S2, Executor S5:** an unpublished tick whose raise reproduces is a match; the reverse case is
  compared too.
- **Determinism S3, Executor S4:** the recorder closes the log when its world is stepped around it, and while a tick
  is in flight, so an interrupt leaves it closed (`RuntimeError` on the next step).
- **Determinism S5, Wire N3:** the environment gains `os` (macOS release, or the C library's on Linux), an empty
  `PYTHONHASHSEED` is unknown, and `BIT_ENTRIES` names what changes bits.
- **Executor S3, Trust NIT 2:** `issued_tick` alone defaults `observed_tick` to `issued_tick − 1`.
- **Trust S1:** every refusal names its line. **Trust S2:** lines are read one at a time (bare newlines: refused at
  line 1, under 0.1 s, no memory added). **Trust NIT 1, Executor N1:** a line must be the one form its value writes.
  **Trust NIT 3, Executor N3:** the unreachable handler is gone. **Trust NIT 4:** a property test edits a recorded
  log past its header; reach counted at 280 of 300 refused past line 1, 13 read whole. A planted `KeyError` turned it
  red.
- **Wire S2:** `raised_name` makes a class name a wire name. **Wire S3:** `.gitattributes` pins LF on the format and
  replay goldens.

**Left, with the author's proposed triggers** (the delta round confirms or replaces them):

- **Wire N1** (a torn last line refuses the whole log): step 9, when a save resumes from a crashed session's log.
- **Wire N2** (`-0.0` reads back as `0.0`): step 7, when client positions first reach a record.
- **Determinism N1** (a raise is matched by class name only), **N4** (a raise between the window's commit and the
  clock's advance would be logged `rolled_back`), **N5** (frames lag by one after an unpublished tick): step 9, whose
  checkpoint from a replay is the first consumer of each.
- **Bio-faithful BF3** (`observed_tick` defaulted, not measured) and **BF4** (which receipt version): the SEM 5a half,
  which fills the slots and the client timing.
- **Architecture A9, A12, A13** (identity's shape; class stages not held by a test; types that admit what never
  happens): A12 at the next refusal code added, A9 and A13 at step 7's host.
- **Architecture A14:** record only.

Ids: O123 and lesson 54 are used. O152 is new (the next free id on `origin/main` at the fold); B56 and B57 are
released.

## The delta round and its fold (the author's claims; no round reads this fold)

The delta round's reports are the `delta_*.md` files, with each finding's status as its reviewer set it. The round
found two BLOCKERs, which went to the owner (O153, amending O152 and O102). By the stop rule no round follows, so the
statuses below are the author's claims, each with the test or plant that holds it.

- **Architecture D1, Determinism NS1, Executor S1** (a restored segment names documents it wasn't built from): a
  checkpoint carries its run's `Identity`, and `restore` inherits it or refuses `content_mismatch` on any differing
  entry (O153 (1)). This also corrects round 1's claim above that restore checked "material table or limits": it
  checked the action limits only (Executor N1). `test_replay.py` refuses each of five other documents by name; with
  the old two-document check planted back, the chemistry, scene and world-limits cases go red, and without
  inheritance the inheritance test does.
- **Architecture D2:** `Identity` is a frozen value, and `identity` returns fresh dicts (`test_inputs.py`).
- **Determinism B1** (CI's image moved to 26.04): CI's Linux is pinned and the golden re-recorded there (O153 (2));
  26/26 replay tests pass in the container with `GITHUB_ACTIONS=true`, and two recordings are byte-identical.
  `test_the_golden_is_the_scripted_session_recorded_on_linux` ties the golden's `os` to `test.yml`'s pin.
- **Determinism NS2:** the unbuilt outcome-class check is the known gap
  `replay-across-environments-checks-no-outcome-class`. **NN1, Executor N2:** the docstrings no longer say the test
  reports, and state the runner's CPU half as unmeasured. **NN2, Executor N5:** a lock regeneration re-records the
  golden; 3.14 was measured on the earlier recording only. A lock move changes bit entries, so B66 stays open (O153).
- **Bio-faithful D1:** `simcore.host.environment` is in `host-reaches-no-maxim`; a plant there breaks it.
- **Trust A, Executor S2, S3, N3:** the one-form checks, the issued-only default, the early close, every refusal
  naming its line and line-by-line reading each have a test; each was planted red. **Trust B:** the property test
  edits typed values past the parser (reach in its docstring). **Trust NIT A:** the trailing-newline refusal names its
  line. **Trust C, NIT B:** Step 7's checklist item derives the read budget, and the gap states its method.
- **Wire N4's half:** `Header.read` refuses another `protocol`. **D1:** `raised_name` maps `"` and `\`, and the
  escaped tick line fits `_TICK_LINE_BYTES` (tested). **D3:** the line goldens are read through the file gate and the
  strict decoder, and the goldens are `-text`.
- **Executor N4:** every `_os` branch is tested by monkeypatching `platform`.
- **Architecture D3, D4, D6:** CLAUDE.md's layout names `recorder.py` and `core/inputs.py`; `MAX_LOG_BYTES` cites
  sim_core §14; kinematics names `refusals.py`, and generation_harness's class column reads as planned.

**Carried to checklists** (the reviewer's triggers): Step 7 takes Wire N1, N2, D2, BF3, A9, A13, the `_blas` bound and
the read budget; Step 9 takes Determinism N1, N4 and N5; Step 5a's SEM half takes Bio-faithful D2, D3 and BF4; 6.1
takes A2's residual (the catalogue judged, then dropped).

**Left:** Architecture D5: the fold cut two passages to pay the design budgets, boundaries §6.1's TB-N4 fairness
bullet (its finding stays in `reviews/boundaries/trust_boundary.md`) and sim_core's pointer to the Step 5a SEM rows
(the checklist holds them). Architecture D7: `core/inputs.py` beside `fields.INPUTS`; CLAUDE.md's layout tells them apart, and a
rename waits for a reader to trip on it. A12 at the next refusal code; A14, record only.

Ids: O153 is new. No lesson or backlog row is added.
