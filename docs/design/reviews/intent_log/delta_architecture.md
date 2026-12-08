# Delta round, Architecture

Diff: `git diff bfe5365..3299cc1` on `phase1/intent-log`. Read: the charter, `boundaries.md` §2.2, §6.2–§6.3,
`sim_core.md` §14, the README's "Round 1's fold", O152, and every changed source file. Ran:
- `lint-imports --no-cache`: 12 kept, 0 broken.
- `scripts/lint_standards.py --base origin/main`: PASS.
- `pytest tests/test_inputs.py tests/test_replay.py tests/test_tooling_config.py`: 70 passed.
- Two read-only scripts against the worktree's code, using `tests/_log.py`. They are described where used.
- Word counts of each touched design document, compared at `origin/main`, `bfe5365` and `3299cc1`.

## Round-1 statuses

| Id | Status | Evidence from the tree |
|---|---|---|
| A1 | **open** (fixed on `from_documents`, open on `restore`) | `from_documents` binds the identity, and `identity` raises without it, as claimed. `restore(documents=)` still lets a header name documents its world wasn't built from. See D1. |
| A2 | fixed | `inputs.build` reads every document by its format, judges `FuelCatalogue`, and sorts the recipes. `_log.build` is gone, and tests use `from_documents`. One residual for 6.1: the catalogue is judged and then dropped (`WorldInputs` doesn't carry it), so once fire reads chemistry, the world is not built from the object the header names. Trigger: 6.1. |
| A3 | fixed | `Recorder._line` round-trips each record and enforces `MAX_LINE_BYTES`. `step` refuses a tick that could pass `MAX_LOG_BYTES` before writing anything. |
| A4 | fixed | `engine` is gone from `WORLD_KEYS` and `HEADER`. The engine's identity is `environment.engine_sha`. |
| A5 | fixed (per O152 (4)) | The golden was re-recorded on x86_64. Digests are asserted only when no `BIT_ENTRIES` entry differs, and on CI Linux every image entry except `cpu_features` must match. One residual, accepted by ruling: an AVX-512 runner asserts nothing about digests. |
| A6 | fixed | No reference to tile §3.4 as the refusal owner remains in kinematics, subcell_solids, generation_harness or fire_solid. Two residuals are listed under N2. |
| A7 | fixed (deferred to step 7 with an item) | `checklists.md` Step 7 now has the `from_documents` plus `Recorder` item, with a socket replay test. |
| A8 | partly fixed | sim_core §14 now states the tick line's keys, the digest's form and both budgets. Which entries make up the world part is still stated only in `intent_log.WORLD_KEYS` (§6.3 says "its world part … is refused" but doesn't list it). The budget caveat makes this acceptable. NIT stands. |
| A9 | deferred (step 7 host; I confirm the trigger) | `scene_identity` is gone, absorbed into `inputs`. `identity` is still an untyped dict, and `_laws` still duplicates `Physics`. See also D2. |
| A10 | fixed | `recorder.header_of`. `replay.py` now holds only replay. |
| A11 | fixed | contracts.md is 666 words (667 on main). |
| A12 | deferred (next refusal code added; I confirm the trigger) | Unchanged. |
| A13 | deferred (step 7; I confirm the trigger) | `observed_tick` and `issued_tick` are still `int | None`. `Header(doc)` still bypasses `read`, but no shipped writer uses it: `header_of` goes through `Header.read`. |
| A14 | record only | Unchanged. |

## New defects

### D1 BLOCKER: `src/simcore/core/simulation.py::Simulation.restore` / `::_matching`: a restored segment's header names a scene and fuel tables its world wasn't built from. The honest replay is refused, and the dishonest one reads "exact"

**Defect.** `restore(documents=)` checks only two things against the checkpoint: the material table and the action
limits. If they match, it adopts the identity of **all** the documents, which covers the scene, chemistry, world
limits and recipes. The checkpoint doesn't record which scene or fuel tables its run had, so nothing can check them.

The docstring claims "a scene other than the run's is found at the segment's first tick digest (O137)". That is
false. The cells come from the checkpoint, so stepping is identical whatever scene document is passed. The O137
test (`test_a_restored_state_that_differs_fails_the_segments_first_tick_digest`) varies the *state*, not the scene
document, so it doesn't cover this case.

O152 (1) says "A header can't name documents its world wasn't built from". The fold claims A1 fixed. Both are
untrue on this path.

**Failure scenario (verified).** Script `a_restore.py`:
1. Record ticks 1–3, then take a checkpoint.
2. `Simulation.restore(ck, documents=wrong)`, where `wrong` moves `crate_far` and sets `ambient_c: 30`. It is
   **not refused**.
3. Record segment 1 from that restored simulation. Its header carries the wrong scene's digest.
4. Replay with the same wrong documents: `Replay(ticks=5, first_difference=None, ...)`, which is exact.
5. Replay with the run's **true** documents: `Refused: the replay's world is not the log's: scene`.

Reading the code, the same holds for chemistry, world limits and recipes, since `_matching` never compares them.

**Who is hit.** Step 9 opens the next segment from a checkpoint whenever a log reaches its 64 MiB budget, and the
fold's own recorder docstring and step 7 checklist item route segments that way. The first long session therefore
produces a bug report that its rightful documents can't replay. `test_bar_4_replay_from_a_checkpoint_equals_every_tick`
passes only because it passes the right documents both times.

**Direction (unverified).** The binding has to come from the run, not the caller. One option: the checkpoint carries
its simulation's identity, and restore inherits it or compares it in full. The author designs the fix.

### D2 SHOULD-FIX: `src/simcore/core/simulation.py::Simulation.identity` / `::_name`: the bound identity is a shared mutable mapping

**Defect.** `identity` returns `{**self._named, ...}`, which is a shallow copy. `content` and `scene` stay the very
dicts `inputs.build` made, so any holder of the simulation can rewrite the world part every later header and replay
will record.

**Failure scenario (verified, script `b_mut.py`).** `s.identity["content"][0]["digest"] = "sha256/c14n-1:fff…"`,
then read `s.identity` again: the stored digest is now `fff…`. A host that post-processes a header dict it got from
`identity` (step 7) silently corrupts the binding D1 and A1 are about.

`WorldInputs` is a frozen dataclass, but its `identity` is a plain `dict`, so the invariant isn't in the type. The
fix belongs with A9's typed identity, but it is a correctness hole now.

### D3 NIT: `CLAUDE.md` Layout: stale after the fold

- It still says `intent_log.py` holds "`Recorder`, its writer". `recorder.py` and `core/inputs.py` are not listed.
- The fold left CLAUDE.md untouched, but moving the writer made its layout entry false.

### D4 NIT: the log's budgets are split across two layers

`MAX_LINE_BYTES` lives in `host/intent_log.py`. `MAX_LOG_BYTES` lives in `adapters/loaders.py`, whose comment cites
"boundaries §5.4", which doesn't state it. sim_core §14 now owns both numbers.

As a result, the writer (`recorder.py`) imports the file-gate module just for a format constant. This is permitted
downward, but the format's two limits have two code homes, and one of them carries a stale design pointer.

### D5 NIT: `docs/design/boundaries.md` §6.1 and `sim_core.md` §12/§14: unrelated text cut to pay the budget, unreported

- The fold deleted §6.1's "fairness … no longer part of the trust rationale (TB-N4)" bullet. That ruling now
  survives only in review files.
- It also deleted sim_core's pointer "The SEM fold rows 5a settles are listed in the checklist's Step 5a section"
  and "(a behaviour change owed to step 5a)".

Cutting is the budget rule's prescribed remedy, so this is not a defect in itself. But the README's fold claims
don't mention these cuts, and a dropped ruling should be moved, not deleted.

### D6 NIT: `docs/design/kinematics.md` §3.2 table and `generation_harness.md` U1: the repointed owners

- kinematics' "Refusal codes" row names `generated/refusals.md` §1 as the edit site. That is a generated file, and
  the owner is `refusals.py::CLASSES`. Line 335 gets this right.
- generation_harness now says "`refusals.py`'s class column" (spec fault or world outcome). `CLASSES` has no such
  column: it holds stages. That is a forward reference written as if it were present.

### D7 NIT: `src/simcore/core/inputs.py`: the module name collides with `fields.INPUTS`

In the same core, "inputs" already means input kinds and their one resolver each (`fields.INPUTS`, sim_core §5.1,
the B43 rule). `simcore.core.inputs` now also means a world's documents. A reader of "the inputs" in review or in a
design document has to work out which one is meant.

## What held

- Layering: `core/inputs.py` has no IO and imports only core formats and types. `simulation` imports it downward.
  It is in `CORE_PUBLIC_SURFACE`, and `membrane-reads-frames` forbids it (with its test list updated).
- The new `host-reaches-no-maxim` contract is pinned by `test_replay_and_its_log_reach_no_agent_indirectly_included`,
  with `allow_indirect_imports` false. I did not re-run the author's plant.
- Separation: `replay.py` now only replays, `recorder.py` writes, and `TickRule` and `step_tick` are shared from the
  format module, so the reader and the writer keep one rule.
- `from_scene` and `restore` without documents yield no identity, and `header_of` and `replay` raise on them
  (tested). The loader's `read_document` is gone, and documents are read once, in the core.
- Word budgets: no design document grew against `origin/main` (boundaries 10,749→10,740, sim_core 3,763→3,762,
  contracts 667→666, kinematics, generation_harness and fire_solid each shrank, subcell_solids stayed at 6,000).
