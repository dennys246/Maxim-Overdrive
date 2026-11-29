# Positive value for a person: questions and one pushback for GL2c (DRAFT)

**Overdrive ids:** OD-C15, with OD-C16 (`docs/roadmap.md`, Phase 3, tier C). **Venue:** one Maxim issue on
`autonomic_layer.md` §3.4 and §3.5, for GL2c's start. `roadmap_1_4.md` §Phase 5 recommends one joint four-lens review
of GL2c's producer and the relief store, as an owner decision at GL2c's start. If it is held, this is input to it; if
not, to GL2c's own review, with Q3 copied to the relief store's. CLAUDE.md's search rule makes an ask that a plan
covers a question to that plan, so this is not a new plan. **Maxim tree read:** `origin/main` `b7380ee7`
(2026-11-25). Re-check against a fresh fetch before filing. Review: `docs/design/reviews/person_valence/`.

## 1. What Overdrive wants, and its scope

Overdrive's owner ruled (slice 2 R6, `docs/design/reviews/slice2/rulings.md`) that the game is a testing ground for
how Maxim assigns positive value to a person. The research aim is that a person is the most important thing Maxim
values (`docs/plans/slice2.md` §9.4). The scenario: slice 2 is a fire drill. A vendor NPC values its stall, and a
player can douse the fire beside it or pull the vendor out of the smoke. Does the vendor come to value *that player*,
from what it perceived? Slice 2's scripted value table is the baseline. Game runs never go on Maxim's ledger.

**Scope, as a divergence.** This asks only about value conditioned by relief a person caused. Attachment research
found that relief alone does not make a bond: infant monkeys preferred a cloth surrogate to a wire one that fed them (Harlow 1958), and
attachment is not secondary to feeding (Bowlby 1969). Social preference also starts from an innate prior toward
conspecifics and faces, whose Maxim analog is `default_network/behaviors/social.py::SocialAttention`. We read innate
social priors and contact or proximity reward as OPEN, in `bio_faithful_roadmap.md`'s terms (Maxim sets the label),
and don't ask about them.

## 2. What Maxim has and plans (searched)

Searched at `b7380ee7`, in `docs/plans/` and `DECISIONS.md`: relief, `CauseRef`, cause rows, satiation, relief store,
trust, attachment, caregiver, ΣV, compound-cue. In `src/maxim`: `CauseRef`, `cause_entity`, `percept_valence`,
`relief_store`, `credit_operant_reward`, `SocialAttention`, `track_id`.

1. **`embodiment/sem.py::CauseRef` is live** (GL2a): `entity` is the YAML noun of the causing entity, never the
   sufferer. GL2a is record-only, and nothing in `src/` reads it to act. GL2b and GL2c are not started.
2. **Cause-keyed valence rows are planned** (`autonomic_layer.md` §3.4): beside the sufferer rows that
   `proprioception/pain_bus.py::create_percept_valence_subscriber` writes, a row keyed on the cause, in its own
   namespace. It is negative at GL2b(iii), and positive at GL2c for "satiation or relief caused by an entity
   (blanket, mother, food)". Positive and negative never net (Namburi et al. 2015).
3. **They are rated oracle attribution** (§3.4, GL1 bio-faithful SF-6): "never cited as learned stimulus valence".
   §3.4 also holds the invariant that "a bystander never becomes a cause".
4. **Cue competition is a known gap with a trigger.** `bio_faithful_roadmap.md`, NAc + CausalLink: per-link
   Rescorla–Wagner is Earned. Its row "Compound-cue competition (ΣV in R-W) | OPEN | Becomes EARN if multi-cue
   contexts (several entities sharing an outcome) show mis-attribution in a pre-registered probe". GL2b(iii)'s PR
   files a follow-up for RW updating on the cause namespace (§3.4).
5. **No reader for positive rows** (§3.4): `get_percept_aversions` treats non-negative values as zero, and "an
   approach reader is a separate mechanism that must be earned; it is not proposed".
6. **Routing is open** (§3.5, `DECISIONS.md` G7): option B feeds roadmap Phase 5's relief store, keyed by world or
   situation cluster, and nothing else; options A and C add a `Reaction`. Delivery as a prediction error against the
   store's expectation for that cluster is proposed as an input to GL2c's review (§3.5, SF-4; Schultz 1997).
7. **One earned mechanism for relief another agent causes:** `decisions/nac.py::NAc.credit_operant_reward`. A reward
   the agent did not cause (a mother feeding the infant because it oriented toward her) reinforces the agent's own
   most recent action. Exp 52's row T1-9 is re-validated on it. `deferred/cradle_mother.md` deliberately doesn't
   credit the caregiver, and the relief store front-gates against this path (`roadmap_1_4.md` §Phase 5).
8. **Provenance** (G16, §3.1.4, §3.5): the cradle mother's feed and the teacher's are `apparatus` and deliver
   nothing. `simulation/tools.py::OrchestratorActorTool`, the actor path, is `narrated`. A latch that clears with
   `cause` None is Recovery, which pays no credit unless an arm declares it. An out-of-band record gets a cause only
   through `cause_pid`, the agent's own invocation.
9. **Learned trust in one source is planned:** `social_referencing.md` §6–§7 and `foreign_advice_layer.md`,
   `trust(source)`, lowered by failure and driven by recorded outcomes, for a mirror source; for an LLM source it is a
   frozen constant.
10. **Per-individual state exists within an encounter, not across them.** `SocialAttention` keeps dwell and
    habituation per `track_id`, and `attention/salience_map.py` reads novelty per `track_id`. Both are lost when the
    track is lost. Nothing keys a value to an individual across encounters (OD-C16).

## 3. The questions

**Q1. Grain.** The cause key is `Entity.name` (`embodiment/body.py` publishes `entity_name`), which
`NAc.record_percept_valence` documents as class grain: "a dragon" raises aversion to all dragons. So grain follows how
the world names entities, and two people of one class share one row. A world that names each person uniquely would
hand Maxim identity as an oracle, on top of item 3's. Does the cause namespace admit an individual's key that
perception makes? Overdrive takes the perception side (re-identification) to OD-C16 now. It asks this review only
whether an individual's key is in scope, or names the trigger.

**Q2. Attribution, against the ΣV row.** Item 4 already names the mechanism and its trigger. The questions:
- Does the ΣV row's trigger cover §3.4's cause namespace, beside the action-keyed links it was written for? And is it
  the same gap as GL2b(iii)'s follow-up, now described in two places?
- Must the probe be a Maxim experiment, such as a pre-registered cradle multi-cue probe, since game runs never go on
  Maxim's ledger? Or can an Overdrive replay serve as evidence that fires it? A fire drill is several entities
  sharing one outcome (the person, the bucket, the doorway, one relief).
- **Pushback on §3.4's invariant.** With competition among perceived cues, a person standing by at relief offset
  gains some value. Biology agrees: cues present at pain offset gain positive value (Tanimoto, Heisenberg & Gerber
  2004, which §3.5 cites). So "a bystander never becomes a cause" is right for oracle rows and wrong for learned cue
  value. We propose scoping it to the oracle rows.

What RW does and doesn't promise is Overdrive's design problem, not Maxim's: credit splits among the cues present, so
the person gains an edge only where their presence varies apart from the other cues across trials (the same player
with other tools and doorways, other people present who don't help; relative validity, Wagner et al. 1968).
Associative learning doesn't compute agency.

**Q3. Operant or Pavlovian, and which path writes it.** Exp 52 earned person-caused relief as operant credit: value
for what the recipient did that brought help (item 7). R6 asks for Pavlovian value of the helper. Is that a distinct
claim, and does the relief store's front-gate against `credit_operant_reward` decide the line between them? Then
the writer: the subscriber §3.4 names is a PainBus callback, and a satiation or relief is not a `PainSignal`.
Option B emits only the store's input, and option A a `Reaction` on `reaction_bus`. So which path writes §3.4's
positive cause row under each option? And what keys the expectation that makes delivery a prediction error? Keyed by
cluster, it predicts help by place, not by person.

**Q4. Reader.** By item 5, a positive row changes no behaviour. Overdrive's test needs an observable effect, such as
approaching, following or helping the person. Should the review scope an approach reader, or name the trigger that
brings one in? "Trusting the person" is item 9's planned `trust(source)`: does a person's relief record feed it, or
is trust kept to advice outcomes?

**Q5. Pushback: relief through the world from another agent.** We argue against three recorded positions: G16's
scope (a scripted caregiver's act is `apparatus`), the `narrated` stamp on the actor path, and §3.5's Recovery rule
as applied to another agent's act. Under the plan as written, a player who douses the fire produces Recovery for the
vendor: no cause, no credit. G16 defines apparatus as a harness write to a drive. Overdrive's agents never write a
drive: the relief reaches the vendor's sensors through physics, as the heat flux on it drops. Where does that case
fall among the four provenance kinds and Recovery? And can a cause attach out of band to an act that isn't the
sufferer's own invocation? No Maxim NPC drives Overdrive's SEM bridge yet: only tests call it, and the NPC host is
to come. When one does, it acts through the affordances its own entities declare. The bridge refuses a `target` that
isn't the structure itself, so `OrchestratorActorTool`'s default target, the agent's own body, is refused
(`src/simcore/adapters/sem/bridge.py`). The player's act is a client intent, outside Maxim.

## 4. What Overdrive brings, and what it won't do

- **A world with other agents, physics-mediated relief and bit-identical replays** (`CLAUDE.md`, Determinism).
  Overdrive could carry a labelled oracle cause, once built. Today `src/simcore/core/intents.py::LogRecord.actor_id`
  is only the ordering key of who issued an intent. Still missing: a map from it to a Maxim entity, an attribution
  rule linking a later drop in heat to one intent (a fire that burns out also drops it), record logging on the
  bridge path (its `TEMPORARY(phase1/agents)` marker), and a sensor that perceives a person. That sensor is R6's
  half for Overdrive, and it isn't built.
- **A baseline:** slice 2's scripted value table.
- **No workaround here.** Overdrive will not keep its own person-value store and feed it to Maxim. If the reviews
  defer these questions, the R6 test becomes a strict red gate naming this item and its trigger. It ships beside a
  passing test that the membrane hands Maxim the relief and the person's percept, once the sensor exists.

## 5. Order

OD-C16 (re-identification across encounters, item 10's gap) is drafted next, independently of Q1. It has to say why
`SocialAttention`'s per-track state can't carry identity across a lost track. This draft is filed through Maxim's
process, as one issue.
