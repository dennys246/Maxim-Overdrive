# NPC authoring: a workbench where creators make Maxim NPCs without code

**What this is.** An input for the third planning session (`docs/roadmap.md`, "The next steps after `v0.1.0`"),
written 2026-12-12 at the owner's ask. It proposes; nothing here is a contract. It is the NPC half of what
`docs/plans/engine_components_note.md` (PR #126) does for the world: that note's editor (EC1) and content harness
(EC2) build and test places; this one builds and tests the people in them. The owner's questions and rulings are §5 (O167).

**The owner's idea (2026-12-12, paraphrased).** Engines give creators interfaces to build behaviour without writing
code. Build that, and in parallel something unique to Maxim: a tool where a creator makes and modifies Maxim NPCs,
interacts with them and explores the NPC's loop, to iterate quickly on everything that goes into one.

**Ruled before drafting (owner, 2026-12-12; O166).** An NPC's dispositions are lived, not typed. A creator authors an
NPC's body, its life, its innate temperament and its world; persona prompts and initial dispositions (trust,
suspicion) are not authorable for a shipped NPC. The fast path is *sketch to life*: a typed description becomes a
proposed life, which the creator edits and the NPC then lives.

**Checked** at Overdrive `43ed88a` and Maxim `c56fb0e03` (read through git refs; nothing run). The creator-content
session (PR #125) and the spec-generator session were asked what they own; their answers are cited, not restated.

## 1. What exists, and the verdict

**In this repository.**
- Phase 4 already plans the thing this tool fronts: "the cradle writer: an arc's fixed event pool plus handcrafted
  inflection points, assembled per NPC in code", and "three NPCs on the first tile, each cradled from an authored
  life" (`docs/roadmap.md`, Phase 4). `docs/book_to_world.md` is the same pipeline fed by a book.
- The NPC inspector (`docs/design/npc_inspector.md`) records what an NPC's mind did at the membrane and shows it;
  it never calls into the agent (its §1).
- Exp 64's draft (`docs/maxim_upstream/exp64_cradle_conduct_prereg_DRAFT.md`) is the experiment this tool rests on:
  twins that differ in one cradle event, compared on conduct toward a matched cue, and against pasting the same
  history into the prompt.
- Creator content (PR #125) owns bodies (CC5), metadata (CC3, never NPC text), place context (CC7) and composed
  mechanisms (CC6); none of it owns NPC creation.

**In Maxim** (`c56fb0e03`):
- **NPCs are authored as personas today.** A component (`_data/components/npcs/street_fixer.yaml`) sets
  `persona_prompt` and sensors with hand-set `initial` values (`trust` 0.4, `greed` 0.7). On the agent path the
  reply prompt is "Your personality: …" plus the percept, with no recall (`runtime/agent_pool.py::
  _generate_llm_response`; OD-B1). `simulation/entity_designer.py` turns natural language into such a spec, persona
  included. No plan deprecates either string.
- **No path writes a past life.** `memory/hippocampus.py::Hippocampus.capture` takes a backdated `experience_us`,
  but it writes the episode store alone: no pain, no NAc, no entorhinal clustering. The seed-memory API is OD-B3,
  unbuilt.
- **Lives can be run.** `simulation/curriculum_runner.py` chains fixtures, arcs and goals with the substrate carried
  across sessions; `fixture_orchestrator.py` runs fixtures without a narrator model; `cradle_mother.py` is the
  scripted caregiver (Exp 48). `analysis/substrate_diff.py` compares two agents' NAc, EC, hippocampus and ATL.
- **Provenance is planned:** `grounding.md` G6, G16 separate `experienced` from `narrated` (discounted) and
  `imagined`; staged at GL3.B1.
- **Temperament has no per-agent knob.** Drive parameters live in body YAML (`bodies/infant_humanoid.yaml`); NAc's
  gains are built from global settings only (`runtime/bio_stack.py`). No knob has a measured range.
- **The hard fact.** `deferred/persona_convergence_crucible.md`, Maxim's own test of persona from lived experience:
  over 8 runs, "substrate carryover writes correctly but is behaviorally inert", root-caused to an encoder split; it
  revives when GL4 S1 ships. Roy-1a's persona carry-over was null.

**Verdict.** The tool is buildable as a front end to the Phase 4 cradle writer, the inspector and Exp 64's twin
design, and that is where it belongs. But its promise, that a life changes who an NPC is, is not yet shown in Maxim,
and Maxim's evidence so far is negative. The workbench must therefore be honest by construction: every edit it
offers is measured against a twin, and a life that changes nothing says so.

## 2. What "lived, not typed" means, concretely

- **Born versus learned.** What a person is born with may be set: the body (CC5, the body standard) and innate
  temperament within measured ranges (NA4). What a person learned must have happened to them: trust, fear,
  grudges, loyalties, skills, names for places.
- **The persona string.** Maxim's language path needs some text today (OD-B2's hook; Exp 64 holds one constant
  across arms as a control). Under O166 it carries no disposition: a role and a voice ("a blacksmith; speaks
  plainly"), never "trusts no one". Exp 64's arms use such a string, so its result measures the life, not the
  prompt.
- **No hand-set dispositions.** Sensors like `trust` start at a neutral value the engine fixes, and move only
  through what the NPC lives.
- **What a reader sees.** A player who asks "why don't you trust the guild?" is answered from recall of an episode,
  or by an NPC that doesn't know, never by a model inventing a backstory the NPC never had.

## 3. Proposals

### NA1. The workbench loop: sketch, life, live, talk, inspect, compare

One loop, each step a view in the Godot editor (EC1's plugin in `client/addons/`) over documents the server
validates:
1. **Sketch:** a short description and a role (NA2).
2. **Life:** a timeline of formative episodes, each a place, who was there, what happened and what it meant (NA3).
3. **Live:** the NPC lives the timeline, accelerated, through the real loop (NA3).
4. **Talk and act:** drop the NPC into a sandbox scene (an EC1 document) and play against it.
5. **Inspect:** the NPC inspector's views over the run, unchanged.
6. **Compare:** the same NPC without one episode, as a twin, on the same cues (NA5).

Owner: a new design, `docs/design/npc_authoring.md`, after Exp 64's first verdict, reviewed with Bio-faithful
integration, Trust boundary and Determinism among its lenses. It shares EC1's plugin and EC2's harness.

### NA2. Sketch to life: a generator proposes, the creator decides

- A model proposes a few episodes from the sketch, in a typed, versioned format the world validates. It is the
  spec generator's shape, and it keeps that line's rulings: proposals cross a validating gate and are never written
  from model output (O57); local by default, hosted only as the creator's opt-in, and hosted output never becomes
  examples or training data (O58, O97, O158); feedback to the model is fixed sentences filled with engine-written
  numbers (`docs/design/research/specgen_spike/stage1b_brief.md` §4); proposals stay in the response cache and only the resolved life is logged
  (CC7's split).
- An episode's people, places and objects must exist in the NPC's world or be created through their own gates
  (EC1, CC7); a generator never invents a percept.
- Readiness is a measured bar before creators get it, as O106 and O157 set for objects: a precision lower bound
  over owner-labelled sketches, and a sealed final test.

### NA3. Living the life: scenes lived, not memories written

- **Two ways to give an NPC a past.** Writing episodes into memory (OD-B3) is fast, but what it writes is text to
  recall, without the pain, valence and clustering that living produces. Under Maxim's provenance plan it is
  `narrated`, and discounted. Running each episode as a short scripted scene the NPC lives through, the way
  `cradle_mother.py` and `curriculum_runner.py` already do, drives the whole loop and is `experienced`.
- **Proposal:** formative episodes are lived as scenes; background facts the NPC was only told ("the guild runs the
  harbour") are written and labelled `narrated`. Each episode in the timeline says which it is.
- **Cost:** lived scenes cost agent steps. The design states a per-NPC budget, measured on Phase 4's first three
  NPCs, and B5's counters (EC4) carry it.
- **Determinism:** a lived life is a log; its world half replays bit for bit, its agent half is a tier-2 rerun
  (`boundaries.md` §6.3). The workbench stores the resulting agent home, so a shipped NPC is the life that was
  inspected, not a rerun of it.

### NA4. Innate temperament, within measured ranges

- A small set of born traits, each mapped to a Maxim parameter: drive set points and pain scales (body YAML today),
  and NAc's learning and aversion gains (global today).
- **Needs from Maxim:** a per-agent configuration path for those gains, and for each exposed knob a range in which
  Maxim's own behaviour is verified. A knob without a measured range is not exposed. These become Phase 3 asks when
  the design opens (§4).

### NA5. Compare against a twin, and report a null

- Every authored episode can be toggled off to make a twin, run on the same cues, with `substrate_diff`'s
  comparison and the conduct measure Exp 64 defines.
- The report states the difference with its interval, or "no measurable effect on these cues". While Maxim's lived
  carry-over is inert (§1), most reports will say the latter, and the tool shows it rather than hiding it.
- Like EC2's NPC half, it is a tool, never a pytest test; each rate is paired with a deterministic check that the
  membrane carried the cue.

### NA6. No-code scripting for creators: a graph over CC6

- A node graph in EC1's plugin edits CC6's mechanism-composition format; the format is the contract (CC6's
  mechanism-catalogue design owns it) and the graph is only its editor.
- It keeps CC6's rules: no code (B39), tuning inside verified ranges refused at the host's loader (O160, PR #125), coupling
  only through declared fields, firing order sorted by id, an objective an observer never a writer
  (`sim_core.md` §5.1), and a detector reaches NPCs only through fields.
- **Not for NPCs.** A graph never scripts what an NPC does; that is the agent's. It scripts the world NPCs live in.

## 4. What it needs from Maxim

Already filed: OD-B1 (replies recall memory), OD-B2 (a persona hook; under O166 a disposition-free one), OD-B3
(seed memory, for `narrated` facts). New, filed when NA1's design opens, after a search of Maxim's `origin/main`:
- per-agent temperament configuration and a verified range per knob (NA4);
- the provenance labels on episodes (`grounding.md` GL3.B1), so a written fact is never credited as lived;
- a question to the crucible's revival (GL4 S1): which evidence would show a lived life changing conduct, and may a
  game's workbench runs count, through Maxim's process.

## 5. Questions for the owner, ruled

The owner accepted every recommendation (O167, 2026-12-12).

| # | Question | Ruling |
|---|---|---|
| Q1 | How does an NPC get its formative past: lived as scenes, written as memories, or both? | Both, labelled: formative episodes lived as scenes (`experienced`), background facts written (`narrated`) (NA3) |
| Q2 | When to build, given Maxim's lived carry-over is inert today | Design after Exp 64's first verdict; build after Phase 4's three cradled NPCs. Until then, the loop's first slice is the inspector plus twins on the hand-built NPCs |
| Q3 | The persona string Maxim's path needs | A role and a voice only, never a disposition; Exp 64's arms use one |
| Q4 | Which temperament knobs a creator sees | Only those with a per-agent path and a measured range in Maxim; none until then |
| Q5 | Who may use the workbench | The owner and collaborators first, as with EC1; creators when Phase 9's permissions and O14's gates allow guest NPCs |
| Q6 | Where the no-code world scripting lives | A node graph over CC6's format in EC1's plugin; never over NPC behaviour (NA6) |
