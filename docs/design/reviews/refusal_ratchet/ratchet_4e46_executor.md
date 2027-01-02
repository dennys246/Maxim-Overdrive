# Executor delta 2: refusal ratchet fold 2 (4e463f86)

Reader: Executor lens, last delta round (stop rule: block only on a false claim, a broken gate or a shipped-behaviour
defect). Read: an export of 4e463f86 (mutated freely, restored byte for byte after each run), the fold-only diff
262fe656..4e463f86, the fold note's section "Delta round 1 on 262fe656, and its fold", and the commit message.
Runs used the branch's venv with `PYTHONDONTWRITEBYTECODE=1` and `-p no:cacheprovider`.

Baseline on the export: `tests/test_digest_numbers.py` + `tests/test_lint_digest_numbers.py` 23 passed;
`tests/test_digest_numbers.py` alone 5 passed (the generator's `from lint_digest_numbers import marker` resolves through
the `sys.modules` entry the test loads first); the ratchet tests in `tests/test_lint_standards.py` 18 passed. Ruff check
and format clean on the six touched code files; mypy (strict config, `MYPYPATH=src:scripts`) clean on the two scripts and
two test files. `test_the_repository_documents_need_no_marker_exemption` fails in the export only because the export is
not a git repository (`git ls-files` exits 128); it fails identically with no mutation and is ignored below.

## 1. Statuses set from the tree

| Id | Status | Evidence |
|---|---|---|
| Ex6 | fixed | Mutation M1 (render reasons as `enumerate(FAILURE_REASONS, start=1)` instead of `AgentFailed.reason_number`): 1 red, `test_a_failure_reason_renumbered_in_the_digest_changes_the_table`; every other test stays green, so this test is the one that holds it, as the fold claims. Unmutated it passes. |
| Ex7 (and Dt10's docstring half) | fixed | Mutation M2 (add `MERGE_HEAD`'s own commit to `published_at`'s revisions): 1 red, `test_a_stack_parents_own_values_stay_unfrozen` (line 928: the lint refuses `pilot` 4 to 5). The test builds a real stack (lower, upper, an uncommitted conflicting merge) and asserts no problems and no notes. `published_at`'s docstring now reads "Only ``base`` publishes, so ``MERGE_HEAD``'s own table is never held (O296)", which matches the code. |
| Ex8 | fixed | Mutation M6 (restore the old note condition, `text is None or digest_numbers(text) is None`): 1 red, `test_an_unreadable_table_on_main_is_a_finding_not_a_note` (an extra note appears). The case Ex8 asked for (a base table that exists but can't be read) is now tested end to end through `number_problems` on a real repository. My first M6 attempt was a no-op mutation (it never fired on the test's text); the result above is the corrected rerun. |
| Dt7 / Ar7 (fail closed) | fixed (execution side) | Mutation M3 (`check_number_ratchet` returns `[]` for an unreadable base): 4 red, the three cases of `test_a_base_table_this_reader_cannot_read_is_refused_never_passed` and the repository-level test above. `number_problems` now notes only a missing table (`text is None`); an unreadable or unknown-version base yields a finding naming why. |
| Ar7 (version line) | fixed (execution side) | Mutation M4 (drop the `table_version(text) != VERSION` check): 3 red (tree v2, tree with two markers, base v2). Mutation M5 (drop `marker()` from `render`): 2 red (byte test, read-back test). Mutation M7 (accept more than one marker): 1 red (tree with two markers). The committed table carries `<!-- digest-numbers: v1 -->` and the generator takes it from `lint_digest_numbers.marker()`, so one constant owns it. |

The commit message's guard-proof counts (1, 1, 4, 3, 2 red) match my M1 to M5 exactly.

Regeneration: `PYTHONPATH=src python scripts/digest_numbers.py > docs/generated/digest_numbers.md` from the export
root reproduces the committed file byte for byte (`cmp` identical). Also identical under `LC_ALL=C LANG=C` and when run
from another working directory with an absolute script path (the script's directory is `sys.path[0]`, so the sibling
import resolves). The test's comment and the generator's docstring state the command correctly.

Commit message claims checked: Dt7/Ar7, the version marker and who owns it, Ex6, Ex7/Dt10, Dt9 ("the 'changes the
table' tests read UTF-8": true for all three such tests), B101 and O296 exist with the content described, the guards row
names O296 and B101. Not re-run by me: the full fast suite count, whole-tree mypy and `lint_standards --base
origin/main` (out of my brief); I found nothing contradicting them. Wi5/Ar8, Ar9 and Ar11 are wording and records,
for their lenses.

Edge checked, no finding: no branch other than `phase1/refusal-ratchet` contains d41ae1c3 or 262fe656 (local and
remote refs), so no branch can have a merge base with main that holds a pre-marker table and would now fail closed;
origin/main is an ancestor of 4e463f86.

## 2. New findings

### Ex9 (NIT, deferred): one read of the committed table still uses the locale's encoding

`tests/test_lint_digest_numbers.py` line 30 (not in this fold) reads `(ROOT / lint.NUMBERS).read_text()` with no
encoding; the table holds a non-ASCII `§`. Dt9's claim is scoped to the "changes the table" tests and is true as worded,
so this is not a false claim. Failure scenario: a non-UTF-8, non-C locale. Under a C or POSIX locale Python's UTF-8
mode applies, and every row is ASCII, so the parse can't change; a strict ASCII codec is the only way it fails, and that
failure is loud. Fix (unverified): `read_text(encoding="utf-8")`. Trigger: the next change to
`tests/test_lint_digest_numbers.py`.

### Ex10 (NIT, deferred): the first version bump will be refused by its own gate

With `VERSION = "v1"` and the base check failing closed on any version it doesn't know, the branch that first moves
`VERSION` to v2 reads main's v1 table as "version v1, this reader's is v2" and gets a finding at every merge base,
unless that reader still reads v1. That is the behaviour O296 asks for (refuse an unknown version) and it fails loudly,
so it is not a defect today; but nothing in the module or O296 says the v2 reader must keep a v1 path (a migration), so
the bumping author meets it as a red gate. Trigger: the first change to `lint_digest_numbers.VERSION` (Dt8's next
`SCHEME` change is the likely one).

Tally: 0 BLOCKER, 0 SHOULD-FIX, 2 NIT (Ex9, Ex10, both deferred); Ex6, Ex7, Ex8 fixed; Dt7/Ar7 and the version line
fixed on the execution side.
