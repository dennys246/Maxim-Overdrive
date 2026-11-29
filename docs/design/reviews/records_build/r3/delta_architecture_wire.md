# R3 delta round: Architecture and Wire integrity

Reviewer: delta, Architecture and Wire integrity lenses. Scope: `git diff af9df85f 6b1aa845` (the fold). Recorded
verbatim.

Old files read at `a5cf4bd`, commit 1 at `1f22cf52`. I wrote nothing in the worktree: `git diff` and `git status`
show only the index the author staged. My scratch files are in `<scratchpad>/r3/delta_aw/`.

What I ran:
- `pytest -p no:cacheprovider` on `test_records.py`, `test_records_migrate.py`, `test_records_branches.py` and
  `test_lint_ids.py`: 265 passed.
- `lint_records.py --base 825e75c`: PASS.
- `lint_markers.check_markers` on the tracked files: `[]`.
- The design is 4,064 words, against a limit of 4,080.
- In-memory mutation probes (`probe.py`, `probe2.py`) and one git-fixture probe (`t/test_probe_late.py`), described
  below.

## 1. Status of each finding (O25, read from the tree)

| Finding | Status | What I read |
|---|---|---|
| A1 | fixed | I scanned every `owner_section` entry at `6b1aa845` against its cell's first citation. All 11 named paths are now right: O6 and O7 point to `npcs_and_sem.md`, O64 to `client_rendering.md`, and O47–O58 to `inference_gateway.md`. No other path is wrong, including the `cites`/`refines` cells (O5, O21, O23, O24, D20–D37, sem_stimuli) and the multi-document cells TP1 and D31, which take the first citation as §4 now says. |
| A2 | fixed for `owner_section` | Both refusals fire: a foreign log and a missing path each give one finding on O47. The same hole is open on the new `wordings` field (DA2). |
| A3 | fixed | Each of the nine kept wordings renders in its own log's row, and I checked the generated rows of D20, T2, O3, O4, O5, O6, O7, O7a and O31 against `a5cf4bd`, character for character. This is a format change the author made without a ruling: no RL record covers it, and §8's old text, which it replaces, was design text, not a ruling. It is the owner's to confirm (RL20), as the fold says. |
| A4 | fixed | Lesson 11 now has `amended: [{2026-11-20, reworded}]` and renders "*Amended 2026-11-20:* reworded". Any other heading tail is refused. |
| A5 | open | The backlog half is done: `stated_in_prose` exists. The gaps half is not: no check holds a gap body's closing-step prose to `closes_at`. §7 now says the gate refuses "prose that duplicates a field (§4)", but the code checks only backlog status prose. `fires-don-t-consume…` still says "it lands before the tile's crate scenario is gated" (DA3). |
| A6 | fixed | All six files carry the marker, the roadmap's step 4 row lists them under "Open:" with RL17's trigger, and `check_markers` is clean. |
| A7 | fixed | `TABLE_HEAD` is a frozen literal, and `BACKLOG_HEAD` has moved into `records_migrate`. `stated_status` staying in `records.py` is justified, because `lint_records` now calls it. |
| A8 | fixed | §3 says "the first of its logs by name", which matches RL15 and `primary`. |
| A9 | fixed | `allow_empty`, the legacy skip, the docstring and `HAND_EDIT` are all done. |
| A10 | open (NIT) | Two of the four points are fixed: the duplicate key is named, and an orphan `done_in` is refused. A hand title for a row that has a lead is still ignored silently, and so is the `isinstance(p, Mapping)` filter. The fold doesn't record either one. |
| A11 | deferred | Main never holds a v1 record with `legacy`. Trigger: the next format change. Accepted. |
| A12 | open (NIT) | The design line "amended, confirmed, corrected," is still broken short in §4. The fold added two unwrapped lines over 120 columns, in the `region-breached…` and `place-accepts…` gap bodies. The README part is fixed. |
| W1 | fixed | Same as A3. |
| W2 | open | The bold marks are gone, but B6 ("done locally; pending its first green CI run"), B7 ("partial (step 2)") and B19 ("(1) done; (2), (3) open; (4) done") still state a status in `lands_with`, and W2 listed all three. `stated_in_prose` reads only a bold mark or a leading "open", so it misses them. Probe: with B6's `status` set to `open` and the files regenerated, `check_records` gives 0 findings, and the row renders `| done locally; pending … | open |`. That is W2's own failure scenario, still live. The "—" for a cell that said only "open" is a faithful value, because status now holds "open" (see DA4 for how it is stored). The B36 and three gap-body edits lose nothing: each removed phrase is in `closes_at` or the derived status. |
| W3 | fixed | Lesson 11 is fixed as in A4. O23–O31 keeps `date: unknown`, and `restates` names O23 (2026-11-17), O24 (2026-11-17) and O31 (2026-11-18), which carries "17/18" exactly. Accepted. |
| W4 | fixed | `restates` names D20, D25, D26–D28, D29, D30, O23, O24 and O31, and each renders in the log and in the index. RT1–4 is held by its path, `realtime_lanes_coop.md §Decisions`. |
| W5 | fixed | Both gaps now close at 6.1b, matching `torch_pilot.md` §9.4 ("Each gate and Known gap then closes by that deletion"). The body this leaves contradicting its `closes_at` is DA3. |
| W6 | fixed | The body now names O61's joiners, O70's two-character inkless runs and O71's cap, and I checked each against its record. Both `closes_at` values are `unscheduled`, with step 7 worded as a trigger. |
| W7 | fixed in the tree | The header's provenance sentence is back word for word. I can't read the commit message, which lives outside the tree, so I haven't checked its listing claim. |
| W8 | fixed | 11 `none` gates. `test_a_gaps_named_red_gate_is_the_one_its_record_names` now holds the reason-to-gap direction, so a later xfail that names one of these gaps fails. |
| W9 | fixed | The row reads `PH2-S2 (re-ruled)`. |
| W10 | fixed | The `reason=` text (114 s, 0.259) matches the gap body. |
| W11 | fixed | Same test as W8. |
| W12 | fixed | The header now says "by the converter's reading", which is true. |
| W13 | deferred | The brief limits the CLAUDE.md wording. Trigger: the next CLAUDE.md edit. Accepted. |

## 2. New defects in the fold

### DA1 SHOULD-FIX: scripts/records_branch.py::branch_diff — `later` refuses every post-migration commit under `docs/design/decisions/`, not only edits of generated files

`SCOPE = (*TODAY, DECISION_LOGS)`, and `DECISION_LOGS = "docs/design/decisions/"` is a directory pathspec. So
`rev-list --no-merges migrated[0]..branch -- *SCOPE` picks up any branch commit that adds or changes a decision record,
and any commit that ran `index` (which rewrites the generated log). §8 says it "refuses a later commit that edits a
generated file". The code refuses ordinary record work, and its message, "move that edit into its record by hand",
tells the session to do what it already did.

**Failure scenario.** The late branch is `phase1/regions-design` (C4: its D38). It runs `migrate-branch` before
merging and commits. It then writes a new decision record by hand, as `HAND_EDIT` tells it to, and runs `index`. Then
it follows `MERGE_NEXT`: merge, take main's side, run `migrate-branch` again. The second run exits 1 with
`refused: commit be3c60e a new decision, as a record edits a generated file after the migration; move that edit into
its record by hand`.

**What I ran.** `t/test_probe_late.py` in my scratch directory, built on the `_migrated_main` and `_merge_as_printed`
fixtures, reproduces it: rc 1 with that message. No test covers a record commit between the first and second runs.

**Fix (unverified).** Limit `later` to the generated paths (`TODAY` plus the `docs/design/decisions/*.md` logs), or
skip commits that change records only.

### DA2 SHOULD-FIX: scripts/lint_records.py::_owner_sections (the A2 fold) — the new `wordings` field has A2's exact hole

`decision_row` renders a wording only where `w["log"] == log`, and no check looks at `wordings`.

**Probes (`probe.py`), one at a time:**
- I changed D20's wording log from `client_rendering` to `nosuchlog`. `check_records` gave 0 findings, and
  client_rendering's D20 row silently fell back to world_model's body. The wording is lost from every table.
- I changed it to `world_model`, D20's own log. That also gave 0 findings, and world_model's row then showed the
  client wording instead of the record's body, so the body is rendered nowhere.

**Failure scenario.** Both errors pass the gate. Decisions never change after merge (§4), so the error is permanent.

**Fix (unverified).** Hold each `wordings` log to the record's `also_in`, not its own log, and allow at most one entry
per log.

### DA3 NIT: docs/known_gaps/fires-don-t-consume-fuel-once-nothing-solid-is-left-under-a.md — the body still states when it closes, and W5's fold changed the field it duplicates

The body's "so it lands before the tile's crate scenario is gated" now sits beside `closes_at: 6.1b…`. This is the
leftover from A5, and nothing checks it. The sibling `a-region-s-temperature-reading…` still closes at "Phase 1's fires
that go out…", the fix of the gap that now closes at 6.1b.

**Failure scenario.** A reader gets two different closing points for one gap, and neither is held to the other.

### DA4 NIT: docs/standards_backlog/{B11,B21,B29}-…::lands_with — the removed mark leaves `done_in` stated twice; "—" is stored as data

- **The duplicate.** Removing the bold mark left each cell equal to its `done_in`. The rendered rows read
  `| first green run at cf4020e, all four jobs | done (first green run at cf4020e, all four jobs) |`. Where a row was
  done now has two owners, and only `done_in` is a field. §4 lets `lands_with` change, so the two can drift apart
  with no check.
- **The dash.** The 15 `lands_with: —` entries store a presentation glyph as the value. The format already has
  `unknown`, which renders "—" (B23, B24). So one fact, "nothing named", now has two encodings.

### DA5 NIT: scripts/records_decisions_build.py::_raw — `restates` drops a named id silently, and the design says otherwise

`[i for i in restated_ids(...) if i in known]` drops any named id that isn't a record (RT1–RT4 today), with no
listing. §4 now says `restates` holds "each decision id it names".

**Failure scenario.** A late branch's restating row with a typo, say `D62–D64` for `D26–D28`, migrates with its ids
silently gone, where a refusal or a listing would catch it.

### DA6 NIT: docs/design/records_layout.md §4, §6, §9 — the contract text the fold changed is incomplete in three places

- **§9.** The condensed test list drops the finding ids it traced to: delta Concurrency B1 and N2, Executor S6 and S2,
  delta Architecture N-S1, Concurrency SF3, and delta Wire S5. That traceability now exists only in git history.
- **§4 and §6, the rendering rule.** Neither says that a log's table renders that log's `wordings` entry instead of the
  body. That rule is generated-file contract, and only the code holds it.
- **§4, the budget.** `wordings` entries (up to 8,000 characters each) fall outside the 400-word decision budget, and
  nothing says whether a record made after the migration may carry one.

## Outside the fold (for the owner, not numbered)

client_rendering's D20 and O31 rows had the status "restates world_model §0" and "restates boundaries §0". Since
commit 1 they render as "live". `_same_meaning(restates_ok=True)` accepted the change, because it compares only the
parts, not the base. This is a per-log fact lost of the same kind as W1. It was already in round 1's tree and the fold
didn't touch it.
