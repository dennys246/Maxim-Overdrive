# Delta round, Concurrency and lanes

Verdict: no BLOCKER. 7 of 11 round-1 findings fixed; C-S3, C-S5 and C-N2 still open in narrower form. The fold adds 4 new SHOULD-FIX and 5 NIT. The order is a DAG with every new external gate.

Read: the three diffs, briefs 0–7, O228; `phase1/bodies-state` (`f4cb1514`) and `phase1/inference-status` via `git show` only.

## Status of round 1's findings (read from the tree)

| Finding | Status | Evidence |
|---|---|---|
| C-B1 | **fixed** | Part 8 (after step 7) owns the barrier, pump, outbox, ceiling, `hung`, D10's merge, host-level bounds and overlap gate (audit §1 pt 2, §3). Part 3 keeps only the codec half (brief item 3; "Not yours: any host loop, barrier or pump"). |
| C-B2 | **fixed** | Part 0 item 2 settles every kind (`hello`, `purge`, snapshot, cancel, the pid, `caused_by`, `agent_down`). Part 3 freezes the codec, the `welcome` and `step_output` rows, and red-first 1 and 3. Part 1 item 3 excludes `welcome` and `step_output`. Part 9 holds behaviour only. |
| C-S1 | **fixed** | Part 7 item 5 moves the save, rerun and `purge` items to part 11. Part 9's row no longer holds 766–770; part 11's row does. |
| C-S2 | **fixed** | Part 11 waits on save v1 (O228, the owner's ruling; audit §1 point 2). |
| C-S3 | **open** | The shared files are listed, but the split rule doesn't hold. See below. |
| C-S4 | **fixed** | `AGENT_DOWN` was read at `08ca758f`. The head is now `f4cb1514`, and `git diff --stat 08ca758f f4cb1514` touches only `tests/_imports.py` and `test_tooling_config.py`. Part 0 re-reads at the head. |
| C-S5 | **open** | Part 4 carries the rule, but step 7's brief doesn't (N-S3). |
| C-S6 | **fixed** | Part 1 item 5 carries the held rows, after 5b PR (3), before any self-state kind, with a plant. |
| C-N1 | **fixed** | Part 3 covers "654–662 but 659". Part 2 item 3 leaves `_offline` to part 5. The audit table's part 2 range (689–694) still spans 692, but the brief names the halves. |
| C-N2 | **open** | Part 0 names the seam's owner, but two parallel parts can still build it (N-S1). |
| C-N3 | **fixed** | Part 11's row now says "part 9", and step 7 is in the order sentence. |

**C-S3 detail:**
- The audit says "the first to touch `gate_rows.py` or `loaders.py` splits it". The briefs say split "if this part would take it past 500" (part 1 for `gate_rows`; parts 2 and 6 for `loaders`). Part 2 has no `gate_rows.py` split clause, yet runs beside part 6.
- Part 6's brief writes "`gate_rows.py` (or its agents module)", but the module is part 1's, and part 1 can start after both.
- `gate_rows.py` is 421 lines after 5b PR (2)'s `gate_rows_bodies.py` split; `loaders.py` is 363.
- Failure: neither part alone crosses 500, so neither splits. The merge crosses it, and the second part's gate fails after merging `main`.
- Step 7 also adds a file gate to `adapters/loaders.py` and a gate row (`7_protocol.md:42–44`). It is missing from the audit's shared-file sentence, which names only 5b PR (2).
- Fix (unverified): pre-assign one new module per part: `gate_rows_agents.py` from part 2, and part 6's rows in its own module beside `inference_wire`. Make the rule unconditional in the briefs, and add step 7 to the shared list.

## New findings

### SHOULD-FIX

**N-S1. `agents_6_inference_1.md` item 8 against `agents_2_worker.md`'s sealed set: the clock seam already has a designed site, and it sits in part 2's new package.**
- Defect: `npcs_and_sem.md:58–59` says the agent step path is "`engine.adapters.agents` minus one named host-only module for timeouts". Part 2 creates that package "with its import contract and sealed set". IP §6.4 on `phase1/inference-status` (`inference_placement.md:368`) points the gateway's ceilings, cooldowns and supervision at "the named host-only timeout module (`npcs_and_sem.md` §1)".
- Part 6 item 8 builds the seam "where part 0 put its one owner". But part 6's file list names only `inference_wire` and the gateway adapter under `src/`. Its "Not yours" excludes `host/`.
- The seam's real clock also needs an exemption in `tests/test_determinism.py`. `BANNED_MODULES` bans `time` everywhere in `src/`. The only function-shaped exemption is spike-only (`SPIKE_HOST_FUNCTIONS`, `:392`). The module form is `NOT_SIMULATION`.
- Failure: parts 2 and 6 run in parallel. Part 2 carves the sealed set's timeout module, because the design names it. Part 6 builds a seam beside the gateway. That gives two clock modules and two `test_determinism.py` exemptions, which is C-N2's scenario after its fix.
- Fix (unverified): part 0 rules which part builds the module. The likeliest is part 2, since it owns `adapters/agents` and its sealed set, which makes part 6 wait on part 2. Otherwise part 2's brief must say it leaves the slot empty. Name `tests/test_determinism.py` (the exemption) in the building part's file list.

**N-S2. `agents_1_stimuli.md` item 2: the `agents-reads-body-frames` contract constrains `adapters.agents`, which part 2 creates. Part 1's "Start when" lacks part 2.**
- Defect: `sem_stimuli.md:428` defines the contract as `forbidden` from the agents package to `_core_modules() − AGENTS_SURFACE`. The order lets part 1 start beside part 2 or before it merges.
- Failure: part 1 merges first, so its contract names a package that doesn't exist. Either import-linter refuses the missing module, or the contract checks nothing until part 2 lands. In the second case the closure test passes while the contract is never applied to a real importer.
- Fix (unverified; import-linter on a missing module not run): add part 2 to part 1's "Start when", or move the contract to part 2 with part 1's surface as its input.

**N-S3. `agents_4_log.md`'s merge rule ("take your log version from `main` … as step 7 does") is one-sided, and part 4 and step 7 overlap beyond the version number.**
- Defect: `7_protocol.md:31`'s "never a number used" rule is about the protocol version, not the log's. Step 7 also changes the log: the header gains `protocol` as a world key (`:51`), and A13 adds typed tick fields and `Header(doc)` (`:40`).
- Part 4 fills the header's SEM slots and sets the tick line's bytes with per-NPC lanes, in the same `log_header.py` and `lines.py`.
- Failure: step 7 merges second. Its brief doesn't tell it to renumber against part 4's version. It also retypes the header and tick lines that part 4 just filled, so the conflict is structural, not just a version constant.
- Fix (unverified): either order part 4 after step 7's 7a (the host loop and log), or amend `7_protocol.md` with the same log-version rule and name A13 against part 4's items 3–5.

**N-S4. `agents_2_worker.md` items 1 and 5 against `agents_3_codec.md`: the worker has two lifecycles and two seal reports, and the brief for the second doesn't move the first.**
- Defect: in part 2 the worker "answers no message", and its seal is observed only through its exit status. The success path is therefore "check, then exit". Part 2 also owns checklist :725, "a test that the worker's main loop is measured", but there is no main loop until part 3.
- Part 3 gives the worker a blocking channel loop and `hello` (ATR-N2), the natural carrier of the seal's result. Part 3's brief doesn't say that part 2's seal and coverage tests are re-pointed.
- Failure: part 3 keeps a "check, then exit" mode for part 2's tests, a band-aid flag. Or part 3 breaks part 2's tests and rewrites them unreviewed by the lens that approved them. Either way the seal ends up reported two ways.
- Testability at "Start when": the refusals are observable through the exit status; the positive path and main-loop coverage are not.
- Fix (unverified): state the split. Exit status carries refusals only. Part 3 moves the success report to `hello` and the main-loop coverage test to its loop, and names part 2's tests it re-points.

### NIT

- **N-N1. O228's record:** "Every code part starts after O205's status pass merges" omits the fold session. Audit §3 and the briefs include it. A session reading the ruling alone starts too early.
- **N-N2. Two gates have no row:** the `openai` lock step and O205's fold session (NW1, NF-2, TB-1) have no roadmap row or brief. The lock step is O229 and the Known gap `the-locked-stack-cannot-build-the-local-model-transport` on unmerged `phase1/inference-status`, which the audit doesn't cite. The briefs' "stop and tell the owner" makes the stall loud, but nobody is scheduled to clear either gate.
- **N-N3. `scripts/lint_inputs.py::INPUT_GATES`:**
  - A `loaders.py` split (parts 2 and 6) adds a module that reads input.
  - Part 3's codec reading the channel likely calls a receive method that `FS_METHODS` flags outside the gates.
  - Only part 6 lists `lint_inputs.py`. Parts 2 and 3 don't, so they either stop or edit outside their brief, concurrently with part 6 (unverified for the codec).
- **N-N4. Part 3 item 3's "a worker reading one byte at a time lives":** the codec half is the worker's decoder reassembling one-byte reads. The host writer not blocking the tick on a slow reader is part 8's. Say so, or a part 3 session builds a non-blocking writer.
- **N-N5.** `5b_code.md:12` still says `phase1/agents` waits on all of 5b. The cut starts parts 2 and 6, and through them 3, 5 and 7, before 5b PR (3) and (4). O228 rules it, but 5b's brief is unamended.
  Every part also edits the roadmap's Agents row and the checklist's state paragraph (trivial conflicts, covered by merge-main).

## Order (DAG check)

Edges (briefs, audit §3): 0 ← none; 1–7 ← O205's pass and fold; 1 ← 0, 5b PR (2), (3); 2 ← 0; 3 ← 1, 2; 4 ← 1, 5b PR (2); 5 ← 3; 6 ← 0, the `openai` lock; 7 ← 6; 8 ← step 7, 3, 4, 6; 9 ← 8, 6.0b, 5b PR (4); 10 ← 8; 11 ← save v1 (Phase 4), the content store, part 9.

No external node waits on an agent part (`5b_code.md:12` puts `phase1/agents` after 5b; 6.0b, the content store and step 7 come after 5b's code; save v1 is Phase 4). So the order is acyclic. Part 9's 6.0b and 5b PR (4), and part 11's content store, are already implied through step 7: redundant but harmless. N-S2 would add a 2 → 1 edge, and N-S1 possibly a 2 → 6 edge. Neither creates a cycle.

Parallel collisions, as briefed:
- **Parts 2 and 6:** `pyproject.toml`, `loaders.py`, `gate_rows.py`, `test_determinism.py` (via the seam's exemption), and the clock module (N-S1).
- **Parts 3, 4 and 7:** the agents gate-rows module and `tests/test_formats.py` (3 and 4). Part 4 also collides with step 7 (N-S3).

The merge-main rule handles textual conflicts. It does not handle the threshold split (C-S3), the duplicate seam (N-S1) or the log's structure (N-S3).
