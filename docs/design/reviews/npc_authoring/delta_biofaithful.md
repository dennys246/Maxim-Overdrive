# NPC authoring note, delta round 1: Bio-faithful integration

Reviewer: Bio-faithful integration lens. Diff: `git diff 1ff1b95 170484a` (the note, O168, lesson 67, OD-B14 to
OD-B17, the roadmap's "NPC authoring" section, the foundations plan's id list, regenerated indexes). Maxim was read
through git refs at `c56fb0e03` only (`git show`, `git grep`); nothing was run, checked out or fetched.

**Correction first.** Round 1's B1 said "a workbench seed-memory write is a harness write too, so it is `apparatus`
under G16". G16 names harness writes *to a drive*; it says nothing about memory writes. The fold carried my
overreach into O168 and lesson 67 (D2 below). That error is mine, not the author's.

**Counts:** round 1: 11 fixed, 1 deferred, 1 open, 0 rejected. New: 1 BLOCKER, 3 SHOULD-FIX, 4 NIT.

## Round 1 statuses (set by this reviewer from the tree, O25)

| Finding | Status | Evidence in the tree |
|---|---|---|
| B1 lived/written line misdrawn | **fixed** | §2 "Lived means through the senses … G16's line, not 'scene versus memory'"; §1 states G6 and G16 correctly; NA3 makes Maxim's runners prior art, with their feeds `apparatus`. The seed-memory half overreaches (D2) |
| B2 gate tests the written path | **fixed** | §1 says Exp 64 tests the written path; NA1, §5 Q2 and O168 gate on a lived-path verdict (OD-B17). New defects in that gate: D3, D4 |
| S1 Exp 64 persona | **fixed** | §1 and O168's correction say `street_fixer`'s persona is dispositional; O168 allows an experiment to hold one constant as a control. The ceiling risk to Exp 64 is now a ruled choice, not a false claim |
| S2 disposition sensors | **fixed** | §2 "No disposition sensors with authored writers". Residue: D8 |
| S3 missed Maxim plans | **fixed** | §1 cites the persona clean-up (with its "do not touch", pushed back as OD-B14), `bio_emergent_persona_foundations.md`, `bio_system_plugin_plan.md` Phase 4 (OD-B15) and `create.py::nac` |
| S4 which Maxim path | **open** | §1 now separates the lightweight turn from the full loop, and §2 names both prompts. But no text says which path the shipped NPC runs on, which path each NA1 step uses, or that NA5's twins are compared on the shipped path. The failure scenario (lived on the full loop, compared on the pool turn, which reads no learned state) still stands |
| S5 percept source | **fixed** | NA3 "Scenes run in Overdrive's world, through the membrane", citing Roy-2c |
| S6 backstory promise | **fixed** | §2 makes it "a bar the design measures with a probe set", "not a promise" |
| S7 twin method | **fixed** | NA5: unit is the seed, interval or detectable effect D, N counted in the budget, conduct is the verdict and `substrate_diff` only explains |
| S8 "accelerated" | **deferred** | Wall-clock compression is fixed (NA3: lives run at the experience clock's rate until tier A, citing OD-A1, OD-B11). Consolidation is not mentioned: a life lived in one session never consolidates. Reason to defer: the runner is the design's ("the design sets the runner and its budget"). Trigger: the `npc_authoring.md` design round, which must say whether a lived life includes its sleeps, tied to OD-B11 |
| N1 crucible precision | **fixed** | §1 drops "over 8 runs" and the salience KS; "Roy-1a's null is bounded since its re-assessment (#1301)" matches `docs/experiments/16_roy_1a.md` line 3 at `c56fb0e03` |
| N2 `capture` scope | **fixed** | "writes the episode store and its links, with no pain and no NAc" |
| N3 unsourced range claim | **fixed** | "Searched … ('range', 'verified', 'individual difference'): nothing found" |
| N4 both prompt paths | **fixed** | §2 "Maxim's two prompt paths need some text today (the lightweight turn, and OD-B2's hook)" |

## New findings

### D1 (BLOCKER). "A background fact … can't shape a disposition" is false in Maxim, and the fold's Q1 rests on it

Anchor: `docs/plans/npc_authoring_note.md::NA3` ("Labels come from the path"), `::§5 Q1` ("context only"),
`O168::Q1, amended`.

The fold keeps seed-memory facts as permitted "context" because they are labelled `apparatus`, and NA3 says such a
fact "can't shape a disposition". Neither half holds:
- A label gates credit and forward-model training (G6, G16). It does not gate recall. Once OD-B1 lands, a seed
  episode is recalled into the reply prompt like any other, and the LLM acts on it. Exp 64's own hypothesis (cited in
  §1) is that a *written* cradle episode, recalled, changes conduct. The note can't hold both that Exp 64 is worth
  running and that written facts can't shape dispositions.
- Even the credit half doesn't act today: G16's amendment under G24 says "until then every writer, `apparatus`
  included, credits as today and is only recorded"; the flag is off. NA3's "recorded and never credited" is present
  tense and false at `c56fb0e03` (§1 does mention the off flag, NA3 doesn't).

Failure scenario: a creator writes the background fact "the guild burned your family's shop". It is stamped
`apparatus` and allowed as context. OD-B1 recalls it whenever the guild comes up, and the NPC refuses guild deals: a
typed disposition delivered through memory instead of the persona, which O166 forbids and O168 Q1 now permits by
label. The rule's guard is a label that no reader of recall consults. Direction (unverified): either seed facts are
excluded from what a shipped NPC recalls into a prompt, or they are restricted to non-dispositional content with a
check the design names; either way the claim "can't shape" goes.

### D2 (SHOULD-FIX). O168 and lesson 67 attribute to `grounding.md` a label for seed-memory writes that it doesn't give

Anchor: `O168` body ("Maxim's `grounding.md` labels a harness write, a seed-memory write or `cradle_mother`'s feeds
included, `apparatus`"), `docs/lessons/67-…md` ("labels both `apparatus`"), `npc_authoring_note.md::§4` (OD-B3
"its writes are `apparatus`").

G16 at `c56fb0e03` (line 86): "any harness write to a drive", with examples that are all body or world writes.
Episode-store writes have no provenance kind in G6, G16 or G24 (G24's per-sensor last-writer stamp is about sensors).
Whether a hippocampus write carries provenance at all is exactly OD-B16's question, which the roadmap row correctly
asks. O168 and the lesson state the answer as Maxim's. Failure scenario: a later session cites lesson 67 as evidence
of Maxim's rule, files no question, and the GL3.B1 PR (which owns the vocabulary) never hears that an embedder needs
memory writes labelled. Lessons are this project's evidence base for pushbacks, so a mis-attributed one propagates.
This traces to my round-1 wording (see the correction above). Fix: say G16 covers drive writes and that memory writes
are the open OD-B16 question (unverified wording).

### D3 (SHOULD-FIX). OD-B17 duplicates the crucible's designed-unrun Roy-1 Adversarial and doesn't cite it

Anchor: `docs/roadmap.md::OD-B17`, `npc_authoring_note.md::§4` (OD-B17); CLAUDE.md "Search Maxim before proposing
to it".

`docs/plans/deferred/persona_convergence_crucible.md` at `c56fb0e03`, line 119: "an agent who repeatedly experiences
betrayal and exploitation in multi-agent encounters will develop substrate-grounded suspicion that expresses
behaviorally on novel agents at test time, distinguishably from a prompt-injected adversarial agent." Line 3: "Roy-1
Adversarial remains designed-unrun"; line 5 makes re-checking it the revival step. That is the lived-path verdict,
with a lived-versus-typed baseline, already designed in Maxim. `grep -i adversarial` finds no citation in the note,
O168 or the roadmap. The rule says an ask duplicating a Maxim plan becomes a question to that plan. Failure scenario:
OD-B17 is filed as a new arm for Exp 64; Maxim's process finds Roy-1 Adversarial, and the proposal either stalls as a
duplicate or runs a second, differently designed lived arm whose result can't be compared with the crucible's. Fix:
OD-B17 becomes a question to the crucible's Roy-1 Adversarial (whether an embedder's membrane may host it), with Exp 64
a fallback (unverified).

### D4 (SHOULD-FIX). The gate and O168's revisit clause can fire on the crucible's known defect

Anchor: `O168` ("revisit the rule if the lived-path verdict is null"), `npc_authoring_note.md::§5` (revisit row),
`::§4` OD-B17.

The crucible root-causes lived-substrate inertness to the LinguisticEncoder/SensorEncoder split, with revival
proposed at GL4 S1 (line 5). A lived-path run before that fix is predicted null on the LLM path by Maxim's own
evidence. Nothing in OD-B17, O168 or the note says which Maxim state the verdict must run on, or how a null before
GL4 S1 is read. Failure scenario: OD-B17 runs on today's pymaxim, returns null, and the revisit clause reopens "lived,
not typed" on evidence of an encoder defect, not of the lived path. Fix: the verdict records its pymaxim version and
encoder state, and a null before the crucible's revival condition is read as the crucible's, not the rule's
(unverified wording).

### D5 (NIT). O168 rules a `reported` label Maxim hasn't defined

Anchor: `O168::Q1`, `npc_authoring_note.md::NA2`, `::NA3`. G6 leaves `reported` open at GL3.B1, with no semantics
(credit, discount, training). NA3 says GL3.B1 owns the vocabulary, but O168 rules speech "`reported`" as settled.
Scenario: GL3.B1 defines `reported` differently (or not at all), and an owner ruling names a kind that doesn't exist.
O168 should read "proposed, pending OD-B16".

### D6 (NIT). §4 says "count toward GL4 S1's revival"

Anchor: `npc_authoring_note.md::§4` OD-B17. GL4 S1 is a build stage (pair assembly in `latent_forward_model.md`);
what revives is the crucible, on GL4 S1's shipping. The roadmap row has it right ("the persona crucible's revival
(GL4 S1)"). The note's wording also sits beside the standing rule "Game runs stay off Maxim's results ledger"
(`docs/roadmap.md`, line 566) without saying how the two square.

### D7 (NIT). NA3's "a harness or seed-memory write (OD-B3) is `apparatus`" restates D2's attribution inside the note

Anchor: `npc_authoring_note.md::NA3`, `::§4` ("its writes are `apparatus`"). Same fix as D2. Kept separate so the
fold touches both files.

### D8 (NIT). §2's sensor rule names authored deltas only

Anchor: `npc_authoring_note.md::§2` ("No disposition sensors with authored writers"). Narrator tools
(`SetEntitySensorTool`, G6 `narrated`) also write entity sensors, and a `trust`-like sensor's `failure_modes` inflict
pain at a hand-set threshold whoever moves it. Scenario: a narrator LLM sets `trust` 0.1 during a scene, the typed
threshold fires betrayal pain, and the NPC "learns" from a typed rule. Say "no disposition sensors", or name the one
non-authored writer and drop typed thresholds.

## Lens questions

- **Is the account of Maxim true?** Mostly, and much better than round 1: G6, G16, G24, Roy-1a's #1301 bound, the
  crucible revival wording, the persona clean-up and the plugin plan all check against `c56fb0e03`. The exceptions
  are the seed-memory label (D2, D7) and NA3's present-tense "never credited" (D1).
- **Lived/apparatus/reported line:** the senses-versus-write line now matches G16. Its weak point is recall: a label
  that recall ignores doesn't keep written context out of conduct (D1).
- **OD-B14 to OD-B17 searched and non-duplicating:** OD-B14, OD-B15 and OD-B16 are aimed at the right Maxim plans and
  framed as pushback or questions. OD-B17 missed Roy-1 Adversarial (D3) and doesn't sequence against GL4 S1 (D4).
