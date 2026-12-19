# Slice 2, O199 fix pass, delta round 2: Executor, Architecture + Bio-faithful, Client

Reader: one reviewer, three lenses (`docs/code_review.md`). Diff: `1af71d3..` the fold (`<scratchpad>/delta2.diff`),
read against the fold's message. Tree: `<export>`, a `git archive` of the fold with the sealed set excluded.

Method: `slice2_server.__file__` resolves to `<export>/spikes/slice2/slice2_server/__init__.py` (the slice conftest
puts the slice first). `simcore` resolves to the worktree's `src/` through the editable install; `diff -rq` of
`<export>/src` against it shows them identical, and the fold touches no `src/` file, so the run is of the fold.
Plants were made in a copy (`<scratchpad>/d2mut`), each restored from `<export>` and checked with `cmp` (all
identical). `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`, HOME and XDG under `<scratchpad>`. Nothing in the
worktree was written; git was used there read-only (`git branch -r --contains`).

Suite, as instructed (`MAXIM_OVERDRIVE_ALL_TIERS=1`, `-n 4`, both slices' tests and `tests/test_playtest_logs.py`):
**1030 passed, 1 xfailed**, which matches the message.

**Counts: 0 BLOCKER, 0 SHOULD-FIX, 1 NIT (new).**

## Delta-1 statuses, read from the tree

| Finding | Status | Evidence |
|---|---|---|
| D1 (Arch SHOULD-FIX) and Executor N1 (same) | **fixed** | Both preconditions in `test_slice2_sim_vendor.py::test_a_flame_over_the_stall_still_reaches_the_vendor` now `raise RuntimeError`. Plant P3 (the `burning_s = 1e6` line removed, so the fire never grows): **1 failed** with `RuntimeError: a precondition: a grown fire, over 400 kW`, not xfailed. Plant P4 (the kindle check inverted): **1 failed**, `RuntimeError: a precondition: the dumpster lights`. Unplanted: **1 xfailed**. |
| D2 NIT | **fixed** | Slice 1's `intents.py::check_order` docstring now says only why it exists (the one reader calls each slice's own); it no longer states slice 2's rule. B68's record and its index row name `intents.check_order` among the per-slice parsers every committed log reads. Line length: see new NIT Q1. |
| D3 NIT | **fixed** | Plan §3.4 cites `npcs_and_sem.md` §5.2 and `boundaries.md` §4.4 B-13 (both headings exist in the export) and is rewrapped (lines 91–92 at 116 and 112 characters). playtests.md's open-question bullet names both halves: the game's contract in §5.2, its owner, and the listener's half in Maxim as a Phase 3 question. Each is a pointer, not a copy of the contract. |
| AR6 NIT | **fixed** | `server.py::Server._hear` branches on `said.to == "vendor"`. `hearing.hear` returns an ask exactly for a heard say to the AI, so the behaviour is unchanged, as the message says. The branch is held: plant `said.to != "vendor"` gives **12 failed** in `spikes/slice2/tests` (among them `test_the_vendor_answers_what_the_player_says_without_a_change_of_state`). |
| CL3 NIT | **fixed** | `main.gd` adds `_say_to: Label`, typed, at (12, 494), above the box at (12, 520), clear of the vitals at y 560. It is shown and hidden in the same places as the box (`_read_input`'s Enter, `_on_say`), and `_input`'s Tab sets its text from `_say_heading()`, so the listener shows mid-sentence. Godot 4.7.2 headless on a copy of `spikes/slice2/godot`: `--import` rc 0, `--check-only --script` clean for `main.gd`, `net.gd`, `room_panel.gd` and `voxels.gd`. Plant (`var _say_to = Label.new()`, untyped): `Parse Error: Variable "_say_to" has no static type. (Warning treated as error.)`; restored, `cmp` identical. Not seen on screen; nobody drew a frame. |
| Wire N1 NIT | **fixed** | `WIRE_VERSION`'s comment lists the danger band (`danger_m`, `danger_steps`), and `LOG_VERSION`'s says `danger_steps` was added to the logged `npc.yaml` after 302b0c1 with no log kept. "Never published" holds: `git branch -r --contains` is empty for 25045a6 and 1af71d3, and `origin/phase1/slice2` is at 5efc895. |
| Wire N2 NIT | **deferred** | Reason: the risk (a one-ulp difference on another platform turning `TRACKS` red) is the same as the committed log's replay, which already runs on every CI job, and it can only be measured there. Trigger: the CI run after this branch's next push. Every job, Linux and Windows included, is read before the PR is called ready, and a red `TRACKS` there makes the pin per-platform or an outcome-class check. |
| Executor NIT, `Nav.reaches` start | **fixed** | `test_slice2_nav.py::test_a_place_walled_off_from_the_start_is_not_reached_though_it_is_reached_from_inside`. Plant P2 (`reaches` takes the goal's point as its start): **1 failed** at line 172, the first assertion (not reached from the stall), so the start half is what turns it red. |
| Executor NIT, `danger_steps` read from data | **fixed** | `test_slice2_npc.py::test_the_danger_bands_cost_is_read_from_the_npc_file`. Plant P1 (`npc.decide` hard-codes `6` for `int(p.danger_steps)`): **1 failed**, with the two commands equal. |

## Claims in the message, checked

- "Plant (the fire never grows): the gate goes red; unplanted it xfails": held (P3, P0).
- "an untyped plant in main.gd fails it": held, on a different variable from the one the message used.
- "Plant (reaches from the goal's own square): red" and "Plant (hard-coded 6): red": held (P2, P1).
- "1030 passed, 1 xfailed": held.
- "every heard say to the AI carries an ask, so no plant tells them apart" (AR6): consistent with `hearing.hear`
  (lines 51–59). I did not plant the old condition back.
- I could not run `scripts/records.py index` on the export: it needs a git checkout. The regenerated B68 index row
  matches the record's text. Its hash is the gate's `lint_records` job to check.

## New findings

### Q1 NIT `docs/standards_backlog/B68-the-slices-copied-log-reader-has-no-equality-check.md` (the record's body): two lines the fold added run past the 120-character wrap

The fold's edit to the "still open" sentence left line 23 at 139 characters and line 24 at 205. The rest of the body
wraps at 120. This is the same defect as D3's second point, now in the file the D2 fold edited. Failure scenario:
the next record edit, or `records.py`'s output, diffs against unwrapped prose. A reader of the raw record sees one
line run past the margin. A later editor rewraps the paragraph and makes an unrelated-looking diff in the generated
index. There is no harm to behaviour. Line 8 (125 characters) was already there before the fold, so it is not this
fold's defect. Fix (unverified): rewrap lines 22–25 of the record at 120, then rerun `scripts/records.py index`. The
table row in `docs/standards_backlog.md` is a single line by design and doesn't change except for its hash, if at
all.

## Checked, no finding

- **Tests that can't fail:** each new or changed test was planted red above.
- **Hard-coded geometry in the wall test.** The wall at cell index 45 assumes the slice's 0.2 m grid, as its comment
  says. The slice's grid is fixed in its data. If the grid changed, the third assertion (no wall, reached) and the
  pins would also need rework. Not a finding.
- **One owner.** B68's parenthesis ("slice 2's pairs a say with its ask, slice 1's accepts any order") names the
  difference between the two parsers, which is what the row exists to record. It points to `check_order` as the
  owner and doesn't restate the pairing rule. Slice 1's docstring no longer carries slice 2's rule.
- **Word budgets.** The plan gained about ten words (2,228 at delta 1, budget 2,500). playtests.md gained about 30
  (1,382 at delta 1, budget 3,000).
- **Engine-choice note** for the new Label is present (`main.gd`, the `##` above `_say_to`).
- Over-length lines in the three committed delta-1 reports are headings carrying `file::symbol` and two lines of 121
  and 178 characters, all written by the reviewers. They are left as written.
