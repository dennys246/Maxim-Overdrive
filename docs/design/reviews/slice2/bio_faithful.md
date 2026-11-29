# Slice 2 plan: Bio-faithful integration lens (2026-11-25)

Reviewed: `docs/plans/slice2.md` at `25fae2a`, with weight on S2-3, §3.5, §8, §9.2 to §9.4 and §10 question 4.
Maxim read at `origin/main` `27825b0c` (2026-11-24 23:06), never its working tree. Nothing fetched or changed.
**Limit:** this is a reading of Maxim's code and plans; no Maxim code was run (the brief allowed no runs). CLAUDE.md's
"Run Maxim when integration needs it" applies before any §9.4 claim about behaviour is drafted upstream.

Counts: **2 BLOCKER, 6 SHOULD-FIX, 3 NIT.** Every suggested fix below is unverified.

## 1. What Maxim has and plans on valuing people (the search §9.4 defers)

**Terms searched** (`git grep -i -E` over `docs/plans`, `DECISIONS.md`, `src`; counts are hits / files):
theory of mind 0/0; conspecific 0/0; affiliat 0/0; social bond 0/0; social value 0/0; entity value 0/0;
empath 0/0; oxytocin 0/0; individual recognition/identity 0/0; "value of a person/agent/entity" 0/0;
attachment 7/4 (all MIME or code, none social); orbitofrontal/OFC 4/4; amygdala 23/13; dopamin 18/16;
appraisal 3/2; reputation 8/7 (none about people being valued); caregiver 52/20; other agent(s) 68/50;
prosocial/altruis/"harm to another" (only `CONSTITUTION.md`); secondary/conditioned reinforcer (two review
files); appetitive; positive conditioning; per-entity; learned trust; multi-agent; valence; salience; reward.

**What exists (shipped):**

1. **Value is keyed by situation and action, not by entity.** `src/maxim/decisions/nac.py`: Rescorla-Wagner per
   causal link; `_cluster_reward_bias[(agent_id, cluster_id, tool_signature)]` (want) and situation-keyed cluster
   fear `(agent_id, cluster_id, failure_mode)`. A person reaches value only as part of a sensed situation cluster.
2. **Percept valence, the one entity-keyed store, is negative only and comes from pain.**
   `nac.py::record_percept_valence` keys `(agent_id, entity_class, failure_mode)`; its only producer is
   `proprioception/pain_bus.py` (about `:571`), which writes `-signal.intensity`. The docstring: "positive valences
   are reserved for future ventral-striatal positive conditioning (no producer in 0.9.1)"; no producer exists today.
   The key is `PainSignal.context["entity_name"]` (else `entity_type`): the environment *tells* the agent what hurt
   it. Origin: `docs/plans/deferred/bio_emergent_persona_foundations.md` Wire 2, which also says
   "Episodic memory carries valence per entity, but only shapes behavior when something explicitly queries it".
   The subscriber skips while `_human_is_driving()`.
3. **A caregiver is a reward source, never a valued object.** `nac.py::credit_operant_reward`
   (`docs/plans/deferred/cradle_mother.md`, DEFERRED; Exp 46/48/52/54): the mother's feeding reinforces the
   *infant's own last action*. Nothing attaches value to the mother.
4. **Valence is self-referential by decision.** `DECISIONS.md` G11: `valence = relief − harm − nociception`, an
   innate prior. Another body's pain or relief enters no term.
5. **Innate social attention, perception only.** `default_network/behaviors/social.py::SocialAttention` and
   `attention/salience_map.py` (`social_weight`, COCO person class): attend to people, habituate. No value.
6. **Social transfer of fear between agents through bundles** (`docs/plans/fear_learning.md`, Exp 61, PARTIAL):
   agents share learned fear; they don't value each other.
7. **A text rule on the LLM path.** `src/maxim/_data/CONSTITUTION.md` ("Never cause harm to humans", "respect for
   persons"), read verbatim into prompts (`agents/llm_context.py`). A rule handed to a model, not a value the
   substrate learns.
8. **A body that can change.** `embodiment/entity_map.py::transfer_to_self` / `transfer_to_scene` (relevant to §9.2).

**What is planned (not built):**

- **A positive, cluster-keyed relief store** (`docs/plans/roadmap_1_4.md` Phase 5, about `:378`), fed by GL2c's
  satiation/relief producer (`docs/plans/autonomic_layer.md`), front-gated against `credit_operant_reward`, with
  one joint four-lens review recommended. Situation-keyed, not entity-keyed. This is the seam through which "the
  vendor who doused my fire" could ever become a positive value.
- **Learned trust in an advice source** (`docs/plans/social_referencing.md`, PROPOSED;
  `docs/plans/foreign_advice_layer.md`, waits for the 1.4.0 cut): `trust(source)`, lowered on failure. The source
  is an Oasis release or an LLM, not a person in the scene.
- **Entity agency** (`docs/plans/deferred/agent_backed_entities.md`, DEFERRED): entities that remember the player.
- **In this repo:** `docs/maxim_upstream/exp64_cradle_conduct_prereg_DRAFT.md` (DRAFT, unreviewed): twin NPCs whose
  cradles differ by one betrayal choose different actions toward a *player carrying a corporate cue*, through
  recall, with NAc percept valence as a secondary path. That is a pre-registration about how an NPC values a person.

**What is missing:** any positive value attached to an entity; any value keyed to an *individual* rather than a
name or class the environment supplies; any other-regarding term (another's harm or relief); any model of another
agent's state (theory of mind: zero hits). OFC appears only as the place a review says outcome valuation *belongs*
(`docs/plans/latent_forward_model.md` about `:575`, `docs/plans/reviews/grounding_gl4/bio-faithful.md` about `:100`),
not as a planned module.

**Verdict on the owner's premise.** Supported, and understated. "Not ideal at assigning value to external things"
is generous: Maxim assigns no learned positive value to any entity, and a person's negative value exists only as a
name-keyed pain association. People are valued only implicitly, as parts of situations, and explicitly only in an
LLM prompt's constitution. The premise's other half, that a human is among the most important values Maxim will
assign, is a design aim, not something the code shows yet.

## 2. Findings

### B1. BLOCKER: §9.4 proposes a new Phase 3 item before the search it needs, and the search shows it duplicates

*Where:* §9.4 ("Proposed as a Phase 3 item ... after a search of Maxim's `origin/main`").
*Defect:* CLAUDE.md, "Search Maxim before proposing to it": the proposal cites what was found, and "an ask that
duplicates a plan Maxim already has becomes a question to that plan, not a new item". §9.4 puts the search
after the proposal, and the item is to be recorded as a decision once step 4 merges.
*What the search finds:* three existing homes: the relief store's review (`roadmap_1_4.md` Phase 5), the reserved
positive sign on `_percept_valences` (`nac.py`), and `social_referencing.md`/`foreign_advice_layer.md`'s learned
trust. In this repo, Exp 64's draft already measures conduct toward a person.
*Failure scenario:* the roadmap gains "OD-x: how Maxim values people" as a new item. A later session files it
upstream as a new plan. Maxim's reviewers find it overlaps the relief store's planned joint four-lens review, which
already decides how positive value is keyed. The ask is bounced, and the real question gets lost: should the store
be able to key on an entity, or only on a situation cluster?
*Suggested fix (unverified):* replace §9.4's new item with (a) a **question** to the relief store's review: can a
positive write key on a perceived individual, and how does that differ from the situation cluster it sits in;
(b) a **question** on `record_percept_valence`'s reserved positive sign and on its key coming from the
environment's `entity_name`; (c) a pointer to Exp 64 as the existing pre-registration in this repo, saying whether
§9.4 is in its scope or a successor to it.

### B2. BLOCKER: "Slice 2's scripted value table is the baseline it is compared with" teaches the wrong lesson and can't survive

*Where:* §9.4, last sentence; §3.5 ("a value table, written down in its data file"); §6; §3.7.
*Defect, in three parts:*
1. **Wrong comparison.** A hand-written table has no history; it is the author's preferences. The research
   question is how value *arises* from a lived life (relief, harm, recall). Scoring a Maxim agent against the table
   measures how close learning gets to our weights. "Tuning" against it fits Maxim to a caricature, which is what
   this lens exists to catch. Maxim's own baselines are controls on the mechanism: Exp 64's matched twin, blank
   cradle, recall-off and transplant arms; social referencing's weight-yoked random arm.
2. **It is deleted.** §6: slice 1 is deleted at step 10's close and slice 2 extends or copies it. Phase 3's item
   lands after mid-2027 at the earliest (roadmap, tier A). The baseline is gone before anything can be compared with it.
3. **Nothing records it.** §3.7 logs the AI's acts, rack heat, exposure and room air, but nothing says whose stake
   each act served. Without that the table's "values" are never measured as behaviour.
*Failure scenario:* in 2027 a Maxim AI in the alley lets the stall burn to cool its rack. Someone reads that as
"Maxim undervalues the vendor against the baseline". But the baseline was a number we typed. The game only shows
that learned value differs from typed value, which nobody doubted, and a Maxim parameter gets nudged toward our table.
*Suggested fix (unverified):* drop "baseline" from §9.4. If slice 2 should seed the research, what carries over is
the **scenario** (self vs person vs property, priced in rack heat and exposure) and a **behavioural readout** (per act,
which stake it protected and at what cost), committed as a fixture outside `spikes/`. Under Maxim's process any
comparison uses mechanism controls, never the scripted tree.

### S1. SHOULD-FIX: §3.5 never says what the AI senses; slice 1 declared its oracle, slice 2 is silent

*Where:* §3.5, §3.6. Slice 1 (`vertical_slice.md` §3.5): "It senses by oracle, on purpose", with lesson 24 named.
*Defect:* the tree's acts need to know where the fire is (the sprinkler aims "at the wall or the dumpster"), who
is near the door, and the stall's state. The room has one camera, over the door; nothing in §3.1 gives the AI a
view of the dumpster. A value table over "the vendor", "the player" and "the stall" assumes the AI knows who is who.
Overdrive's own stimuli design has no vision or touch row yet (`sem_stimuli.md` M11, M12), and sound has no producer.
*Failure scenario:* the playtest likes that the AI fired the sprinkler at the right moment to save the vendor
(H3). The tree read the fire's position and the vendor's identity from the frame. §8's verdict then credits "a mind
that cared", and the asks for Phase 3 are written for a perceiver that couldn't exist.
*Suggested fix (unverified):* list every input the tree reads. Mark each as oracle or as carried by a named SEM
component: the rack's own temperature is a fair interoceptive sensor, and an instrument could measure the room's air
at a probe. Repeat slice 1's "on purpose" sentence.

### S2. SHOULD-FIX: exposure has no physical carrier

*Where:* §3.5 ("Each act raises ... an exposure count"), §9.1, §9.2.
*Defect:* exposure is a game counter. If the tree reads it, the AI gets a number no component could sense. §9.2
then puts "every push risks exposure" into the AI's reach for Phase 5, for a Maxim agent.
*Failure scenario:* Phase 5 hands a Maxim AI `exposure` as a sensor reading. It learns our formula rather than
what a real intrusion leaves behind (logs, alerts, a watcher's response), lesson 24's failure. A future value
study would then mix "fear of being found out" with knowledge of the counter.
*Suggested fix (unverified):* say in §3.5 whether the tree reads exposure. In §9.2, name exposure as a world
consequence that has to reach the AI through something it senses, or label it gamey/ANALOG.

### S3. SHOULD-FIX: §8 derives Phase 3 asks from a scripted tree's limits

*Where:* §8 ("what the scripted AI could not do that a Maxim AI would have to (the asks for Phase 3)").
*Defect:* a behaviour tree's gaps are evidence about behaviour trees. CLAUDE.md's pushback rule needs evidence
from the game about Maxim (numbers, a failing scenario), and each ask needs its own search of Maxim.
Many likely gaps are ours, not Maxim's: perception (M11, M12), sound, and a Maxim body for a motherboard.
*Failure scenario:* the verdict lists "remember who helped", "trade self against others" and "talk while acting"
as Maxim asks. The first two are the relief-store and percept-valence questions from B1, and the third is
OD-H5. Each one is filed again without a search, or blamed on Maxim when the missing piece is our percept channel.
*Suggested fix (unverified):* §8 writes "what a Maxim AI would need", split into *ours* (percepts, components)
and *Maxim's*. Only the second half can become Phase 3 items, each after its own search.

### S4. SHOULD-FIX: §9.4 skips a prerequisite in this repo: Overdrive can't deliver a person to Maxim yet

*Where:* §9.4.
*Defect:* to value a person, an NPC has to perceive one, and tell one person from another. Today Overdrive's
percepts are thermal, radiant, contact-free and soundless (`sem_stimuli.md` §2, M11, M12). Maxim's one
entity-keyed store keys on a name the pain signal *carries*. In this game that name would be an oracle: the world
tells the NPC who hurt it, the thing lesson 24 rules out.
*Failure scenario:* §9.4 sits under Phase 3 and waits on Maxim, while the first blocker is a vision row and an
identity a receptor could carry, which is our work. Or the bridge fills `entity_name` from the roster to make the
store work, and the "value of the vendor" learned is the value of a string.
*Suggested fix (unverified):* §9.4 names the game-side prerequisites (a percept that carries a person, the
identity question raised as a question to GL3 with M11/M12) and the oracle risk in the `entity_name` key.

### S5. SHOULD-FIX: §9.4's "a safe place ... to tune it" goes past Maxim's process

*Where:* §9.4.
*Defect:* game runs never go on Maxim's ledger, and Maxim's mechanisms change only through its plans,
pre-registrations and reviews. "Tune it" in the game means changing a Maxim default from evidence Maxim's process
won't accept. Maxim also runs on robot bodies. A valuation of people tuned in a game and folded back into
Maxim's defaults would act on real people without having gone through Maxim's gates.
*Failure scenario:* a game session finds a learning rate at which NPCs "care" about the player. Someone sets it in
Maxim's config through an Overdrive PR, which breaks "keep Maxim untouched", or carries it into Maxim as a default
change with game logs as the evidence.
*Suggested fix (unverified):* state the path in §9.4. The game supplies scenarios, observations and lessons
(`lessons_maxim_in_games.md`). A claim becomes a Maxim pre-registration (four lenses, frozen before data, a ledger
row) run in a Maxim harness or under Exp 64's terms. Its result can change Maxim, and the game consumes the
release. "Safe" means sandboxed for exploring; it doesn't mean exempt.

### S6. SHOULD-FIX: §9.3 cites no Maxim search, and makes money a need

*Where:* §9.3.
*Defect:* NPC homeostasis is Maxim's job (drives; `autonomic_layer.md` GL2c's satiation producer; the relief
store; M20 in `sem_stimuli.md`). §9.3 cites none of them. "Earns money, buys food, and turns it into energy" puts
money in the need chain. Biologically, a need is the internal variable: energy store, hunger. Money is a learned
instrumental value, which is the same thing B1's question is about.
*Failure scenario:* the economy is built with `money` as a drive or a sensed need. NPCs then "want money"
innately, and the open question (do they *learn* to value money, and people, from relief?) is answered by
construction.
*Suggested fix (unverified):* §9.3 cites Maxim's drive and relief plans, keeps money as a world object, and
treats valuing money as a learning outcome to measure.

### N1. NIT: S2-3 departs from the owner's words without saying so

The owner's scenario is "a data center holding Maxim" (`playtests.md`, 2026-11-24). S2-3's reasons are right
(O6, O15a, O29; and determinism: a live Maxim agent reads clocks and models). But the plan should say plainly that
slice 2 gives **zero evidence about Maxim**. The verdict must never say "the AI valued X", only "the tree was told
to". On §10 question 4: a scripted AI is a fair stand-in for H1 to H3, which are about the player. It teaches the
wrong lesson only if B2's baseline claim stands.

### N2. NIT: H3 measures the player valuing the minds; nothing measures the minds valuing anyone

H3 reads whether the player changes course after a line. That fits slice 2's question, but §9.4 leans on the
slice, and none of H1 to H4 reads the AI's or the vendor's trade-offs. B2's readout would cover it. If it's
deliberately out of scope, §9.4 should say so.

### N3. NIT: §9.2 doesn't cite the seam Maxim already has for a changing body

`entity_map.py::transfer_to_self` / `transfer_to_scene` let an entity move between scene and self at runtime, which
is §9.2's motherboard reach. The open Maxim question is different: NAc's values key on `tool_signature`, so what
an AI learned through one motherboard's fan may not carry over to another's. §9.2 should cite the seam and raise
that question, after its own search.

## 3. On §10 question 6 (duplication), for this lens

§9.4 duplicates Maxim's plans in part (B1) and this repo's Exp 64 draft in part. §9.2 and §9.3 touch Maxim-owned
mechanisms without a search (N3, S6). §9.1 and §9.5 are game-side and outside this lens.
