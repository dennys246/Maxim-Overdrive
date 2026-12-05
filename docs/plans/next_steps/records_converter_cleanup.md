# Delete the records migration's converter (`phase1/records-converter-cleanup`)

Step 4 kept the converter `migrate-branch` needs under `TEMPORARY(phase1/records-build)` markers until no branch
older than the migration remained (RL17; the roadmap's step 4 row). Both late branches merged on 2026-11-28 (#88
`phase1/slice2-design`, #89 `phase1/regions-design`). The one unmerged branch older than the migration,
`phase6/specgen-spike` (session -18's run checkout), will never merge (O115). So the trigger has fired. This step
runs beside step 6 (O115); it shares only the roadmap's Phase 1 marker list with 6a and 6b, a merge overlap. Follow [`rules.md`](rules.md).

**Your one job:** delete the converter and its tests, and leave `scripts/records.py` with the commands a branch
still needs (`index`, `renumber`).

## Scope

- Delete `scripts/records_hand.py`, `scripts/records_hand.yaml`, `scripts/records_migrate.py`,
  `scripts/records_decisions.py`, `scripts/records_decisions_build.py` and `scripts/records_branch.py`.
- Remove the `migrate` and `migrate-branch` subcommands from `scripts/records_cli.py`.
- Delete `tests/test_records_migrate.py`, the `migrate-branch` section of `tests/test_records_branches.py` (it
  imports `migrate` from `tests/_records.py`), and the parts of `tests/_records.py` and `tests/test_records.py` that
  only the converter uses.
- `scripts/records.py`'s docstring, and `scripts/lint_records.py`'s docstring and hand-edit message, which tell users
  to run `migrate-branch`: point them at what a late branch does now.
- Coverage only ratchets up: if deleting covered code moves the measured coverage, report the before and after
  numbers; never lower `fail_under`.
- `docs/design/records_layout.md` §8: state that the converter is gone, in place (the document doesn't grow).
- `docs/roadmap.md`: the step 4 row's open item, and the six files under Phase 1's marker list.
- First check the trigger against the tree: `git branch -a --no-merged origin/main`, and for each branch whether it
  holds the migration (`git merge-base --is-ancestor fcbecf7 <branch>`). If a branch other than
  `phase6/specgen-spike` lacks it, stop and ask the owner.

## Files you may touch

The files above, `docs/design/reviews/records_cleanup/`, nothing else.

## Review

Executor, Architecture and Wire integrity. One round, one delta, then stop ([`rules.md`](rules.md)).

## Reserved ids

None. If the work teaches a lesson or needs a ruling, ask the owner for an id.

## Exit test

```bash
set -e
for f in records_hand.py records_hand.yaml records_migrate.py records_decisions.py records_decisions_build.py \
         records_branch.py; do test ! -e "scripts/$f" || exit 1; done
! grep -rq 'TEMPORARY(phase1/records-build)' scripts tests src || exit 1   # `set -e` ignores a bare `!`
! grep -rq 'migrate-branch' scripts tests || exit 1
.venv/bin/python scripts/records.py index && git diff --quiet -- docs   # on the committed tree
.venv/bin/pytest -q tests/test_records.py tests/test_records_branches.py
.venv/bin/python scripts/lint_standards.py >/dev/null
```

Then `prepush: PASS <sha>` and all five CI jobs read.
