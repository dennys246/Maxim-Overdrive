# Person-valence draft: Bio-faithful integration review

- **Lens:** Bio-faithful integration (`docs/code_review.md`), plus CLAUDE.md "Search Maxim before proposing to it",
  "Push back on Maxim" and "Review finds; it doesn't design".
- **Reviewed:** `docs/maxim_upstream/person_valence_DRAFT.md` at `2c644ed` (branch `phase1/slice2-design`).
- **Maxim read:** `b7380ee7` (origin/main, 2026-11-25), through `git show` and `git grep` only.
- **Overdrive read:** `src/simcore/core/intents.py`, `src/simcore/adapters/sem/bridge.py`, `docs/plans/slice2.md`
  §9.4, `docs/design/reviews/slice2/rulings.md` R6.

Every claim in the draft's §2 was checked at `b7380ee7`. Items 1, 2, 3, 4, 6 and 7 are accurate. Item 5 overstates
one point (BF11) and item 8 leaves one thing out (BF10). The defects are in what the search missed, and in how
three of the five questions read Maxim's decisions.

## Findings

### BF1 BLOCKER: Q2 is already answered by a Maxim row with a written trigger

`person_valence_DRAFT.md::§3 Q2` asks the joint review to "take up the Rescorla–Wagner follow-up for the positive
namespace … and name its trigger". Maxim has already named it. `Maxim b7380ee7:docs/plans/bio_faithful_roadmap.md`
§"NAc + CausalLink" says per-link RW is already Earned ("ΔV = α(R−V), novelty-adaptive α; `last_rpe` = true
single-trial RPE"). It also carries the gap row **"Compound-cue competition (ΣV in R-W) | OPEN | Becomes EARN if
multi-cue contexts (several entities sharing an outcome) show mis-attribution in a pre-registered probe."** That is
Q2's mechanism (cues competing for one outcome) and Q2's trigger, word for word. The draft's §2 search terms (relief,
`CauseRef`, cause rows, satiation, relief store) could not have found it.

*Failure scenario:* filed as written, the ask repeats the error of the earlier public ask: it asks Maxim for a
trigger Maxim's living bio roadmap already states. Maxim's reply is "see the ΣV row". Worse, the draft never offers
the one thing Maxim lacks, a multi-cue probe, though the fire drill (person, bucket, doorway, one relief) is exactly
"several entities sharing an outcome".

*Fix (verified: `git show b7380ee7:docs/plans/bio_faithful_roadmap.md`, lines 20–28):* turn Q2 into a citation plus
a question to that row. Ask whether the ΣV row's trigger covers the cause namespace §3.4 adds, beside the
action-keyed links it was written for. Then ask whether the probe has to be a Maxim experiment (a cradle multi-cue
probe, pre-registered on Maxim's side), given that game runs never go on Maxim's ledger, or whether an Overdrive
replay can serve as the evidence that fires it. Also say how the ΣV row relates to GL2b(iii)'s follow-up issue,
since §3.4 and the roadmap now describe one gap in two places.

### BF2 BLOCKER: Q5 misreads G16, and leaves out the two kinds Maxim would actually assign

`§3 Q5` says: "Under G16, it must count as `experienced`, not `apparatus`. A scripted rescue is a scripted agent's
act, not the harness's." At `b7380ee7`, three things in Maxim cut against that reading:

1. **G16's own precedent counts scripted agents as apparatus.** `DECISIONS.md` G16 and `autonomic_layer.md` §3.1.4
   list "Exp 52's mother feed (`simulation/cradle_mother.py::reactive_mother_tick`)" and "Exp 56's teacher feed" as
   `apparatus`. The cradle mother *is* a scripted caregiver agent. "A scripted agent's act is not the harness's" is
   therefore an argument **against** G16's scope, not a reading of it.
2. **Maxim's existing path for another actor's act is `narrated`.** `autonomic_layer.md` §3.4 names
   `simulation/tools.py::OrchestratorActorTool` (`source_entity`, `source_affordance`) as a cause-passing caller
   and says "the actor path is narrated, §3.1.4", and §3.1.4 stamps `OrchestratorActorTool` records "`narrated`,
   never `experienced`". Overdrive's own bridge accepts calls from that tool (`src/simcore/adapters/sem/bridge.py`,
   the comment above `_TARGET_RULE`). Q5 never mentions the narrated kind.
3. **Another agent's out-of-band relief lands as "Recovery", which pays nothing.** §3.5 defines Recovery as "a
   latch clears with `cause` None … recorded and pays **no** credit unless an arm declares it". The out-of-band
   join (§3.1.4, "Out-of-band path") attaches a cause only through `CauseRef.cause_pid`, the agent's **own**
   invocation's pid. So under the plan as written, a player who douses the fire produces Recovery (no cause, no
   credit) for the vendor. Nothing in the plan lets it count as `experienced` relief with a cause.

The draft also misses useful evidence in Maxim's own text: §3.4's example of a positive entity cause is "(blanket,
**mother**, food)", but the only mother Maxim has built is classified `apparatus` and "delivers **nothing**"
(§3.5, "Narrated and apparatus satiation"). Maxim's canonical example of a person causing relief is excluded by its
own decision.

*Failure scenario:* filed as written, Maxim's reviewers answer from G16 and §3.5 that a scripted agent's feed is
apparatus and that another agent's out-of-band relief is Recovery. Overdrive then looks as if it had not read the
decision it cites. Under CLAUDE.md's pushback rule, that is the worst way to argue against a recorded decision.

*Fix (unverified as wording; the facts verified by `git show` of `DECISIONS.md` lines 667–672 and
`autonomic_layer.md` §3.1.4, §3.4 and §3.5):* recast Q5 as an explicit pushback that names G16's scope, the
narrated stamp on the actor path and §3.5's Recovery rule as the decisions argued against. The evidence is
Overdrive's own: G16 defines apparatus as "harness writes to a drive", and Overdrive's agents never write a drive,
because relief reaches the vendor's sensor through physics. Ask where that case falls among the four provenance
kinds plus Recovery, and whether a cause can attach out of band to an act that is not the sufferer's own invocation.
State which Maxim path an Overdrive scripted agent's act takes today (its own NPC tool, or `OrchestratorActorTool`).

### BF3 BLOCKER: the search missed Maxim's one earned mechanism for relief another agent caused

§2 and Q3 treat "which store holds relief a person caused" as open between `percept_valences` and the relief store.
Maxim already has a live, earned answer for one case. `Maxim b7380ee7:src/maxim/decisions/nac.py::NAc.credit_operant_reward`:
"an environmental reward the agent did NOT cause … (e.g. a mother feeding the infant *because* it oriented toward
her) reinforces the agent's own most-recent action on the `_cluster_reward_bias` action-selection surface". Exp 52's
row (T1-9, `behavioral_graduation_candidates.md`) is RE-VALIDATED on it. `deferred/cradle_mother.md` says the design
deliberately does not credit the caregiver ("`_drive_potential_diff` … deliberately excludes caregiver
`target_effect` so a caregiver's policy isn't credited by the recipient's relief"). And `roadmap_1_4.md` §Phase 5
says the relief store must "Front-gate against `credit_operant_reward` (teacher)".

So Maxim's one validated treatment of person-caused relief credits *what the recipient did that brought help*
(operant), not *who brought it* (Pavlovian value of the person). Both are real in biology, and Exp 52 chose the
first. That is the most relevant prior art for this ask, and the draft does not mention it.

*Failure scenario:* the public ask frames person-caused relief as having no home, when Maxim has a graduated
mechanism and a roadmap line that front-gates the relief store against it. This is the same class of error as the
corrected earlier ask (missing what `src/` already has). Maxim would reasonably answer "use the operant path", which
values the vendor's own call for help, not the player.

*Fix (verified: `git show b7380ee7:src/maxim/decisions/nac.py`, lines 2934–2958; `roadmap_1_4.md`, lines 378–379;
`deferred/cradle_mother.md`, line 17):* add `credit_operant_reward` to §2 as a third existing home. In Q3, ask whether
Overdrive's R6 claim (value for the person) is distinct from the operant claim Exp 52 earned (value for the
recipient's own act), and whether the joint review's front-gate against `credit_operant_reward` decides that
distinction or leaves it open.

### BF4 SHOULD-FIX: Q3 misreads the no-second-store rule's scope, and misses the real gap in §3.4

Q3 says the §3.4 positive rows and option B's relief store are "two homes for one positive value, against the
no-second-store rule". In `roadmap_1_4.md` §Phase 5, the rule applies to **relief stores**, the world-keyed or
situation-keyed positive writes (fear_learning's Exp A, coding_world C3's reserved sign). `percept_valences` already
exists (Wire 2, `NAc.record_percept_valence`). Biology also keeps cue (CS) value apart from context value, so two
maps are not a violation in themselves.

The defect Q3 brushes against is real and sharper. The writer §3.4 names, `create_percept_valence_subscriber`, is a
**PainBus** callback (`proprioception/pain_bus.py::_on_pain`, subscribed at line 832). A satiation or relief is not
a `PainSignal`. Option B emits nothing but the store's input, and option A emits a `Reaction` on `reaction_bus`. So
under every routing in §3.5's table, §3.4's positive cause row has no producer path. Nothing in the plan writes it.

*Failure scenario:* Maxim answers the "no second store" charge by saying the rule covers relief stores only. The
real hole (a promised positive row with no writer under A, B or C) never gets asked.

*Fix (verified by reading `pain_bus.py` lines 489–580 and 832, and the §3.5 routing table):* drop the rule charge.
Ask instead which delivery path writes §3.4's positive cause row under each routing option, and what keys the
expectation that turns that delivery into a prediction error. Keep the draft's sound point that a cluster-keyed
expectation predicts help by place, not by person.

### BF5 SHOULD-FIX: Q2's Rescorla–Wagner claim is wrong as stated

Q2 says cue competition means "the person who put out the fire wins credit over the bucket and the doorway". Under
RW with a summed error (ΔVᵢ = αᵢβ(λ − ΣV)), credit on one trial splits by salience among the cues present. A cue
gains more only by predicting the outcome better *across trials* (relative validity, Wagner et al. 1968). Blocking
(Kamin) needs one cue trained first. If the player always douses with the bucket, and the doorway is always there
too, the three cues are perfectly confounded, and RW gives the person no edge. Associative learning also does not
compute agency ("who did it").

*Failure scenario:* Maxim's bio lens rejects the premise. Or worse, it accepts it, Overdrive builds the scenario, the
bucket ties with the player, and the result is read as Maxim failing when the design never separated the cues.

*Fix (unverified; textbook RW):* state the condition. The person wins only where the person's presence varies apart
from the other cues across trials (the same player with different tools and doorways, other people present without
helping). Scenario design is Overdrive's obligation, and the draft should say so.

### BF6 SHOULD-FIX: Q2 runs into a §3.4 invariant without naming it

§3.4 ends: "that a bystander never becomes a cause stays an invariant." With cue competition on *perceived* cues
(Q2's ask), a person who stands by at relief offset does acquire some value. That matches biology: cues present at
pain offset gain positive value (Tanimoto, Heisenberg & Gerber 2004, which §3.5 cites). Q2 therefore asks Maxim to
relax a stated invariant, and does not say so.

*Failure scenario:* the joint review answers Q2 "yes", then finds it breaks an invariant, and the item goes back
round. Or the review keeps the invariant, and Q2's answer is meaningless, because oracle attribution is the only way
to hold it.

*Fix (unverified):* name the invariant in Q2 and argue it under CLAUDE.md's pushback rule. The invariant is right
for oracle rows and wrong for learned cue value, so it should be scoped to the oracle rows.

### BF7 SHOULD-FIX: §4 overstates what Overdrive's membrane can carry

§4 says "our membrane can carry a cause, because the intent log names each act's `actor_id`". At `2c644ed`:

- `src/simcore/core/intents.py::LogRecord.actor_id` is a u32 ordering key for **who issued an intent**. Nothing maps
  it to a Maxim `Entity` name or a `CauseRef`, and nothing in `src/simcore/adapters/sem/` emits a cause.
- The vendor's relief is a later drop in heat flux. Linking it to one intent needs an attribution rule (a
  counterfactual replay without the intent, or a contact rule), and none exists. A fire that burns out also drops
  the flux.
- The bridge-driven path doesn't log records today (`bridge.py`, the `TEMPORARY(phase1/agents)` marker: "the records
  aren't logged (a bridge-driven session can't be replayed)").
- §4's promised "passing test that the membrane hands Maxim the relief and the cue" needs a **cue**: a percept of the
  person, built from cells, light or sound. Overdrive has no sensor for another agent. R6 assigns that half to us,
  and it isn't built.

*Failure scenario:* Maxim plans around an Overdrive oracle arm and a stimulus test that cannot be built as described.
The future-bar rule's evidence (a passing membrane test) is then promised against a sensor that doesn't exist.

*Fix (verified by reading `intents.py` lines 167–210 and `bridge.py` lines 107–200):* change "can carry" to "could
carry, once built", and list what's missing: the actor-to-entity mapping, the attribution rule, record logging on
the bridge path, and a sensor that perceives a person.

### BF8 SHOULD-FIX: relief is presented as the only route to valuing a person, with no divergence named

§1 states the aim as "a person is the most important thing Maxim values", and every question routes person value
through relief the person caused. That is the secondary-drive ("cupboard love") account of attachment, which
Harlow's contact-comfort studies (1958) and Bowlby's attachment theory (1969) showed is not sufficient. Infants
prefer a non-feeding cloth surrogate. Social preference also starts from an innate prior toward conspecifics and
faces. Maxim's analog of that prior is `default_network/behaviors/social.py::SocialAttention` (innate attention to
people and faces), which the draft cites only as a tracker.

*Failure scenario:* Maxim's bio lens reads the aim and the mechanism as mismatched. Or nobody flags it, and the game
tests "relief conditions value to a person" while claiming to test "how Maxim values people".

*Fix (literature from memory, unverified against the papers here):* keep the narrow scope, but state it as a
divergence in Maxim's vocabulary (`bio_faithful_roadmap.md`: EARN, ANALOG, OPEN). Relief-caused value is one route.
Innate social priors and contact or proximity reward are not asked about, and are OPEN.

### BF9 SHOULD-FIX: the venue is a recommendation, not a decided review

`roadmap_1_4.md` §Phase 5, the *Producer* note: "The recommendation is one joint four-lens review covering producer
and store … that is an owner decision at GL2c's start." GL2c has not started (`autonomic_layer.md` status line) and
waits for the fence. The draft's header reads as if the joint review exists. It names no filing form and no
fallback if the owner splits the reviews. Q1 (an individual's key from perception) is a perception question that an
autonomic review can only answer "in scope or trigger". That is fine, but it should go on to OD-C16, not wait there.

*Failure scenario:* the questions are filed against a review that may never be convened. If the owner chooses
separate reviews, Q1 to Q5 land nowhere.

*Fix (unverified as process; the quote verified at `roadmap_1_4.md` lines 387–391):* say "if held", name the filing
form (an issue on `autonomic_layer.md` §3.4 and §3.5, for GL2c's start), and give a fallback: GL2c's own review, or
the relief store's.

### BF10 SHOULD-FIX: two more search misses, trust and per-track state

- **Learned trust in a specific other.** `social_referencing.md` §6 and §7 and `foreign_advice_layer.md` plan
  `trust(source)`, a learned value keyed to one advice source ("Failure lowers `trust(source)`"; "Each consulted
  entry's outcome is recorded locally, where it drives learned trust"). For the LLM source, trust is frozen. Q4 lists
  "trusting the person" as an observable, and Maxim already plans the nearest mechanism. Cite it, or drop "trusting".
- **Per-individual state within an encounter.** `SocialAttention` keeps `_person_dwell` and habituation per
  `track_id`, and `attention/salience_map.py` reads novelty per `track_id`. Item 8 ("nothing found keys a value to an
  individual across encounters") is true, but it should add that a per-track key exists within an encounter and is
  lost when the track is lost. That is exactly the gap OD-C16 has to argue.

*Failure scenario:* each is a "Maxim already has X" reply, which costs credibility on a public ask.

*Fix (verified by `git show` of the three files):* cite both, and list in §2 the extra terms searched (trust,
attachment, caregiver, `track_id`, `credit_operant_reward`, ΣV).

### BF11 NIT: §2 item 5 states a recommendation as a fact

"A satiation is delivered as a prediction error against the store's expectation" appears in §3.5 under
"**Intensity and expectation, inputs to GL2c's joint review**" (SF-4), so it is a recommendation, not a decision.
Write "is proposed to be delivered".

### BF12 NIT: Q1 should give the key's real source

The cause key is `Entity.name` (`embodiment/body.py` publishes `entity_name: entity.name`), and
`NAc.record_percept_valence` documents it as class grain ("a dragon … carries elevated aversion for *all* dragon
percepts"). The grain therefore follows how the world names entities. Saying so heads off the reply "just name each
person uniquely", which hands Maxim the identity oracle Q1 already rejects.

## Biology checked

- Schultz, Dayan & Montague 1997 (reward as prediction error): cited correctly, as Maxim cites it.
- Namburi et al. 2015 (separate positive and negative BLA populations): cited correctly, for keeping the namespaces
  apart.
- RW and Kamin blocking: the mechanism is right, but the conclusion drawn from it is wrong (BF5).
- Relief learning (Tanimoto et al. 2004): supports the draft's direction, and collides with an invariant (BF6).
- Attachment: missing (BF8).

## Verdict

**File after folds.** BF1, BF2 and BF3 must fold before the draft goes to the Maxim repo. Each one is a public
statement Maxim can answer by quoting its own tree. BF4 to BF10 should fold in the same pass, because they change
what the questions ask. The draft's core is sound and well aimed: the oracle-versus-perceived split, the
class-versus-individual grain, and the missing approach reader. Its honesty about Overdrive's side needs BF7.
