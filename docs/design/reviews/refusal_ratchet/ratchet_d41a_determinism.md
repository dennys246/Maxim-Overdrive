# Determinism and replay review: refusal ratchet (d41ae1c3)

Lens: Determinism and replay (`docs/code_review.md`). Commit d41ae1c3 on `phase1/refusal-ratchet`, parent 9f6fc107.
Read from a read-only export of the commit; mutations ran in scratch copies of it, with the worktree's venv and
`PYTHONPATH` set to the copy's `src/` (checked: `simcore.__file__` resolved into the copy).

Question asked: does the ratchet hold the digest contract (`tick_digest.REFUSAL_NUMBER`, enum position from 1, in
`sha256/raw-3` member 5)? Answer: for the case it was written for (a resolver putting a branch's codes before main's
plain `NAME = "value"` members, merging main) yes, and its tests show it. It has two holes: it fails open on member
forms its `ast` reader skips (Dt1), and it doesn't hold the codes of a branch being merged that isn't yet on the
base, which under the stack habit is the usual merge (Dt2). The only check outside the lint that pins the numbers
is the replay golden, and it only compares where the environment matches (Dt3).

## Findings

### Dt1 SHOULD-FIX: `scripts/lint_refusals.py::refusal_codes`: misses member forms the runtime enum counts

**Defect.** `refusal_codes` keeps only `ast.Assign` statements whose value is a `str` `ast.Constant`. Any other
statement in the class body that Python's `Enum` turns into a member is invisible to it, but
`enumerate(RefusalCode, start=1)` counts it, so every code after it shifts in member 5 and the lint stays silent.

**Evidence.** Probe (each case is a `StrEnum` named `RefusalCode`; `ast` = `refusal_codes`, runtime = `[c.value for c in RefusalCode]`):

| body | ast | runtime |
|---|---|---|
| `B: str = 'b'` (annotated) | a, c | a, b, c |
| `B = 'b' + 'x'` | a, c | a, bx, c |
| `B, X = 'b', 'x'` | a, c | a, b, x, c |
| `B = enum.auto()` | a, c | a, b, c |
| `B = f'b'` | a, c | a, b, c |
| `if True: B = 'b'` | a, c | a, b, c |
| two `class RefusalCode` in the module | first's: a | last's: b, a |
| `B = 'a'` (alias) | a, a, c | a, c |
| `_order_ = 'A C'` | 'A C', a, c | a, c |

The last two rows fail closed (a false refusal, see Dt4). The rest fail open. Shipped-path check: in a copy of the
export I inserted `FUEL: str = "fuel_x"` after `BAD_JSON` in `src/simcore/core/refusals.py`.
`check_refusal_ratchet(tree, base)` returned `[]`, while at runtime `list(RefusalCode)[1]` was `fuel_x`, which moves
every published code's number up by one.

**What does catch it.** `tests/test_lint_refusals.py::test_it_reads_the_real_enum_in_order_without_importing_it`
went red on that mutation: it holds the parse to the imported enum, but only for the tree. So the full gate holds,
because pytest runs that test. But:
- the lint's docstring, the guard row added to `docs/standards_guards.md` and the `refusals.py` docstring all cite
  `scripts/lint_refusals.py` as the thing that holds the place. None of them says the guarantee also needs that test.
  A later change that drops or relaxes the test (it says it's "the one test that holds the parse to the enum", but
  nothing marks it as half of the ratchet) leaves the lint unsound with nothing going red;
- the reason the MERGE_HEAD branch exists is to check an uncommitted merge, which `prepush.sh` refuses unless
  `ALLOW_DIRTY=1`. In practice a resolver runs `scripts/lint_standards.py --base origin/main` by itself mid-merge, and
  then only the lint runs. An annotated or `auto()` member put before main's codes passes that check.

**Failure scenario.** A resolver merging main into a branch keeps the branch's new code first and writes it as
`FUEL_SPENT: str = "fuel_spent"` (annotated members are common in typed code), runs the lint alone, sees it pass, and
signs the merge. Every main code after it is renumbered in member 5. The full gate then goes red on the paired test,
after the merge commit is already signed. On a branch where someone has "fixed" that test, nothing goes red, and logs
recorded on main stop replaying digest for digest with no reason shown (Dt3).

**Fold status:** open. Proposed direction, unverified: make the reader fail closed, so that any statement in the class
body it can't classify as a plain string member, a docstring or a comment is a finding. Or say in the lint and the
guard row that the paired test is half of the guarantee.

### Dt2 SHOULD-FIX: `scripts/lint_standards.py::refusal_problems`: the merged branch's own codes aren't held

**Defect.** During a merge, `refusal_problems` compares the tree with `merge_base(base, MERGE_HEAD)`, which is the
base's codes as of where the incoming branch left main, not the incoming branch's own codes. When a branch merges a
branch that isn't on the base yet (a stack parent, which the standing stack habit makes the usual case), the parent's
codes aren't held at all, uncommitted or committed. The commit says it is meant to catch "the second branch placing
its own codes ahead of main's, including in an uncommitted merge before it is signed". That holds for codes already on
main. For codes in an unlanded parent it doesn't hold until the parent lands.

**Evidence.** Probe test, a copy of the `coded` fixture in `tests/test_lint_standards.py`: main = (a, b). `parent`
appends p1. `work` appends c1, merges `parent` with `--no-commit` (conflict) and resolves to (a, b, c1, p1).
- uncommitted: `refusal_problems` → `[]`
- committed: `[]`
- after `parent` lands on main with `--no-ff`: `'p1' is number 3 on the base and number 4 here`

So the check only fires once the parent is on main. On GitHub, CI's synthetic merge ref would catch it on the
child's PR at that point, as long as the parent landed by merge commit (this repo's practice). If the parent landed by
squash, the parent's tip isn't an ancestor of main. The probe didn't cover the squash case: unverified.

**Failure scenario.** #200 stacks on #198. #198 appends codes, and the parent branch commits digests that number them
(a regenerated replay golden, a recorded playtest log). #200 merges #198 with its own codes first and signs. Nothing
complains until #198 is merged to main. Then #200 has to renumber codes again, and any artifact recorded on #200 in
between carries numbers that are wrong for both branches.

**Fold status:** open. Proposed direction, unverified: during a merge, also compare against MERGE_HEAD's own
`refusals.py`, not only against its merge base with `--base`. Whether a parent's unlanded codes count as "published"
is a contract question for the owner or the Architecture lens, not one for this lens to decide.

### Dt3 NIT (pre-existing; the answer to "would anything go red independently?"): the golden is the only independent pin, and it is environment-gated

**Defect.** Outside the lint and its paired test, the only checks on refusal numbering are:
- `tests/test_tick_digest.py::test_refusal_numbers_follow_the_append_only_enum_from_one`, which pins the formula
  (positional, from 1). Verified: changing `start=1` to `start=2` turned it red.
- the committed replay golden `tests/fixtures/replay/v2/alley.log`. Its session (`tests/_log.py::session`) is
  refused at stage 2 three times (`act_not_offered`, `no_regulation`, an act in the actor's leave tick), so those
  numbers are inside its committed digests.

But `test_the_committed_golden_replays_digest_for_digest_where_its_bits_match` compares digests only where every bit
entry matches the recording's (CI Linux with matching `cpu_features`). Verified on this Mac: swapping `not_int` and
`bad_shape` in the enum and in `SHIPPED` left `test_tick_digest.py`, `test_replay.py` and `test_intent_log.py` green
(253 passed; the only reds were `test_refusals.py`'s class-table order and the generated artifact, which a resolver
regenerates in the same edit). With `start=2`, `test_replay.py` and `test_intent_log.py` also stayed green. The
intent-log header doesn't bind the refusal vocabulary: `registry` is the field registry, `vocabulary` is the record
kinds, and `tick_digest` stays `sha256/raw-3`. So a log recorded before a renumbering, replayed after it, diverges at
the first refused tick, and replay can't name the cause.

**Failure scenario.** A renumbering that gets past the lint (Dt1 or Dt2) is caught only on a CI host whose CPU
features match the golden's recording, and is then reported as an unexplained digest mismatch.

**Fold status:** open. This is not the diff's defect. It belongs with the known gap
`replay-across-environments-checks-no-outcome-class`, or a header entry could pin the refusal vocabulary's digest
(unverified, and a format change).

### Dt4 NIT: `scripts/lint_refusals.py::refusal_codes`: counts non-members as codes

**Defect.** An alias (`X = "bad_json"`), `_order_` and `_ignore_` string assignments are read as positions, though
the runtime enum has no member for them (probe rows above). Adding `_order_` (an `Enum` feature that would itself
check the order) or an alias anywhere before the end gives a false "number N on the base and number N+1 here"
refusal. This fails closed, so there's no digest risk, but the error message points at the wrong cause.

**Fold status:** open.

### Dt5 NIT: `scripts/lint_standards.py::refusal_problems`: duplicate findings, and a traceback without a merge base

**Defect.** (a) During a merge the check runs once per head, so a tree it can't read (conflict markers left in the
file) prints the same "this tree has none it can read" finding twice. Seen in the probe. (b) `Git.merge_base` runs
with `check=True`. If `HEAD` or `MERGE_HEAD` has no merge base with `--base` (a shallow or bundle clone, or a merge
of unrelated history), running the lint directly dies with `CalledProcessError` instead of giving a finding.
`prepush.sh` dies first for HEAD ("no merge base"), but not for MERGE_HEAD. (b) is unverified by a run; I read it
from the code.

**Fold status:** open.

### Dt6 NIT (pre-existing pattern): `tests/test_lint_standards.py::_refused`: git under the inherited environment

**Defect.** `refusal_problems` builds `Git(root, os.environ)` "on purpose" for the gate. The new tests call it on a
temp repository with the test process's environment, so an inherited `GIT_DIR`, `GIT_WORK_TREE` or
`GIT_INDEX_FILE` (a hook, `git rebase -x`) would point the ratchet's git at another repository, and the test's result
would depend on its environment. AGENTS.md wants tests to run git only through `tests/_gitutil.py`. The existing
`record_problems` tests through `lint.main` already do the same thing, so this copies the pattern rather than
introducing it. Unverified whether any shipped path exports `GIT_DIR` into pytest.

**Fold status:** open.

## Checked, no finding

- **CI depth.** `test.yml`, `nightly.yml` and `drift.yml` check out with `fetch-depth: 0` and run
  `BASE=origin/main scripts/prepush.sh`. On a PR, HEAD is the synthetic merge ref, so the base compared is main's
  current tip. On a push to main the comparison is trivially against itself.
- **Stale local base.** `prepush.sh` prefers `origin/main` over a local `main`, never fetches, and prints the base it
  compared against. A stale `origin/main` holds fewer codes, never different ones, so a local pass can miss
  something but can't refuse wrongly. CI compares against the fresh tip.
- **No hidden inputs.** The lint reads no wall clock and no branch name other than `--base`. It reads the working
  tree's `refusals.py` (conflict markers fail closed, as seen) and the base's file by `cat-file`.
- **Digest version bump.** A versioned renumbering (raw-4) would change `REFUSAL_NUMBER`'s formula in `tick_digest.py`
  and leave the enum in place. The ratchet reads only the enum, so it doesn't block that. Moving the enum itself is
  forbidden anyway by `refusals.py`'s append-only rule and `CLASSES`' order test. One gap: nothing ties the lint's
  premise ("place is the number") to `SCHEME`. After a scheme that stops numbering by position, the lint would still
  run but would no longer guard the digest, and its messages would be wrong. Not a defect today.
- **Wire and log.** Codes travel and are logged by value (the wire spelling), not by number. Only member 5 depends on
  position, which matches the lint's docstring.

Tally: 0 BLOCKER, 2 SHOULD-FIX (Dt1, Dt2), 4 NIT (Dt3, Dt4, Dt5, Dt6); all open.
