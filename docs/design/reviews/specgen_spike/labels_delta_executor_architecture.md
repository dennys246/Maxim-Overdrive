# Labels delta round: Executor and Architecture (2026-11-29)

Verbatim, except scratch and home paths redacted to `<scratchpad>` and `<home>`. Reviewed: `e83ae11` against `dbdb405`, and `labels_fold.md`'s claims. Its status table sets round 1's fold statuses (O25).

---

## Delta round: Executor and Architecture, phase6/specgen-labels at e83ae11 (base dbdb405)

**What I ran**
- `test_spike.py` passes: 75 tests.
- `lint_standards.py` passes with 0 findings.
- `dev_labelled.json` sha256 is `a3de1dc7…f43644`, which matches results.md and the `_durable` `--check` log (PASS, the same digest twice).
- I recomputed M9 per good spec with `score.py`'s own functions (scratch `<scratchpad>`). Good counts per cell: S-A3 7, R-A3 20, S-A0 1, S-A1 1, S-A2 0.
  - S-A0 has two "yes" labels but one good spec, because `S/A0/b15/0` is degenerate.
  - No drawn key is missing from the runs.
  - Every figure equals `m9.*.per_good_spec_labelling_sets` in the JSON and the results.md M9 text: 84,379 / 258.0, 12,754 / 278.3, 13,524 / 131.1, 12,472 / 104.4.
  - "About a seventh" (0.151) and "about the same" (1.08×) are fair.
- Guard proof, done on a mirrored copy in scratch (the tree is untouched):
  - Mutation A puts M8 back in. The new test goes red: `len(good)` is 10, not 8.
  - Mutation B puts back "labelled samples only". The test goes red: `len(good)` is 3, not 8.
  - The original passes. Both mutations fail at the first assertion, so the cost assertion's independent power is unproven, though it would fail too.

## Status table (set from the tree)

| Finding | Status | Evidence |
|---|---|---|
| AW B1, ED B1: M9 per good spec | **fixed** | `good_on_labelling_sets` covers the 120+120+60 drawn non-M8 items, failures included. The figures and test are verified as above, and results.md names the first scoring's error. The basis it chose has no owner ruling (S1 below). |
| AW S1: the instrument departs from §5 | **fixed** | The header says "except M6's instrument ('What ran')". "What ran" names the departure, the views and the owner's 2026-11-28 ruling. |
| AW S2: labels given on the SVGs | **fixed** | results.md and the README say those labels were discarded and all 218 were labelled on the page. It gives "a few", not a count (N1). |
| AW S3, ED S1: roadmap redesign clause | **fixed** | The roadmap row says rule 3 leaves the next step to the owner and points to "Owed". The README and results.md scope the redesign to the labelling instrument. |
| AW S4: lesson 50 overclaims | **fixed in part, open on the title** | The body is narrowed: it names `place` as a legality check, adds the four limits including the exposure, and moves to "Game and general engineering" (`section:` in the record). The title "accept objects that aren't what was asked for" and the lead "Most specs … were not judged the object asked for" still count the 71 "partly" labels as not the object. That was the finding's third point, and nothing changed it. |
| AW S5: three.js licence | **fixed** | `tools/three.LICENSE` holds the full 21-line MIT text, and `ASSETS_LICENSE.md` now has a carve-out. Removing the duplicate copy was only "consider"; keeping it is reasoned (the rebuild needs it). The carve-out's placement is N2. |
| ED S2: "Δ here is larger" | **fixed** | The text now reads "Δ's best case (0.358) is larger". |
| AW N1: out-of-tree paths | **open** | The rejection says the reports are "verbatim records". The finding asked for a header note in the fold file, and the fold file is the author's own text, not verbatim. `results_fold.md:42` still says the reviews "stay in `.worktrees/_durable/specgen_reviews/` until the labels are in". That was false at e83ae11: the reviews are committed in the same commit. |
| AW N2, ED N2: §6 rules restated | **fixed** | The text says "rules 1 and 2 fail" and no longer restates the rules. |
| AW N3, ED N4: GPU capture and rebuild inputs | **fixed** | The README lists the files `compare.py` needs in its directory, and says the capture can't be regenerated. |
| AW N4 | **fixed** | Answered by the S2 fold. |
| ED N1: M6 rows | **fixed** | The rows now read "plain prompts". |
| ED N3: `--check` log | **fixed** | `_durable/specgen_stage1_score/check_labelled_2026-11-29.log` exists, shows PASS with the digest twice, and its M9 rows match. It is outside the tree, which is the established practice. |

## New findings

### SHOULD-FIX

**S1. `spikes/specgen/score.py::good_on_labelling_sets` and `m9` disagree with errata E8, and the change carries no owner ruling.**
- E8, owner-confirmed on 2026-11-22, reads "M9 per good spec is computed on the labelled set only". E17 repeats "per good spec on the labelled set".
- The new code computes per good spec over unlabelled samples: the 53 S-A3 and 4 R-A3 failures that were never labelled. It also drops M8, which E11 puts in the labelling set. The docstrings still cite E8 and E17 as their authority.
- results.md calls the old reading a "defect". But the old code followed E8's literal text. ED B1 itself said the cut "is a reading, not a code bug" and asked for both bases, or for the owner to say which basis E8 meant. The fold did neither.
- The errata say readings change only before the first run, except by owner ruling (E18 is the precedent). This is a silent change to a frozen reading.
- Failure scenario: a later round or the planning session reads E8 and recomputes "on the labelled set". It gets 27,165 tokens and 74 s for S-A3 (paired, labelled), and the two documents disagree with no record of why.
- Fix (unverified):
  - Record the change as a ruling the owner confirms, an E18-style entry naming the basis "drawn paired and trend items, M8 excluded".
  - Until then, mark it in results.md as the author's reading, and give the labelled-only figures beside it.

### NIT

- **N1. results.md "What ran → Labelling" and the README: "a few items".** AW S2 asked how many items were labelled on the SVGs. Those items were seen twice, and the text doesn't record that exposure. Give the count.
- **N2. The paragraph order in `ASSETS_LICENSE.md`.**
  - The three.js sentence now sits directly before "You may read these files … You may not copy, modify, distribute …". "These files" can be read as covering three.js, which is the confusion S5 was about.
  - The code licence (`LICENSE`, Apache-2.0) has no carve-out of its own.
  - Fix (unverified): put the carve-out last, or in a top-level third-party notice that both licences point to.
- **N3. `score.py::m9`: a `null` in `per_good_spec_labelling_sets` means two different things.**
  - For S/A2 it means zero good specs among the drawn items. For R/A0–A2 it means those cells were never drawn.
  - The S-A0 and S-A1 figures each rest on one good spec, and results.md doesn't flag them as n = 1.
  - Failure scenario: a reader takes R/A0's `null` as "R-A0 produced no good spec".
- **N4. `score.py::good_on_labelling_sets`: `index.get(k)` maps a drawn sample that is missing from the runs to "not good" with zero cost, silently.**
  - Today the `--labels` path refuses partial splits before this point, so nothing is reachable.
  - The function itself has no guard. The new test depends on that behaviour for R's absent keys.
  - Failure scenario: a future caller without the completeness check underreports cost without any error.
- **N5. Reflow lost in results.md (lines 4 and 173) and in the roadmap Phase 6 row.** The edited lines run to 156, 141 and about 140 characters, while the rest of the file wraps at 120. No lint catches it.

Nothing in the tree was edited. The only scratch is under `<scratchpad>`.
