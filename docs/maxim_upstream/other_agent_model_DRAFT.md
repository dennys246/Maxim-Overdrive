# A model of another agent: a question to Maxim's owner on a recorded stance (DRAFT)

**Overdrive id:** OD-C21 (`docs/roadmap.md`, Phase 3, tier C). **Venue:** one issue for Maxim's owner, since no plan
owns the topic (§1), linking #1807 (positive value for a person, OD-C15) and #1810 (who a person is, OD-C16).
**Maxim tree read:** `origin/main` `2f6aeb16` (2026-12-19), pymaxim 1.3.6. **Source:** slice 2's verdict
(`docs/plans/slice2_verdict.md`, "What the scripted AI could not do"), which the owner took up on 2026-12-18. **Not
filed;** the owner posts it, or gives the go. Slice 2 is Overdrive's second playable prototype: a fire in an alley, a
scripted (not Maxim) data-centre AI and a scripted vendor, played by its designer.

## 1. What is argued against

Maxim's only recorded position on modelling another agent is in the archived
`docs/plans/archive/realtime_refinement_plan.md`, "Future: User-State Sweep Parameters":

> **No new subsystem.** These are orchestrator prompt-level variations, measured via existing introspection tools.
> Theory-of-mind emerges (or doesn't) from whether the AUT's NAc learns to associate user phrasing patterns with
> downstream outcomes. If this proves useful and a first-class user model becomes warranted, it gets its own plan.

Its exclusions list "First-class user modeling subsystem (deferred until user-state sweep parameters prove
insufficient)". **The trigger can't fire.** The sweeps (`user_patience`, `user_engagement_drift`, `user_context`) are
"conceptual additions (not implementation plans)", and none exists: `grep` for `user_patience` and
`user_engagement_drift` over `src/`, `scenarios/`, `tests/` and `docs/experiments/` at `2f6aeb16` finds nothing. The
plan is archived, so no live plan owns the stance or its trigger.

**Searched (B22) at `2f6aeb16`:** `docs/plans/` (active, `deferred/`, `archive/`), `DECISIONS.md` and `src/` for theory
of mind, mentaliz(e/ing), other agent(s), model of the other, partner model, user model, `user_model`, player model,
perspective taking, social cognition, belief about, false belief, other's goal/intent/belief/knowledge, trust,
reputation, pecking, social referencing, multi-agent attribution, cooperat(e/ion), conspecific, vicarious,
observational; `docs/experiments/` for the same; Maxim's issues (with `gh`) for theory of mind, other agent and user
model. Found, and none models what another agent wants, knows, can do or will do next:

- **`src/maxim/agents/permissions.py::PerceivedAuthorityTracker`**, "a learned belief about another character's
  authority": an EWMA per id of the outcome valence that followed that character's directive. Its module docstring
  says NAc, FearAgent and the prompt assembler use it; no module under `src/` names it outside its own (§2's run),
  and only `tests/unit/test_agent_permissions.py` calls it. The archived `cleanup_wave.md` records all three as
  deferred: the NAc hook "once we settle on which valence signal to use", the prompt and FearAgent "Pending B1"
  (`agent_permissions_plan.md` is its design). `docs/user/dm-campaigns.md` still says the bio-stack learns perceived
  authority through it.
- **NPC components** (`_data/components/npcs/*.yaml`, the blacksmith among them) carry `trust` as one scalar sensor
  in [0, 1], keyed to no one.
- **`default_network/behaviors/social.py::SocialAttention`** keeps gaze on a person (COCO class 0), with habituation.
- **`social_referencing.md`** (PROPOSED, a parallel line) consults what others learned, through the Oasis, with learned
  trust in a mirror source. It models a source's reliability, not an agent's mind.
- **`deferred/persona_convergence_crucible.md`** (Roy-1, designed, unrun) predicts valence keyed by
  `(agent_class, betrayal)`: a value for a class of agent, not a model of one.
- **Shared fear by transfer:** Exp 61 (graduation row T1-14, EARNED) moves a donor's fear to an observer through a
  hivemind bundle; its bio-faithful review (`docs/experiments/rationale/exp61-shared-fear/bio-faithful.md`) frames
  the control arm as "the observer that saw the situation without the conspecific's distress". Maxim's vicarious
  learning moves value between agents by transfer; nothing has an agent perceive another's distress.
- **#1807** (OD-C15) asks for positive value keyed to a person; **#1810** (OD-C16) asks how a person is recognised.
  Both are prerequisites of the topic here, and neither covers it.

## 2. Evidence

**From the game.** Slice 2's AI was scripted by design (no Maxim agent runs before Overdrive's Phase 4): a value table
over its acts, a request adding 0.3 (`heed`) to an act's score. Its declared inputs (`spikes/slice2/data/ai.yaml`,
`inputs:`) hold nothing about the player except the request mapped to its closed set of acts: not where the player is,
what state they are in, what they know or what they will do. In session 6 the player stood 1.4 m from the AI's camera in
7.3 to 9.1 kW/m² while talking to it, tripped at 253 s with the core at 85 °C, and peaked at 114.5 °C
(`docs/design/reviews/slice2_build/session5.md`, session 6). A request naming the fire would have tipped a spray, but
the AI could not help on the player's account, unasked, or choose not to: it had no representation of the player in
danger. The verdict names the gap: "A test of the player, such as the AI choosing not to put out a fire, needs a model
of another agent".

**Its limits, stated.** This is a design need, not a measured failure. Seven sessions, one player, the designer; no
fresh player has played it; the hypothesis that the dilemma is felt was null. Nothing here shows that a model of the
player would have changed play.

**From Maxim** (pymaxim 1.3.6 at `2f6aeb16`, its own venv, every endpoint at `127.0.0.1:9`, no model call; the probe and
its output are in [slice2_asks_probe.md](slice2_asks_probe.md)): `tests/unit/test_agent_permissions.py` passes; an AST
scan of `src/maxim` finds no module naming `PerceivedAuthority*` besides `agents/permissions.py`; one painful outcome
(−1.0) from `"player"` moves the score from 0.5 to 0.4.

## 3. Questions

1. **Is the stance still Maxim's position:** that a model of another agent emerges from NAc's associations, with no
   subsystem of its own? If so, which measurement now decides "a first-class model becomes warranted", since the sweeps
   never existed? If not, which plan owns it?
2. **What should the agent hold about another agent?** The game needs, at the least, the other's state as perceived (in
   danger, hurt), what they can do and what they will likely do next. Biology separates these: tracking another's body
   and actions is perception, and inferring goals and beliefs from action is its own competence (Premack and Woodruff
   1978; Frith and Frith 2006; as inverse planning, Baker, Saxe and Tenenbaum 2009; Overdrive's reading, unreviewed).
   Does Maxim want one mechanism or two, and does either belong in `autonomic_layer.md` §3.4's cause-keyed rows, the
   fabric's §B identity, or a plan of its own? Is perceiving a conspecific's distress the input Exp 61's line lacks, so
   an observer can learn from what it sees rather than from a transferred bundle?
3. **`PerceivedAuthorityTracker`'s deferral.** `cleanup_wave.md` deferred its three consumers to "B1" and "the next
   memory-consolidation pass". Have those triggers come and gone, and is the tracker the intended seed of a per-agent
   belief? Either way `docs/user/dm-campaigns.md` states as fact what isn't wired (#1686's class).
4. **Help or test.** An AI choosing to let the player struggle, to teach or to test them, needs the model of question 2
   plus a value on the other's outcome. #1807 asks for value keyed to the person who caused a relief, a different
   quantity: does a value on another's welfare belong in its scope, or elsewhere? Is that a behaviour Maxim wants earned
   by experiment, and on which rung?

## 4. What Overdrive does meanwhile

No workaround. Slices keep scripted minds whose inputs are declared, so a slice that needs the player modelled
says so as a finding. Phase 4's first NPCs decide without a model of the player until question 1 has an answer.
Whether the game's AI tests the player is the owner's design ruling, and it waits on this.
