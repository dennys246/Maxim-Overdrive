# Architecture lens, delta round: phase1/records-converter-cleanup (fold of round 1)

**Verdict:** no BLOCKER and no SHOULD-FIX. Every Architecture finding from round 1 is either fixed or acceptably deferred. The fold adds three new NITs: two overlong lines, and miscounted findings in the README. Its §8 and §9 history now matches git.

**Scope:** the staged fold, `<scratchpad>/review_rc/fold1.diff`, read against `6c915f4`.

**What I ran:**
- `git log` and merge ancestry checks on origin/main.
- `wc -w` on `records_layout.md`, and `awk 'length>120'` on it and on main.
- `lint_standards.py`: PASS, 0 findings.
- Mutations in an export of the staged index (`git checkout-index` into `<scratchpad>/review_rc/delta_architecture/tree`), run with `PYTHONDONTWRITEBYTECODE=1`.

## Statuses of round 1's Architecture findings (O25)

| Finding | Status | How I verified it |
|---|---|---|
| **A1** (§8 and §9 R4 history) | **fixed** | §8 now says `migrate` ran as R3 (#86, `fcbecf7`), and `migrate-branch` ran as R4 on the two late branches (#88, #89). §9 R4 says "the late branches ran `migrate-branch` (#88, #89)". Git agrees, see "History against git" below. The roadmap's step 4 row and the design no longer disagree. |
| **A2** (RL4's budgets unguarded) | **fixed** | Details below the table. |
| **A3** (`lint_records.changes`' pre-migration window) | **deferred** | Details below the table. |
| **A4** (`stated_status` docstring) | **fixed** | It now names `lint_records.stated_in_prose` as its reader, and that matches `lint_records.py:242`. There is no converter wording left. See the wording NIT D3. |
| **A5** (§6 stale sentence, R2 tense, 145-char line) | **fixed** | "Until that commit … `legacy` fields" is cut, and §6 now says the presentation commit "switched to" the forms. The 145-char §6 line is rewrapped, and so is §5's paragraph. R2's lead now says "deleted with its tests (§8)". The fold added two new overlong lines in the same areas (D1). |
| **A6** (`tree_files`' `prefixes`) | **deferred** | The reason (no behaviour at stake, test-only use) and the trigger (the next edit of `records_tree.py`) are adequate for a NIT. |

**A2 in detail.** `tests/test_records.py::test_no_familys_budget_is_above_rl4s` passes on the fold, and its values match RL4's record exactly: 500, 400, 400 and 600. I proved the guard in the export:
- backlog 600 → 900: the test fails.
- decisions 400 → 800 (my round-1 mutation): the test fails.
- Both restored: it passes.

One limit, not a defect. The test caps each family at RL4's numbers, not at the base branch's. After a family is tightened, raising it back up to RL4's number passes. Round 1's proposed fix allowed either a cap or a ratchet, and the cap is what RL4 itself states, so this counts as fixed.

**A3 in detail.** The author left it with two triggers: the next edit of `lint_records.changes`, or a pre-migration branch revived against O115. I accept the deferral:
- Removing the window changes the lint's behaviour, which is outside a deletion brief.
- The only branch it can matter for is `phase6/specgen-spike`, which O115 rules never merges.
- The first trigger can be found by whoever makes that edit: the module docstring already states the condition ("once the base holds records (the migration has landed)").

The second trigger is weak. Reviving the branch is exactly the case where the window lets a new `unknown` through silently, so nothing would announce that it has fired. Since reviving it already needs the owner to overturn O115, the risk is bounded. No change asked.

## History against git (task 2)

- `git log --oneline origin/main | grep -i migrat` shows `90a9de5` (R3 commit 1) and `fcbecf7` (the merge of #86).
- It also shows four `migrate-branch` commits. I checked which merge each one reached main through:

| Commit | Description | Reached main through |
|---|---|---|
| `b16f6e9` | migrate-branch | #88 (`19a2521`) |
| `b6c6d77` | second run | #88 (`19a2521`) |
| `74cc7a5` | migrate-branch | #89 (`dbdb405`) |
| `e56bb1f` | second run | #89 (`dbdb405`) |

So "`migrate` ran as R3 (#86, `fcbecf7`)" is right. "`migrate-branch` … as R4 on the two late branches (#88, #89)" is right, and so is the new §9 R4.

**Word budget:** `records_layout.md` is 3,931 words, against 3,930 at `6c915f4` and 4,074 on origin/main. It is still well under its no-growth limit.

**README coverage numbers:**
- I could not verify them independently. No `coverage.xml` is in the tree or the scratchpad, and I did not run the gate.
- They match the author's own notes (`<scratchpad>/pending_commits.md`): `91120b1` 100.00% (9,253 lines, 2,318 branches), and `6c915f4` PASS on the mini at 100.00% (8,659 lines, 2,114 branches).
- The Executor's round 1 measured 100% on the records modules independently, which is consistent with these numbers.
- The numbers are for `6c915f4`, not the fold. The fold has no gate run yet, and the README does not claim one. The hand-off still needs a `prepush: PASS` for the commit that holds the fold, once signing works.

**README fold table:** the claims for A1, A2, A4 and Exec SF-1 hold as written. The A5 row ("two badly wrapped lines … folded") is accurate for the lines it names, but leaves out the two new overlong lines the fold created (D1). The round-1 summary miscounts the findings (D2).

## New findings in the fold's diff

### D1 NIT: `docs/design/records_layout.md` §8 and §9 R2 have two new overlong lines

The prose wraps at 120. The fold added:
- line 289 (§8, "branches (#88, #89). Both were kept … never merges (O115)."), 157 characters;
- line 324 (§9 R2, "stage 1 of §8, deleted with its tests (§8). `migrate` and …"), 148 characters.

Neither exists on main; main's own long lines are lines 40 and 226–230 (tables) and 349–350. This is the same defect A5 and Exec N-2 asked to remove, now moved to new places.

R2's lead also cites §8 twice in one clause ("stage 1 of §8, deleted with its tests (§8)").

**Failure scenario:** the next session to edit §8 or R2 rewraps those paragraphs. That inflates its diff, and a later wrap fold gets reported as "folded" a second time.

**Fix:** rewrap both at 120, and drop the second "(§8)".

### D2 NIT: the README's round-1 count of findings is wrong

`README.md` § "Round 1" says "4 SHOULD-FIX (two pairs are one defect), 6 NITs".

The reports hold 5 SHOULD-FIX labels:
- Arch A1, A2
- Exec SF-1, SF-2
- Wire SF1

Two pairs are one defect each (A1 with Wire SF1, A2 with Exec SF-2), so that is 3 distinct defects. Neither 3 nor 5 is "4".

The reports hold 8 NIT labels:
- Arch A3–A6
- Exec N-1, N-2
- Wire NIT1, NIT2

Neither count is 6.

The same paragraph says "the three scope calls", but the README lists four. The fourth (`records_tree.py` outside the brief) was raised by the Executor, so only the Executor's report judged it.

**Failure scenario:** the owner reconciles the README against the reports and cannot match the numbers. That is exactly the overstatement risk O25's fold-table rule exists for.

**Fix:** state the raw labels and the distinct defects, for example "5 SHOULD-FIX labels (3 defects), 8 NIT labels". Say "the first three scope calls" or similar.

### D3 NIT: `scripts/records.py::stated_status`'s docstring says the lint refuses prose "when it restates the `status` field"

`lint_records.stated_in_prose` refuses any backlog prose that states a status (`said != UNKNOWN`). That includes prose that contradicts the field, not only prose that repeats it.

**Failure scenario:** a reader takes "restates" to mean "only when they agree". They then add a check-cell note like "**done** for X" on a row whose field is `open`, and expect it to pass. The lint refuses it, so the harm is only confusion.

**Fix:** "which `lint_records.stated_in_prose` refuses wherever it states a status (§4)."

## Note on the RL4 test's comment (no finding)

The comment `# §6, at the fold` on `RL4_BUDGETS` points at §6, which states no numbers. RL4's record holds them, and RL4's `owner_section` is §6, so the pointer is defensible. Citing "RL4" there would be more direct; author's call.

## Summary for the README

| Finding | Status |
|---|---|
| A1 | fixed |
| A2 | fixed |
| A3 | deferred: lint behaviour change outside the brief, O115 bounds the risk; trigger: the next edit of `lint_records.changes`, or `phase6/specgen-spike` revived |
| A4 | fixed |
| A5 | fixed (see D1) |
| A6 | deferred: test-only parameter; trigger: the next edit of `records_tree.py` |
| D1 | NIT |
| D2 | NIT |
| D3 | NIT |

D1–D3 are the author's call under the stop rule. All three are wording or wrapping, and none changes code behaviour.
