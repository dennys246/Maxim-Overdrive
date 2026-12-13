# Wire integrity lens: affordance lifecycle, delta round (staged, uncommitted on `phase3/affordance-lifecycle`, against `origin/main` `6573987`)

Read-only. Read from the tree: the draft, lesson 70, O170 and both generated indexes, the 5b brief, the roadmap's 5b,
OD-C19 and OD-I14 rows, `maxim_upstream/README.md`, `foundations_plan.md`, the review directory, and the neighbours
below. Checks run from the worktree: `scripts/lint_standards.py --base origin/main` PASS (0 findings);
`scripts/check_plan.py` PASS (0 findings).

## Status of round 1's Wire findings (set by this reader, O25)

| Finding | Status | Read from the tree |
|---|---|---|
| W1 (unruled 5b and `grab` stated as settled) | fixed | Draft §1 now opens with the ruled body-act model (`fire_model.md` §5.4, line 241; `tile_and_client.md` line 211, "never `crate.kindle`"), calls the owner's design "an idea, not yet ruled", and puts carry, drop and place in Phase 4 (`fire_model.md` line 238 agrees). §5 says "if step 5b adopts the owner's design ... a pick-up intent in a later vocabulary". Lesson 70's consequence opens with "if step 5b adopts the design". Nothing claims `grab` is in vocabulary v1. |
| W2 (5b brief missing the narrower idea) | fixed | Brief input 2 adds the 2026-12-12 idea, marked not a ruling, places its acts under the ruled model, links OD-C19 and O170, and notes that left click is `move_to` today (`client_rendering.md` §3 line 47: correct). The brief is 943 words, under the 2,500 budget. A remaining gap is N2 below. |
| W3 (sense-tool plans missed) | fixed | §2 names `sense_tool_registry.md` (1.0 shipped, grayscale visibility), `passive_sense_discovery.md`, `sem_entity_ownership.md` and `sem_tool_discovery.md`. L1 is addressed to the first two. Leftover NIT, not reopened: §5's lesson 46 bullet still doesn't name `sense_tool_registry.md`, the plan lesson 46 points to. |
| W4 (L7 "found") | fixed | "inferred, without running". |
| W5 (roadmap textual conflict with #131) | deferred | Reason: a textual conflict in a hand-edited table. It is expected, and no id collides. Trigger: whichever of #131 and this branch merges second resolves the roadmap by hand and the lessons index with `records.py index`. #131 is still open. |
| W6 (#1967 cited before #131) | fixed | The citation is gone. L1 and L6 cite OD-C18 alone, which is on `origin/main`. |
| W7 (truncated lesson 46 path) | fixed | Removed. §5 says "Lesson 46", and that lesson exists. |
| W8 (OD-B5 unlinked) | fixed | L5 cites "#1159 ... (Overdrive OD-B5)", and the OD-C19 row cites OD-B5. |
| W9 (B-13, JP1 unglossed) | fixed | JP1 now reads "Overdrive's joint plan, link JP1, not yet filed". "Link" is that plan's own term for its ids (`joint_plan_DRAFT.md` line 12). B-13 is glossed by its sentence ("a host label naming the act would be an oracle"). It has no path to `boundaries.md` §4.4, but this outward draft carries no links at all, so that is consistent. |
| W10 (owner direction unrecorded) | fixed | O170 exists and is indexed in `npcs_and_sem.md` and `generated/decisions_index.md`. Its wording raises a new finding, S2. |
| W11 (`action_bar_dive.md` stale on pick-up) | fixed | The roadmap's 5b row says D86 (OD-I14) makes the note's account of pick-up optimistic, and the note itself is not edited. The brief does not carry this pointer (N2). |
| W12 (lesson 65 muddle) | fixed | The sentence went with L4's rewrite, and L4 no longer asks for a kind key. |
| W13 (review directory missing) | fixed | The directory is staged with the README and four reports. It ships only if the commit takes the whole index. |

## New findings

### SHOULD-FIX

**S1. `docs/roadmap.md::OD-I14` says "All three run in this branch's review". The second finding was read, not run.**
- **Defect:** `round1_executor.md` X2 (line 79) says of the `try` finding that "the code path was read, not run". Its
  probe table covers cases A to E and the drop: findings 1 and 3. Draft §6 is accurate, because only findings 1 and 3
  say "run". The roadmap row, which the owner files from, claims more.
- **Failure scenario:** the owner files the D86 comment citing the row. Maxim's maintainer asks for the run behind
  finding 2, and none exists. That costs the credibility of the two findings that were run.
- **Fix (unverified):** "Findings 1 and 3 run, finding 2 read, at `2247994bd`."

**S2. `O170` states the author's split as the owner's ruling.**
- **Defect:** the owner's quoted words are "a moment to refine Maxim since we should have those kinds of
  functionality inherently". The record has `who: owner`. Its title adds "for every body", and its body adds "The
  world keeps every world fact (range, sight, contact, who holds what, what an act did)". That partition is the
  draft's §3, the author's framing, and its source sentence doesn't mark it as the author's. This is the failure
  `reviews/slice_week4/round1_architecture.md` A1 recorded: a later session reads a record as rulings and never
  reviews what it contains. Lesson 70's "come from the host" and OD-C19 both cite O170 as their authority.
- **Failure scenario:** the 5b session, or the step that builds held things, treats the split as ruled. The split
  says "who holds what" is world-only. If the owner meant only that Maxim should grow the lifecycle, then L2's "the
  bridge's own producer is off for that host" is being argued from a ruling that was never made.
- **Fix (unverified):** either the owner confirms the split as worded, or the record keeps the quote as the ruling and
  marks the partition "(author's framing, draft §3)".

**S3. Draft `§3` and `roadmap.md::OD-I14` say an Overdrive NPC "has NAc, so the first [finding] doesn't reach it".
That holds for only one of finding 1's three conditions.**
- **Defect:** finding 1 has three conditions: no bridge (case B), interactive mode (case C) and a speculative call
  (case D). NAc's presence rules out only B. C and D skip acquisition with a bridge present. Nothing in Overdrive's
  designs or `src/` says an NPC never runs `speculative_calls()` or `InteractiveMode.ON` (I grepped both and found
  nothing).
- **Failure scenario:** step 5b, or the step that builds held things, plans on acquisition working for NPCs. An NPC
  path that uses speculation, such as imagination or planning, then holds nothing, and the plan said it couldn't
  happen.
- **Fix (unverified):** "the no-bridge condition doesn't reach it; whether interactive or speculative calls do is
  open until NPCs are built" (or cite evidence that they never run).

**S4. The evidence behind OD-I14 lives only in a non-durable scratchpad.**
- **Defect:** `round1_executor.md` cites `<scratchpad>/al-review/probe/probe_acq.py` and `probe_drop.py`. The
  README keeps `round1.diff` "in the author's scratchpad". The OD-I14 row and draft §6 rest on those probes, and a
  reboot deletes them. Nothing committed lets the owner, or Maxim's maintainer, rerun them.
- **Failure scenario:** after a reboot, D86's owner asks for the reproducer, and it is gone. The comment then becomes
  a claim from reading alone.
- **Fix (unverified):** commit both probes, with the private paths replaced by placeholders, under the review
  directory, and cite them from §6. Or put their full text in §6.

### NIT

**N1. `round1_architecture.md` (2,550 words) and `round1_bio_faithful.md` (2,781 words)** are under the 3,000-word
report budget. No action needed. The copies match the scratchpad originals: `round1_wire.md` changes only the lesson
spans the README discloses, and `round1_executor.md` only the placeholder paths. No home path, account name, hostname
or address appears in any new file (I grepped the review directory, the draft, lesson 70 and O170).

**N2. The 5b brief and the 5b row differ in two places.** Only the row warns that `action_bar_dive.md`'s pick-up
account is optimistic (D86, OD-I14), yet the brief is what sends the 5b session to that note. Only the brief notes
that M1 conflicts with `move_to`. Each should carry both, since the brief is the prompt and the row is the index.

## Neighbours read

| Neighbour | Verdict |
|---|---|
| O170 against open PRs and every branch and worktree | No collision. `git ls-remote` matches the local `origin/*` refs (none stale). #128 holds O164–O165d, #132 (`phase1/windows-ci`) holds O169, and no remote branch, local branch or worktree (including untracked files) holds O170, OD-C19 or OD-I14. Lesson numbers `68` and `69` are only on `phase3/vision-upstream` (#131), so 70 is free. |
| Links in the new text | The roadmap and README links to `maxim_upstream/affordance_lifecycle_DRAFT.md` resolve. The cited lessons (24, 46, 66) and decisions (O6, O77, O159, O170) exist. `docs/design/reviews/affordance_lifecycle/` is staged. |
| `fire_model.md` §5.4, `tile_and_client.md` §3.2 | Agree with draft §1 and the brief. |
| `client_rendering.md` §3 | Left click is `move_to`, as the brief says. |
| `boundaries.md` §4.4 (B-13), §7.2 | Cited consistently. |
| `joint_plan_DRAFT.md` JP1 | Cited correctly as unfiled. |
| `foundations_plan.md` | OD-C19 and OD-I14 are listed; `check_plan` PASS. |
| Generated indexes (decisions, lessons) | Regenerated; lint PASS. |
| `round1_executor.md` probe table, X2 | Source of S1 and S3. |

Counts: W1–W13: fixed 12, deferred 1 (W5), open 0, rejected 0. New: BLOCKER 0, SHOULD-FIX 4, NIT 2.
