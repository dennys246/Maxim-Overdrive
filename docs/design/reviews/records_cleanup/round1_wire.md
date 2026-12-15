# Wire integrity lens: `phase1/records-converter-cleanup` at 6c915f4 (base origin/main 91120b1)

## Summary

No BLOCKER. One SHOULD-FIX: two new sentences in `records_layout.md` misstate history. Two NITs. Every consumer of
what was deleted is gone or still works. None of the seven branches that will merge touches the changed files apart
from `docs/roadmap.md`, and each merges into 6c915f4 without a conflict. The shipped command line behaves as its
docstrings say. I agree with all three scope calls.

## What I checked, and how

- **References to deleted names, whole tree at 6c915f4:** `git grep` for `records_hand`, `records_migrate`,
  `records_decisions`, `records_branch`, `migrate-branch`, `slugify`, `TODAY`, `HAND_FILE`, `fixtures/records/today`
  and `records-build`, over everything (`.github`, `ci/`, `pyproject.toml`, `scripts/prepush.sh`, `scripts/lint_*.py`,
  `gate_rows.py`, `tests/test_isolation.py`, `tests/test_tooling_config.py`, `spikes/`). The only hits outside reviews
  and plans are history: the RL17 record and its `decisions_index.md` row, `records_layout.md` §8 and §9, and roadmap
  rows 4 and "4 clean-up". Nothing in `pyproject.toml` (coverage omit, size limits, mypy, ruff, importlinter), CI,
  prepush or `ALLOWED_SPAWNS` names a deleted file. `ALLOWED_SPAWNS` names only `records_git.py::_git`, which stays.
  `SLUG_CHARS`, no longer imported by `records.py`, is still used by `records_fields.Slug`.
- **Unmerged branches** (`git fetch`, then `git branch -a --no-merged origin/main`): `phase1/dev-velocity`,
  `phase1/slice2`, `phase3/affordance-lifecycle` (local and origin), `phase3/mental-map-upstream` (local, and origin at
  `ffc4750`, whose merge base is `bc66df0`), `phase6/specgen-structure-brief` (local and origin, merge base `021b076`),
  `phase6/specgen1c-step3` (local and origin) and `phase6/specgen1c-step4`. All of them hold `fcbecf7`.
  `phase6/specgen-spike` lacks it, as the brief expects (O115).
  - None of these branches changes `scripts/records*.py`, `scripts/lint_records.py`, `tests/_records.py`,
    `tests/test_records*.py`, `tests/fixtures/records/` or `records_layout.md` against its merge base. A `git grep` of
    each tip for `slugify`, `records_tree.TODAY` or the deleted modules finds only the unchanged base copies.
  - Only the two `phase3` branches change `docs/roadmap.md`, and only rows 5b, OD-I14 and OD-C19, far from lines 62,
    112 and 121.
  - `git merge-tree --write-tree 6c915f4 <branch>` exits 0 for all eight refs: no conflicts.
- **The shipped command line**, run in a scratch copy (`git archive 6c915f4` into
  `<scratchpad>/review_rc/wire/tree`, `git init` and a commit there, using `<worktree>/.venv/bin/python`):
  - `index` printed "16 generated file(s), 404 record(s)", exited 0 and left the tree clean, with no `origin`.
  - `renumber O1` exited 1 with "'O1' is not old=new with two different ids".
  - `renumber O99999=O99998` exited 1 with a clear "git fetch -q failed" (no origin), not a crash.
  - `migrate-branch` exited 2 with argparse's "invalid choice … (choose from index, renumber)".
  - `--help` lists only `index` and `renumber`.
- **The hand-edit message.** I added three edits to generated files in the scratch copy: a decision row added by hand,
  a line in `known_gaps.md`, and a rewritten header line in `lessons_maxim_in_games.md`. For each, `index` exited 1,
  named the file and the line, printed `HAND_EDIT` ("a hand edit. Move it into its record or _header.md, then run
  `scripts/records.py index`") and wrote nothing.
- **Tests:** `pytest -q tests/test_records.py tests/test_records_branches.py` in the scratch copy: 161 passed in 45 s.

## Findings

### SHOULD-FIX 1: `docs/design/records_layout.md` §8 ("The converter is gone") and §9 R4 misstate what ran

**Defect.** §8 now says "`migrate` and `migrate-branch` (…) ran as R3 (#86, `fcbecf7`)", and §9 says "**R4, a late
branch:** none needed it". Both are false. R3 ran `migrate` only. `migrate-branch` ran as R4, on both late branches:

- `74cc7a5` "Migrate the branch's record edits to one file per record (step 4's migrate-branch)" and its second run
  `e56bb1f`, merged in #88;
- `b16f6e9` and its second run `b6c6d77`, merged in #89 (`git log --oneline origin/main | grep -i migrat`).

The roadmap row 4 on this same branch says "Both late branches migrated and merged (#88, #89)", so the design and the
roadmap now disagree.

**Failure scenario.** A session later auditing the migration, or deciding whether a branch from before the migration
can be brought back with the history copy at `91120b1`, reads §9's "none needed it". It concludes that
`migrate-branch` was never exercised on a real branch, when it ran four times on two branches. It then judges the
tool's track record, or R4's lessons, from a false premise. It is a one-owner design document stating a false
historical fact.

**Fix (unverified as text; the commits are verified by the `git log` above).** In §8, say `migrate` ran as R3 (#86,
`fcbecf7`) and `migrate-branch` ran on the two late branches (#88, #89). In §9, replace "none needed it" with "the two
late branches ran it (#88, #89)". This adds no words net, since the fix replaces text.

### NIT 1: `scripts/lint_records.py::changes` keeps the migration window (`migrated = bool(base)`)

**Defect.** When the base holds no records, `changes` lets any new record hold `unknown` and `amended_by_external`.
The converter that this window existed for is gone. Since `merge_base` raises when there is no merge base, the window
opens only on a base from before the migration, which today means `phase6/specgen-spike` alone. The code still
describes this as "what only the migration may write", and no writer now exists.

**Failure scenario.** Contrived: a branch cut from before `fcbecf7` is revived instead of being remade from `main`,
which §8 tells it to do. On it, a hand-written record with `date: unknown` passes the lint.

**Status.** Outside the brief's letter: it says "parts that only the converter uses", and this is the lint. I leave it
to the author. Trigger: the next change to `lint_records.py`, or any revival of a pre-migration branch.

### NIT 2: `docs/design/records_layout.md` §6, the folded line is 145 characters

**Defect.** The rewritten sentence "…is a hand edit, and `index` refuses, names it, and says to move it into its
record or `_header.md`." runs to 145 characters, where the document otherwise wraps at 120. Other lines in the file
already exceed 120 (lines 40 and 225 to 229), so no check enforces the width. This is cosmetic. Its wording is
accurate: it matches `HAND_EDIT` and the behaviour I ran.

## On `HAND_EDIT` and §6, §7

The new text covers every case that can arise on a branch holding the migration:

- a line added or changed by hand: move it into its record or `_header.md`, then run `index`;
- a stale file that only `index` wrote: the separate message "it is stale: run `scripts/records.py index`";
- a conflict: resolved by `index`, as `test_index_resolves_a_conflict_whichever_side_the_record_keeps` covers.

The one case the message no longer addresses is a branch from before the migration editing the old files. §8 now
answers it ("remade from `main`, its records written by hand and `index` run"). The message doesn't point to §8, but
the only such branch never merges, so I don't count that as a finding. §6's prose and §7's bullet ("a generated file
that differs from its regeneration, naming the record or `_header.md` to edit") describe the shipped behaviour
accurately.

## The three scope calls

1. **Deleting `tests/fixtures/records/today/`: agree.** No file at 6c915f4, and no unmerged branch, reads it: the
   only readers were `tests/test_records_migrate.py` and the converter's tests. Keeping the fixtures would be dead
   weight that no test touches.
2. **Deleting `records.slugify` and `records_tree.TODAY`: agree.** At 6c915f4 and on every branch that will merge,
   neither has a caller outside the deleted modules and their tests; I checked by `git grep` of each tip. "A fix ships
   with a caller" argues for deleting code that has lost its caller. `test_records_branches._files` now holds its own
   `GENERATED` tuple instead of `rtree.TODAY`, which is test-local and fine. One cost: a session writing a record by
   hand now has no helper to make a slug. `records_fields.Slug` still validates every slug, and §3 states the rule,
   so a wrong slug is refused, not silently accepted.
3. **Editing `records_layout.md` §5, §6, §7 and §9's R4 as well as §8: agree in principle.** Each of those passages
   told the reader that `index` or the lint names `migrate-branch`. After this branch that would be false, and a
   one-owner design must describe the shipped behaviour. The §5, §6 and §7 edits are accurate. The §9 R4 edit is
   not: see SHOULD-FIX 1.

Out of the brief's file list, so not a finding: the RL17 record (`docs/design/decisions/records_layout/RL17-…md`)
and its `decisions_index.md` row still read "live" and name a file that no longer exists. Whether RL17 should become
"done" is the owner's call. Its own text already says the file "is deleted with `migrate-branch`", so it is not
false.
