# The third planning session (`phase1/planning-3`, 2026-12-12)

**Trigger:** step 6c merged (#120, `cf6f01b`; O118 (1)). **Base:** `origin/main` at `91120b1`. This is documents
only: the roadmap's two Phase 1 tables reconciled against the tree, and one brief per step O118 and the owner's
kickoff (2026-12-09) leave to this session, under `docs/plans/next_steps/`. No ruling is made here, so no decision
id is minted; every choice is a numbered question below, with a recommendation.

## Corrections first

1. **The imagination budget is already a header member.** The 6b review's open item says 6c should ask whether it
   is one. O123 (1) ruled it in, and 6c built it: `Simulation.identity` carries
   `budget`, a digest of `imagination.DEFAULT_BUDGET`. What stays open is only its home (O23: game data through a
   gate), which [`imagination_budget.md`](../../../plans/next_steps/imagination_budget.md) moves.
2. **Ids.** `rules.md` ("Records") says a step takes only the ids its brief reserves and asks the owner for any other.
   This session was told that ids are no longer reserved: a step mints the next free id at writing time, checked
   against `main` and every open branch. That conflict is question 9. Until it is ruled, `rules.md` governs, and each
   brief says so: ask the owner for an id, and mint at writing time only once question 9 is ruled as recommended.
3. **"The agent line" and `phase1/agents` are one PR in the tree** (`checklists.md`'s "The agent line's PR"; the
   roadmap's Phase 1 bullet), treated as one here (question 8).
4. **The Phase 1 table had drifted:** 6a, 6b, 6c, 6.0a, the content-identity review and the 1.3.5 lock were still
   written as "built on its branch"; all have merged (table below). The known gap
   `place-accepts-an-object-that-loses-most-of-its-geometry-or` still closes "at step 5a"; 6b left the bounds refusal
   out on the owner's ruling (2026-12-06). It is assigned below.
5. **CI has six jobs, not five.** `rules.md` ("Gate, push, CI") says to read "all five jobs"; since O169 the Windows
   shader job is required too (#132's checks: four `prepush`, `golden`, `windows-shaders`). The briefs say "every CI
   job read as `rules.md` says (six jobs since O169)"; `rules.md`'s count is amended only with question 9's ruling.

## What was reconciled (read from `git log`, `gh pr view` and the tree at `91120b1`)

The table (each merged step, its PR and where its open items go) moved to
[`fold2.md`](fold2.md#what-was-reconciled) for this README's word budget.

Merged since the second planning session and read as inputs: #124 (O155, Phase 9), #125 (creator content), #126 (O161,
O163), #129 (O166–O168), #130 and #132 (O169). #131 (OD-C18, `bc66df0`) changes no Phase 1 step. Engine components and
NPC authoring are only recommendations (question 10). #135's debug UI feeds steps 7 and 8, pending its rulings
(question 11).

## The step order

The order and triggers are the roadmap's next-steps table ("The next steps after `v0.1.0`"), their one owner. The
reasoning: the sweep, the budget step,
chemistry v1 and (under question 3 (b)) the SEM 5a half wait only on this PR and the owner's answer each names. The
critical path to Phase 1's exit is 5b's design, 5b's code, 6.0b, 6.1, 6.1b and step 8, with the SEM 5a half on it
only under question 3 (a). Step 7 waits on 5b's code, 6.0b, the content store and the budget, and runs beside 6.1
and 6.1b. Every "beside" pair that touches one file follows 6a and 6b's precedent: whichever merges second merges
`main` and adapts, and names each digest or golden break in its commit.

## Questions for the owner

1. **Physics D2: `fire_solid.md` §4.2's quiescence claim** (fire_data README; physics round 1 P-B1, P-S1, P-S2,
   P-N1). §4.2 defines T_cut where A·e^(−E/RT) = 10⁻⁹ s⁻¹ and claims "a cooled profile is exactly quiescent". For
   NIST-StMU-FSRI's `PMMA1` (A = 5.81e5 s⁻¹, E = 71.3 kJ/mol) that T_cut is 252 K, so at a 20 °C ambient the rate is
   1.15e-7 s⁻¹ and the claim is false for the data as fitted. Two facts frame every option. **A cutoff at or below the
   ambient never fires:** a cooling surface approaches T∞ and never falls below it in finite time (§3.1's loss
   vanishes as T_s → T∞), so a T_cut gives quiescence only if it sits above the warmest ambient a scene may have, by
   a margin δ that cooling crosses. **The truncation error has one closed form:** for every admitted n ≥ 0, a
   component cut off at T_cut loses at most k(T_cut)·t of its own initial mass over a window t (`PMMA1` is 3.5% of its
   object's mass; the ledger error is |ΔH|·ρ₀·k·t), and k·t grows without limit, so the bound means something only
   over a named t.
   - (a) Drop the claim: cooled fuel keeps reacting, no object can sleep, every quiet tick steps every node.
   - (b) Raise the floor to one rate r_f for every reaction: the bound is r_f·t, the same closed form. By the first
     fact, each T_cut so derived (E/(R·ln(A/r_f))) must still clear T∞,max + δ or the set is refused, so (b) needs
     (c)'s declared cap too; only the constant moves, not the loader check's shape.
   - (c) Set each reaction's T_cut ≥ T∞,max + δ, where T∞,max is a declared cap on the scene's `ambient_c` (default
     20 °C; admitted today up to `MAX_AMBIENT_C`) and the scene loader refuses a warmer ambient; the bound is
     k(T_cut)·t. With one tolerance ε for every reaction, (c) is (b) with r_f = ε/t: it differs only if ε is weighted
     per reaction (by mass fraction and |ΔH|), and that weight and the source error ε derives from are part of the
     ruling.
   - **`PMMA1`'s numbers** (fraction of its own mass): with δ = 5 K, T∞,max = 20, 25, 30, 35 °C puts T_cut at 25, 30,
     35, 40 °C, a bound of 1.6%, 2.6%, 4.1% and 6.4% per day. Over §4.6's longest graded window (1,500 s) at T_cut
     25 °C, 2.8e-4. This question first quoted 4e-4 per hour at T_cut = 20 °C, the ambient itself, where the cutoff
     never fires: that figure was wrong to offer.
   - **The window t:** §4.6's graded windows (≤ 1,500 s) for the verification bar; for the game, the sleep cap 6.2
     sets, which nothing has set: without it the bound passes 100% after about 62 days at T_cut 25 °C (1/k).
   - **The caveat:** the kinetics are fitted to elevated-temperature gasification and TGA data (`pmma_25R1.fds`); a
     room-temperature rate is that fit extrapolated far below its range (a shelf half-life of about 43 days at 25 °C).
     Whether real PMMA loses mass there is a validation question that needs a cited stability figure. If it doesn't,
     truncation moves the model toward reality, and k·t bounds only the gap between two models.
   - **(c)'s added cost:** a declared T∞,max and δ, and a scene-format refusal, landed by the second of chemistry v1
     and 6.0b to merge (the next-steps table orders neither before the other; each brief says so). And §4.2's 10⁻⁹ s⁻¹
     definition and the v0 loader's "no hotter than its definition" check (`RATE_FLOOR_PER_S`) are replaced by the
     bound k(T_cut)·t ≤ ε, weighted per reaction, with the existing refusal test rewritten: a `CHEMISTRY` format rule
     change, carried by the v1 bump. Left in place, the two checks are disjoint for `PMMA1` (T_cut ≤ 252.25 K and,
     at a 20 °C cap, ≥ 298.15 K), so every `PMMA1` set would be refused.

   **Recommendation: (c),** with T∞,max and δ declared with their provenance, ε weighted per reaction, and t named as
   above. It keeps the quiescence 6.2's sleeping objects and the quiet-tick budget lean on, and at the verification
   windows its bound is a factor of about 89 under §4.6's 2.5% mass-lost tolerance: k(298.15 K) =
   5.81e5·e^(−71,300/(8.3145 × 298.15)) = 1.87e-7 s⁻¹; × 86,400 s = 1.6% a day; × 1,500 s = 2.8e-4. The sleep cap (6.2)
   and the validation line (chemistry v1 cites a figure or records a Known gap) stay open under any answer. Chemistry v1
   builds the ruling.
2. **The 5b design's questions move five briefs** (`phase1/bodies-design`, `docs/design/reviews/bodies/README.md`,
   questions 1–4, a draft that may change before it lands). No recommendation
   here: the 5b design's author has given one, and the briefs are written for either answer.
   - **Its Q1 (scope: which owner sections 5b edits).** If widened, the 5b design edits `boundaries.md` §6.3–§6.4,
     `sim_core.md` §2, §9, §14, `client_rendering.md` §4.1, `tile_and_client.md` §1.3, §6.2 and `sem_stimuli.md`
     §4.1, §11.1, and 6.0b, K1, the content store, step 7 and step 8 read those sections as 5b left them. If not,
     `bodies.md` states them until 5b's code moves them; all five start after 5b's code, so both answers meet before
     they start, and only the version each bump takes differs. It also meets the SEM 5a half (question 3).
   - **Its Q4 (the bodies tables' carrier).** If a per-tick binary `bodies` message in 5b's protocol bump (with
     `i16`, `i32` and its Godot decoder): step 7 builds `tick` on that version and bumps it again; step 8 draws bodies
     from 5b's decoder. If 5b waits for step 7's `tick`: step 7 carries the bodies and pilots tables in `tick` and
     TP11's `i32`, TP11's typed tables are dropped, and step 8 decodes bodies from `tick`. Either way a protocol bump
     takes the next version after whatever merged (5b's, step 7's, or K1's if K1 puts `pose_um` on the wire).
   - **Its Q3 (self-state refusals as receipts)** changes the receipt vocabulary; it no longer moves the SEM 5a half,
     which leaves `receipt_version` null for `phase1/agents`.
   - **`bodies.md` §14 Q5 (no working `douse` from 6.1b to 6.2):** 6.1b records the Known gap; step 8's audit asks
     whether the exit needs a working `douse`, and if so 6.2's water sink is pulled forward, a ruling for you.
3. **When the SEM 5a half runs.** As listed, it reserves `join`, `leave`, the `body_points` container and the agent
   lifecycle records, whose payload keys on the `body_key` 5b's `join` defines, while the 5b design is still setting
   `join`'s fields and the body store. (a) Run it after the 5b design merges. (b) Run it now, cut: the lanes, per-lane
   typing, `Replay.sem`, the slot policy, the `forbidden` lists and BD3; `join`, `leave`, `body_points` and the
   lifecycle records move to 5b's code, which implements them anyway. Under either, three things hold that the first
   draft didn't say (Bio-faithful round 1): the half **reserves** the header slots, as `sem_stimuli.md` §11.1 says, and
   fills only those whose source exists: the `lanes` slot, the empty set in every shipped world (law versions are no SEM
   slot: they are the world part's `laws`, refused on change, O123; the Bio-faithful delta, BFD-S1); `BoundFrame`,
   receipt and the constants stay null with their filling step named (`phase1/agents`, the stimulus laws), which reads
   O123 (1)'s "null until the SEM 5a half fills them" as §11.1's "reserves": **please confirm or overrule that
   reading.** And §5's refuse-on-bound branch waits for the first step that logs bindings (`phase1/agents`), so the half
   builds only the reported side. **Under (b) with the 5b design's Q1 widened,** both would edit `boundaries.md` §6.3
   and `sem_stimuli.md` §11.1 at once: say which adapts. If the half adapts, its contract-first commit (which needs
   §6.3) waits for the design to merge, and the half is on the critical path again. **Recommendation: (b),** with the
   design leaving §6.3's SEM-slot and lane text and §11.1 to the half, because only that keeps the half off the critical
   path, and it leaves each body-shaped contract with the step that defines it. It changes O113's "the half reserves
   what 5b implements", so it is your ruling to make.
4. **Who briefs 5b's code.** Its design is in round 1 (the draft cited in question 2 lists its findings and four
   questions), so a brief now would restate an unsettled contract. **Recommendation:** the 5b design session writes
   the code brief in its last fold, after your rulings, under its delta round, in `rules.md`'s form; otherwise a short
   planning follow-up when it merges.
5. **The imagination budget's file.** (a) An `imagine:` section in `data/world/actions.yaml`, which becomes v1; the
   header's `budget` member keeps its form, the actions digest moves and the replay golden is re-recorded. (b) A new
   `data/world/imagination.yaml`: a new header document, so an `intent_log` bump. (c) A section in `limits.yaml`.
   **Recommendation: (a):** O23 points at `ActionLimits`, and `actions.yaml` already says what one action may ask of
   the world. Its cost: 5b's `actions.yaml` v1 becomes v2, whichever merges second.
6. **6.0b and the content store side by side.** Both follow 5b's code (6.0b the budget step too), both touch
   `imagination.py` and the tick digest's members. **Recommendation:** beside each other, since 6.0b is on the critical
   path and the store gates step 7; one digest scheme bump, the store's (6.0b's fuel members add no bytes when empty,
   `fire_solid.md` §5.4), and W2, T9 and the rod axis go to whichever merges second, the first tree holding both
   `SpecId` and spec v1. The other way is the store first, then 6.0b.
7. **S1's brief.** Its slot is beside 6.1, triggered by 6.0b (O156 (6)). **Recommendation:** brief it when 6.0b merges,
   since its inputs (spec v1, the fuel store) land there; not in this PR.
8. **The agent line's size.** Its checklist section is about 200 lines, larger than step 5a's PR 4b, which was cut in
   three. **Recommendation:** its brief is an audit that measures and cuts it, as `planning_step6/audit.md` did, and the
   cut steps get briefs from the audit, with your approval.
9. **Ids.** `rules.md` reserves ids per brief; this session was told to mint the next free ones at writing time, and
   O127–O136, lesson numbers 56–59 and B60–B63 stay reserved and unused. **Recommendation:** amend `rules.md`'s
   "Records" in this PR so each step mints at writing time, after `git fetch origin` and a check of every open branch
   with `git ls-tree`, and `scripts/records.py renumber` handles a late collision; release the unused reservations;
   and count six CI jobs (correction 5).
10. **Engine components and NPC authoring** (roadmap sections of those names; "nothing scheduled until then").
    **Recommendation, for you to place:** EC4 (B5's budgets before any tool runs the world live) into step 7's host
    loop (turn time) and step 8 (snapshot size per profile); EC2's world half after step 8, seeded by the exit script;
    EC1, the editor, after S1 and a thin-feature check (Phase 2); EC3, audio, Phase 2; EC5, Phase 8's tile design; the
    NPC-authoring slice (inspector plus twins) after Phase 4's first NPCs and its lived-path verdict (OD-B17).
11. **#135's debug UI.** **Recommendation, pending #135's rulings:** host-side items in step 7 (single step while
    paused, the notes sidecar, debug granted by a host flag, one launch command); client-side items in step 8 (F-row
    keys, jump to a note, the bundle key, replay to frames for the fixture viewer).
12. **The sweep's reach.** The kickoff names checklist sections "Step 1", "3b" and "4". "Step 5a" also holds items
    whose PRs merged without marking them (§3, §4, §5, §7, §8, §10, §11, §13). **Recommendation:** the sweep closes or
    re-homes those too, leaving only the SEM half's.
13. **The 6.2 markers' spelling** (ED-S3). TP2 and `torch_pilot.md` §10 write `TEMPORARY(phase2/6.2)`, which
    `lint_markers.py::TEMP_TARGET` refuses (no `.` in a step). 6.1b's brief now spells it `TEMPORARY(phase2/6-2)`
    (checked against the regex) and corrects §10. **Please confirm** it as TP2's, or name another the lint accepts.
14. **The budget step and stage 1b's scoring module** (WD-S1). Removing `imagination.validate`'s default breaks
    `spikes/specgen/protocol.py::place_verdict` (three arguments), stage 1b's scoring module, though not a file
    `protocol.FROZEN` pins. **Recommendation:** the budget step passes the data budget there (verdicts stay identical;
    the corpus test holds it), telling stage 1b's session first. Otherwise `validate` keeps its default for now.

## Review of this PR

**Lenses:** Executor, Architecture and Wire integrity (as the second planning session), plus Physics and resolution
for question 1 and the chemistry, 6.0b, 6.1 and 6.1b briefs, and Bio-faithful integration (the kickoff requires it;
the SEM 5a half and agent-line briefs), as parallel independent readers (`docs/code_review.md`).

**The stop rule, written before round 1:** one round plus one delta, then stop (B33). A BLOCKER or SHOULD-FIX is
folded; if a fold changes text, one delta round reads only that fold's diff, and no round follows it. A BLOCKER the
delta round finds goes to the owner, not to another round. A NIT is the author's call, recorded here with its
reviewer's trigger. Reviewers, not the author, set each finding's status (O25), and their reports are kept verbatim
in this folder.

## Round 1

**Read:** tree `65502c6811b37c3f0844f3c8daa49abcef87c280` on `origin/main` `91120b1`, 2026-12-12, by five parallel
independent readers ([Executor](round1_executor.md), [Architecture](round1_architecture.md), [Wire
integrity](round1_wire_integrity.md), [Physics](round1_physics.md), [Bio-faithful](round1_bio_faithful.md)); fold 1
is in [`fold1.md`](fold1.md).

## Delta round

**Read:** fold 1's tree `b62f33bf4f92f9fe9d45a7c8ede8e9168d477ba9` (staged), 2026-12-12, by the same five lenses, each
on fold 1's diff ([Executor](delta_executor.md), [Architecture](delta_architecture.md),
[Wire](delta_wire_integrity.md), [Physics](delta_physics.md), [Bio-faithful](delta_bio_faithful.md)). The round-1
statuses are the reviewers' (O25).

| Lens | Round 1 found (B/S/N) | Round-1 statuses at the delta | Delta found (B/S/N) |
|---|---|---|---|
| Executor | 1 / 11 / 8 | 20 fixed | 0 / 3 / 3 |
| Architecture | 1 / 11 / 8 | 17 fixed; 1 open (A-S7, from the reviewer's own round-1 fix); 2 deferred (A-N1, A-N6) | 0 / 3 / 2 |
| Wire integrity | 0 / 9 / 3 | 11 fixed; W-S9 fixed in `src/`, its `spikes/specgen1c/` half deferred (stage 1c's) | 0 / 1 / 4 |
| Physics and resolution | 2 / 5 / 3 | 10 fixed | 0 / 2 / 3 |
| Bio-faithful integration | 1 / 3 / 3 | 7 fixed | 0 / 1 / 1 |
| **Total** | **5 / 39 / 25** | 65 fixed, 1 split, 1 open, 2 deferred | **0 / 10 / 13** |

**Fold 2,** the author's final fold of the ten delta SHOULD-FIXes, A-S7 and the delta NITs, is listed in
[`fold2.md`](fold2.md); every status there is the author's. **Under the stop rule no round followed fold 2, so the
final fold is unreviewed:** only the author checked it against the tree. It corrected questions 1, 2, 3 and 6
and added 13 and 14.
