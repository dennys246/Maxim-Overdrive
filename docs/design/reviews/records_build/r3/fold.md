# Fold of R3's round 1 (author's account)

What the author did for each finding of `round1_architecture.md` (A), `round1_wire.md` (W), `round1_concurrency.md`
(C) and `round1_executor.md` (E). The **Status** column is the delta round's to set (O25), in `delta.md`. Every fold
below is in the presentation commit's state. Commit 1's state (the migration, gated with the full suite) is
unchanged. Every new mechanism was proven by deleting it: 22 scripted mutations, every one red.

## BLOCKERs

| Finding | The author's fold | Status |
|---|---|---|
| A3, W1 | Not dropped. Each other log's ruling is kept where its wording differs, in a new decision field, `wordings: [{log, ruling}]` (§4), rendered in that log's row. All nine differing wordings are kept, the four restatements too, since no rule tells a restatement from content without judging by hand. This departs from §8's "dropped there by name", so the design now says a `legacy` fact that is a record's own moves into its field first. It is a contract fold by the author; the owner may overrule it. | |
| A1 | `records_decisions.cell_document` reads past a leading "cites" or "refines", takes a code-span document anywhere it opens (`cites` `npcs_and_sem.md` `§6`), or a leading name the hand file's new `documents` section maps (`IG` to `inference_gateway.md`, `client_rendering`), else the log's design. All 11 paths are now right (O6, O7, O64, O47–O58). | |
| C1 | The replay is gone. `records_branch.branch_diff` takes the branch's diff up to the first commit on its first-parent history that holds the migration (the merge of migrated main, or its own first run), against that point's merge base with `origin/main`, the same computation as before any merge. Main's own edits since the branch forked are never the branch's. A branch commit after that point that changes an old file is refused by name. Test: main appends lesson 45 after the branch forks, the branch appends lesson number `44` at the same end, merges the migrated main and migrates. This also removes E3, E4, E8 and C5 (no temporary index, no replay of a first run's commit). | |
| E1, A5, W2 | The status prose is gone from the backlog: 15 `lands_with` cells reading "open" become "—", three "**done** (…)" and one "**done in part** (…)" lose the mark, "open; trigger" and "open:" lose "open", and B36's body says "Checked for enumerations" instead of "**done** for enumerations", each listed in the commit. `lint_records.stated_in_prose` refuses backlog prose that states a status, using the converter's one reading. Three gap bodies lose the closing step their `closes_at` renders (8a, 5a twice). `done_in` renders only when a row isn't open. | |
| E2 | The converter test holds only what §4 makes permanent: every decision converted from the a5cf4bd fixtures equals its committed record field for field and body for body; every lesson and backlog row keeps its path; a gap may be deleted. New records, lesson amendments and status flips pass. | |

## SHOULD-FIX

| Finding | The author's fold | Status |
|---|---|---|
| A2 | `lint_records._owner_sections` refuses an entry whose log doesn't list the decision, and one whose path is no file in the tree. | |
| A4, W3, E7 | The converter reads a heading's tail ", reworded 2026-11-20" as an `amended` entry (`2026-11-20`, `reworded`), and refuses any other tail. Lesson 11 shows its trail. | |
| W3 (O23–O31) | Folded with W4: the restating row's `restates` names O23, O24 and O31, each dated. The row's own date stays `unknown`, since "2026-11-17/18" is no one day. | |
| W4 | `restates` holds the ids a restating row's id cell names, first, then its section (`D26, D27, D28, docs/design/world_model.md §0`). RT1–RT4 are the realtime design's decisions, not records, so they aren't added. The status proof accepts the longer target list. | |
| W5 | The carved-hollow and fuel gaps close at 6.1b, as `torch_pilot.md` §9.4 and the roadmap say. | |
| W6 | The hidden-channel gap's body names what passes (O61's joiners, O70's inkless runs, O71's capped marks). Both O73 gaps' `closes_at` is `unscheduled`, naming `checklists.md` step 7's trigger as a trigger. | |
| W7 | The Known gaps header keeps its provenance sentence. The commit message lists every change of the presentation commit that isn't a removal: the headers, the two O73 gaps, the `checklists.md`, roadmap and `reason=` edits, and the folds above. | |
| A6 | The converter's six files carry `TEMPORARY(phase1/records-build)` markers, and roadmap step 4's row says they go with their tests once both late branches have migrated and merged (RL17). | |
| C2 | `MERGE_NEXT` now says: commit, merge, take main's side of every conflicted file, commit, run `migrate-branch` again. The second run maps the branch's edits onto main's newest records, and `_edited`'s race check refuses by name an edit main also made. Test: main amends lesson 1 after the run; the second run refuses it and main's amendment stays. | |
| C3, E11 | §5 now says the seal makes any two branches that change one family conflict on its marker line, which `index` resolves. That cost, with "require up to date" off (RL8), is the owner's to weigh; named in the hand-off. | |
| C4 | Not changed: the owner allowed the foundations plan's §4 edit on 2026-11-28. regions-design's session will resolve one conflict there, dropping its D38 line, since `check_plan` no longer requires decision ids. Named in the hand-off for that session. | |
| E3 | Gone with C1's fold. `records_migrate.gaps` also refuses a file with no group line instead of raising `StopIteration`. Test: a second run is a no-op. | |
| E4 | Gone with C1's fold: the anchor is the branch's own first-parent history, not the migration commit's parent. | |
| E5 | `lint_records.changes` refuses a record the base holds whose field becomes `unknown`. `test_a_gaps_named_red_gate_is_the_one_its_record_names` holds the reason→gap direction too. | |

## NITs

Fixed:
- A7: the converter owns today's table heads, frozen.
- A8: §3 states the tie-break.
- A9: `Line.allow_empty`, the legacy skip in the converter test, the docstring, `HAND_EDIT`'s `--hand`.
- A10, E9: a duplicate key is named, and a `done_in` with no status is refused.
- A12: the edited lines are wrapped, and this record cites the brief's CLAUDE.md paragraph.
- W8: the 11 gaps no strict red gate names say `none`, by hand.
- W9: "re-ruled".
- W10: the reason's number.
- W11: the named gap's gate.
- W12: the hand file's header.
- C6: the merge rule names `git checkout origin/main -- <paths>`.

Left, each with its trigger:
- A11, E10: no version bump for removing `legacy`, since main never holds a v1 record with it; named in the commit;
  trigger, the next format change.
- E6: the test of the gaps' prose removal is gone with E2's fold, and the removals are listed in the commit.
- E8: gone with C1's fold.
- C5: gone with C1's fold.
- W13: CLAUDE.md's "This file is the seed…" after `docs/lessons/`. The brief allows only its wording; trigger, the
  next CLAUDE.md edit.

## The delta round, and the fold after it

The delta round (`delta_architecture_wire.md`, `delta_executor_concurrency.md`) set every round-1 status above, in its
own tables, which are the record. It found no BLOCKER. The stop rule allows no round after it, so the author folded
its SHOULD-FIXes and some NITs, each with a test and a deletion that turns it red (5 mutations, all red). **No review
round has read these folds.**

- **DA1, DE1:** `records_branch._hand_edits` refuses a later commit only when a generated old file it changed no
  longer matches its seal (RL19), a hand edit. A commit made by `index` or by a committed run stays sealed, so record
  work between runs, and a second run after the printed merge, now pass. Test: a run, a new decision and gap record,
  `index`, the printed merge, a second run, then a third, all rc 0.
- **DA2:** `lint_records._owner_sections` refuses a wording under the record's own log, one under a log it isn't in,
  and one log named twice.
- **DA4:** B11, B21 and B29's lands-with cells, which only repeated `done_in`, are "—".
- **DA5:** a restated id that is no record (RT1 to RT4) is listed by `migrate`, never dropped silently.
- **DE3, DA6:** §4 now says the lint refuses status prose "as the converter reads it", and that a wording shows in its
  log's table. The status paragraph is rewrapped.
- **C6:** the test helper's docstring.

Left, each with its trigger:
- **A5's gaps half and DA3.** No check holds a gap body's closing-step prose to `closes_at`, and the fuel gap still
  says it lands before the crate scenario is gated. Free prose can't be parsed for a step. Trigger: the next edit of a
  gap that states a step.
- **W2's B6, B7 and B19.** They keep scope prose ("done locally; pending", "partial", "(1) done; …") that the
  converter's reading doesn't count as a status. Trigger: the next edit of those rows.
- **DE2.** The race check counts the presentation commit's prose removals as main's edits, for a late branch other
  than the two that edits those rows. Neither does. Trigger: a third late branch.
- **A10's rest and E9's rest.** A hand title for a row that has a lead, and a hand status key naming no row, are
  ignored. Trigger: the next hand-file edit; the file goes under RL17.
- **A12's gap lines.** These are long lines in gap bodies, as today's file had them.
- **DA6's §9 traceability.** The trimmed finding ids are in git history and the step-1a review record.

For the owner, from the delta round, with the owner's rulings of 2026-11-28 (statuses set by the author after the
owner decided):
- the `wordings` field was an author's contract fold. Confirmed as RL20.
- client_rendering's D20 and O31 rows rendered "restates …" in their status cell. Since commit 1 the cell reads
  "live", though the row's wording is now kept. The loss is accepted, in RL20.
- C3 and E11's cost, that concurrent edits of one family conflict on its seal: accepted as RL21.
- C4: the regions-design session is told to take main's side of `foundations_plan.md` §4.
