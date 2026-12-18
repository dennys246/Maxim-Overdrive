# Round 1's fold

The author's folds of round 1's findings, at the fold commit after 567cc1c. The status column is the delta
reviewer's, read from the tree (O25); until the delta round it says `open`.

## A correction first

567cc1c's message said `.worktrees/rulings-draft` holds D1-D15, O91, S4, PH2-S2 and lesson 49 "under slugs main
doesn't have". For O91 and lesson 49 that was wrong (Wire SF1): main renamed both in 883668b, and the drafts hold the
old names. The fold counts every name main ever gave an id as main's, so those two no longer show. The other 17 are
draft names main never held, and the command still reports them.

## The model after the fold

- `origin/main` holds every id at its tip and every id it ever added (`git log --no-renames --diff-filter=A`).
- Each branch main doesn't contain, and each detached worktree `HEAD` main doesn't contain, holds what it has.
- Each worktree holds what its index or disk has and its `HEAD` lacks.
- A **lane** is main, a branch with its remote copy and its worktree, or a detached worktree. A collision is a lane
  holding an id as a record main never held while main holds it, or two lanes besides main holding it as different
  records. Roadmap items are held by id alone.

A first fold subtracted each branch's merge base; with main's history counted it changed no output on this repository
and no test could pin it, so it was removed.

## Findings

| Finding | Author's fold | Status |
|---|---|---|
| Arch S1, Conc SF3 SHOULD-FIX: nothing enforces the tool, the race is unstated, "the whole check" overstates | The module docstring says what it can't do: it makes no one run it (the owner's ruling on O177), closes no race, sees other machines only after a fetch; the index conflict and `renumber` stay the backstop. The report's second line says it on every run: "nothing reserves an id: write the record right after, and renumber what still collides" | open |
| Arch S2 SHOULD-FIX: records_layout §5 "Allocation" is stale; the rule is in four places | §5 now points to O177 and names the command, 7 words shorter. `docs/plans/next_steps/rules.md` still restates O177 with `ls-tree`: that text is the rule sessions follow, so it changes with the owner's ruling on making the command the rule. Trigger: that ruling | open |
| Arch S3, Exec SF, Wire SF1 SHOULD-FIX: false collisions from titles, renames and stale branches; the row grammar parsed outside lint_ids | Roadmap items are held by id alone, with no cell parsed. Any name main ever gave an id is main's record. Two lanes must hold different records to collide. `test_a_roadmap_item_a_branch_rewords_is_not_a_collision`, `test_a_record_main_renamed_after_a_branch_forked_is_not_a_collision`, `test_a_branch_carrying_mains_own_record_is_not_a_collision`. On this repository: 17 collisions, all `.worktrees/rulings-draft`'s draft names, against 19 before and 286 in a first fold | open |
| Arch S4 SHOULD-FIX: exit 0 with a collision; `next-id` can't be captured | `claimed` exits 1 when it prints a collision; `next-id` prints the id alone on stdout and the report on stderr | open |
| Conc SF1, Wire SF2 SHOULD-FIX: a commit on a detached HEAD is held by no one | Each detached worktree `HEAD` main doesn't contain is read as a holder. `test_a_record_committed_on_a_detached_head_is_held` | open |
| Conc SF2 SHOULD-FIX: no default fetch; staleness unstated | The report's first line names `origin/main`'s tip and date, says "as last fetched", and that another machine's branches show only once pushed and fetched. Fetching by default writes shared refs: the PR asks the owner | open |
| Arch N1 NIT: the file-name rule re-derived outside `records` | `records.id_of_file`, beside `file_name`, its inverse; `test_id_of_file_inverts_file_name` | open |
| Arch N2 NIT: a decision prefix `B` would share the backlog's counter | Left: no decision prefix is `B` today. Trigger (reviewer's): a decision prefix `B` | open |
| Arch N3 NIT: `Git` at 11 of 12 public methods, two concerns | Left. Trigger: the twelfth method | open |
| Arch N4 NIT: labels assume the first worktree is the main one | Left: labels only. Trigger: a bare main repository | open |
| Conc N4 NIT: a worktree removed mid-scan crashes the run | Left: a crash, never a misreport, and a rerun answers. Trigger: a reported crash | open |
| Conc N5, Exec N3 NIT: `GIT_OPTIONAL_LOCKS` and the roadmap index read untested; other `GIT_*` kept | The roadmap index read has `test_a_roadmap_item_staged_then_reverted_on_disk_is_still_held`. `reading` drops every variable that locates a repository. `GIT_OPTIONAL_LOCKS=0` stays untested: no command the module runs takes optional locks; it guards a later `status` or `diff` | open |
| Conc N6 NIT: rulings-draft's collisions on every run | Now 17, each real (draft names main never held). That worktree isn't this branch's: reported to the coordinator | open |
| Exec N1 NIT: a rename looks like a collision | One lane holding an id under two names is a rename. `test_one_lane_holding_an_id_under_two_names_is_a_rename_not_a_collision` | open |
| Exec N2 NIT: an id main deleted is handed out again | Main's history counts. `test_an_id_main_deleted_is_not_handed_out_again`. Whether ids may be reused is the owner's; the tool never reuses one | open |
| Wire N3 NIT: `texts_at` breaks on a spec holding a newline | Refused with `ValueError`; the docstring names files only | open |

## Guard proofs of the fold

Each planted in `scripts/`, run against `tests/test_records_claims.py`, and restored (checked with `cmp`): no main
history (2 red), no detached `HEAD` read (1), main's names not accepted (12), renames collide (1), no roadmap index read
(1), no worktree scan (9), no index read (2), no disk read (5), `HEAD` not subtracted (4), `GIT_DIR` kept (1), a git
write in a worktree (1), no local branches (4), `next-id` printing the report on stdout (2), a collision exiting 0 (2),
a newline spec accepted (1).

## Edits to the filed reports

The reports are verbatim but for one change: five mentions of a next-free lesson number (77 and 76, each written as the
word lesson followed by the number) now carry the word "number" between them, because `lint_ids` reads "lesson N" as a
citation of a lesson that must exist.
