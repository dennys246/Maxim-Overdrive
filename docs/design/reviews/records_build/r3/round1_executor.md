# R3 round 1: Executor

Reviewer: Executor lens. Trees `1f22cf5` (commit 1) and `af9df85` (commit 2) over `825e75c`. Recorded verbatim, apart from its hypothetical lesson numbers, written as "lesson number `n`" so
`lint_ids` doesn't read them as citations.

Probes are in `<scratchpad>/r3/executor/`: `probes/test_probe_branch.py`, `probes/test_probe_unknown.py`,
`probes/test_probe_anchor.py`, `compare_commits.py`, `xfails.py`, and the scratch clones `c1/` (commit 1 committed on
825e75c), `m/` (a5cf4bd plus commit 1's scripts, `migrate` rerun) and `c2/` (commit 2). I edited nothing in the
worktree. The named suites pass there: 431 passed in 52 s. `lint_records` passes against `825e75c` and against
`origin/main`.

### E1 BLOCKER: docs/standards_backlog/*, scripts/lint_records.py::check_records — the backlog's duplicated status prose was kept, but the check that held it to the field was deleted

§4 "One owner per fact" says that from the presentation commit "the prose is removed and the generated file renders
the field". Commit 2 removed only the gaps' red-gate sentences. It also deleted `prose_agrees`, the only check that
held prose and field to agree, for gaps and backlog both. Five backlog rows still state their status in prose, beside
the `status` and `done_in` fields:
- B11, B21, B29 and B37: `lands_with: '**done** (…)'` / `'**done in part** (…)'`;
- B36: its body opens `**done** for enumerations (phase1/docs-contracts)`.

The generated table now prints the status twice, for example B11:
`| **done** (first green run at cf4020e, all four jobs) | done (first green run at cf4020e, all four jobs) |`.

Some gap bodies also still state their closing step beside `closes_at`:
- `region-breached-…`: "at step 8a (`phase1/fuel-surface`)";
- `physics-runs-slower-…`: "Step 5a owns it (B5)";
- `place-accepts-…`: "step 5a, where `place`…".

**Failure scenario:** a session flips B37 to `status: done` as the new `_header.md` tells it to ("set the row's
`status` and `done_in`"). The table then shows `**done in part** (…) | done`, and no check fails, because
`prose_agrees` is gone. That is two owners of one fact with no guard, against §4 and §7 (§7 still lists "a field that
disagrees with the prose it duplicates"). Found with `grep -l '\*\*done' docs/standards_backlog/B*.md` and by reading
the generated table.

### E2 BLOCKER: tests/test_records.py::test_the_converter_reads_the_migrations_base_into_exactly_the_committed_records — it pins the live tree to a5cf4bd, so the first ordinary record change after merge turns the gate red

The test compares `rtree.tree_files(ROOT)` (the live records) with a parse of the a5cf4bd fixtures. Every extra record
must start with one of the 7 `ADDED_SINCE` prefixes, and every converted record must have the same meta and body. Any
change §4 allows breaks it: a new lesson, an amended lesson, a backlog status flip, a deleted gap (the rule when a gate
flips) or a new decision.

**Run (in `c2/`):**
- Set B2 to `status: done`, ran `records.py index`, then pytest: **FAILED** at line 514 (meta differs).
- Added `docs/lessons/99-a-new-lesson.md` and ran `index`: **FAILED** at line 511 (`extra` not in `ADDED_SINCE`).
- `lint_records` passed in both cases.

So the next PR that records a lesson, which CLAUDE.md requires, fails the gate. The test's purpose ("what
migrate-branch relies on") is a comparison against the migration commit, not against the tree.

### E3 SHOULD-FIX: scripts/records_branch.py::branch_diff / _replayed, scripts/records_migrate.py::gaps — a second migrate-branch run on a branch crashes with an uncaught StopIteration

When the branch's own commits include an earlier migrate-branch commit, that commit rewrites the old files into
generated form. `git apply --cached` takes it cleanly, because its context is the branch's own old-form text. The
replayed tree then holds §6-form files:
- `records_migrate.gaps` calls `next(...)` with no default and raises `StopIteration`;
- `migrate_branch` catches only `(MigrationError, ValueError)`, and `records_cli.main` only `CalledProcessError`.

The result is a traceback, not a refusal.

**Runs:**
- `test_p1b_rerun_before_merging`: migrate-branch, commit, migrate-branch again gives a StopIteration traceback.
- `test_p1_second_run_after_a_committed_first_run`: resolve the merge as `MERGE_NEXT` prints, then hand-edit the
  generated lessons file. `index` refuses and names migrate-branch (HAND_EDIT); migrate-branch then crashes the same
  way.

The lessons parser alone would not fail: `records_migrate.lessons` takes the §6 file silently. It reads `## Index` as
a section and drops the index table, and an `amended` trail would be absorbed into the body. So the replay's "today's
form" refusal covers only patches whose context exists only in the new form.

### E4 SHOULD-FIX: scripts/records_branch.py::branch_diff — the anchor `merge_base(<first commit adding docs/lessons/_header.md>^, branch)` is wrong when main moved during step 4 and R3 re-migrated after merging it

§8 says R3 "reruns `migrate` from scratch if `main` moves", and O21 rules out rebasing, so a rerun on top of a merge is
the expected path. In that case the first commit adding `_header.md` is the original C1, and C1's parent lacks the
newer main (M1). A late branch that had merged M1 and then appended a lesson after M1's lesson is replayed onto M0's
files. Its patch context, M1's lesson, is missing there, and the branch is refused with a message that wrongly blames
its own commit.

**Run:** `test_p4_main_moved_during_the_migration_branch` gives rc 1 with `commit 12e6bf9 lesson number 44 edits the old
files in a way today's form can't take`, although the commit only appends a lesson to today's form. The docstring
promises "the last base before the migration", which is main just before the migration merged, not C1's parent.

### E5 SHOULD-FIX: scripts/lint_records.py::changes — a migrated record may newly take `unknown`, and a gap may drop its gate, with no finding

§4 says only the migration writes `unknown`. `changes()` checks for `unknown` only in records the base doesn't hold.

**Run:** `test_p3_existing_record_newly_set_to_unknown_passes`, on a copy of the live tree:
- set `region-breached-…`'s `gate:` to `unknown`;
- set B11's `status:` to `unknown`.

`changes()` returns `[]`. `test_every_gaps_red_gate_names_its_gap_and_every_named_gap_exists` also stays green,
because it checks the record→gate direction only when `gate` starts with `tests/`. The reason→gap direction only
requires that the named gap exists. So a gap can lose its gate link while the strict xfail still names it. This rule
is kept by luck, not by a check.

### E6 NIT: tests/test_records.py::PROSE_REMOVED check — "only the duplicated prose was removed" is held by `len(committed.body) < len(record.body)`

Deleting any text from those 7 gap bodies passes. I diffed the actual removals by hand (`compare_commits.py`, plus
`git diff` of `docs/known_gaps/`) and they are the red-gate sentences. There is one rewording rather than a pure
removal: `fires-diverge-…` reads "Its red gate checks the spread on every turn for 60 turns." Nothing in the tree
holds that.

### E7 NIT: docs/lessons/11-… — the presentation commit drops the fact "reworded 2026-11-20"

`legacy.heading_tail: ', reworded 2026-11-20'` was removed. No `amended` entry carries it, and the generated lessons
file no longer says it anywhere (`grep reworded docs/lessons_maxim_in_games.md` finds nothing). §8 allows the removal,
but this is a correction trail §4 wants visible "where the lesson is read".

### E8 NIT: scripts/records_branch.py::_replayed — "refuses a commit that edits a generated file" holds only when the edit's context exists only in the §6 form

**Run:** `test_p2_…`. A branch made after the migration edits a lesson body inside `docs/lessons_maxim_in_games.md`.
The patch's context lines also exist in today's form, so it applies at an offset. migrate-branch exits 0 and writes
lesson 2 with `amended: why: moved from phase1/new's edit…`. The result is benign, but the claim and the test (which
inserts right after the marker line) cover only the head.

### E9 NIT: scripts/records_hand.py::read_hand / records_migrate.backlog — hand entries that match nothing are silently ignored

Ignored without a finding:
- a `statuses` or `titles` key naming no row;
- a `done_in` key with no `statuses` entry, or for a row whose prose states a status.

The hand file lives on for every migrate-branch run (RL17), so a stale or mistyped entry never shows. Found by reading
`backlog()`: `hand.done_in.get(ident)` is reached only inside `if ident in hand.statuses`.

### E10 NIT: scripts/records.py formats — `legacy` was removed from the version-1 schemas with no version bump

The removed `TEMPORARY(phase1/records-build)` comment promised "a version bump". A v1 record from commit 1 now fails as
an unknown key, where it should fail as an unknown version. In practice nothing on main holds one, since both commits
land in one PR.

### E11 NIT: tests/test_records_branches.py::test_two_branches_adding_lessons_conflict_in_the_lessons_index — the seal makes the index-line detector redundant, and every edit now conflicts

The author's one failed deletion proof is right. Line 1's seal changes whenever any record of the family changes, so
two branches that each edit a different lesson body, gap or backlog status also conflict in the generated file. The
test can't tell index lines from the seal, so it can't fail by deleting the index. §1's "editing two records never
conflicts" now holds only for the record files, not for the PRs (RL8 keeps "up to date" off, so GitHub refuses the
second merge). The rule is the owner's (RL19); I'm only recording the consequence.

### Checked and found sound

- **Stage 1 byte for byte.** For every one of the 14 old files, commit 1's copy with its marker line stripped is
  identical to a5cf4bd's. The one exception is `decisions/records_layout.md`, which differs by exactly the RL15–RL19
  rows, RL14's status cell (amended by RL18) and the header sentence.
- **Converter reproduces commit 1.** In clone `m/`, rerunning `records.py migrate` on a5cf4bd with commit 1's scripts
  and hand file gives exactly commit 1's records and generated files, apart from RL15–RL19 and their log and index
  lines.
- **Commit 1 is consistent.** In clone `c1/`, `lint_records --base 825e75c` passes and `index` is a no-op.
- **Presentation commit scope.** Commit 1 to commit 2 changes no record's id, slug, title or relation fields. Bodies
  change only in the 7 gaps. Removed: every `legacy`. Added: the two O73 `trust boundary` gaps. Changed: three
  `_header.md` files (`compare_commits.py`).
- **Hand statuses.** They fill only rows whose prose states none, and a conflicting hand status raises (by reading,
  and by the test's `pytest.raises`).
- **Red-gate reasons.** All 7 strict red gates' `reason=` strings name an existing gap slug, and each `gate:` test id
  is a strict xfail (`xfails.py`).
- **§6 forms.** Lessons index first, then sections. Gaps grouped by kind in slug order, with gate and step. Backlog
  status column rendered from the fields. Decision logs in id order with `(ruled <qualifier>)`. No "Section unknown"
  or "Kind unknown" group appears in the real files.
- **Other paths.** The replay's temporary index is removed on refusal. `--into` subdirectory refusal. The git-failure
  refusal. Retiring check_plan's decision half and the `lint_ids`/`lint_guards` table readers, with the `TEMPORARY`
  markers removed.
