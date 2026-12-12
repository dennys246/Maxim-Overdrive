# NPC authoring note, round 1: Bio-faithful integration

Reviewer: Bio-faithful integration lens. Diff: `git diff origin/main...HEAD` on `phase1/npc-authoring-note`
(`docs/plans/npc_authoring_note.md`, O166, O167, the roadmap section, regenerated indexes). Maxim was read through
git refs at `origin/main` = `c56fb0e03` only (`git show`, `git grep`, `git ls-tree`); nothing was run, checked out
or fetched.

**Counts:** 2 BLOCKER, 7 SHOULD-FIX, 4 NIT.

## What I checked, and what held

| Note claim | Maxim source at `c56fb0e03` | Verdict |
|---|---|---|
| Crucible: "substrate carryover writes correctly but is behaviorally inert", root-caused to an encoder split, revives on GL4 S1 | `docs/plans/deferred/persona_convergence_crucible.md` lines 3, 5 | True (see N1 on "8 runs" and Roy-1a) |
| Agent-pool reply prompt is "Your personality: …" plus the percept, no recall | `runtime/agent_pool.py:407-417` | True; but see S4: this is the lightweight NPC turn, not "the agent path" |
| `street_fixer` sets `persona_prompt` and `initial` trust 0.4, greed 0.7 | `_data/components/npcs/street_fixer.yaml` | True |
| `Hippocampus.capture` takes backdated `experience_us`, writes the episode store, no pain/NAc/EC | `memory/hippocampus.py:640-728, 946-991` | True in substance (see N2) |
| NAc gains built from global settings in `bio_stack` | `runtime/bio_stack.py:395-445` | True for `build_bio_stack`; overstated as "no per-agent knob" (S3) |
| Drive set points and pain scales in body YAML | `bodies/infant_humanoid.yaml` (`set_point`, `pain_scale`, `deprivation_pain`) | True |
| `substrate_diff` compares NAc, EC, hippocampus, ATL | `analysis/substrate_diff.py` header | True |
| `grounding.md` G6/G16 separate `experienced` / `narrated` (discounted) / `imagined`; staged at GL3.B1 | `docs/plans/grounding.md` lines 24, 67, 86 | **Misread** (B1) |
| Exp 64 holds a role-and-voice persona constant across arms | `docs/maxim_upstream/exp64_cradle_conduct_prereg_DRAFT.md` (this repo) | **False** (S1) |
| Exp 64 is the experiment the lived-life tool rests on | same draft, "Mechanism" and arm A | **It tests the written path** (B2) |

## BLOCKER

### B1. The note maps "written background facts" to `narrated` and "scripted scenes like `cradle_mother`" to `experienced`; Maxim's provenance plan says the opposite of both

Anchor: `docs/plans/npc_authoring_note.md::NA3` ("Two ways to give an NPC a past", "Proposal"), `::§4` (second
ask), `docs/design/decisions/npcs_and_sem/O167-npc-authoring-rulings-q1-q6.md` (Q1).

What Maxim says (`grounding.md`, `c56fb0e03`):
- **G6:** `narrated` is "Consequences written by the narrator's tools (`SetEntitySensorTool`, `DamageComponentTool`,
  `OrchestratorActorTool` …)". It is a label on world consequences a narrator LLM wrote, and it is **credited at a
  declared discount** and used for forward-model training. It is not a label for hearsay facts in memory.
- **G6, last clause:** "whether to add `declared` and `reported` stays open at the start of GL3.B1". A fact the NPC
  was *told* is exactly the open `reported` case.
- **G16:** `apparatus` covers "any harness write to a drive", and names "Exp 56's teacher writes, Exp 52's mother
  feeds": "recorded, never a forward-model training target, never credit".

What the note says: written facts (the OD-B3 seed-memory write) are `narrated`, and scenes "the way `cradle_mother.py`
and `curriculum_runner.py` already do" drive the loop and are `experienced`. But `cradle_mother.py` feeds by
`_apply_sensor_deltas(root, {"hunger": -amount}, delta_kind="target_effect")` and calls `credit_operant_reward`
directly (its module docstring and lines 229-245). Those are the mother feeds G16 names as `apparatus`. A workbench
seed-memory write is a harness write too, so it is `apparatus` under G16, not `narrated`.

Failure scenario: the design follows O167 Q1. A creator's typed fact ("the guild runs the harbour") is written and
labelled `narrated`. When GL3.B1's credit flag flips, it earns discounted credit and forward-model training weight,
so typed text shapes learning: the disguised write O166 exists to forbid. In the other direction, a scripted
betrayal scene that inflicts pain by a harness write to the NPC's drive is shown to the creator as `experienced`;
after GL3.B1 it earns no credit at all, and the twin that "proved" the episode mattered stops reproducing. The
workbench then reports as lived what Maxim will exclude.

The bio-faithful core is right (a life must be lived, not written), but the line between lived and written is not
"scene versus memory". It is whether the consequence arose from the world through the NPC's own senses, or from
a harness or narrator write. A scripted *actor* in the world whose acts reach the NPC through the membrane can be
`experienced`. A scripted *effect* on the NPC cannot. Q1's ruling needs restating in Maxim's vocabulary, and §4's
provenance ask becomes a question to GL3.B1's open `reported`/`declared` kinds and to G16, not a request for labels
Maxim already has. (Proposed direction, unverified against any code path in Overdrive, since none exists yet.)

### B2. The gate in Q2 is Exp 64, which tests the written-memory path, not the lived path the note's rule depends on

Anchor: `docs/plans/npc_authoring_note.md::§1` (Exp 64 "is the experiment this tool rests on"), `::NA1` ("after
Exp 64's first verdict"), `::§5 Q2`; O167 Q2; O166's revisit clause.

Exp 64's draft states its mechanism as "cradle episodes written through the seed-memory path → Hippocampus →
recall into the NPC prompt", and arm A is "life with the betrayal (text + pain 0.8)". That is OD-B3, the path O167
Q1 demotes to background facts. Its pain value is set by the harness (`apparatus` under G16, see B1). Exp 64 never
runs a scene through the loop.

Failure scenario: Exp 64a passes G2 (written recall changes conduct). The workbench design opens on that verdict,
with its formative episodes lived as scenes, a mechanism Exp 64 never exercised. The crucible's evidence is that
lived substrate is behaviorally inert on the LLM path. Or Exp 64 returns a null, and O166's proposed
revisit-on-null clause throws out the lived rule on evidence about the written path. Either way the gate decides
the wrong question. The note must say which mechanism the gate tests. Then either Exp 64 gains a lived arm (a
change to the draft, through Maxim's process), or the workbench names a separate gate for lived scenes.

## SHOULD-FIX

### S1. "Exp 64's arms use such a string" is false of the draft as committed

Anchor: `::§2` ("The persona string"), `::§5 Q3`, O167 Q3.

The draft says only that all arms "share the persona", with a body that is "`npcs/street_fixer`-derived". The
`street_fixer` persona is dispositional ("Everyone owes you something … Loyalty is bad for business"). Its sensors
set `trust` 0.4 and `greed` 0.7, and a `betrayal` failure mode fires below `trust` 0.15. Nothing in the draft
restricts the string to a role and a voice. Failure scenario: Exp 64 runs on the derived persona. The prompt prior
of distrust raises arm C's baseline, so A − B is compressed toward a ceiling, and a null is read as "lived history
doesn't matter" when the persona masked it. O167 records as fact something that isn't. The fix is an edit to the
Exp 64 draft, made in the same branch or listed as owed, and Q3's wording should say "will use".

### S2. "`trust` starts neutral and moves only through what the NPC lives" keeps a typed disposition under another name

Anchor: `::§2` ("No hand-set dispositions"), O166 reason 3.

In Maxim, `trust` on an NPC component is an **entity sensor**. Affordance `target_effect` deltas authored in YAML
move it, and so do narrator tools (`SetEntitySensorTool`, which G6 labels `narrated`). Its `failure_modes`
inflict pain at a hand-set threshold. Nothing in NAc or the hippocampus writes it. Maxim's learned dispositions
live elsewhere: NAc `_percept_valences[(agent_id, entity_class, failure_mode)]` (Wire 2), cluster fear, causal
links and episodes (`deferred/bio_emergent_persona_foundations.md`). Failure scenario: the workbench keeps `trust`
at a neutral start, but `negotiate` or `betray` affordances carry authored `trust` deltas, so an authored rule
moves "trust" by a fixed amount per event. That is a typed disposition the NPC never learned, and it still
inflicts pain at a typed threshold. Under O166 the note should say that disposition sensors are removed from a
shipped NPC's body (or kept only as world-visible state with a named, non-authored writer), and that what the NPC
learned lives in the substrate.

### S3. The Maxim search behind §1 and §4 missed four on-topic items

Anchor: `::§1` ("In Maxim"), `::NA4`, `::§4`; CLAUDE.md "Search Maxim before proposing to it" and "Push back on
Maxim".

- `docs/plans/archive/persona_cleanup_and_mode_transition.md` (COMPLETE): Maxim deleted prompt-injection personas
  because they contradict "identity emerges from learned experience". O166 matches that principle, and the note
  should cite it as support. But the same plan rules NPC `persona_prompt` fields "separate concept … do not touch".
  O166 argues against that decision, and the rule requires naming it and filing the pushback under Phase 3. The
  note says only "No plan deprecates either string".
- `docs/plans/deferred/bio_emergent_persona_foundations.md`: Wires 1, 2, 3 and A shipped (0.9.1). They annotate
  learned state into the **full loop's** prompt. Its deferral note says the persona blocker is encoder alignment,
  not missing wires. This is the plan the workbench fronts, and the note doesn't cite it.
- `docs/plans/deferred/bio_system_plugin_plan.md` Phase 4, "Per-agent config for bio-system enablement": the
  nearest existing plan to NA4's per-agent ask, so the ask should be a question to it.
- `create.py::nac(**config_kw)` already builds a standalone NAc from any `NACConfig` fields (`base_learning_rate`,
  `percept_valence_alpha`, `cluster_fear_alpha`, …). The gap is that `build_bio_stack` and the pool don't thread a
  per-agent config through, not that no per-agent path exists. "Temperament has no per-agent knob" overstates it.

Failure scenario: the NA4 ask is filed as new and duplicates the plugin plan's Phase 4. The O166 pushback is never
filed, and Maxim keeps NPC personas as a do-not-touch concept that the game silently departs from.

### S4. The note never names which Maxim path an NPC lives on and ships on, and the default path can't express a life

Anchor: `::§1` ("On the agent path"), `::NA1` steps 3–4, `::NA3`.

`AgentPool.run_turn` is documented as a lightweight turn that "does NOT run the full agent loop". It stores an
observation, generates from personality plus percept, and calls `nac.observe(... "npc_respond" ...,
Valence.NEUTRAL)` (`agent_pool.py:157-245`). It records no pain, no valence and no affordance credit. Wires 1 and A
render learned state only through `PromptBuilder` in the full loop. Calling AgentPool's NPC turn "the agent path"
also blurs which path OD-B1 and OD-B2 each fix. Failure scenario: lives are lived on the full loop, as NA3 says,
while talk-and-act and the shipped NPC run on the AgentPool path. Twins then read identical on every cue, and the
null is blamed on Maxim's inertness (§NA5) when the integration never read the learned state. The note should name
the path for each of the six steps, and say that twins are compared on the shipped path (as Exp 64's claim already
requires).

### S5. A life lived in Maxim's simulation harness won't carry into Maxim Prime's percepts

Anchor: `::NA3` ("the way `cradle_mother.py` and `curriculum_runner.py` already do"), `::NA2` (episodes "must
exist in the NPC's world").

Roy-2c's diagnosis (`persona_convergence_crucible.md` ~line 678-688): "Priming-acquired EC clusters and test-phase
EC clusters are structurally disjoint" when priming percepts and test percepts come from different sources. Maxim's
harnesses produce narrator-text and orchestrator percepts. Overdrive NPCs perceive through the SEM membrane as
region readings. Failure scenario: the workbench lives an episode in Maxim's curriculum runner, ships the agent
home into Maxim Prime, and the betrayal's clusters never pattern-complete on Overdrive's percepts, which repeats
Roy-2c in the game. The note should require scenes to run in Overdrive's world through the membrane, with the same
percept channels the NPC will act on, and cite the Maxim runners only as prior art.

### S6. "Never by a model inventing a backstory" is a promise nothing in the design keeps

Anchor: `::§2` ("What a reader sees"); O166 reason 2.

OD-B1 adds recalled records to the prompt. Nothing stops the LLM from inventing beyond them, and nothing measures
whether it does. Exp 64 rates conduct and a distrust scale, not confabulation, and its "Not claimed" list excludes
personality. O166's reason 2 ("an NPC without the memory confabulates") is true but not a contrast: an NPC with
the memory also confabulates. Failure scenario: a player asks the cradled NPC "why?", it gives a vivid account of
an episode it never lived, and the shipped game breaks the rule's headline claim. The note should say what it
measures (for example, the share of "why" answers whose cited events match recalled records), or downgrade the
sentence to an aim.

### S7. NA5's twin report can show divergence that means nothing, and its interval has no budget

Anchor: `::NA5`, `::NA3` ("Cost").

- `substrate_diff` divergence is exactly what the crucible showed does **not** imply conduct ("writes correctly
  but is behaviorally inert"; Roy-1a `cluster_reward_bias_l2 = 2.45` with zero behavioral expression). Shown to a
  creator next to the conduct measure, it invites reading "the life took" from substrate alone.
- An interval needs N seeds per twin, and each seed re-lives the whole life on a tier-2 agent half. NA3's per-NPC
  budget counts one life, not N × 2 per toggled episode. Exp 64a's sizing (20 seeds × 7 arms × 16 turns) shows the
  scale.
- "No measurable effect on these cues" at workbench N isn't evidence of no effect, and the report should carry the
  smallest effect its N could detect.

Failure scenario: a creator toggles an episode and runs one pair. The substrate distance is large and the conduct
difference is noise, and the tool reads as "this episode shapes the NPC". The note should say substrate distances
are diagnostics, never the verdict, and that the verdict reports its detectable effect size.

### S8. "Accelerated" living is undefined against the experience clock and consolidation

Anchor: `::NA1` step 3 ("accelerated"), `::NA3`.

What a lived episode leaves depends on experience-time decay (OD-A1, #1361) and on consolidation, which today
happens at session end (OD-B11 asks for it during sessions). Failure scenario: a twenty-year life is compressed into
one session with no sleep. Decay runs on compressed time, consolidation never runs, and the shipped agent holds
traces no lived life would leave. The note should state that acceleration compresses wall time, never experience
time, and that a lived life includes its sleeps, or name both as open items tied to OD-A1 and OD-B11.

## NIT

### N1. Crucible citation precision

Anchor: `::§1` ("The hard fact"). "Over 8 runs" follows the deferral header. The log itself lists Roy-1a, 1b, 2,
2pc, 2c, 3a, 3b, 4 and 5a after Roy-0, so quote it as the header's count. "Roy-1a's persona carry-over was null":
Roy-1a was methodology validation with a placeholder persona. Its cluster bias didn't express, but salience
diverged strongly (KS 0.879, p = 2.1e-9). "Did not express in behavior" is the accurate phrase. (The Exp 64 draft
has the same wording.)

### N2. `Hippocampus.capture` writes more than "the episode store alone"

Anchor: `::§1` ("No path writes a past life"). The insert also enrols consolidation candidates, links the
associative graph, may promote to long-term at birth, and notifies `ConceptExtractor` (`hippocampus.py:946-991`,
docstring at 676-678). "No pain, no NAc, no EC clustering" stands. The phrase "alone" invites the reading that a
written episode can't reach anything downstream.

### N3. "No knob has a measured range" is unsourced

Anchor: `::§1` (temperament bullet). The note doesn't say what was searched. The search terms ("temperament",
"individual difference", per-agent config) found only `bio_system_plugin_plan.md`. Say "searched, nothing found:
<terms>".

### N4. "OD-B2's hook" is the full loop's prompt, not the pool's

Anchor: `::§2` ("The persona string"). OD-B2 is about `agents/prompt_builder.py` hard-coding "You are Maxim".
AgentPool's NPC turn already injects `personality`. Under O166 both prompts need the role-and-voice constraint.
Name both, or the rule binds only one of them.

## Lens questions answered

- **Real job, not caricature:** the rule itself is bio-faithful and matches Maxim's own principle in
  `persona_cleanup_and_mode_transition.md`. Its mechanism, as drafted, isn't: the lived/written line is drawn
  where Maxim doesn't draw it (B1), the gate tests the other mechanism (B2), the disposition sensor survives (S2),
  and the path and percept source are unnamed (S4, S5).
- **Born versus learned:** consistent with Maxim's model. Drive set points and pain scales are per body, and NAc
  gains are per `NACConfig` instance. Per-agent threading is missing in `build_bio_stack`, and no plan gives the
  gains a validated range. The NA4 ask should go to the existing plugin plan (S3).
- **Asks that duplicate Maxim:** the provenance ask duplicates G6, G16 and GL3.B1 (B1). The temperament ask
  overlaps `bio_system_plugin_plan.md` Phase 4 (S3). The GL4 S1 question is not a duplicate and is well aimed.
- **Twin overclaims:** S7, and S6 for the confabulation promise.
