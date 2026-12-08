# Step 6c round 1: Architecture

Diff: `git diff origin/main..HEAD` on `phase1/intent-log` (HEAD `bfe5365`). Read: the charter's Architecture row,
the 6c brief, the review README, CLAUDE.md, `boundaries.md` §2.2, §6.2, §6.3, `sim_core.md` §12, §14, and every
changed source file. Ran: `lint-imports` (11 kept, 0 broken), `scripts/lint_standards.py --base origin/main`
(PASS), `pytest tests/test_intent_log.py tests/test_replay.py tests/test_refusals.py tests/test_formats.py`
(1874 passed). Two experiments ran against the tree: a script run with the worktree's code, read-only, and a planted
copy made with `git archive`. Both are described where they are used.

## Findings

### A1 BLOCKER: `src/simcore/host/replay.py::replay`, `::header`, `src/simcore/host/intent_log.py::Recorder`: a content mismatch between the documents and the simulation is not refused. It is reported as a physics divergence

**Defect.** The header's world part is assembled by `replay.world(documents, simulation)`. The scene entry and
`content` come from `documents`. Only `dx_um`, `config`, `laws`, `tick_digest`, `registry` and `budget` come from
`simulation.identity`. Nothing ties the `Simulation` handed in to the `WorldDocuments` handed beside it. `replay`
takes both as independent arguments, and so do `header` and the `Recorder` that writes `header`'s output. So the
scene and every material document named in the header are a claim about what the caller passed, not about the world
being stepped. The `WorldDocuments` docstring says "the header digests these documents and the simulation is built
from them, so the two can't disagree". That holds only when the caller happens to use `WorldDocuments.simulation`.
`boundaries.md` §6.3 says "A content mismatch is refused, loudly". The API doesn't keep that rule. `Recorder`
checks only `first_tick` and `config` against the simulation, not the rest of the world part.

**Failure scenario (verified).** I ran a script from the worktree with `PYTHONPATH=.`, reusing `tests/_log.py`. It
recorded the scripted session, then built a simulation from documents whose wood conductivity was doubled:
- `replay(log, build(changed), documents(), ...)` was **not refused**. It returned
  `Replay(ticks=10, first_difference=10, ...)`.
- It also recorded with `header(documents(), build(changed))` and a `Recorder` over the changed simulation, then
  replayed with the true documents. Same result: `first_difference=10`.

Either way the log reports "tick 10 diverged". That is the verdict a law change gets (compare
`test_replay_names_the_first_tick_a_one_quantum_law_change_moves`). The real cause is that the recorded world wasn't
the documented one. Telling those two apart is what a bug report is for. Step 7's host is the likely first trigger.
The game builds its world through `maxim_overdrive/data.py`'s typed `load_*` calls, so a host that records would
also have to build a `WorldDocuments` on the side. That is exactly two paths that can drift.
`test_a_replay_given_other_content_is_refused_before_any_tick` passes only because it hands in a consistent pair:
`build(changed), changed`.

**Proposed direction (unverified).** Push the invariant into types. One possibility is that only the
documents-to-simulation path can produce a header or a replay subject, so a recorded or replayed simulation always
carries the documents it was built from. A restore would carry them through the checkpoint or its documents. The
author designs it.

### A2 SHOULD-FIX: `src/simcore/host/replay.py::WorldDocuments`: its validation and its "as its reader reads it" rule are neither in the type nor applied evenly

- Every field is a bare `Mapping[str, object]`. The rule "each document as its reader reads it
  (`loaders.read_document`)" is only a comment. A raw YAML dict that never passed through `Format.read` is accepted,
  and its digest is not the read document's digest.
- `simulation()` builds `Chemistry.from_document(self.chemistry)` and throws the result away ("so a document its
  type refuses can't be logged as content"). The same reason applies to `world_limits` and `recipes`, and neither is
  built: `WorldLimits.from_document` and `Recipe.from_document`/`FuelCatalogue` are never called. So a recipe set or
  world-limits document that its type refuses is logged as content. Either the rule holds for all three or for none.
- Chemistry, world limits and recipes are digested into the header, but nothing in the simulation uses them today.
  The header says "this world was built from X" for three documents the world wasn't built from. That is harmless
  now. But when 6.1 makes fire read chemistry, nothing forces `WorldDocuments.simulation` (the path the log
  vouches for) to be the path that passes chemistry in. Without that, A1 recurs per document.
- `tests/_log.py::build` duplicates `WorldDocuments.simulation`, minus the chemistry check. Most replay tests use
  `build`, so they exercise a construction path that is not the module's.

### A3 SHOULD-FIX: `src/simcore/host/intent_log.py::Recorder` against `src/simcore/adapters/loaders.py::MAX_LOG_BYTES` and `intent_log.py::MAX_LINE_BYTES`: the writer writes logs its reader refuses

`_Ticks` is documented as "the one rule … so a writer can't log a batch its reader refuses". But the byte budgets
are only on the reading side: 64 MiB per log in `read_log_text` and 1 MiB per line in `_decoded`. `Recorder` counts
neither. In the golden, a published tick line is about 145 bytes. At T3's 10 ticks per second, an idle session's
tick lines alone reach 64 MiB in roughly 46,000 s, which is 12.8 hours. Records, and later the NPC population's
intents, shorten that. So a long session writes a bug report that `read_log_text` refuses with `over_budget`. A
format other people hold has a hard reader limit that is stated only as a code constant. `boundaries.md` §6.3 and
`sim_core.md` §14 don't state it, and the writer doesn't share it. Segmenting at a budget, or the writer refusing,
are both design choices. Neither exists.

### A4 SHOULD-FIX: `src/simcore/host/intent_log.py::WORLD_KEYS` ("engine"): the package version is in the refused world part, which contradicts §6.3's goldens rule

`engine` is `simcore.__version__` and sits in `WORLD_KEYS`, so a mismatch is a `content_mismatch`. **Verified:** in
a `git archive` copy I changed only `__version__` from 0.0.1 to 0.0.2. Replaying the committed golden then raised
`Refused: the replay's inputs are not the log's: engine` (`content_mismatch`).

Consequences:
- Every version bump refuses every existing log, including users' bug reports, though no content changed.
- The golden then has to be regenerated. §6.3 says "Goldens are regenerated only on a recorded content or
  environment change".
- The same §6.3 edit says "the engine SHA is environment" (reported, never refused). That puts the build's precise
  identity in the reported part and its coarse identity in the refused part.

O123 lists "protocol and engine versions" as header entries, but says nothing about which part they belong to. The
split was the author's.

### A5 SHOULD-FIX: `tests/test_replay.py::test_the_committed_golden_replays_digest_for_digest_on_its_environment`: an environment-conditional guard whose assertion contradicts its docstring

The docstring says that on another environment "replay runs, says which entries differ, and promises only the outcome
class". Then:
- The assertion `result.ticks == 14` runs on every environment. Because `replay` stops at the first differing
  digest, it demands equal digests through tick 13 on every machine, which is a cross-machine bit-identity claim
  CLAUDE.md doesn't make.
- `if not result.environment: assert result.exact` is a special case that switches the exactness check off
  wherever the environment differs.

The golden was recorded on arm64 with Accelerate (see its header). CLAUDE.md's standing rule is that goldens are
gated only in the Linux CI image. So the one replay golden is "exact" only on the author's class of machine, and on
CI it is held to a bar nobody has measured. Two outcomes are possible:
- CI goes red, and the bar was never stated.
- CI stays green on a cross-platform coincidence that a later numpy dispatch change breaks, with no ruling on which
  outcome is correct.

The author flagged the cross-platform question as unmeasured. The finding is that the test encodes an answer anyway.

### A6 SHOULD-FIX: stale owners after the refusal-class move: `docs/design/kinematics.md` (§3.2 table row "Refusal codes", and the line at 335), `subcell_solids.md` (lines 452, 495), `generation_harness.md` (lines 239, 268), `fire_solid.md` (line 376)

These documents still tell future steps to add the new codes' rows to `tile_and_client.md` §3.4, or to add a class
column (spec fault or world outcome) there:
- kinematics: "§3.4: the new codes' rows, `space_taken`'s, and `out_of_reach`'s widened meaning".
- subcell_solids: "The class column belongs with `tile_and_client.md` §3.4".
- generation_harness: "codes tile §3.4 classes spec faults".

§3.4 is now a link. The class table's one owner is `refusals.py::CLASSES` (O118). A session that follows kinematics
or subcell_solids will write rows into tile §3.4 again, which is a second copy, or add the spec-fault axis outside
`CLASSES`. `lint_contracts` won't catch prose rows. These files are outside the brief's allowed list, so the author
couldn't fix them. That gap is the brief's, and the owner should decide whether this branch or the third planning
session repoints them.

### A7 SHOULD-FIX: no shipped caller, and the deferral has no checklist item: `Recorder`, `replay`, `header`, `WorldDocuments`, `environment.capture`, `loaders.read_document`, `read_recipe_documents`, `read_log_text`

Every new host entry point and loader gate has test-only callers. The author flags this, and the roadmap's 6c row
says "the writer's shipped caller is step 7's host loop". But `docs/plans/checklists.md` "Step 7" names no item to
wire the `Recorder` into the host loop, or to move `maxim_overdrive/data.py` onto the `WorldDocuments` path
(see A1). The deferral lives in prose on a roadmap row, without a test to write. CLAUDE.md ("A fix ships with a
caller") treats this as capability, not a fix. That is acceptable for a step scoped this way only if the step that
supplies the caller carries it as an item.

### A8 NIT: `docs/design/boundaries.md` §6.3, "Header v0 (O123)": the header contract is delegated to code

The brief asked for the ruling to be written into §6.3 in place. §6.3 now points at `intent_log.py`'s `HEADER` and
says the world part is refused. Which entries make up the world part (`WORLD_KEYS`), which are session entries and
which are environment entries is stated only in code and in the O123 record. Other people hold this format, and
replay's refuse-or-report behaviour depends on the split, so it is contract. `tests/fixtures/formats/schemas.txt`
pins the field list, but not the world/session/environment split. The budget is tight (boundaries.md shrank by 2
words), so this is a NIT, not a demand to grow the document.

### A9 NIT: `src/simcore/core/simulation.py::Simulation.identity`, `::scene_identity`, `Simulation._laws`

- `identity` returns an untyped `dict` whose keys (`dx_um`, `config`, `laws`, `tick_digest`, `registry`, `budget`)
  are owned by the host's `HEADER` schema one layer up. The agreement is checked only at runtime, by `Header.read`.
  A frozen dataclass would put the core-to-host interface in a type.
- `scene_identity` is a statement about `SCENE`'s format and digest, and it lives in `simulation.py` because the
  host may not import `scene` (skip-layer). It works, and the contract is kept. But the scene format's identity is
  now owned outside `scene.py`, by routing around the contract rather than through a capability `Simulation` itself
  has.
- `self._laws` duplicates the tuple `Physics` already holds: two copies of the order the header records.

### A10 NIT: `src/simcore/host/replay.py::header`: the header builder for writing a log lives in the replay module

`header()` and `world()` serve the writer, which tests use to build `Recorder` headers, as much as the reader. As a
result the module named "tier-1 replay" holds three concerns: constructing a world from documents, assembling a
header, and replaying. A host that only records has to import the replay module.

### A11 NIT: `docs/design/contracts.md` grew from 667 to 694 words

The document is in `docs/design/`, and it grew in its prose (the `refusal.codes` reference note), not in marker
lines. The B24 rule says an existing design document doesn't grow. It is on the brief's list. Whether a registry
counts as a "design document" for B24 is the owner's call. The other changed design documents are within budget:
boundaries 10,749→10,747, sim_core 3,763→3,763, tile_and_client 5,387→5,235.

### A12 NIT: `src/simcore/core/refusals.py::CLASSES`, `::STAGES`, `::logged`

- `test_refusals.py` holds each code's built/planned status to the tree, but not its stages. Example:
  `CONTENT_MISMATCH` is classed `load` only, but `Recorder.__init__` produces it on a programming error (a host
  passing a header for another config), which is no load. Stage membership is review-held.
- `STAGES`' reply strings (`` `intent_result` ``, `` `time_decision` ``, `` `error` ``) name `server.messages`
  members as free text, with no check against `simcore.protocol.registry`. A protocol rename leaves the generated
  table stale and green.
- `logged()` has no caller outside tests. The old docstring said the writer would need the class. The writer
  doesn't consult it.

### A13 NIT: types that admit what never happens: `src/simcore/core/intents.py::LogRecord.observed_tick` and `issued_tick`, `src/simcore/host/intent_log.py::Header`

- `observed_tick` and `issued_tick` are typed `int | None` but are always `int` after `__post_init__`, so every
  consumer has to handle a `None` that can't occur.
- `Header` is a public frozen dataclass over a bare `Mapping`. `Header(doc)` skips `Header.read` and its scheme and
  vocabulary checks. `test_formats.py` uses it that way as the builder, and `Recorder` accepts any `Header`.

### A14 NIT (record only): `src/simcore/core/schema.py`: touched outside the brief's file list

The brief's allowed core files are `intents`, `refusals`, `simulation` and `applier`. The `content` flag is covered
by the owner's ruling O123 (2), and `test_only_content_is_held_to_the_tick_rule` pins every other sample format to
`content=True`, so the flag is not an unguarded escape hatch for the five shipped formats. A new format can still
opt out without review, since nothing lists which formats may. This is recorded so the README's file accounting
names it.

## What held

- Import contracts: all 11 kept. The host reaches the scene build only through `Simulation.from_document`, which
  `boundaries.md` §2.2's layer-6 row ("construction") puts in `engine.sim`.
- `read_log` takes text, and the file read is `loaders.read_log_text`, a registered gate. That is the brief's
  second option, taken cleanly, and `lint_inputs` passes.
- One tick rule (`_Ticks`) is shared by the reader and the writer, apart from the byte budgets (A3).
- `invocation: None` puts the null-only rule in the type. A non-null value is refused with `not_a_pid`.
- The refusal-class move left no copy in tile §3.4, and the `refusal.codes` marker moved to the generated owner.
  The stale pointers are elsewhere (A6). The `content_mismatch` and `not_a_pid` codes are appended, not inserted.
- Size and complexity: `lint_standards` passes, and the biggest new module, `intent_log.py`, is 368 lines.
