# Executor delta: refusal ratchet fold (262fe656)

Lens: Executor (does the fold do what it claims on the shipped path; can each new test fail). Read from the export
of 262fe656 and the fold-only diff (parent d41ae1c3). Mutations ran on a private copy
(`<scratchpad>/rev2-exec/tree`, `spikes/` not copied or searched), one test file at a time, `PYTHONDONTWRITEBYTECODE=1`,
`PYTHONPATH=<copy>/src`, the ratchet worktree's venv; each file was restored after its run.

Baseline: `tests/test_digest_numbers.py` and `tests/test_lint_digest_numbers.py` 19/19 green;
`tests/test_lint_standards.py` + `tests/test_refusals.py` 294 passed, 1 skipped, 2 failed. The two failures are the
same two round 1 saw (`test_the_repository_documents_need_no_marker_exemption`,
`test_every_rule_in_the_repository_has_one_guard_row_and_every_row_one_rule`), both `git ls-files` exiting 128
because the export is not a git repository: an export artifact, not the fold. Targeted `mypy` (strict, the two new
scripts, `lint_standards.py`, the two new test files) and `ruff check` / `ruff format --check` on the six changed
Python files: clean.

## Shipped path

- `scripts/prepush.sh` still runs `scripts/lint_standards.py --base "$BASE"` (only the step label changed), `BASE`
  defaulting to `origin/main`; `main()` calls `number_problems` and adds its findings to `problems` (removing that
  call: 1 red, below). CI workflows are untouched, so the round-1 path analysis stands.
- This PR's own CI run: main has no `docs/generated/digest_numbers.md`, so `texts_at` gives `None`,
  `check_number_ratchet` returns `[]`, and `main` prints `lint_standards: note: <rev> has no
  docs/generated/digest_numbers.md it can read, so the digest-number ratchet has nothing to compare there yet` on
  stdout and does not fail. It says so aloud, as the fold claims. Once this is on main, a PR's merge ref has main's
  tip as its merge base and the ratchet fires against main's table.
- The table's own guard: `tests/test_digest_numbers.py::test_the_committed_table_is_the_digests_numbering` is in the
  gate's pytest run, so the code cannot renumber without the table changing, and the lint compares tables.
- Appended refusal, end to end (copy `tree-app`): `PROBE_APPENDED` added after `BINDINGS_INVALID` (plus its class
  entry), table regenerated with the documented command: row 66 appears, both new test files 19/19 green, and
  `check_number_ratchet(new, old)` is `[]`. The same code inserted before `BINDINGS_INVALID`: the byte test passes
  once regenerated, and the lint reports `refusal 'bindings_invalid' is number 65 on the base and number 66 here`.
- `render` reads `simcore.core.tick_digest.REFUSAL_NUMBER` and `simcore.core.lines.FAILURE_REASONS` /
  `AgentFailed.reason_number` through module attributes at call time, so the monkeypatch tests reach what they patch
  (confirmed: E6 and M1 below behave as predicted).
- Old names: `lint_refusals`, `refusal_problems`, `check_refusal_ratchet`, `test_lint_refusals` appear nowhere in
  `src/`, `scripts/`, `tests/`, `docs/` (outside the round's own review reports), `.github/`, `pyproject.toml`,
  `AGENTS.md` or `CLAUDE.md` of the export. `docs/standards_guards.md`'s row cites the new names, and both cited
  symbols exist.
- Ex4's textual-conflict argument still holds with the table: two branches each appending a refusal row after
  `bindings_invalid` in a copy of the table conflict on merge (`Automatic merge failed`).

## Mutations

| Id | Mutation | File run | Result |
|---|---|---|---|
| E1 | `published_at`: during a merge, `MERGE_HEAD` only | `test_lint_standards.py -k upper` | 1 failed: killed (the new Ex1 test) |
| E1b | `published_at`: `HEAD` only | `test_lint_standards.py` (ratchet tests) | 1 failed: killed |
| E2 | `published_at`: `base`'s tip instead of the merge base | same | 1 failed: killed |
| E3 | `main`: drop `numbered` from `problems` | same | 1 failed: killed |
| M6 | `number_problems`: no finding dedupe | same | 1 failed: killed |
| M5 | `main`: don't print `number_notes` | same | 1 failed: killed |
| E4 | `check_number_ratchet` returns `[]` | `test_lint_digest_numbers.py` | 5 failed: killed |
| E5 | `digest_numbers`: accept a number read twice | same | 1 failed: killed |
| E7 | unreadable tree table treated as empty | same | 5 failed: killed |
| E6 | render refusals from the enum's order, not `REFUSAL_NUMBER` | `test_digest_numbers.py` | 1 failed: killed |
| R1 | render reasons from a hard-coded tuple | same | 1 failed: killed (the read-back test) |
| R2 | render drops the `failure_reason` vocabulary | same | 2 failed: killed |
| M1 | render reasons as `enumerate(FAILURE_REASONS)`, not `reason_number` | same | **survives** (Ex6) |
| M2 | `published_at`: also publish the `MERGE_HEAD` tip (freeze a stack parent's codes) | `test_lint_standards.py` | **survives** (Ex7) |
| M2b | `published_at`: also publish the `HEAD` tip | same | 3 failed: killed |
| M3 | note only when the base text is `None`, not when unreadable | same | **survives** (Ex8) |
| M4 | `published_at`: no merge-base dedupe | same | survives: equivalent for findings (deduped later); only a duplicated note when both merge bases lack a table |

## 1. Round-1 findings: statuses set from the tree

| Id | Status | Evidence |
|---|---|---|
| Ex1 | fixed | `tests/test_lint_standards.py::test_an_upper_branch_merging_a_stale_lower_one_is_held_by_its_own_merge_base` builds the stacked shape (upper has merged newer main with `z`; merging stale `lower`); E1 (`MERGE_HEAD` only) turns exactly that test red; E1b keeps the older `MERGE_HEAD` case guarded. |
| Ex2 | fixed | `number_problems` returns `list(dict.fromkeys(problems))` and `published_at` dedupes merge bases; `test_a_finding_both_merge_bases_share_is_reported_once` asserts 2 findings where both bases hold `a`, `b`; M6 turns it red. |
| Ex3 | deferred, accepted | Still a `CalledProcessError` traceback on unrelated history (`git.merge_base` unchanged); loud, pre-existing in `record_problems`, unreachable on the shipped path (`prepush.sh` dies at its merge-base line first). Trigger (a change to how `lint_standards` builds `Git`) is a concrete event. |
| Ex4 | deferred, accepted with a reservation | Reason still true and re-checked for the new file (two appending branches conflict in the table). The trigger, "the next read of the main ruleset", is not an event that will happen by itself; a trigger tied to an event (the next ruleset change, or the next ratchet added to `lint_standards`, as Ar4 uses) would make it fire. The reliance on the PR run plus textual conflict is still stated nowhere outside the review records. |
| Ex5 | fixed | `prepush.sh` step label now reads "coverage, size and digest-number ratchets against $BASE"; `--base` help adds "nor its digest numbers move". |
| Ar1 (touches this lens) | fixed | E6 (render from enum order) red on `test_a_refusal_number_swapped_in_the_digest_changes_the_table`; the lint no longer parses code. |
| Ar2 / Wi1 (touches this lens) | fixed, with a residual test gap (Ex6) | Reasons are rows of the table and ratcheted; R1, R2 red. The "from the number the digest writes" half for reasons has no test that can fail (M1). |
| Wi4 / Ar3 note (touches this lens) | fixed for the absent table; unreadable-table branch untested (Ex8) | `test_a_base_with_no_table_is_said_aloud`; M5 red. |

## 2. New findings

| Id | Severity | Where | Status |
|---|---|---|---|
| Ex6 | SHOULD-FIX | `scripts/digest_numbers.py::numbers` (test: `tests/test_digest_numbers.py`) | open |
| Ex7 | NIT | `scripts/lint_standards.py::published_at` | open |
| Ex8 | NIT | `scripts/lint_standards.py::number_problems` | open |

### Ex6 (SHOULD-FIX): reasons are rendered from the digest's number, but nothing fails if they aren't

Defect: round 1's central finding (Ar1) was that a stand-in (the vocabulary's order) was checked instead of the
number the digest writes. The fold fixed that for refusals with a test that swaps `REFUSAL_NUMBER` itself. For
failure reasons the only movement test, `test_a_failure_reason_moved_changes_the_table`, reorders
`FAILURE_REASONS`, which moves the stand-in and the real number together; the read-back test also derives its
expectation from `FAILURE_REASONS`' order. Mutation M1, rendering reasons as `enumerate(FAILURE_REASONS, start=1)`
instead of calling `AgentFailed.reason_number`, leaves all four tests green. The fold note's survivor list names a
different survivor (the hard-coded tuple, which is in fact killed by the read-back test, R1) and not this one.

Failure scenario: `reason_number` is changed to read a mapping (say, to let the tuple be reordered for prose, or a
reason is retired in place and numbers are kept explicitly), while `numbers()` has been "simplified" to `enumerate`.
`simulation._lifecycle` writes the mapping's number into member 5; the table, the byte test and the lint all keep
showing the tuple's order, so a renumbering reaches the digest with every gate green. It is equivalent today only
because `reason_number` is `FAILURE_REASONS.index(...) + 1`.

Fix, verified: a test that monkeypatches `AgentFailed.reason_number` to a swapped property
(`monkeypatch.setattr(lines.AgentFailed, "reason_number", property(lambda self: swap[self.reason]))`) and asserts
`render()` differs from the committed table. Ran in the copy: passes unmutated (5 passed); with M1 applied it is the
one failure (1 failed, 4 passed).

### Ex7 (NIT): the owner's ruling "stack codes stay unfrozen" has no test

Defect: the ruling is carried only by `published_at` not including `MERGE_HEAD`'s tip. Mutation M2, adding
`MERGE_HEAD` itself to the published revisions, leaves every test green. The docstring's "(review Dt2; held by adding
``MERGE_HEAD`` itself here)" reads as though something holds it; nothing does.

Failure scenario (probe, copy only): `work` appends `pilot`, stack parent `lower` appends `fuel`, `work` merges `lower`
and the resolver writes `a, b, pilot, fuel`. Unmutated: no findings (probe test passes). With M2: the lint refuses
`fuel` 3 to 4 (probe test red). A later edit that "tightens" the ratchet this way would contradict the owner's ruling
and refuse every stack resolve that puts the upper branch's code first, with no test noticing. Loud, not silent,
hence NIT. Fix (verified as a probe, above): commit that probe as the ruling's test.

### Ex8 (NIT): the note for a base table that exists but can't be read is untested

Defect: `number_problems` notes a merge base whose text is `None` or whose table `digest_numbers` can't read.
Mutation M3 (note only on `None`) survives; only the absent-file case is tested.

Failure scenario: a branch changes the table's format (a column added to `render` and to `ROW` together). The
read-back test stays green on the branch, main's old-format table no longer parses, `check_number_ratchet` returns
`[]`, and the note is the only sign that the ratchet compared nothing for that PR. With M3 the PR passes silently,
including any renumbering it carries. Narrow (it needs a format change), hence NIT. Fix (unverified): a
`number_problems` test whose base commits an unreadable table (e.g. a row with number `0`) and asserts one note.

## Edge cases checked, no finding

- Absent table on main (this PR's CI): note printed, gate passes, as claimed (M5 proves the print is tested).
- Duplicated value at two numbers in the tree's table: not refused by the lint, but the table is byte-held to
  `render()`, whose values come from an enum and a tuple, so it cannot occur on a gated tree.
- `AgentReady.reason_number` is `0` and refusal `0` means none: reserved zeros, not in the table; nothing renumbers
  them, so no ratchet is needed.
- Regeneration command `python scripts/digest_numbers.py > docs/generated/digest_numbers.md` truncates the file if
  the import fails; the byte test then fails loudly. No finding.

Tally: 0 BLOCKER, 1 SHOULD-FIX, 2 NIT (new); round 1: Ex1, Ex2, Ex5 fixed; Ex3 deferred (accepted); Ex4 deferred
(accepted, trigger should be an event).
