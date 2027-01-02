# Architecture review: refusal ratchet (d41ae1c3)

Lens: Architecture (`docs/code_review.md`). Commit d41ae1c3 on `phase1/refusal-ratchet`, parent 9f6fc107. Read from
the read-only export; mutations were made only in a copy under `<scratchpad>/rev-arch/x` and run with the worktree's
venv (`PYTHONPATH=src`, `PYTHONDONTWRITEBYTECODE=1`, single test files). No whole-tree lint or mypy was run.

## What holds up

- **A lint against the base, not a test, is the right kind of guard for As1.** `tests/test_refusals.py::SHIPPED`
  lives in the tree a merge resolver edits, so it cannot see a published code move; the base branch is the only
  reference a resolver can't co-edit. This matches the As1 failure.
- **The merge base, not the base's tip, is the right comparison point.** A branch behind main isn't held to codes it
  hasn't merged (`test_main_holds_a_branch_to_the_codes_it_has_merged_not_to_mains_tip`). After a *committed* merge
  of main, `merge_base(base, HEAD)` is main's tip, so a reorder the resolver commits is caught by the HEAD path
  alone. The `MERGE_HEAD` path only adds early warning during an uncommitted merge, which the gate reaches only under
  `ALLOW_DIRTY=1` (it refuses a dirty tree). That is fine, but it isn't load-bearing.
- **Reading the enum with `ast`** keeps `scripts/` from importing the base's code, and
  `test_it_reads_the_real_enum_in_order_without_importing_it` holds the parse to the real enum. A member syntax the
  parser misses (`auto()`, an annotated assignment) therefore fails on the tree side.
- **Size and separation.** `lint_refusals.py` is 51 lines and `refusal_problems` has a 6-line body.
  `lint_standards.py` is 139 lines. Splitting `size_problems` out of `main` is a clean, responsibility-aligned cut.
  Putting the check in `lint_standards` is consistent with the other base ratchets (coverage, sizes, records), which
  all take `--base` there. A separate gate step would duplicate the base plumbing for no gain.

## Findings

### Ar1 SHOULD-FIX: `scripts/lint_refusals.py::check_refusal_ratchet` holds a proxy, not the number the digest uses

**Status:** open

**Defect.** The invariant As1 cares about is "a published code keeps its number in digest member 5", and that
number is `src/simcore/core/tick_digest.py::REFUSAL_NUMBER`. The lint holds something else: the source order of
`RefusalCode` in `refusals.py`. The digest's numbering is a second, independent site that derives numbers from that
order, and nothing compared with the base holds it. Its only guard is
`tests/test_tick_digest.py::test_refusal_numbers_follow_the_append_only_enum_from_one`, which checks two things: that
the values run 1..N in dict-insertion order, and that the first code is 1. Any permutation built in insertion order
passes it.

**Failure scenario.** A change to `tick_digest.py` derives the numbers from a reordered or filtered sequence, for
example by grouping by class or skipping `RETIRED`, written so the dict still enumerates 1..N. That renumbers
published codes in every digest. The enum is unchanged, so the ratchet stays green, `SHIPPED` stays green, and the
digest test stays green. Old intent logs then no longer replay to their recorded digests.

**Evidence (mutation run).** In the copy, line 138 was changed to
`enumerate([*list(RefusalCode)[:-2], *list(RefusalCode)[:-3:-1]], start=1)`, which swaps the numbers of `agent_down`
and `bindings_invalid` (now 65 and 64). `tests/test_tick_digest.py`, `tests/test_refusals.py`,
`tests/test_lint_refusals.py` and `tests/test_replay.py` all passed (99 passed). A `sorted(RefusalCode)` mutation was
caught, but only because it moved the first code.

**Note.** sim_core §9 member 5 makes "enum order from 1" the contract, so the mutation breaks the contract at the
digest site, and the lint's docstring claim ("a published code keeps its number in the tick digest", which is also
the guards row's wording) is wider than what it checks. I'm not designing the fix here. The gap is between where the
guard sits (refusals.py text) and where the published number is made (tick_digest).

### Ar2 SHOULD-FIX: `scripts/lint_refusals.py::REFUSALS` closes As1 for one vocabulary; the same hole stays open for at least one other in the same digest member

**Status:** open

**Defect.** The lint is hard-wired to one file and one class. Digest member 5 also carries
`src/simcore/core/lines.py::FAILURE_REASONS`, numbered by tuple position: "Append-only: a reason's place from 1 is
digest member 5's number for it (O221 R3), so a reorder moves digests". Its only pin is a literal in
`tests/test_intent_log.py::test_a_lifecycle_line_carries_its_reason_s_number_from_1_in_the_closed_order`, which is
exactly the kind of co-editable pin As1 showed a resolver edits. `content/items/type_index.yaml` (O176, "its number is
permanent", `item_types.py`) is a third position-numbered, append-only sequence. I found no base comparison for it in
`scripts/` (searched `type_index` with `ratchet`, `base` and `merge`). I did not test whether that number reaches a
digest or a save.

**Failure scenario.** A merge resolver puts a new reason `timeout` before `protocol` and edits the test's two pins to
match. That renumbers `protocol` and `build` in member 5. Everything stays green, and the guards row now tells readers
that digest numbering is ratcheted.

**Evidence (mutation run).** In the copy, `FAILURE_REASONS` became `("hung", "crashed", "timeout", "protocol",
"build")`. With the test's tuple and `[1, 2, 3, 4]` edited to match, `tests/test_intent_log.py`,
`tests/test_tick_digest.py` and `tests/test_lint_refusals.py` passed (192 passed). `lint_contracts` registers
`agent_failed.reasons` (owner `agent_channel.md` §11). I did not run it (no whole-tree lint), so I don't know whether
it checks order. If it does, its doc copy is co-editable too.

**Architectural point.** The root is a recurring pattern: persisted numbers derived from declaration position, pinned
only in-tree. A per-file lint is the narrowest instance. Whether to widen it is the owner's call, but the scope should
be stated, not implied.

### Ar3 NIT: `scripts/lint_standards.py` (module docstring, `main`'s `--base` help, `ratchet_notes`) not updated for the new check

**Status:** open

**Defect.** The module docstring numbers every check (1–11) and doesn't list `lint_refusals.py`. The `--base` help
still reads "git ref whose coverage floor and size limits this branch may not loosen". `ratchet_notes` exists so that
"what the ratchets could not compare" shows rather than passes silently. When the merge base has no `refusals.py`,
`refusal_problems` returns `[]` with no note.

**Failure scenario.** A reader using the docstring as the index of checks won't find the refusal ratchet. A
`--base` pointing at a commit before `refusals.py` existed passes this ratchet with nothing said, contrary to the
module's own rule.

**Evidence.** `scripts/lint_standards.py` lines 1–21 and the `add_argument("--base", ...)` help string; the
`if before is None: return []` path in `check_refusal_ratchet`.

### Ar4 NIT: `scripts/lint_standards.py::refusal_problems` is a third copy of base resolution

**Status:** open

**Defect.** The same `--base` ref is now verified three times by separate code: `lint_repo.base_pyproject` (its own
`subprocess` with `rev-parse --verify`), `record_problems` and `refusal_problems` (each `Git.ok("rev-parse",
...)`). And the ratchets compare at different points with no single owner of that choice: coverage and sizes compare
with the base's *tip* (`{base}:pyproject.toml`), records with `merge_base(base, HEAD)`, and refusals with
`merge_base(base, HEAD)` plus `MERGE_HEAD`. Each choice may be right for its ratchet, and the refusal docstring
justifies its own. But "resolve the base once, and say per ratchet which point it compares with" has no home, so the
next ratchet will copy one of three patterns. `refusal_problems` also re-implements "no base, unknown base" handling
that `record_problems` has, in a slightly different shape (`base is None` folded into the verify).

**Failure scenario.** A change to how the base is found (for example records_git's RL12 rule, a fresh
`origin/main`) lands in one copy and not the others, and the ratchets silently compare against different commits.

**Evidence.** `scripts/lint_standards.py::record_problems`, `::refusal_problems`, `scripts/lint_repo.py::base_pyproject`.

### Ar5 NIT: `tests/test_lint_standards.py::_refused` drives `refusal_problems` with the inherited `GIT_*` environment

**Status:** open

**Defect.** `refusal_problems` builds `Git(root, os.environ)` "on purpose, as record_problems" (the command line reads
the repository it's run in). The new tests call it directly on a temp repository. With an inherited `GIT_DIR` (a
hook, `git rebase -x`), they read another repository's `main`, `HEAD` and `refusals.py`. `tests/_gitutil.py` exists to
prevent exactly this. The access is read-only, so the result is a false red, not damage. The pattern predates this
commit: existing `main(..., root=repo)` tests share it.

**Failure scenario.** The test suite runs under a hook that exports `GIT_DIR`, and the new ratchet tests fail against
the wrong repository's codes.

**Evidence (run).** A decoy repository with `RefusalCode` holding only `z`, then `GIT_DIR=<scratchpad>/rev-arch/decoy/.git
pytest tests/test_lint_standards.py -k refus`:
`test_main_refuses_a_branch_that_moves_a_published_refusal_code` and
`test_main_refuses_an_uncommitted_merge_that_puts_its_own_code_before_mains` fail, alongside the pre-existing
`test_main_refuses_a_loosened_limit` and `test_an_ignored_instructions_file_is_still_refused[.git/info/exclude]`.
Without `GIT_DIR`, everything passes (46).

### Ar6 NIT: `src/simcore/core/refusals.py` (module docstring) restates the numbering contract and describes the lint's mechanism

**Status:** open

**Defect.** sim_core §9 member 5 owns "a refusal's number is its enum place from 1". The new docstring text ("holds
every code the base branch has to its place, its number in the tick digest") restates it in the sealed core and
documents a script's behaviour there. The append-only rule is now stated in six places:

- the `refusals.py` docstring
- the generated `docs/generated/refusals.md` header (rendered from `refusals.render`)
- the `tests/test_refusals.py` module docstring and the `SHIPPED` comment
- the `lint_refusals.py` docstring
- the `tick_digest.py` comment at `REFUSAL_NUMBER`
- the guards row

Each is a short pointer rather than a second statement of a value, so this is B36 prose drift risk, not a contract
fork.

**Failure scenario.** The lint's scope or mechanism changes (see Ar1 and Ar2), and the core docstring keeps
describing the old behaviour. Nothing checks it.

**Evidence.** The diff hunk in `src/simcore/core/refusals.py`; `docs/design/sim_core.md` line 228–229.

## Not findings (checked)

- **"Push invariants into types."** `check_refusal_ratchet(tree_text: str | None, base_text: str | None)` uses `None`
  for both "no file" and, through `refusal_codes`, "unparseable". The cases are reported distinctly enough
  (`this tree has none it can read`) that a type split would add little.
- **Layering.** `scripts/` reading `src/` by path (not import) matches `lint_gates` and `lint_inputs`.
- **Branch-to-branch merges (stacks).** A reorder among codes not yet on main is outside "published" by design and
  moves no recorded main digest. Once the branch merges main, the HEAD merge base catches it.

Tally: 0 BLOCKER, 2 SHOULD-FIX (Ar1, Ar2), 4 NIT (Ar3–Ar6); all open.
