# Review: slice2-design uncommitted change (Wire integrity, Bio-faithful integration)

**Scope:** the working tree at `b6c6d77` in `.worktrees/slice2-design`: `docs/roadmap.md` (OD-C15, OD-C16), `docs/lessons/44-…md`, new `docs/lessons/47-…md` and `48-…md`, and the regenerated `docs/lessons_maxim_in_games.md`. I edited nothing in the tree. The scratch copies are under `<scratchpad>/review_slice2/`.

**Verdict:** no BLOCKER. There are two SHOULD-FIX items, both places where the text overstates what Maxim has or what the evidence shows against Maxim, plus three NITs. Every number and git fact I checked matches its source.

## What I checked

- **Records.**
  - I ran `scripts/records.py index` on a full copy of the tree in scratch: 15 generated files and 313 records. `docs/lessons_maxim_in_games.md`, `known_gaps.md` and `standards_backlog.md` came out byte-identical to the worktree, and `git diff --stat` in the copy was empty.
  - In the worktree, `scripts/lint_standards.py` gave PASS with 0 findings. Its `check_records` covers the front matter, the base-relative change rules and the regeneration. `scripts/check_plan.py` gave PASS.
  - Front matter of lessons 47 and 48: `version: 1`, quoted dates, `amended: []`, and slugs that match the file names. The sections are "Working with Maxim" and "Game and general engineering" (RL7).
  - No file in `docs/maxim_upstream/` cites lesson 44, 47 or 48. I grepped for this because of the §7 rule against citing a lesson that is not on the base.
- **Lesson 44 edited without an `amended` entry: correct.** Under `records_layout.md` §4 "What may change", the rules are judged "Compared with the base". `git diff origin/main --stat -- docs/lessons/` shows lesson 44 as a pure addition (+24), and `git log origin/main -- docs/lessons/44-*` is empty. So it is a new record, and editing its body before merge is allowed. `check_records` agrees.
- **Id collisions.**
  - The only open PR is #87 (`phase1/record-filings`). Its only lesson is `49-read-a-small-generator-s-failures…`.
  - Lessons 47 and 48 are the same lessons the memory note `owner-away-2026-11-28` lists as drafts with those ids. Their filing here is consistent with that plan. No collision is visible.
- **Lesson 47 against `results.md` §"The encoding check, joined"** (lines 317–357).
  - The table there gives 189 row 3 cells, split 141/26/6/16. The 141 are explained by the environment being redrawn per encounter ("every environment sensor is redrawn per encounter from 4 uniform places"), and 141+26+6 = 173.
  - The quoted "173 … summed person and environment vector" appears in `reviews/person_reid_probe/results_bio_faithful.md:13`, `results_executor.md:28` and `results_architecture.md:9`. All three are B1 findings, so "three independent reviewers" holds. `results_fold.md:8` confirms the fold.
- **Lesson 48 against git history.**
  - `1107a36` is dated 2026-11-25 13:23 and `33b1755` is dated 2026-11-27 20:36.
  - `git rev-list --count 1107a36..33b1755` gives 32, so the fix is the 32nd commit and the red span is 31 commits. "About 30" holds.
  - I ran `check_plan` on `git archive` copies of four commits:

    | Commit | `check_plan` |
    |---|---|
    | `1107a36^` | PASS |
    | `1107a36` | FAIL (OD-C13 to OD-C16 missing from the plan) |
    | `33b1755^` | FAIL |
    | `33b1755` | PASS |

  - `33b1755`'s message says "the branch wasn't gated again until today" and "2,498 words". "Red for two days" and "with a cut to keep the plan under its 2,500-word budget" both hold.
- **Maxim facts.**
  - Maxim's `origin/main` is at `93e144b3` (2026-11-28); I did not fetch. `0dd412e4` is an ancestor of it.
  - `git diff 0dd412e4 origin/main` shows no change to `docs/plans/deferred/cross_modal_perception_fabric.md`. `DECISIONS.md` has two unrelated hunks: `safe_agent_name`, and the NO_PROXY amendment. G4 is unchanged.
  - §B "Emergent identity" exists at line 234, with "Identity is never declared" and "One canonical region, not N detections". G4 (`DECISIONS.md:812`) re-keys the fabric to "GL3's registry+provenance stage ships AND a 1.4 rung needs cross-modal binding".
  - `git grep -il re-identif 0dd412e4 -- docs/plans DECISIONS.md` hits only `archive/mother_maxim_plan.md`, and line 432 is "re-identify deidentified memories". Lesson 44's causal clause holds.
  - `gh issue view 1810` shows: open, created 2026-11-25T21:31Z, titled "Fabric §B questions: recognizing a person across encounters (Overdrive OD-C16)", exactly seven `**Q` items, and 0 comments. That matches "filed … (2026-11-25), seven questions" and "posting [the probe] waits on the owner".
- **OD-C15's added sentence** matches `person_reid_DRAFT.md:3` ("the perception half of OD-C15 (Maxim #1807, Q1)").

## Findings

### SHOULD-FIX 1: `docs/lessons/47-…md` (Consequence) counts the 26 and 6 cells as evidence against Maxim, which the source refuses to do

- **What it says:** "For a pushback to Maxim, only the cells that fail first at Maxim's layer count as evidence against it: here 26 and 6, not 173."
- **What the source says:**
  - `results.md` §"What this is, and isn't, for #1810": the probe "is evidence for no Maxim rung".
  - Item 2 on the 26 cells: they "support Q3's route … rather than being a new pushback". The 15 E = 0 cells are "consistent with Maxim's N = 6 record", which is Maxim's own `SensorEncoderConfig` comment that A4 "COLLAPSES" at N = 6. The mechanism behind the 11 shared-place cells is "unmeasured".
  - `reviews/person_reid_probe/encoding_check_bio_faithful.md:23` and `encoding_check_delta_bio_faithful.md:12`: putting a person into `world` with an explicitly set `gain_modalities` is "the probe's route, not one Maxim ships".
- **Failure scenario:** a later lane (or #1810, if this lesson is quoted there) cites "26 and 6 cells of evidence against Maxim's gain". That is a pushback the write-up's own review round removed, and it repeats a collapse Maxim has already recorded as known behaviour. This misattributes the mechanism in the direction lesson 47 itself warns about.
- **Fix (unverified wording):** "…only the cells that fail first at Maxim's layer can count against it: here at most 26 and 6, not 173. Even those are on the probe's route, a person summed into `world`, which Maxim doesn't ship, and the E = 0 ones match Maxim's own N = 6 record. So they support a question (#1810 Q3), not a pushback."

### SHOULD-FIX 2: `docs/roadmap.md::OD-C16` overstates the fabric plan's coverage and status

- **What it says:** "Re-identifying a person across encounters … Maxim designs it: … §B, identity as an EC cluster, revived on `DECISIONS.md` G4".
- **Problem (a), "revived":** this reads as past tense, as if the plan has been revived. The plan's header and G4 say it *revives when* GL3's stage ships AND a 1.4 rung needs binding. It is still under `deferred/` as "DESIGN DRAFT, rev 4 … Zero code". The draft (`person_reid_DRAFT.md:5`) and #1810's body both say "revives on".
- **Problem (b), "Maxim designs it":** whether §B covers a *person across encounters* at all is #1810's open Q1. §B binds a sound to what is at the centre, with fixed cardinality (`person_reid_DRAFT.md:55–60`).
- **Failure scenario:** a reader takes OD-C16 as solved or scheduled upstream. They then skip Q1 and Q2 (whether G4's trigger covers a game's need) when the fan-out plans slice 2's R6.
- **Fix (unverified wording):** "Maxim's nearest design: … §B, emergent identity as an EC cluster (deferred, zero code; revives on `DECISIONS.md` G4's trigger). Whether §B covers a person across encounters is #1810 Q1."

### NIT 1: `docs/lessons/48-…md` (Consequence) overstates the cost of finding the red late

- "A red found late costs a bisect through every commit since" is not what happened here: the failure named OD-C13 to OD-C16 directly, and no bisect was needed.
- "The gate runs after every commit" means the full `prepush` (several minutes each, under the two-suite cap). The cheap checks that would have caught this one were `lint_standards.py` and `check_plan.py`.
- **Suggested wording (unverified):** "…at least the fast lints (`lint_standards`, `check_plan`) after every commit, and the full gate whenever it is next free. A red found late is paid for by every commit stacked on it."

### NIT 2: `docs/lessons/44-…md:22` is 169 characters

The reflow after the inserted clause left one long line; the rest of the body wraps at about 120. Re-wrap it, then regenerate the index. Records are not width-linted, so this is cosmetic.

### NIT 3: `docs/roadmap.md::OD-C16` calls the probe "its evidence" without the label

`results.md` labels it a diagnostic, "evidence for no Maxim rung", and says only the `SensorEncoder` route was tested. **Suggested wording (unverified):** "is its candidate evidence (a labelled diagnostic, no rung)".

## Nothing makes this wrong to commit

None of the findings would break the gate: the regeneration is identical, both lints pass, and the citations resolve. The two SHOULD-FIX items are about honesty toward Maxim, which is this lens's core concern, so I recommend folding them before commit. If you fold them, rerun `records.py index` and `lint_standards.py`.
