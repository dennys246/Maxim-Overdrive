# Record filings, fold of round 1: the author's claims

These are the author's claims, not statuses (O25); the delta reviewer sets each status from the tree. Round 1 is
`round1_wire_architecture.md`.

| Finding | Where | Author's claim |
|---|---|---|
| S1 | `docs/lessons/49-…md` | Retitled ("Read a small generator's failures before judging its capacity: they may be its output format"); the lead says "consistent with confusing a corner and a size but not yet separated from a capacity limit"; the half-of-min rule called a heuristic with one example read by hand; the 150 stated descriptively, with A3 as S's largest step (0.29 to 0.55) and no no-feedback arm; the levers are untested candidates for a new plan; "the world's refusals a Maxim agent reads", as a question. Slug kept; `amended` stays empty because the record is unmerged |
| S2 | `decisions/npc_inspector/O87` | Took the reviewer's second option: "whose owners take the change at their build steps; `npc_inspector.md` §8 lists both, and neither is made yet". No `also_in`: the author couldn't confirm which `boundaries.md` cell owns the audit record's guest text (`npc_inspector.md` cites §6.1, which is "Three rules (TB-B3)"), and a wrong cell in a record that never changes is worse than none. The relation to O17 isn't recorded |
| S3 | `reviews/npc_inspector/rulings.md`, `plans/body_standard_note.md` §5, `npc_inspector.md` §8 and §10 | Each "filed after step 4" sentence now points at O82–O90 or O91–O96. Word counts: 440 → 410, 1,946 → 1,936, 4,338 → 4,334 |
| N1 | O84, O90 | Rule: the cell is what the ruling's "What it changes" column names in `npc_inspector.md`. O84 drops §9 (§1 only). O90 keeps §7, which that column names ("v3's §7 already holds this") |
| N2 | O91 | "SEM" removed from the title and body, as BS1 words it |
| N3 | both gaps | "dev" added to both; the M3 addition carries the `too_small` caveat |
| N4 | `results.md` M3 and M5 | "The two Known gaps named below carry these numbers" |
| N5 | lesson 49; PR text | The long line is gone with the rewrite. The PR says the author chose `npcs_and_sem` for O91–O96, since no design document owns the body standard yet |

Verified by the author: `scripts/records.py index` (326 records), `scripts/lint_standards.py` PASS, `scripts/check_plan.py`
PASS.
