# OD-C16 follow-up comment on Maxim #1810: review record

**Reviewed:** `docs/maxim_upstream/person_reid_followup_DRAFT.md` (OD-C16), staged and unsigned (GPG waiting); the
staged text is the round-1 subject. Maxim read at `24c8c6847` by every reader, `git show` and `git grep` only.

**Round 1:** three independent readers, Bio-faithful integration, Executor and Architecture, run as a Workflow (the
author launched it without the owner's opt-in; disclosed to the owner). Reports verbatim: `round1_bio_faithful.md`,
`round1_executor.md`, `round1_architecture.md`. Totals: 2 BLOCKER, 13 SHOULD-FIX, 10 NIT.

**Stop rule** (`docs/code_review.md`): one delta round reviews the fold; if it finds new blockers in text the fold
added, the rounds stop and the owner rules.

## Fold table

The "Fold" column is the author's claim. **Statuses set by the delta round's reader** (O25; `delta.md`): 16 fixed
(BF1–BF7, BF9, EX1–EX3, AR1, AR2, AR4–AR6); 5 open (EX4, EX5, AR3, EX6, EX7); BF8 and EX8 rejected
(the author's non-folds accepted).

| Finding | Fold (author's claim) |
|---|---|
| BF1 B | the bar is two-sided: median merge ≤ 0.10 and median miss ≤ 0.20 at P = 20 (`protocol.md` lines 179–183); merge alone named as a never-recognise trap |
| BF2 S | the bar's limits stated: σ_w 0.1 only, never under clothing stress, 1 to 8 mechanism combinations |
| BF3 S | the centroid policy (item 4) is back in the pre-registration ask |
| BF4 S | Q1 for places names the difference (centre vs surround; self-motion and context) and asks on what input |
| BF5 S | §4 split: identity commitments stand, declared features withdrawn (O162) |
| BF6 S | as AR1: the Q6 evidence is rewritten around `Entity.name` |
| BF7 N | voice and gait named as other receptors' inputs |
| BF8 N | not folded: its citations are from memory and unverified |
| BF9 N | "a population code for bearing" |
| EX1 S | as AR1 |
| EX2 S | "no NPC acts through this path yet"; `RegionInstrument` named lab-only in the known gap |
| EX3 S | the A4-gain point is linked from #1967 by a pointer comment (Venue) |
| EX4 S | as BF5 |
| EX5 S | Done when lists the place forms and says #1810 has no completion rule of its own |
| EX6 N | as BF9 |
| EX7 N | "of the code #1810's §2 cites" |
| EX8 N | the draft says 2026-11-29 UTC (GitHub's stamp); the roadmap's pre-existing "2026-11-28" is the results' local date, left as is |
| AR1 B | Q6 now cites `to_maxim_entity` and `generate_tools_for_entity` (verified at `24c8c6847`: `sense_{ent.name}`, `read_{ent.name}_…`, `{ent.name}_{aff}`) and asks how tools address an unnamed entity; the world can't withhold it alone |
| AR2 S | known gap `a-region-s-authored-name-reaches-maxim-as-its-entity-s-name`; OD-C17's row records #1971 §4's error and a correction comment waiting for the owner |
| AR3 S | the place forms of Q4, Q5, Q7 are asked of whichever plan takes places, "beside #1971's questions" |
| AR4 S | as AR1 |
| AR5 N | the hand-over is one sentence pointing at #1967's comment |
| AR6 N | the probe's pairwise numbers dropped; only the bar and its limits remain |

## Delta round

**Delta** (on the staged fold): one reader across the three lenses, report `delta.md`. No new BLOCKER, so by the
stop rule the rounds end. Its DL1 found the author's own fold wrong: #1971 §4 was incomplete, not misplaced (tool
outputs return `entity_name`, `tool_bridge.py` lines 318 and 909 at `24c8c6847`), so the planned "correction" on
#1971 became an addition. The statuses below are the author's claims, unreviewed.

| Finding | Fold (author's claim) |
|---|---|
| EX4 (open), DL2 | §4: visible features (incl. gait) reach NPCs only as images (O162); voice pitch waits on a hearing receptor |
| EX5, AR3 (open), DL8 | Done when lists the place forms of Q1, Q4–Q7; Venue adds a pointer on #1971; both pointer texts drafted |
| EX6 (open) | §B "has no place identity (the fabric's population code for bearing sits outside §B)" |
| EX7 (open) | header no longer lists changed files; it names the symbols #1810 relies on, which remain |
| DL1 S | Q6 names three routes (`Entity.name` in tool names, `entity_name` in tool outputs, the `structure` target); the known gap and the OD-C17 row say #1971 §4 missed the first, not misplaced the leak |
| DL3 S | §4: ids stay on the evaluation side "except through the name routes Q6 asks about, which no NPC uses yet" |
| DL4 S | the known gap cites OD-C17's aim (O161, amended by O163), not a ruling it doesn't make |
| DL5 N | "every tool's name", not name and description |
| DL6 N | "every condition that met the bar had σ_w 0.1" (the results' wording), no layer claim |
| DL7 N | the results comment is linked, with the pairwise 0.95 / merge 0.31 / about 0.98 numbers |
| DL9 N | `closes_at` reads "unscheduled: …" |
| DL10 N | §4 says it stands with two changes: the feature list and the owed sensor (now the NPC eye, gate waits on the receptor) |
| DL11 N | the OD-C16 row says "two-sided bar (merge and miss at a population)" |
