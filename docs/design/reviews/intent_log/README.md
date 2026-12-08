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
