# NPC authoring: a workbench where creators make Maxim NPCs without code

**What this is.** An input for the third planning session (`docs/roadmap.md`, "The next steps after `v0.1.0`"),
written 2026-12-12 at the owner's ask; it proposes, and nothing here is a contract. It is the NPC half of the
engine-components note (`docs/plans/engine_components_note.md`, open PR #126), whose editor (EC1) and harness (EC2)
build and test places. The owner's rulings are §5 (O166, O167, O168).

**The owner's idea (2026-12-12, paraphrased).** Engines let creators build behaviour without code. Build that, and
something unique to Maxim: a tool to make, modify, talk to and explore Maxim NPCs, to iterate quickly on all that
goes into one. **Ruled first (O166, scoped by O168):** a shipped NPC's dispositions are lived, not typed. A creator
authors its body, life, innate temperament and world, never a dispositional persona or an initial trust. The fast
path is *sketch to life*: a description becomes a proposed life the creator edits and the NPC lives.

**Checked** at Overdrive `7b70372` and Maxim `c56fb0e03` through git refs; nothing run. Ids from open PRs carry their
PR: EC1, EC2, EC4 (#126); CC3, CC5, CC6, CC7, CC9 and O160 (#125). Reviews: `docs/design/reviews/npc_authoring/`.

## 1. What exists, and the verdict

**In this repository.**
- Phase 4's cradle writer ("an arc's fixed event pool plus handcrafted inflection points, assembled per NPC in
  code") cradles three NPCs from authored lives (`docs/roadmap.md`, Phase 4). Under O166 and O168 its events are
  lived as scenes, never written, so it is NA3's scene runner. `docs/book_to_world.md` feeds it from a book.
- The NPC inspector (`docs/design/npc_inspector.md`, unbuilt) shows what an NPC's mind did at the membrane.
- Exp 64's draft (`docs/maxim_upstream/exp64_cradle_conduct_prereg_DRAFT.md`) compares twins differing in one cradle
  event. Its episodes are *written* through seed memory (OD-B3), and its body derives from `street_fixer`, whose
  persona is dispositional: it tests the written path, not the lived one.
- `docs/design/boundaries.md` §8.1 names NPC authoring's surface; §5.3 refuses an agent home from another machine
  until Maxim's persistence is pickle-free.

**In Maxim** (`c56fb0e03`, paths under `src/maxim/` unless shown):
- **NPCs are personas today.** `_data/components/npcs/street_fixer.yaml` sets `persona_prompt` and hand-set sensors
  (`trust` 0.4, `greed` 0.7); `trust` moves by authored deltas and narrator tools, with pain at a set threshold. The
  lightweight turn (`runtime/agent_pool.py::_generate_llm_response`) prompts "Your personality: …" with no recall
  (OD-B1); the full loop has no persona hook (OD-B2).
- **Maxim's principle agrees with O166.** `docs/plans/archive/persona_cleanup_and_mode_transition.md` (complete)
  deleted prompt-injected personas because identity emerges from experience; its "do not touch" covers only campaign
  NPCs, and no plan covers component NPCs (OD-B14). `docs/plans/deferred/bio_emergent_persona_foundations.md`
  shipped wires that put learned state in the full loop's prompt.
- **No path writes a past life.** `memory/hippocampus.py::Hippocampus.capture` takes a backdated `experience_us`
  and writes episodes and links, with no pain and no NAc. The seed-memory API (OD-B3) is unbuilt.
- **Lives run only in Maxim's own world:** `simulation/curriculum_runner.py`, `simulation/cradle_mother.py`.
  `analysis/substrate_diff.py` compares two agents' substrates.
- **Provenance is planned** (`docs/plans/grounding.md`): G6's `narrated` is a narrator tool's write, credited at a
  discount; G16's `apparatus`, any harness write to a drive ("Exp 52's mother feeds"), is never credited once
  GL3.B1's credit flag flips (G24), and until then every writer credits. `reported` is open at GL3.B1; no kind names
  a seed-memory write (OD-B16).
- **Temperament:** drive set points and pain scales are per body (`_data/components/bodies/infant_humanoid.yaml`).
  `create.py::nac(**config_kw)` builds one NAc from any `NACConfig`; `runtime/bio_stack.py` and the pool use global
  settings. `docs/plans/deferred/bio_system_plugin_plan.md` Phase 4 toggles whole bio-systems, not gains. Searched
  ("range", "verified", "individual difference", "per-agent config"): no per-agent gains, no measured range (OD-B15).
- **The hard fact.** `docs/plans/deferred/persona_convergence_crucible.md`: "substrate carryover writes correctly
  but is behaviorally inert", root-caused to an encoder split (Roy-2c: priming clusters "structurally disjoint" from
  the test's). Its Roy-1 Adversarial design, a lived betrayal, never ran. Roy-1a's null is bounded (#1301); the
  revival at GL4 S1 is proposed, not confirmed.

**Verdict.** Buildable as a front end to the cradle writer, the inspector and a twin design. Its promise, that a
lived life changes who an NPC is, is not shown: the crucible is inert, Exp 64 tests the written path, and a lived run
before GL4 S1 is predicted null by the crucible's root cause. So the workbench measures every edit against twins
and says when a life changes nothing.

## 2. What "lived, not typed" means, concretely

- **Born versus learned.** The body (CC5, #125) and innate temperament (NA4) may be set. What an NPC learned (trust,
  fear, grudges, loyalties, skills) must have happened to it.
- **Lived means through the senses.** A consequence is lived when it arose in Overdrive's world and reached the NPC
  through the membrane. A scripted actor in the world can give an NPC a lived episode; a scripted write to the NPC's
  drives, sensors or memory cannot. G16 draws that line for drives; the note proposes it for memory (OD-B16).
- **The persona string.** Maxim's prompt paths need some text. A shipped NPC's carries a role and a voice ("a
  blacksmith; speaks plainly"), never "trusts no one"; the design names its author and the check that refuses a
  disposition. O166 binds shipped NPCs only (O168): an experiment may hold a dispositional persona as a control.
- **No disposition sensors with authored writers.** A shipped NPC's body carries no `trust`-like sensor that
  authored deltas or a narrator tool move, and no typed pain threshold on one; what it learned lives in its
  substrate (NAc valences, cluster fear, episodes).
- **No written facts** (O168): a shipped NPC knows only what it lived or was told in a scene, until GL3.B1's credit
  flag, a kind for seed writes (OD-B16) and the host's memory gate (OD-A18) land. A written fact reaches the prompt
  by recall (OD-B1) and credits until then, so it would be a typed disposition.
- **What a reader sees.** "Why don't you trust the guild?" is answered from recall (OD-B1) or not at all, a bar the
  design measures with a probe set.

## 3. Proposals

### NA1. The workbench loop: sketch, life, live, talk, inspect, compare

One loop, each step a view in the Godot editor (EC1's plugin in `client/addons/`, #126) over documents the server
validates. The agents run in the host's agent workers on the full loop a host drives (tier A), the path the NPC
ships on; every step and every twin uses it, never the lightweight turn (`boundaries.md` §8.1, which the design
amends):
1. **Sketch:** a short description and a role (NA2).
2. **Life:** a timeline of formative scenes, each a place, who was there and what they did (NA3).
3. **Live:** the NPC lives the scenes in Overdrive's world, through the membrane (NA3).
4. **Talk and act:** drop the NPC into a sandbox scene and play against it.
5. **Inspect:** the NPC inspector's views over the run, unchanged.
6. **Compare:** twins on a scripted probe sequence (NA5).

Owner: a new design, `docs/design/npc_authoring.md`, after a lived-path verdict (OD-B17), with Bio-faithful
integration, Trust boundary and Determinism among its review lenses. It settles content safety, privacy and licence
for creator-made NPCs (O158, `docs/design/ip_and_licensing.md`) before Q5's creator stage.

### NA2. Sketch to life: a generator proposes, the creator decides

- A model proposes a few scenes from the sketch, as a **life document**: a typed, versioned format with its own
  reader and a row in `boundaries.md` §5.3, as the spec generator's specs have (O57). Nothing from the model is
  written to an agent, a world or a log before that gate passes.
- Local by default; hosted only as an opt-in, as O58 and O158 set for players, after O158's content standards. Feedback to the model is fixed sentences filled with engine-written numbers
  (`docs/design/research/specgen_spike/stage1b_brief.md` §4).
- A scene's people, places and objects exist in the NPC's world or are created through their own gates (EC1; CC7,
  #125). What scripted actors *say*, and any text a scene writes into the world (a sign, a letter, a name), is told
  content: it passes `engine.text.player_text` and O14's line, speaker and provenance rules, and is `reported`
  (pending OD-B16), not lived. Scene lines are model text in the intent log and follow `boundaries.md` §6's
  redaction rule. A creator's note on what a scene "meant" never reaches the agent.
- Readiness is a measured bar before creators get it, as O106 and O157 set for objects: a precision lower bound over
  owner-labelled sketches, a sealed final test, and an adversarial set that tries to smuggle a disposition into a
  scene's lines, whose pass criterion the design sets.

### NA3. Living the life: scenes in Overdrive's world

- **Scenes run in Overdrive's world, through the membrane** (O168), on Phase 4's cradle writer as the scene runner.
  Maxim's runners (`curriculum_runner.py`, `cradle_mother.py`) are prior art only: their feeds are `apparatus`.
- **Labels come from the path, never the author.** A consequence that reached the NPC through its senses is
  `experienced`; told content is `reported`; a write into the NPC is `apparatus`. Maxim stamps a kind by its own
  writer, and the SEM types carry no provenance field, so OD-B16 asks how an embedder declares the kind of a write it
  makes; GL3.B1 owns the vocabulary.
- **After tier A only.** Lives run after tier A's named subset (O29), as Phase 4 does: before it Maxim's substrate
  runs on the wall clock (OD-A1, OD-B11), so machine load would change the life, and no rerun tier exists. The world
  runs slower than real time (B5: 1.4 to 7.7 times under load), so a life is not compressed; its time is the
  world's integer tick (`npcs_and_sem.md` §1). Consolidation and sleep inside a life are the design's (OD-B11).
- **Cost:** lived scenes cost agent steps. No counter for them exists (`work.py` counts world work); the design adds
  one and a per-NPC budget, measured on Phase 4's first three NPCs, carried by B5's counters (EC4, #126).
- **Determinism:** a lived life is the life document (by digest) plus its run's intent log, rerun manifest and
  per-segment response cache (`boundaries.md` §6.3). Its world half replays bit for bit on the recording
  environment; its agent half is a tier-2 rerun, or tier 3 under §6.3's conditions (an `abandon` latency policy, a
  machine-decided `thought_failed`).
- **Shipping** (O168): the resulting agent home is the NPC. It never leaves the machine it was lived on until
  Maxim's persistence is pickle-free and Phase 4's save format owns the home (§5.3's row), which also sets what a
  pymaxim move does to it.

### NA4. Innate temperament, within measured ranges

- A small set of born traits, each mapped to a Maxim parameter: drive set points and pain scales (per body), and
  NAc's learning and aversion gains (global in the pool today).
- **Needs from Maxim:** per-agent gains threaded through the pool and, per exposed knob, a range in which Maxim's behaviour is verified (OD-B15). A knob without a measured
  range is not exposed; the host's loader refuses a value outside its range, as O160 (#125) does for tuning.

### NA5. Compare against twins, and report a null

- **The method is Exp 64's:** a twin replaces one scene with a matched neutral one (never deletes it, which would
  shift every later scene's time and drives), the life documents differ only in that scene and the world logs agree up to it, drives are
  equalized before the probe, and the cues are a scripted probe sequence, not interactive play.
- **The unit is the seed.** Each arm runs N seeds; the report states the conduct difference with its interval, or
  "no effect larger than D on these cues", with D the effect N can detect. The design sets N and counts it in the
  budget. Conduct is the verdict; `substrate_diff` only explains it, since the crucible shows substrate can differ
  while conduct doesn't.
- Twin arms run on one machine with one model placement, which each verdict carries, and the world tick is their
  only clock; each rate is paired with a deterministic check that the membrane carried the cue. Like EC2's NPC half, it is a tool, never a pytest test.

### NA6. No-code scripting for creators: a graph over CC6

- A node graph in EC1's plugin edits CC6's mechanism-composition format (#125); the format and its rules are CC6's
  and `sim_core.md` §5.1's, and the graph is only their editor.
- **Not for NPCs.** A graph never scripts what an NPC does; that is the agent's. It scripts the world NPCs live in.

## 4. What it needs from Maxim

Already filed: OD-B1 (replies recall memory), OD-B2 (a persona hook; under O166 a disposition-free one), OD-B3 (seed
memory; no shipped NPC uses it until O168's conditions hold). New Phase 3 rows (`docs/roadmap.md`, tier B), each after
a search of Maxim's `origin/main` that this note cites:
- **OD-B14**, a proposal: component NPCs' `persona_prompt` and the lightweight turn's prompt carry a role and a voice,
  by the persona clean-up's own principle.
- **OD-B15**, a new ask: per-agent NAc gains through the pool, and a verified range per knob.
- **OD-B16**, a question to GL3.B1: the `reported` kind, a kind for seed-memory writes, and how an embedder declares
  the kind of a write it makes.
- **OD-B17**, a question to the crucible: run its Roy-1 Adversarial design, lived in an embedder's world on Phase 4's
  cradle writer, after GL4 S1 ships. It would be a pre-registered Maxim experiment; workbench runs never go on
  Maxim's ledger. Its verdict gates NA1's design.

## 5. The owner's rulings

| # | Question | Ruling |
|---|---|---|
| Q1 | How does an NPC get its formative past? | Scenes in Overdrive's world, through the membrane (`experienced`); told content `reported` (O168, amending O167) |
| Q2 | When to build | Design after a lived-path verdict (OD-B17); build after Phase 4's three cradled NPCs. The first slice, the inspector plus twins, is the third planning session's to schedule (O168) |
| Q3 | The persona string Maxim's paths need | A role and a voice only, for shipped NPCs; experiments may hold a dispositional one constant (O167, O168) |
| Q4 | Which temperament knobs a creator sees | Only those with a per-agent path and a measured range in Maxim; none until then (O167) |
| Q5 | Who may use the workbench | The owner and collaborators first, on the machine that lives the NPCs; creators when Phase 9's permissions allow (CC9, #125) and the design has settled content safety, privacy and licence (O167, O168) |
| Q6 | Where the no-code world scripting lives | A node graph over CC6's format in EC1's plugin; never over NPC behaviour (O167) |
| Q7 | Written facts on a shipped NPC | None until GL3.B1's credit flag, OD-B16 and OD-A18 land (O168) |
| — | O166's revisit clause | Revisit "lived, not typed" if the lived-path verdict, run after GL4 S1, is null (O168) |
| — | Shipping an authored NPC | Its agent home stays on the machine it was lived on until pickle-free persistence and Phase 4's save format (O168) |
