# Round 1, Executor lens: `phase1/lock-135` (`d12627c..9fd6d01`)

Reviewer: independent, read-only. All runs used the worktree's `.venv` (pymaxim 1.3.5, import-linter 2.17, grimp 3.20,
rich 15.0.0, numpy 2.5.5, scipy 1.18.1). Mutations and comparisons ran on `git archive` copies under the scratchpad.

## Findings

### E1, BLOCKER: the brief's exit test fails as written (`docs/plans/next_steps/2r_lock_135.md`, exit test line 5; `tests/fixtures/records/today/docs/lessons_maxim_in_games.md`)

**Defect.** The exit test's line `! grep -rq 'test_maxim_fixes_pending' tests scripts src pyproject.toml || exit 1`
matches `tests/fixtures/records/today/docs/lessons_maxim_in_games.md:604`. That file is the records layout's frozen
copy of the lessons file at `a5cf4bd` (`tests/test_records.py:4`, `TODAY`), and it quotes lesson 41's evidence. Run
with the system grep (`/usr/bin/grep -rl ...` lists exactly that file), the exit test stops at that line with exit 1.
None of the three commit messages says the exit test was run.

**Failure scenario.** The session reports the step "done" with an exit test that is red when the owner or CI runs it.
Under the honesty rule that is a false "done".

**Fix (direction, partly verified).** Don't edit the fixture: it is a byte-for-byte round-trip input for
`test_records.py` and `test_records_migrate.py`, so changing it would break their reason to exist. The brief's grep is
too broad, and this needs a recorded deviation: say in the PR body and the review record that the exit test fails on
that fixture alone, and get the owner's acceptance (or an amended brief that excludes `tests/fixtures`). Verified:
with `--exclude-dir=fixtures` on that line, the whole exit test passes (check_lock PASS; the three test modules, 121
passed in 83 s; `lint_standards.py` exits 0; `EXIT-OK`).

### E2, SHOULD-FIX: lesson 61's headline claim is false (`docs/lessons/61-a-fix-that-arrives-as-a-deprecation-keeps-a-strict-gate-red.md`)

**Defect.** The title says the gate "can't tell that from the defect", and the body says the strict gate "keeps
failing, and its failure looks the same as the defect still being there". It doesn't. With the defect present (1.3.4)
the gate was `XFAIL`, a passing outcome. On 1.3.5 it is `FAILED` with a `DeprecationWarning`, a red suite. I ran the
deleted module from `d12627c` against 1.3.5 (scratch copy, project `pyproject.toml` and `conftest.py`):

```
FAILED test_a_world_time_of_zero_is_a_time            (DeprecationWarning)
FAILED test_the_embedding_store_refuses_a_pickled_file  [XPASS(strict)]
FAILED test_pymaxim_admits_rich_14                    [XPASS(strict)]
FAILED test_the_zero_time_gate_passes_once_zero_is_honoured (DeprecationWarning)
4 failed, 2 passed
```

So the gate did tell the two apart: green (XFAIL) while the defect stood, red (FAIL) once the contract changed, and
that red is also different in kind from the XPASS red of the other two. That is `raises=AssertionError` working as
CLAUDE.md intends ("a precondition the gate needs raises something other than its `raises=` type"). The lesson's
consequence ("read the failure's exception before reading it as 'not fixed yet'") rests on the false premise: a
defect still present never shows as a failure. Also, the warning that fails the test is raised by
`record(timestamp=1.0)` (traceback: `_ignore_caller_clock("record", "timestamp")`), before `get_totals(now=0.0)` is
reached. The lesson attributes it to `get_totals`' keyword.

**Failure scenario.** Lessons are "the evidence base for pushbacks to Maxim". A later session reads lesson 61, treats a
plain FAIL from a strict gate as ambiguous with "still broken", and either waits on a release or argues upstream from
a mechanism that isn't real. It also misteaches how `raises=` behaves, which B34 depends on.

**Fix (unverified wording).** Restate the lesson as what happened: a fix that arrives as a deprecation makes a strict
gate with a narrow `raises=` fail plainly, neither XFAIL nor XPASS. That third outcome is the signal the contract
changed, and it needs an owner ruling (O141), not another release. Name `record(timestamp=...)` as the call that
warned. The slug and title change with it (`scripts/records.py` handles a renamed record; regenerate the index).

### E3, NIT: O141 and the OD-I1 row name the wrong call as the one that warned (`docs/design/decisions/boundaries/O141-*.md`; `docs/roadmap.md` OD-I1)

O141 says "O75's gate held only `get_totals`, so on 1.3.5 it failed on the `DeprecationWarning`". The first warning
comes from `record(timestamp=1.0)` (see E2's traceback). The ruling's conclusion stands, since `get_totals(now=...)`
warns too (`cost_tracker.py:491` in 1.3.5). The OD-I1 row also keeps the 1.3.4 line numbers (`:376`, `:469`, `:480`).
In 1.3.5 the three methods are at `:383`, `:489` and `:502`. The brief asked for the sites "as you read them in the
release". Trigger: fold with E2 if the text is touched anyway.

### E4, NIT: two live documents still point at the deleted module (`docs/maxim_upstream/joint_plan_DRAFT.md` JP14; lesson 41)

JP14 lists `tests/test_maxim_fixes_pending.py` as a vehicle with status "exists; the 1.3.5 flip is intended". The
file is now gone and the flip has happened. That draft is meant for Maxim. Lesson 41 says the module "holds OD-I1,
OD-I3 and OD-I6 red on pymaxim 1.3.4", which is accurate as history but present tense. Neither file is in the brief's
touch list, so name them in the PR body for the upstream lane (O77, brief 3) rather than editing them here. Trigger:
the upstream lane's next run at 1.3.5.

## Checked and found sound

- **Locks reproduce.** `uv pip compile pyproject.toml --extra dev --extra maxim --python-version {3.12,3.14}
  --no-header`, run on copies of HEAD's lockfiles, gives a byte-identical body for both, with the header lines
  excluded. Only pymaxim, grimp, import-linter and rich move, plus their `via` annotations. numpy and scipy don't
  move. The headers are restored. `check_lock.py`: PASS, 0 differences.
- **"Newest pair that resolves".** With the two pins removed and `--upgrade-package import-linter --upgrade-package
  grimp`, uv picks import-linter 2.17, grimp 3.20 and rich 15.0.0. Confirmed.
- **The contracts read the same.** `lint-imports` under 2.17: 11 kept, 0 broken, exit 0. import-linter 2.6 (the main
  checkout's venv, read-only) on the same HEAD tree also gives 11 kept, 0 broken. The two outputs differ only in
  wrapping and ANSI codes. `prepush.sh::lint_imports` reads only the exit code. `lint_imports_command` still exists
  in 2.17.
- **grimp's graph is unchanged.** `tests/_imports.py`'s `_GRAPH` script was run on a copy of HEAD's `src/`
  (`simcore`, `maxim_overdrive`, `include_external_packages=True`) with grimp 3.13 and with grimp 3.20. Its JSON
  output is byte-identical (64 modules). So `ALLOWED` and `EXTERNAL_NAMES` in the input-allowlist tests see the same
  graph, and the upgrade weakens neither guard. I did not repeat the author's mutation proofs (`import maxim` and
  `import http.client` in `heat.py`). The identical graph and the identical contract outcomes cover the same ground.
- **The 1.3.5 site claims (O141, OD-I1).** In the installed release, `salience_map.py:227` and
  `salience_network.py:222` use `is not None`. `CostTracker.record`, `get_totals` and `get_per_provider_totals` call
  `_ignore_caller_clock` (lines 396, 491 and 504). No `x or time.time()` remains at the five sites. Overdrive's
  `src/` has no `CostTracker` caller.
- **The gates' deletion is justified on 1.3.5.** OD-I3 and OD-I6 are `XPASS(strict)`, and OD-I1 fails as described.
  Their stand-ins have nothing left to prove once the gates are gone. Nothing in `tests/`, `scripts/`, `src/` or
  `pyproject.toml` still references the module, apart from E1's fixture. No `rich` import anywhere in the tree's code.
- **Rest of the exit test.** OD-I1, OD-I3 and OD-I6 each carry a **Done:** that names 1.3.5. OD-I1 cites O141. O141's
  record file exists. The step's row was already in the next-steps table on main (`docs/roadmap.md:124`).
  `lint_standards.py` passes, so the records, indexes, ids and guards are consistent.
- **Review record.** The stop rule is committed before the round, as `rules.md` asks.

Not checked: whether the stage 1b session and the owner were told before the push (brief part 5). It is a process
step with no artifact in the diff. The author should confirm it in the PR body.

## Summary

One BLOCKER (E1: the brief's exit test fails on a frozen fixture; needs a recorded deviation and the owner's
acceptance, not a fixture edit). One SHOULD-FIX (E2: lesson 61 states a mechanism that the run contradicts). Two NITs.
The lock moves themselves are correct, reproducible and contract-neutral.
