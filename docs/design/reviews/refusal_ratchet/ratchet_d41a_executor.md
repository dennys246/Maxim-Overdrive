# Executor review: refusal ratchet (d41ae1c3)

Lens: Executor (does it do what it claims, on the shipped path; can each test fail). Read from the read-only export
of d41ae1c3 and its diff; mutations run on a private copy under `<scratchpad>/rev-exec/tree`, single test files only,
`PYTHONDONTWRITEBYTECODE=1`, the ratchet worktree's venv.

## Shipped path

- `scripts/prepush.sh` runs `scripts/lint_standards.py --base "$BASE"` (line 107), `BASE` defaulting to `origin/main`
  (else `main`). It dies earlier (line 79) when there is no merge base, and refuses a dirty tree unless
  `ALLOW_DIRTY=1`.
- `.github/workflows/test.yml`, `nightly.yml` and `drift.yml` run `scripts/prepush.sh` with `fetch-depth: 0`, so
  `origin/main` and the merge base resolve. On a `pull_request` run HEAD is the PR's merge ref, so
  `merge_base(origin/main, HEAD)` is main's tip: the ratchet fires against everything main has published. That is
  the real protection, and it is live.
- `main()` calls `refusal_problems(files, root, args.base)`; removing that call turns
  `test_main_refuses_a_branch_that_moves_a_published_refusal_code` red (checked below).
- `REFUSAL_NUMBER = {code: n for n, code in enumerate(RefusalCode, start=1)}` (`src/simcore/core/tick_digest.py:138`)
  confirms the premise: a code's place is its digest number.

## Mutations (each applied to the copy, test file run, restored)

| Mutation | Result |
|---|---|
| `lint_refusals.check_refusal_ratchet`: `now[n - 1] != code` becomes `code not in now` | 2 failed: killed |
| `refusal_codes`: drop the `isinstance(..., str)` filter | 1 failed: killed |
| `check_refusal_ratchet`: return `[]` when the tree has no enum | 1 failed: killed |
| `check_refusal_ratchet`: `n > len(now) or ...` becomes `n <= len(now) and ...` (removal unseen) | 1 failed: killed |
| `refusal_problems`: compare with `{base}` tip instead of the merge base | 1 failed (behind-main test): killed |
| `main`: drop the `refusal_problems` call | 1 failed: killed |
| `refusal_problems`: always `return []` | 2 failed: killed |
| `refusal_problems`: drop the unknown-base guard | 1 extra failure in the file: killed |
| `refusal_problems`: during a merge, check `HEAD` only (drop `MERGE_HEAD`) | 1 failed: killed |
| `refusal_problems`: during a merge, check `MERGE_HEAD` only (drop `HEAD`) | **survives** (Ex1) |
| `refusal_problems`: read the working file directly instead of `files.get` | survives: equivalent today |

Baseline note: in the export (not a git repository, specgen1b excluded) `tests/test_lint_standards.py` has two
failures before any mutation (`test_the_repository_documents_need_no_marker_exemption`,
`test_every_rule_in_the_repository_has_one_guard_row_and_every_row_one_rule`); they come from the export, not from
the commit, and mutation results above are counted against that baseline. `tests/test_lint_refusals.py` is 10/10
green, and the three new repository tests in `tests/test_lint_standards.py` are green.

`test_it_reads_the_real_enum_in_order_without_importing_it` also holds the parse to the real enum, so a future member
written as `auto()`, an annotated assignment or a value alias (forms the AST reader skips or counts differently) turns
that test red rather than silently blinding the ratchet. Good.

## Findings

| Id | Severity | Where | Status |
|---|---|---|---|
| Ex1 | SHOULD-FIX | `tests/test_lint_standards.py::test_main_refuses_an_uncommitted_merge_that_puts_its_own_code_before_mains` | open |
| Ex2 | NIT | `scripts/lint_standards.py::refusal_problems` | open |
| Ex3 | NIT | `scripts/lint_standards.py::refusal_problems` | open |
| Ex4 | NIT | `scripts/lint_standards.py::refusal_problems` | open |
| Ex5 | NIT | `scripts/prepush.sh` (step label), `scripts/lint_standards.py::main` (`--base` help) | open |

### Ex1 (SHOULD-FIX): HEAD's merge base during a merge is untested

Defect: `refusal_problems` checks both `HEAD`'s and `MERGE_HEAD`'s merge base while merging, but no test needs
`HEAD`'s. Mutating `heads = ["HEAD", "MERGE_HEAD"]` to `["MERGE_HEAD"]` during a merge leaves every test green.
The only merge test merges `main` itself, where `merge_base(main, MERGE_HEAD)` is main's tip and already holds
everything `HEAD`'s merge base holds, so `HEAD` is redundant there.

Failure scenario (reproduced, `<scratchpad>/rev-exec/probe.py`): a stack. `lower` was cut from main before main
appended `z`. `upper` has merged the newer main (codes `a, b, z`) and appends `u`. While `upper` merges the stale
`lower`, a resolver writes `a, b, u, z`. `MERGE_HEAD`'s merge base with main predates `z`, so only `HEAD`'s holds it.
Current code reports "`'z'` is number 3 on the base and number 4 here". With the mutation that line goes away and no
test notices. This is the stacked-PR shape the commit cites (the merge of #198 into #200; #200's PR base is #198's
branch). A later edit that "simplifies" to `MERGE_HEAD` alone would ship unguarded.

Ran: the mutation table row above; `probe.py` against a temporary repository with the unmutated code (finding
present).

### Ex2 (NIT): the same finding is printed once per head

Defect: during a merge both heads' published texts are checked and the findings concatenated, with no dedupe.

Failure scenario (reproduced, `probe.py` second half): `upper` has already merged main (`a, b, z`) and is merging
main again (`m` appended), and the resolver swaps `a` and `b`. Output: the `'a'` and `'b'` lines each appear twice,
then the `'m'` line. Five findings for three moved codes; the gate's count (`FAIL (5 finding(s))`) overstates.

Ran: `probe.py` (findings2 output).

### Ex3 (NIT): a git failure is a traceback, not a finding

Defect: `Git.merge_base` runs with `check=True`, so when `--base` and HEAD share no history (an orphan branch, a
shallow clone whose depth stops short of the merge base) `lint_standards.py --base X` stops with
`subprocess.CalledProcessError: ['git', 'merge-base', 'HEAD', 'main'] returned non-zero exit status 1` instead of
naming the problem. It is loud, not swallowed, and on the shipped path `prepush.sh` dies at line 79 first, with
CI at `fetch-depth: 0`, so only a direct run is affected. `record_problems` has the same call earlier in `main()`, so
this predates the commit; noted because the new code repeats the pattern and its docstring says an unknown base "is
already a finding" while an unrelated base is not.

Ran: `<scratchpad>/rev-exec/probe2.py` (orphan branch, `refusal_problems(..., "main")` raises
`CalledProcessError`).

### Ex4 (NIT): main's own CI run cannot fire; the guarantee rests on the PR run and git's conflict

Defect: on a push to main, `BASE=origin/main` equals HEAD, so `merge_base` is HEAD and the ratchet compares main
with itself: always green. The check therefore holds only on branch and PR runs. Two PRs that each append a code at
the end each pass against the main they saw; what stops the second from landing with a stale green is git's textual
conflict at the shared insertion point, which I reproduced (two branches each appending after the last member:
`Automatic merge failed`), after which GitHub runs no CI and refuses the merge until main is merged in, and that merge
is gated. That is sound for appends at the end, but it is not stated anywhere; the commit's claims (lint docstring,
`docs/standards_guards.md` row) read as if the lint alone guarantees it. Whether the ruleset requires branches to be up
to date was not checked (no network).

Ran: the conflict experiment in `<scratchpad>/rev-exec/cx`; read `.github/workflows/test.yml` and `prepush.sh`
lines 73-79.

### Ex5 (NIT): two labels don't mention the new check

`scripts/prepush.sh` line 106's step label lists "coverage and size ratchets against $BASE" but not the refusal
ratchet, and `--base`'s help in `lint_standards.main` still reads "git ref whose coverage floor and size limits this
branch may not loosen". A reader of the gate log can't tell the refusal ratchet ran.

Ran: read both files in the export.

## Edge cases checked, no finding

- Unknown `--base`: `refusal_problems` returns `[]` and `base_pyproject` reports it; guard proved by mutation.
- Base without `refusals.py` at the merge base: `texts_at` gives `None`, nothing to compare (unit-tested).
- Tree lost the enum, renamed the class, used the functional form, moved the module, or holds conflict markers
  mid-merge: "this tree has none it can read", a finding (loud).
- Branch behind main: held to its merge base, by design and tested; its PR's merge ref is held to main's tip.
- Rebase: HEAD is on the new base, so the rebased commits are held to it. Cherry-pick: `CHERRY_PICK_HEAD` is not
  consulted, so a cherry-picked main commit's code moved by the resolver is caught only when main is next merged or
  at the PR run; acceptable given Ex4's PR run.
- Detached HEAD: `HEAD` resolves; no difference.
- Main deliberately retiring a code: the module rule is `RETIRED`, never removed, and the lint enforces exactly that;
  a retirement in place keeps the value and passes.

Tally: 0 BLOCKER, 1 SHOULD-FIX, 4 NIT.
