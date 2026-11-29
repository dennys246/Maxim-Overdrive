# Delta review of the slice 2 record edits (Wire integrity, Bio-faithful integration)

**Scope:** the worktree tree as it stands now (uncommitted), checked against `round1_wire_bio_faithful.md`. I set each status from the files themselves, not from `fold.md` (O25). I edited nothing; the only scratch I wrote is `<scratchpad>/review_slice2/tree2/`.

**Verdict:** all five round-1 findings are fixed. The fold added one NIT and nothing more serious. The edits can be committed as they stand.

## What I ran

- `ALLOW_DIRTY=1 scripts/lint_standards.py`: PASS, 0 findings.
- `scripts/check_plan.py`: PASS, 0 findings.
- `scripts/records.py index` on a full copy of the tree in scratch: 15 generated files, 313 records. Afterwards `git diff --stat` in the copy was empty, so `docs/lessons_maxim_in_games.md` matches its regeneration byte for byte.
- `git diff --word-diff=porcelain` on lesson 44 against `HEAD`: the only word changes are the clause added in round 1 ("deferred plans included … designs emergent identity."). The re-wrap changed no other words.
- I read the folded text of lessons 47 and 48 and roadmap rows OD-C15 and OD-C16.
- Line widths: no body line is longer than 120 characters. The only longer line in lessons 44, 47 and 48 is lesson 44's `title:` in the front matter (135), which the body wrap doesn't cover.

## Status of the round-1 findings

| Finding | Status | What the tree shows |
|---|---|---|
| SF1, lesson 47's Consequence | **fixed** | It now reads "can count against it: here at most 26 and 6, not 173". It says those cells "ran on the probe's route, a person summed into `world`, which Maxim doesn't ship", and that they "support a question (#1810 Q3), not a pushback". This matches `results.md` §"What this is, and isn't, for #1810" item 2 and `encoding_check_bio_faithful.md:23`. The 15 E = 0 cells are a subset of the 26, which matches the table at `results.md` §"The encoding check, joined". |
| SF2, `roadmap.md::OD-C16` | **fixed** | It now reads "Maxim's nearest design … (deferred, zero code; revives on `DECISIONS.md` G4's trigger; read at `0dd412e4`). Whether §B covers a person across encounters is #1810 Q1." Round 1 checked this against the plan's own header ("DESIGN DRAFT, rev 4 … Zero code", and the revive trigger re-keyed to G4) at Maxim `origin/main` `93e144b3`, which has not changed it since `0dd412e4`. The claim no longer suggests the work is revived or settled. |
| N1, lesson 48's Consequence | **fixed** | It now reads "at least the fast lints run (`lint_standards`, `check_plan`, which would have caught this one), and the full gate whenever it is next free. A red found late is paid for by every commit stacked on it." The bisect claim is gone. Round 1 confirmed that `check_plan` fails at `1107a36` and passes at `33b1755`, which supports "would have caught this one". |
| N2, line widths | **fixed** | No body line is over 120 characters, and the word-diff shows no other wording changed in lesson 44. Lessons 47 and 48 are untracked, so no word-diff was possible for them. I re-read both and every fact checked in round 1 is still there. |
| N3, `roadmap.md::OD-C16` | **fixed** | It now reads "its candidate evidence (a labelled diagnostic, no rung)", which matches `results.md` ("evidence for no Maxim rung"). |

## New findings

### NIT 1: `docs/lessons/47-…md` (Consequence) says "match" where the source says only "consistent with"

- **The claim:** "the 15 E = 0 cells match Maxim's own N = 6 record".
- **Why it's stronger than its source:** `results.md` says these cells are "consistent with Maxim's N = 6 record". It also says that because "Maxim's records measure cluster stability, and the probe measures verification AUC … 'consistent with' is as far as either goes".
- **Failure scenario:** someone quoting the lesson to Maxim calls the probe a replication of Maxim's A4 collapse at N = 6. The metrics differ, so it isn't one.
- **Fix (unverified):** replace "match" with "are consistent with". Then rerun `records.py index`.

### Bio-faithful check of the rewritten text

- **Lesson 47.** The direction of blame is now right. The 141 cells are attributed to our scenario. The 26 and 6 are presented as the most Maxim could be held to, with the probe's route and Maxim's own record named, and the conclusion is a question rather than a pushback. Apart from NIT 1, nothing overstates what Maxim has or misattributes the mechanism.
  - Leaving the 11 shared-place cells unnamed is acceptable. "At most" covers them, and `results.md` keeps their mechanism (L11's range-declaration finding) labelled as unmeasured.
- **OD-C16.** It now describes Maxim's own plan accurately: the design is §B, it is deferred and has no code, it revives on G4's trigger, and whether it covers our case is #1810's open Q1. It neither understates the plan ("nearest design" plus the lesson 44 note that the lane missed it) nor overstates it.
- **OD-C15.** The added sentence is unchanged since round 1 and still matches `person_reid_DRAFT.md:3`.

## Anything that makes this wrong to commit

No.
