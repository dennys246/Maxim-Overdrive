# Delta, Wire integrity

Tree: `.worktrees/planning-step6` at `702e936` (base `origin/main` `ff80d15`, refetched; unchanged). I edited nothing. I did not run `records.py index` because it writes files. `scripts/lint_standards.py` gives PASS with 0 findings, so the generated indexes are current. `scripts/check_plan.py` also gives PASS.

## Round 1 statuses (reviewer-set, O25)

| Id | Status | Evidence at `702e936` |
|---|---|---|
| W1 | fixed | O118 (1) names the third planning session, triggered when 6c merges. Roadmap rows 5a (SEM half), 7, 8, 9, K1, K2 and "Off the path" now read "the third planning session assigns it (O118)". `kinematics.md` §7.1 is rewritten. The fold also removed one owner; see D-W1. |
| W2 | fixed | O118 (2) and `content_identity_review.md` exist. 6c's start condition and the roadmap's Phase 1 bullet ("before 6c (O118)") both include the review. 6b's logged form belongs to 6c (6b, "Not yours"). |
| W3 | fixed | 6b's exit test greps only `src/simcore/core/imagination.py`; 6a's greps only `simulation.py`. |
| W4 | fixed | The cleanup scope now names `records.py`'s docstring, `lint_records.py`'s docstring and hand-edit message, `test_records_branches.py` and `records_cli.py`'s subcommands. Grep confirms that only these files and the deleted ones reference the converter. Wire integrity is now among its lenses. |
| W5 | fixed | `rules.md`, Scope: "plus, always, the record files your reserved ids are for and the indexes `scripts/records.py index` regenerates". |
| W6 | fixed | `slice2.md` lists `pyproject.toml`, `prepush.sh`, `test_determinism.py::SPIKE_HOST` and `test_isolation.py::ALLOWED_SPAWNS`. Both symbols exist (lines 308 and 139). |
| W7 | fixed | 6.0a Scope 4 states the v1/v0 contradiction, says to stop and ask before bumping `core.yaml`, and adds checklist "Step 3b"'s line to its files. |
| W8 | fixed | The "Off the path" trigger now reads "6c and 7". |
| W9 | fixed | Rows 6, 10 and "Off the path" now have full stops between sentences. |
| W10 | fixed in part (NIT, author's call) | The intro now says the table was reconciled again at `ff80d15`. The heading and the column header still say `v0.1.0`. `rules.md` cites the heading by that name, so leaving it is consistent. |
| W11 | fixed | The test now greps `'"intent.log"'`. No current `src` string matches, and Format names use spaces (`"action limits"`), so the test is red until 6c lands. |
| W12 | fixed | 6b lists `docs/design/contracts.md` and no longer lists `lint_contracts.py`. |
| W13 | fixed | 6c Scope 3 now includes "one digest over the sorted recipe set". |
| W14 | fixed | `rules.md` now reads "rulings O113 to O118". |
| W15 | fixed | Row 10: "four playtests, three of them on the current rules". |
| W16 | fixed | O116 cites "O79 part 3's first-run reservations". |

## Checked in the passages the fold changed or added, holding

- **PRs and commits:** every PR and merge commit the roadmap cites matches `git log --merges --first-parent origin/main`. That covers #73 `7cb15b1`, #74 `1268f4e`, #76 `cf289a2`, #77 `7adc604`, #79 `3b3999c`, #84 `2b5a0b2`, #86 `fcbecf7`, #88 `19a2521`, #89 `dbdb405`, #85, #91, #93, #97 to #102 and #103 `ff80d15`.
- **Ids:** O116's blocks, O118's (O137–O138, lesson number 60, B64–B65) and every brief's "Reserved ids" agree exactly. I scanned every local and `origin/*` branch for decision files and text O113–O138, B50–B65 and lesson numbers 51–60, and found nothing. The highest ids in use are still B49 and lesson 50. O116's account of O79 part 3 matches O79's text.
- **Markers:** `TEMPORARY` markers remain in `simulation.py:98`, `imagination.py:159`, `bridge.py:192`, `actions.yaml:7` and the six `records-build` files. `check_markers` is clean, so each is still listed under Phase 1.
- **Cited items exist:** O91–O96, O112, `slice2.md` §9.1–§9.5, OD-C15, `rulings.md`, `body_standard_note.md`, `specgen1b/provenance.py`, `tests/fixtures/formats/v0/`, and `records_cli.py`'s `migrate` and `migrate-branch` subcommands. 6.0b after 5b matches `fire_solid.md:39`.
- **Stale statements:** none of the roadmap's done-claims contradicts a merged PR. The removed Phase 3 bullet about brief 3's `/^#/` is applied in `3_upstream_sync.md`.

## New findings

### SHOULD-FIX

**D-W1. `docs/roadmap.md`, Phase 1 table, row 6, right-hand cell: "6.0b: trigger 5b merged; 6.1 follows 6.0b; 6.1b follows 6.1".**
- **Defect:** 6.0b, 6.1 and 6.1b each have a trigger but no owner. Before the fold the cell read "planning assigns it", so O118 (1)'s mapping ("every roadmap row that read 'planning assigns it' means that session") covered them. The fold rewrote the cell without that phrase, so the mapping no longer reaches it. O118 (1)'s explicit list (SEM 5a half, 5b's code, step 7, K1) doesn't name them either.
- **Failure scenario:**
  1. 5b's code merges, which is 6.0b's trigger.
  2. No row or ruling says who briefs 6.0b.
  3. The fire chain stalls: 6.0b, 6.1, then 6.1b, which removes `actions.yaml`'s marker and closes the `ignite` red gates. Step 8 waits on 6.1b, so it stalls too, and with it the Phase 1 exit.
- **Fix (unverified):** "6.0b, 6.1 and 6.1b: the third planning session assigns them (O118); 6.0b's trigger: 5b merged; …".

### NIT

**D-W2. `O114` ("6c corrects §12's sentence in place") and `6c_intent_log.md`, Scope 8 ("Correct `sim_core.md` §12's sentence that 6.0a regenerates the golden").**
- **Defect:** this commit already made that correction, in `sim_core.md` ("…after 6.0a (O114)") and in checklist §12 (line 191).
- **Failure scenario:** the record and the brief name work that is already done. A 6c session searches for a sentence that no longer exists, and the decision record misstates which PR made the edit.
- **Fix (unverified):** drop Scope 8's second sentence, and change O114 to say that the planning PR made the correction. O114 is unmerged, so it can still be edited.

**D-W3. `docs/plans/checklists.md`, §13 (the line the fold changed from "three" to "two").**
- **Defect:** the line still says "`heat.py`'s floor marker go(es)". `audit.md:26` records the floor marker as done, and `git grep 'TEMPORARY(' src` shows no marker in `heat.py`.
- **Failure scenario:** a 6a or 6b session looks for a marker that is gone, or reports it as still open.

**D-W4. Where 5b's code sits in the order.**
- **Defect:** the order is stated three ways:
  - roadmap row 5a: the SEM 5a half comes "before 5b's code";
  - O113: the SEM half comes only "before `phase1/agents`";
  - `kinematics.md` §7.1 and O115: "5b's code follows step 6c".
- These don't contradict each other, but the "SEM half before 5b's code" order has no ruling; it rests only on row 5b's stated reason.
- **Fix (unverified):** the third planning session rules on it. Until then, row 5a could cite row 5b's reason.

No BLOCKER. Under the stop rule no further round follows this one: D-W1 is folded or goes to the owner.
