# Delta round, Bio-faithful integration: the third planning session's draft, fold 1

**Trees:** round 1 read `65502c6811b37c3f0844f3c8daa49abcef87c280`; this delta reads the fold's tree
`b62f33bf4f92f9fe9d45a7c8ede8e9168d477ba9` (staged, uncommitted; `git write-tree` in the worktree matches it), and
only the diff `git diff 65502c6 b62f33b -- . ':!docs/design/reviews/planning_3/round1_*'`. **Date:** 2026-12-12.
**Reader:** Bio-faithful integration lens, the same reader as round 1. Statuses are set from the tree (O25), not
from `fold1.md`. Under the README's stop rule this round is the last, so a new BLOCKER would go to the owner.

**Read for the statuses and the delta:** `sem_5a_half.md`, `agent_line.md`, `7_protocol.md` item 1, the roadmap's
5a, 5b and next-steps rows, README questions 2 and 3, `fold1.md`'s Bio-faithful section. Against:
`src/simcore/host/intent_log.py` (`_SEM_CONSTANTS`, `SEM_SLOTS`, `EMPTY_SEM`, `WORLD_KEYS`, `HEADER`),
`src/simcore/host/replay.py::replay`, `recorder.py`, `sem_stimuli.md` §2.1, §5, §11.1, `boundaries.md` §4.4 and §6.3,
`checklists.md`'s section headings, and decisions O123 and O152.

**Maxim:** not fetched again. Local `origin/main` is still `20230c227`. I read `src/maxim/decisions/nac.py` and
`src/maxim/simulation/sim_teardown.py` there with `git show`, only to check the line numbers the BF-N2 fold cites.
Nothing was run.

## Round-1 findings

| id | status | evidence |
|---|---|---|
| BF-B1 | **fixed** (the defect as written); the remainder is BFD-S1 | The core defect was a step told to invent values for slots whose formats and constants don't exist. That is gone. `sem_5a_half.md` intro: "this step **reserves** the SEM slots and fills only those whose source exists". The one job: "otherwise null with the step that fills it named". Item 4 keeps `stimulus_schema_version`, `bound_frame_version`, `receipt_version` and `constants` null, says the constants slot "stays null as a whole until every member has a derived source", and adds "No value is invented to fill a slot". The checklist's and `intent_log.py`'s "fills" are corrected as part of the step (both are in its files), not in this PR, which is right for a brief. The claim that "the lanes and each law's version" have sources is only partly true, and three slots are left without a meaning: see BFD-S1. |
| BF-S1 | **fixed** | Item 1: the bound lane is "reserved by name only … its key waits for the first step that logs bindings". Item 3 builds the reported side only, and hands the refuse-on-bound branch and its plant to "The agent line's PR" as state, giving the reason (no stand-in binding contract). Item 6 runs "under (a) only", keyed on "`body_key` as 5b's `join` defines it", and goes with `join` under (b). README Q3 states both. `agent_line.md` item 2 lists "the bound lane's key and §5's refuse-on-bound branch with its plant". |
| BF-S2 | **fixed** | Old item 10 (BF3 "on the port this step leaves") is gone, and "Not yours" names 6c's BF3 with both halves' owners. `7_protocol.md` item 1: "6c's BF3, the player's half; the agent port's half is the agent line's". `agent_line.md` item 2 carries "`observed_tick` is the tick of the frame pinned at the agent's last `step`, `npcs_and_sem.md` §7.3, a required keyword on that path", which is the NPC path BF3's failure scenario was about. |
| BF-S3 | **fixed** | Item 9 names `boundaries.md` §4.4 as the one owner with no "or". It names the earning step (§4.4's perceiver half extends to entity names) and adds a state item to `checklists.md`'s "The SEM stimulus laws", a section that exists (`checklists.md:797`). The exit grep reads `boundaries.md` only. §4.4's "Lands: … the perceiver half with the first NPC body (Phase 4)" (`boundaries.md:266`) gives the trigger a real home. |
| BF-N1 | **fixed** | "6c's BF4", "content identity's BF4", "6c's BF3" and "content identity's BD3" are qualified in `sem_5a_half.md`, `agent_line.md`, `7_protocol.md` and the roadmap's 5a row. |
| BF-N2 | **fixed** | `agent_line.md` item 2 now reads as a probe: run it under B44, search, and file a Phase 3 item if needed. The cited lines are right at Maxim `20230c227`: `nac.py:2122` is `def tag_imagined_links`, and `sim_teardown.py:770` is its call, followed by `decay_imagined_links(0.5)`. |
| BF-N3 | **fixed** | README Q2: "Its Q3 (self-state refusals as receipts) changes the receipt vocabulary; it no longer moves the SEM 5a half, which leaves `receipt_version` null for `phase1/agents`". This is the dependency removal my fix allowed. |

**Statuses:** 7 fixed, 0 deferred, 0 rejected, 0 open.

## The ruling the lead asked for: is BF-B1's fold right, and do "the lanes and law versions" have sources now?

**The reading (README Q3, "please confirm or overrule").** Reading O123 (1)'s "null until the SEM 5a half fills
them" as §11.1's "reserves" is right in substance, and sending it to the owner is right in form. §11.1 is the
contract's owner. It gives 5a "§5's reservations (lanes with their keys, header slots)", and §5's version line says
"`phase1/sim-clock` **reserves** the lanes, header slots …". O123 is a ruling on 6c's header. Its phrase describes
who comes next, and it doesn't set the content of a later step. Still, it is the owner's own word, so the author
asking rather than reinterpreting it is correct. I agree with the reading, for the reason BF-B1 gave: every value
for `BoundFrame`, receipts, the stimulus schema and the seven constants would otherwise be invented.

**The sources, checked against the code.**

- **"Each law's version": the source exists, but there is no SEM slot for it.** `SEM_SLOTS` has eight fields:
  `stimulus_schema_version`, `bound_frame_version`, `receipt_version`, `vocabulary`, `rows`, `lanes`, `id_maps` and
  `constants`. None of them is a law version. The law versions are already recorded, as the world part's `laws`
  (`HEADER`: `Field("laws", ListOf(Nested(_LAW), 64))`, name, version and cadence). `laws` is in `WORLD_KEYS`, so
  `replay()` **refuses** a changed law version with `CONTENT_MISMATCH` before `Replay.sem` is computed
  (`replay.py:56-59`). `boundaries.md` §6.3 still lists "each law's version" among the SEM slots, but O123 put the
  law tuple in the world part and O152 (2) took the SEM slots out of it. So §6.3's item is already met, by the world
  part. Within SEM, law versions appear only as the `producers` inside a row lane's key (§5).
- **"The lanes": half a source.** A row lane's key is `(name, derivation_version, producers)` (§5). `producers` has
  a source today: the closure over the registry's declared reads and writes, and the laws' versions. `name` and
  `derivation_version` are a row's (§2.1), and rows are `schema.py`'s, which §11.1 gives to `phase1/agents`. No
  shipped world has a row, and every lane is "empty in a world with no NPC" (item 1). So what 5a can fill in a
  shipped header is the **empty lane set**. The keying can be exercised only on item 10's toy row. That is a
  legitimate value with a real source, but it is not the "filled" the brief and Q3 imply.

So the fold is right to reserve. Its list of what has a source is wrong in one entry (law versions, which have no
slot) and overstated in another (lanes: empty in every real world). BFD-S1 covers the consequences.

## New findings in the fold's diff

### BFD-S1 SHOULD-FIX: the slot list has a slot that doesn't exist, three slots with no meaning, and a plant that can't reach `Replay.sem`

**Where:** `docs/plans/next_steps/sem_5a_half.md::Your one job`, `::Scope` items 4 and 5; `README.md::Questions for
the owner` 3 ("fills only those whose source exists (the lanes, each law's version)"); `agent_line.md::Scope` item 2
(the handed-on list).

**Defect.**
1. **"Each law's version" is named as a SEM slot to fill, but `SEM_SLOTS` has no such field.** It is the world
   part's `laws`, which is refused on mismatch, not reported (`WORLD_KEYS`; `replay.py:56-59`).
2. **Item 5's plant "a planted changed law version named" never reaches the code item 5 fixes.** A changed law
   version is refused as `CONTENT_MISMATCH` at `replay.py:57-59`, before line 63 computes `found["sem"]`. Item 5 is
   6c's D2: compare the log's slots with the replaying world's, not with `EMPTY_SEM`. The plant passes whether D2 is
   fixed or not, so it is a guard that cannot fail for what it claims to guard (CLAUDE.md, "Prove a guard by
   deleting what it guards"). The plant was changed from round 1's "a changed constant" because the constants are
   now null. That change is what broke it.
3. **The one job says "every SEM slot … has one stated meaning", but item 4 gives none for `rows`, `vocabulary` or
   `id_maps`.** None of them has a source in 5a: rows are `phase1/agents`' `schema.py`, and the SEM vocabulary and
   id maps are agent-side. Item 4 names neither a meaning nor a filling step for these three, and the exit test can't
   see the gap.
4. **Two handed-on fills have no carrier.** `stimulus_schema_version` goes to "the rows' step", which §11.1 makes
   `phase1/agents`, but `agent_line.md` item 2's handed-on list names only "the `BoundFrame` and receipt versions in
   the header". The `constants` slot names a step for four of its seven members (the tissue and irradiance laws).
   No step is named for `event_byte_budget`, `max_cognition_divisor` and `max_emitters`. No checklist item carries
   the slot's fill: "The SEM stimulus laws" gets only BD3's item.

**Failure scenario.** The 5a session follows item 4. It looks for a law-version slot and finds none, so it either
adds a SEM `laws` slot in item 2's bump, or stops to ask. Adding the slot duplicates the refused world entry as a
reported one: two copies of one contract, and the reported copy can never differ while the refused one passes. It
then writes item 5's plant. The plant goes green on the first run because the world part refuses the log. D2's
replaying-side comparison ships with no test that goes red when it is reverted, and the review's Executor lens is
left to find a guard that cannot fail. Separately, `rows`, `vocabulary` and `id_maps` stay null with no stated
meaning. When `phase1/agents` audits its triggers from `agent_line.md` item 2, it finds `BoundFrame` and receipt but
not the stimulus schema version, rows, vocabulary or id maps. The constants slot has no trigger anywhere, so it
stays null past the laws that could fill it. A replay then reports nothing for a constants change that does alter
what NPCs perceive: the event byte budget decides how events coalesce (§4.2).

**Fix (unverified as wording; the facts are verified by reading `intent_log.py:97-147` and `replay.py:53-63`):**
- In the one job, item 4 and README Q3, replace "each law's version" with: "law versions are the world part's
  `laws` (O123), refused on change; within SEM they enter only as lane producers". Say that a shipped world's
  `lanes` is the empty set, keyed for real only on item 10's toy row.
- Change item 5's plant to one that reaches `found["sem"]` with the world part equal. A toy row whose lane key
  differs between the log and the replaying world, under an unchanged law tuple, fits: for example a bumped
  `derivation_version` on the toy row. Add a deletion proof: restore `EMPTY_SEM` on line 63 and watch it go red.
- In item 4, give `rows`, `vocabulary` and `id_maps` a meaning and a filling step each. They are null, filled by
  `phase1/agents`, which owns `schema.py`'s rows, the binding vocabulary and the id maps (§11.1). Add these three and
  `stimulus_schema_version` to `agent_line.md` item 2's handed-on list. Add one state item to "The SEM stimulus
  laws", or to whichever step owns D10, that fills the `constants` slot, naming the source each of the seven members
  needs.

**Severity:** SHOULD-FIX, not BLOCKER. The session's first commit is a contract edit read by its own lenses before
code, and that edit would likely catch items 1 and 2. But README Q3 asks the owner to confirm a reading whose stated
evidence includes "each law's version". **The owner should know, when ruling Q3, that this half of the parenthesis
has no SEM slot.** The reading itself is still right (see above).

### BFD-N1 NIT: item 3 cites "item 11's unbound plants" after the renumbering

**Where:** `sem_5a_half.md::Scope` item 3. The fold dropped the old item 10, so the toy-row plants are now item 10.
The exit-test footer was updated ("Each plant in item 10"), but item 3 still says item 11, which doesn't exist.
**Failure scenario:** the session looks for an item 11, finds none, and either builds no unbound plant for the
reported side or guesses which plant is meant. **Fix (unverified):** "item 10's unbound plants".

## What holds in the fold

- No brief adds a field to Maxim's frozen types, touches `_compat.py`, or works around Maxim in this repo. Nothing
  in the delta needs routing to Phase 3. The BF5 probe wording respects B44 and B22.
- The 5a half's new "First: the contract" section makes a header-format change go through a design read before code.
  That is the right place for BFD-S1's items 1 and 2 to be caught if the brief isn't corrected.
- The bound lane, receipts and bindings no longer have a stand-in. This keeps what an NPC perceives from being
  defined twice before §3.2's binding contract exists.

## Counts

**Round-1 statuses:** 7 fixed (BF-B1, BF-S1, BF-S2, BF-S3, BF-N1, BF-N2, BF-N3), 0 deferred, 0 rejected, 0 open.
**New in the delta:** 0 BLOCKER, 1 SHOULD-FIX (BFD-S1), 1 NIT (BFD-N1).
