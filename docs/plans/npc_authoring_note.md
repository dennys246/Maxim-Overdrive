# NPC authoring: a workbench where creators make Maxim NPCs without code

**What this is.** An input for the third planning session (`docs/roadmap.md`, "The next steps after `v0.1.0`"),
written 2026-12-12 at the owner's ask. It proposes; nothing here is a contract. It is the NPC half of what the
engine-components note does for the world (`docs/plans/engine_components_note.md`, open PR #126): that note's editor
(EC1) and content harness (EC2) build and test places; this one builds and tests the people in them. The owner's
rulings are §5 (O166, O167, O168).

**The owner's idea (2026-12-12, paraphrased).** Engines give creators interfaces to build behaviour without writing
code. Build that, and in parallel something unique to Maxim: a tool where a creator makes and modifies Maxim NPCs,
interacts with them and explores the NPC's loop, to iterate quickly on everything that goes into one.

**Ruled before drafting (owner, 2026-12-12; O166, scoped by O168).** A shipped NPC's dispositions are lived, not
typed. A creator authors its body, its life, its innate temperament and its world; no dispositional persona prompt
and no initial disposition (trust, suspicion). The fast path is *sketch to life*: a typed description becomes a
proposed life, which the creator edits and the NPC then lives.

**Checked** at Overdrive `7b70372` and Maxim `c56fb0e03`, read through git refs; nothing run. Ids from open PRs are
marked with their PR: EC1, EC2, EC4 (#126); CC3, CC5, CC6, CC7, CC9 and O160 (#125). Round 1's six reports are in
`docs/design/reviews/npc_authoring/`.

## 1. What exists, and the verdict

**In this repository.**
- Phase 4 plans the thing this tool fronts: "the cradle writer: an arc's fixed event pool plus handcrafted
  inflection points, assembled per NPC in code", and "three NPCs on the first tile, each cradled from an authored
  life" (`docs/roadmap.md`, Phase 4). `docs/book_to_world.md` is the same pipeline fed by a book.
- The NPC inspector (`docs/design/npc_inspector.md`, unbuilt) records what an NPC's mind did at the membrane; it
  never calls into the agent (its §1).
- Exp 64's draft (`docs/maxim_upstream/exp64_cradle_conduct_prereg_DRAFT.md`) compares twins that differ in one
  cradle event on conduct toward a matched cue. Its episodes are *written* through seed memory (OD-B3), and its body
  derives from `street_fixer`, whose persona is dispositional. It tests the written path, not the lived one (§3 NA3).
- `docs/design/boundaries.md` §8.1 names NPC authoring's surface (`AgentFactory`, seed memory, the arc loader), and
  §5.3 holds agent homes: one from another machine is a gate-to-be until Maxim's persistence is pickle-free.

**In Maxim** (`c56fb0e03`, paths under `src/maxim/` unless shown):
- **NPCs are authored as personas today.** `_data/components/npcs/street_fixer.yaml` sets `persona_prompt` and
  sensors with hand-set `initial` values (`trust` 0.4, `greed` 0.7). `trust` is an entity sensor moved by authored
  affordance deltas and narrator tools, with pain at a set threshold. The lightweight NPC turn
  (`runtime/agent_pool.py::_generate_llm_response`) prompts "Your personality: …" plus the percept, with no recall
  (OD-B1); the full loop has no persona hook (OD-B2). `simulation/entity_designer.py` writes such specs.
- **Maxim's own principle agrees with O166, and its ruling on NPCs does not.** `docs/plans/archive/
  persona_cleanup_and_mode_transition.md` deleted prompt-injected personas because identity emerges from learned
  experience, but rules NPC `persona_prompt` "separate concept … do not touch". O166 argues against that ruling
  (OD-B14). `docs/plans/deferred/bio_emergent_persona_foundations.md` shipped Wires 1, 2, 3 and A, which annotate
  learned state into the full loop's prompt.
- **No path writes a past life.** `memory/hippocampus.py::Hippocampus.capture` takes a backdated `experience_us`; it
  writes the episode store and its links, with no pain and no NAc. The seed-memory API is OD-B3, unbuilt.
- **Lives can be run, in Maxim's own world.** `simulation/curriculum_runner.py` chains fixtures and arcs;
  `simulation/cradle_mother.py` is the scripted caregiver. `analysis/substrate_diff.py` compares two agents'
  substrates.
- **Provenance is planned** (`docs/plans/grounding.md`): G6's `narrated` is a consequence a narrator's tool wrote,
  credited at a discount; G16's `apparatus` is any harness write to a drive ("Exp 52's mother feeds"), never
  credited; `declared` and `reported` stay open at GL3.B1; G24 acts on provenance only behind a credit flag, off.
- **Temperament:** drive set points and pain scales are per body (`bodies/infant_humanoid.yaml`).
  `create.py::nac(**config_kw)` builds one NAc from any `NACConfig`, but `runtime/bio_stack.py` and the pool build it
  from global settings; `docs/plans/deferred/bio_system_plugin_plan.md` Phase 4 is the per-agent config plan.
  Searched for a measured range per knob ("range", "verified", "individual difference"): nothing found.
- **The hard fact.** `docs/plans/deferred/persona_convergence_crucible.md`: "substrate carryover writes correctly
  but is behaviorally inert", root-caused to an encoder split; Roy-2c found priming-time and test-time clusters
  "structurally disjoint". Roy-1a's null is bounded since its re-assessment (#1301), and the revival at GL4 S1 is
  proposed, not confirmed.

**Verdict.** The tool is buildable as a front end to the Phase 4 cradle writer, the inspector and a twin design.
Its promise, that a lived life changes who an NPC is, is not yet shown in Maxim: the crucible's headline is inert,
and the one experiment drafted (Exp 64) tests the written path. The workbench must be honest by construction:
every edit is measured against twins, and a life that changes nothing says so.

## 2. What "lived, not typed" means, concretely

- **Born versus learned.** What a person is born with may be set: the body (CC5, #125) and innate temperament
  within measured ranges (NA4). What a person learned must have happened to them: trust, fear, grudges, loyalties,
  skills, names for places.
- **Lived means through the senses.** A consequence is lived when it arose in Overdrive's world and reached the NPC
  through the membrane. A scripted actor in the world can give an NPC a lived episode; a scripted write to the NPC's
  drives, sensors or memory cannot. That is G16's line, not "scene versus memory".
- **The persona string.** Maxim's two prompt paths need some text today (the lightweight turn, and OD-B2's hook).
  For a shipped NPC it carries a role and a voice ("a blacksmith; speaks plainly"), never "trusts no one". The
  design names its author (the creator, through the workbench) and the check that refuses a disposition in it.
  O166 binds shipped NPCs only (O168): an experiment may hold a dispositional persona constant as a control.
- **No disposition sensors with authored writers.** A shipped NPC's body carries no `trust`-like sensor that
  authored deltas move; what it learned lives in its substrate (NAc valences, cluster fear, episodes).
- **What a reader sees.** A player who asks "why don't you trust the guild?" is answered from recall (OD-B1), or by
  an NPC that doesn't know. That is a bar the design measures with a probe set of such questions, not a promise.

## 3. Proposals

### NA1. The workbench loop: sketch, life, live, talk, inspect, compare

One loop, each step a view in the Godot editor (EC1's plugin in `client/addons/`, #126) over documents the server
validates; the agents run in the host's agent workers (`boundaries.md` §8.1, which the design amends):
1. **Sketch:** a short description and a role (NA2).
2. **Life:** a timeline of formative scenes, each a place, who was there and what they did (NA3).
3. **Live:** the NPC lives the scenes in Overdrive's world, through the membrane (NA3).
4. **Talk and act:** drop the NPC into a sandbox scene and play against it.
5. **Inspect:** the NPC inspector's views over the run, unchanged.
6. **Compare:** twins on a scripted probe sequence (NA5).

Owner: a new design, `docs/design/npc_authoring.md`, after a lived-path verdict (O168, OD-B17), reviewed with
Bio-faithful integration, Trust boundary and Determinism among its lenses. It shares EC1's plugin and EC2's harness. Content
safety, privacy and licence for creator-made NPCs are its to settle before Q5's creator stage opens, with O158 and
`docs/design/ip_and_licensing.md`.

### NA2. Sketch to life: a generator proposes, the creator decides

- A model proposes a few scenes from the sketch, as a **life document**: a typed, versioned format with its own
  reader and a row in `boundaries.md` §5.3, as the spec generator's specs have (O57). Nothing from the model is
  written to an agent, a world or a log before that gate passes.
- Local by default; hosted only as the creator's opt-in (O58, O158), and O158's content standards land before any
  hosted caller ships. Feedback to the model is fixed sentences filled with engine-written numbers
  (`docs/design/research/specgen_spike/stage1b_brief.md` §4).
- A scene's people, places and objects exist in the NPC's world or are created through their own gates (EC1; CC7,
  #125). What scripted actors *say* reaches the NPC as speech: it passes `engine.text.player_text` and O14's
  line and speaker rules, and is `reported`, not lived. A creator's note on what a scene "meant" is never shown to
  the agent.
- Readiness is a measured bar before creators get it, as O106 and O157 set for objects: a precision lower bound over
  owner-labelled sketches, a sealed final test, and an adversarial set that tries to smuggle a disposition into a
  scene's lines.

### NA3. Living the life: scenes in Overdrive's world

- **Scenes run in Overdrive's world, through the membrane** (O168). Maxim's runners (`curriculum_runner.py`,
  `cradle_mother.py`) are prior art only: their feeds are `apparatus`, and Roy-2c shows what an agent learns from one
  percept source need not carry to another.
- **Labels come from the path, never the author.** A consequence that reached the NPC through its senses is
  `experienced`; speech it heard is `reported`; a harness or seed-memory write (OD-B3) is `apparatus`, recorded and
  never credited. A background fact may be written for context, and it can't shape a disposition. The engine sets
  each label; GL3.B1 owns the vocabulary (OD-B16).
- **A scene runner does not exist.** Overdrive's world runs about 1.4 times slower than real time (B5), and before
  tier A Maxim's substrate runs on the wall clock (OD-A1, OD-B11), so compressing time would change the life. Lives
  run at the experience clock's rate until tier A; the design sets the runner and its budget.
- **Cost:** lived scenes cost agent steps. No counter for them exists (`work.py` counts world work); the design adds
  one and a per-NPC budget, measured on Phase 4's first three NPCs, carried by B5's counters (EC4, #126).
- **Determinism:** a lived life is the life document (by digest) plus its run's intent log, rerun manifest and
  per-segment response cache (`boundaries.md` §6.3). Its world half replays bit for bit on the recording
  environment; its agent half is a tier-2 rerun. Without those artifacts it is tier 3.
- **Shipping** (O168): the resulting agent home is the NPC. It never leaves the machine it was lived on until
  Maxim's persistence is pickle-free and Phase 4's save format owns the home (§5.3's row), which also sets what a
  pymaxim move does to it.

### NA4. Innate temperament, within measured ranges

- A small set of born traits, each mapped to a Maxim parameter: drive set points and pain scales (per body), and
  NAc's learning and aversion gains (global in the pool today).
- **Needs from Maxim:** the per-agent path threaded through the pool (a question to `bio_system_plugin_plan.md`
  Phase 4) and, per exposed knob, a range in which Maxim's behaviour is verified (OD-B15). A knob without a measured
  range is not exposed; the host's loader refuses a value outside its range, as O160 (#125) does for tuning.

### NA5. Compare against twins, and report a null

- **The method is Exp 64's:** a twin replaces one scene with a matched neutral one (never deletes it, which would
  shift every later scene's time and drives), a byte check confirms the lives differ only there, drives are
  equalized before the probe, and the cues are a scripted probe sequence, not interactive play.
- **The unit is the seed.** Each arm runs N seeds; the report states the conduct difference with its interval, or
  "no effect larger than D on these cues", with D the effect N can detect. The design sets N and counts it in the
  budget. Conduct is the verdict; `substrate_diff` only explains it, since the crucible shows substrate can differ
  while conduct doesn't.
- Each verdict carries the model placement it ran on, and each rate is paired with a deterministic check that the
  membrane carried the cue. Like EC2's NPC half, it is a tool, never a pytest test.

### NA6. No-code scripting for creators: a graph over CC6

- A node graph in EC1's plugin edits CC6's mechanism-composition format (#125); the format and its rules are CC6's
  and `sim_core.md` §5.1's, and the graph is only their editor.
- **Not for NPCs.** A graph never scripts what an NPC does; that is the agent's. It scripts the world NPCs live in.

## 4. What it needs from Maxim

Already filed: OD-B1 (replies recall memory), OD-B2 (a persona hook; under O166 a disposition-free one), OD-B3 (seed
memory; its writes are `apparatus`). New Phase 3 rows (`docs/roadmap.md`, tier B), each after a search of Maxim's
`origin/main` that this note cites:
- **OD-B14**, a pushback: shipped NPCs carry no dispositional `persona_prompt`, against the persona clean-up's "do
  not touch".
- **OD-B15**, a question to `bio_system_plugin_plan.md` Phase 4: a per-agent NAc config through the pool, and a
  verified range per knob.
- **OD-B16**, a question to GL3.B1: the `reported` kind, and `apparatus` for seed-memory writes.
- **OD-B17**, an experiment proposal: a lived-scene arm for Exp 64, or a follow-up, and whether a game's runs may
  count toward GL4 S1's revival through Maxim's process. Its verdict gates NA1's design.

## 5. The owner's rulings

| # | Question | Ruling |
|---|---|---|
| Q1 | How does an NPC get its formative past? | Scenes in Overdrive's world, through the membrane (`experienced`); actors' lines `reported`; seed-memory facts `apparatus`, context only (O168, amending O167) |
| Q2 | When to build | Design after a lived-path verdict (OD-B17); build after Phase 4's three cradled NPCs. The first slice, the inspector plus twins, is the third planning session's to schedule (O168) |
| Q3 | The persona string Maxim's paths need | A role and a voice only, for shipped NPCs; experiments may hold a dispositional one constant (O167, O168) |
| Q4 | Which temperament knobs a creator sees | Only those with a per-agent path and a measured range in Maxim; none until then (O167) |
| Q5 | Who may use the workbench | The owner and collaborators first, on the machine that lives the NPCs; creators when Phase 9's permissions allow (CC9, #125; O167, O168) |
| Q6 | Where the no-code world scripting lives | A node graph over CC6's format in EC1's plugin; never over NPC behaviour (O167) |
| — | O166's revisit clause | Revisit "lived, not typed" if the lived-path verdict is null (O168) |
| — | Shipping an authored NPC | Its agent home stays on the machine it was lived on until pickle-free persistence and Phase 4's save format (O168) |
