# The planning sweep: delta round 1 (Executor, Architecture, Wire integrity)

Read: `git diff 041cdce 50b7d4c` in `<worktree>` (branch `phase1/planning-sweep`, HEAD 50b7d4c), with the three
round-1 reports and `fold.md`. Every status below is the reviewer's, read from the tree (O25). Nothing under the sealed
set was read. I ran `git fetch origin` (read-only for the tree; it moved `origin/main` to b113e46).

## Statuses

| Finding | Status | Evidence |
|---|---|---|
| A-B1, E-S1 | fixed | `checklists.md` "The SEM stimulus laws" gains the sorted-sum test, citing `sem_stimuli.md` §7.1, which owns the table and its key ("the key that orders sums and refresh", line 395). Row 155 names both halves' homes |
| A-S1, E-S2 | fixed | "The agent line's PR" gains BF3's port half. Step 7's line now says "on the host recorder's paths (BF3; the agent line's port is that PR's)". Row 240 names both homes |
| A-S2 | fixed | Step 7 gains "stage-1 intent parsing (`intents.py`) moves onto the schema with the wire format". Row 3b.b2 says its remainder went to step 7 |
| A-S3, W-S2, E-N1 | fixed | `fire_solid.md` §1.3 (line 89): "An object partly outside the world is refused". §5.3 lists `outside_extent`, which exists (`refusals.py:32`). The gap's front matter, its body and the generated `known_gaps.md` agree (`lint_standards` PASS) |
| A-S4 | fixed in part; the rest deferred | The first rule now reads "Specs enter the world only as `imagine` records": the scope is restored. The second rule still says a prop "enters through `judge`", and `judge` writes nothing. That half is deferred to a README row (trigger: the first shipped prop). See N-2 on that row |
| E-N5 | fixed | The "(no scene build calls `judge` yet)" claim holds: `scene.py`, `simulation.py`, `world.py` and `maxim_overdrive/` never call `judge` |
| A-S5 | fixed | `boundaries.md` status: "partly built". The README row follows |
| A-S6, W-S3 | deferred: reason (code is outside a documents-only step); trigger: the next edit of each file | The README row's five sites are exact (`digest.py:1`, `test_formats.py:1` and `:371`, `test_refusals.py:1`, `test_scene_v1.py:53`). A grep over `src scripts tests client` finds no sixth |
| A-S7, W-N3 | deferred: reason (a licence classification is the owner's call); trigger: the owner's ruling on the PR | README row added |
| E-S3 | fixed | §9.2 now says "`imagine` creates fuel objects …; `judge` stops refusing …". That agrees with `fire_solid.md` §1.4 |
| E-S4, W-S1 | deferred: reason (both files are outside the brief's list); trigger: each file's next edit | Verified: `world_model.md` line 192 is in §8 ("Formats and trust"), and the known gap `a-destroyed-region-still-claims-its-space` line 11 holds `spec.place`. Neither file is in the brief's item 1 list |
| A-N1, E-N4 | fixed | Rows 114 and 176 read "kept in Step 5a", and 176 gives its reason |
| A-N2 | deferred: trigger is the reviewer's own (5b's code or step 9, whichever reads `body_key` first) | not folded, as the fold says |
| A-N3 | deferred: trigger is the reviewer's own (the section's next edit) | not folded |
| A-N4 | fixed | Row 261: "its open sub-question kept in Step 5a" |
| A-N5 | deferred: trigger is the reviewer's own (stage 1c's docstring fix) | The README's first row already carries it |
| E-N2 | fixed | Row 199: "on the shipped path … (two tests build one directly)" |
| E-N3 | fixed | Row 162: "kept in Step 5a", and the test is marked "reserved:" |
| E-N6 | rejected: not in the tree | At 041cdce, `checklists.md` lines 66–68 are an item, one blank line, then "## Step 5b". An awk scan for two blank lines in a row finds none in the file, and there are no CRs |
| W-N1 | fixed | `../design/reviews/sem_stimuli/` resolves from `docs/plans/`. It holds `fold.md` and `delta1/`, `delta2/`, `final/` (each with a `fold.md`), the four tables, and the text says "tables … read" |
| **W-N2** | **fixed, but missing from `fold.md`** | §4's three "`validate`'s" became "`SpecRejected`'s" (`imagination.py:71`; `validate` raises it). `fold.md` has no W-N2 row, though its header counts four Wire NITs. See N-1 |
| W-N4 | fixed | `checklist_sweep.md` line 6: "and again by round 1's reviewers at 041cdce" |

Totals: 23 findings across 21 rows (counting A-S4 and E-N5 apart). 15 fixed (W-N2 among them), 1 fixed in part with
the rest deferred (A-S4), 6 deferred, 1 rejected (E-N6, and I agree), 0 open.

## Checks run

- **Citations:** `sem_stimuli.md` §7.1 owns `radiant_emitters` and its key; `fire_solid.md` §1.3 and §5.3
  `outside_extent` both resolve; `world_model.md` §8 is line 192's section; PR #165 is the SEM 5a half. They all hold.
  One citation doesn't hold: `ip_and_licensing.md` §6 in a README row (N-2).
- **Word budgets:** no design document grew against the merge base b9028a9. `boundaries.md` went 10644 → 10643,
  `fire_solid.md` 5906 → 5905, `generation_harness.md` 3985 → 3977 and `subcell_solids.md` 6000 → 5993.
  `fire_model.md` and `kinematics.md` are unchanged. The fold itself moved `generation_harness.md` 3970 → 3977, still
  under the base.
- **One owner per contract:** the new `radiant_emitters` item and the step 7 and agent-line items cite their owner
  sections. They restate nothing beyond a test to write. `lint_standards.py --base origin/main` passes: 0 findings.
- **Merge:** `git merge-tree --write-tree origin/main 50b7d4c` is clean.
- **The exit test:** it **fails at HEAD against today's `origin/main`**, with `grew: docs/design/records_layout.md`
  (see N-3). Run with the merge base b9028a9 in place of `origin/main`, it **passes** (exit 0): no stale `place` name
  outside `place_allowed.txt`, the three sections gone, no growth, and lint PASS.

## New findings (from the fold's own text)

No BLOCKER.

**N-1 (SHOULD-FIX) `docs/design/reviews/planning_sweep/fold.md::table`: W-N2 is folded but not recorded.** The
header claims Wire's "(0, 3, 4)", and the table holds W-N1, W-N3 and W-N4 only. The `validate`'s → `SpecRejected`'s
edit to `generation_harness.md` §4 (three sites) is a contract-text change in a design document with no row, so no
reviewer was asked to set its status. Failure scenario: a later reader auditing the design's diff against the fold
table finds an unexplained change and can't tell whether a reviewer ever checked it. The O25 audit trail has a hole.
§6's "`validate`'s refusals" was left unchanged. That is accurate (validate raises them), so the edit is consistent.
Fix (verified by reading): add a W-N2 row, "§4's three `validate`'s → `SpecRejected`'s; `place_refused` left as
future vocabulary", status per this report: fixed.

**N-2 (NIT) `docs/design/reviews/planning_sweep/README.md::Open items`, the `generation_harness.md` §2 row.** It names
its owner as "the IP gate's build (`ip_and_licensing.md` §6)". §6 is "Content identity (the contract)", and the gate
is §3 ("The gate"). The IP gate is also stage 2's filter for the LLM caller (§1 item 1), not the scene-build path, so
it is an odd owner for "how a shipped prop enters". The row also records only "no caller yet". It doesn't record the
design question A-S4 raised: construction calling `judge` then `requests`, or `imagine` records at tick 0. Rule 1
("Specs enter … only as `imagine` records") now pulls toward the second answer, while rule 2 ("enters through `judge`
when its scene is built") reads as the first. Failure scenario: the first-prop builder reads the two rules as
contradictory and picks one without a ruling. Fix (unverified): cite §3, or name the generation harness's H4 as the
owner, and state the open choice in the row.

**N-3 (NIT, procedural) the exit test against a moved `origin/main`.** #167 merged (b113e46) after 041cdce and shrank
`records_layout.md` (3931 → 3924 words). This branch doesn't touch that file, but the brief's `wc -w` loop compares
the working tree with `origin/main`, so it reports "grew". This is not the fold's defect. Failure scenario: the hand-off
runs the exit test as written and it goes red, or someone "fixes" it by trimming `records_layout.md`. Fix (verified
by a merge-tree dry run, which is clean): merge `origin/main` into the branch, then rerun the exit test and the gate.

**N-4 (NIT) line length.** The fold lengthened three prose lines past 120 characters:
- `boundaries.md` line 3 (120 → 124);
- `checklists.md` line 35 (116 → 137);
- `checklist_sweep.md` line 6 (118 → 163).

No lint holds documents to 120, and the base already has many such lines, so this is cosmetic. Fix: rewrap each.
