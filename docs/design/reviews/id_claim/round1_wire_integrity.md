# Round 1, Wire integrity lens: phase1/id-claim 567cc1c (base a961fda)

## Verdict

No BLOCKER. Two SHOULD-FIX, one NIT. The refactors are wire-identical: `_blobs`/`files_at` callers and
`check_roadmap_ids` give the same results as before. The git parsers read real git 2.50.1 output correctly. The two
SHOULD-FIX findings are in what the new command reports. One reports a false COLLISION whenever a record is renamed
or a roadmap title is edited. The other misses records committed on a detached worktree.

## Findings

### SHOULD-FIX 1: `scripts/records_claims.py::Holdings.collisions` (with `row_claims`, `ref_claims`): a renamed record or a retitled roadmap row is reported as a COLLISION

`collisions` counts distinct `record` strings per id: file stems for records, the first 8 title words for rows. Each
unmerged branch contributes its whole tree, including main's records as they stood at its fork. So any record
renamed on main since a branch forked, or any row whose title changed, shows as "COLLISION … held by 2 records", but
it is one record under two names.

- Live, on this repository (`records.py claimed`, read-only from the worktree): `COLLISION O91` and `COLLISION 49`
  are both slug renames on main. `git log --name-status origin/main` shows `883668b` renaming
  `O91-…-sem-body-spec-and` to `O91-…-body-spec-and-a` and `49-a-generator-s-failures-…` to
  `49-read-a-small-generator-s-failures-…`. The rulings-draft worktree still holds the old names.
- Crafted with the commit's own functions: `row_claims` of `cf5c699:docs/roadmap.md` (as an old branch) plus
  `origin/main:docs/roadmap.md` renders `COLLISION OD-C17: A mental map of places (O161, reshaped by (origin/main)`
  vs `A mental map of places: a new memory (phase1/old-branch)`. History on main shows title edits to
  OD-B14–B17 and OD-C17 as well, so any branch forked before those edits will raise false collisions.

Failure scenario: a session runs `next-id O` before minting and gets a wall of COLLISION lines. The 19 printed today
include these false ones. It either learns to ignore COLLISION, which hides the real case the tool exists for, or it
renumbers a record that never collided. The commit message says the tool shows "each id two different records
hold". It actually shows each id held under two file names or two title prefixes, and a rename gives two file names
for one record. The docstring "a row whose status is edited later still reads as the same item" does not hold for
title edits.

Fix (unverified): count only what a holder adds relative to main. For each branch, take the names and rows at the
tip minus those at `merge-base(tip, origin/main)`, as `worktree_claims` already does against HEAD. A stale copy of
a main record then claims nothing. A rename on the branch itself would still show, which is correct.

### SHOULD-FIX 2: `scripts/records_claims.py::all_claims` / `worktree_claims`: records committed on a detached worktree are missed

`ref_claims` reads only `refs/heads` and `refs/remotes`. `worktree_claims` subtracts the names at the worktree's
`HEAD`. A commit made on a detached HEAD is on no branch and is subtracted as "committed", so it is read nowhere.

Verified in a scratch repo (`<scratchpad>/idc-wire-git`) against the commit's code. A detached worktree commits
`docs/lessons/9-det.md`. `all_claims` returns idents `['5', '7']` from the other worktrees' uncommitted files, with
no `9`.

Failure scenario: a session works detached, as `.worktrees/rulings-draft` is today (its HEAD 825e75c is on main, so
nothing is lost yet), commits lesson number 77, and another session runs `next-id lesson`. The answer is 77: the collision
the tool exists to prevent. The commit message's scope ("every worktree's staged and uncommitted records") is
literally accurate, but O177's "every open branch" intent and the tool's promise ("who holds each id") are not met
for this case.

Fix (unverified): in `all_claims`, treat each worktree's `HEAD` that `origin/main` doesn't contain as one more
holder (for example `worktree <label> (detached HEAD)`) in `ref_claims`. A test with a detached commit would cover it.

### NIT: `scripts/records_git.py::Git.texts_at`: a general-purpose docstring over a framing that silently breaks on two inputs

`texts_at` is documented for any `<rev>:<path>`. A spec containing a newline splits into two cat-file requests, and
every later text is then paired with the wrong spec. A spec naming a tree (`<rev>:docs`) decodes the binary tree as
UTF-8 and raises. Today's callers pass only blob shas and `…:docs/roadmap.md`, so neither can occur; the risk is
for a later caller. Fix (unverified): refuse a spec containing `\n`, and say "blob" in the docstring.

## Claims checked

- **`_blobs`/`files_at` through `texts_at` behave as before.** Held. Framing is unchanged: header, size bytes, then
  the trailing `\n`. Decoding is unchanged. A blob without a final newline is fine, since size counts bytes. A
  missing blob used to raise `IndexError` and now raises the strict-zip `ValueError`; both refuse. A normal header
  (`<sha> blob <n>`) can never end in ` missing` or ` ambiguous`. Real cat-file output from git 2.50.1 was checked
  for the zero-sha, `HEAD:nonexist` and `nosuchref:` specs: each prints `<spec> missing`. Paths with spaces or
  quotes never reach cat-file: `files_at` passes shas, and `ls-tree -z` is unquoted. `test_records.py`,
  `test_records_branches.py` and `test_lint_ids.py` pass in the export, except two tests that need the export to be
  a git repository, which it is not (`fatal: not a git repository`). That is environmental.
- **`check_roadmap_ids` is unchanged.** Held. Old (a961fda) and new were run side by side on `origin/main`'s
  roadmap, an empty file, a missing key, and crafted rows: duplicates, decorations, `\r\n`, a letter suffix, `\v`
  and `\u2028` (splitlines boundaries). Findings were identical in every case. `_ROADMAP_ID` and `_ROADMAP_SERIES`
  accept the same language, so `row_claims`'s assert cannot fire.
- **`worktree list --porcelain -z` parse.** Held on real output: a path with a space, a path with a newline,
  `locked <reason with spaces>`, `prunable <reason>`, `detached`, an orphan branch (`HEAD 000…0`) and the
  double-NUL terminator. `all_claims` on that repo skipped the prunable one with a note and read the others. Bare
  was not exercised: the code skips on the `bare` key.
- **`for-each-ref --no-merged`, `ls-tree -z --name-only`, `ls-files -z`.** Held. NUL-safe, cwd is each worktree's
  root, and symrefs are dropped.
- **"Ids come from file names, which read_record holds equal to the id".** Held. `file_name` is `{id}-{slug}.md`,
  and `_SLUG` is lowercase, so a slug can never extend an uppercase `NUMBERED_ID` head. The longest head
  (`PH2-S2`) is correct.
- **"only reads" / "--fetch only".** Held. Every git call goes through `records_git._git`, and `test_isolation`
  passes. Without `--fetch` no network command runs; only `fetch` is gated. GIT_DIR, GIT_WORK_TREE and
  GIT_INDEX_FILE are dropped and `GIT_OPTIONAL_LOCKS=0` is set.
- **Output figures in the commit message.** Held: next O199, lesson number 77, B73; O198 is held only by
  `phase6/specgen1c-node-gate`; rulings-draft holds D1–D15, O91, S4, PH2-S2 and lesson 49. But see SHOULD-FIX 1:
  O91 and 49 are renames, not distinct records.
- **"1.3 s".** Measured 1.41 s wall time. Close enough.
- **Gates.** `ruff check` and `ruff format --check` are clean. Full `mypy` reports "no issues in 192 files".
  `lint_sizes.check_sizes` finds nothing over scripts. Branch coverage of `records_claims`, `records_git`,
  `records_cli` and `lint_ids` is 100% under the four test modules. `test_records_claims.py` and `test_isolation.py`
  pass.
