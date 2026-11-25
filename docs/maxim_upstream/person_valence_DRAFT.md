# Positive value for a person: questions to GL2c's joint review (DRAFT)

**Overdrive ids:** OD-C15, with OD-C16 (`docs/roadmap.md`, Phase 3, tier C). **Venue:** questions to plans Maxim
already has, for the joint four-lens review of GL2c's producer and the relief store that Maxim's owner decides at
GL2c's start (`roadmap_1_4.md` §Phase 5, the relief store's *Producer* note). It is not a new plan: CLAUDE.md's
search rule makes an ask that an existing plan covers a question to that plan. **Maxim tree read:** `origin/main`
`b7380ee7` (2026-11-25). Re-check against a fresh fetch before filing. Nothing here is built in Maxim or claimed for
it.

## 1. What Overdrive wants, and why

Overdrive's owner ruled (slice 2 R6, `docs/design/reviews/slice2/rulings.md`) that the game is a testing ground for
how Maxim assigns positive value to a person: the research aim is that a person is the most important thing Maxim
values (`docs/plans/slice2.md` §9.4). The scenario is concrete. Slice 2 is a fire drill; a vendor NPC values its stall,
and a player can douse the fire beside it or pull the vendor out of the smoke. The question is whether the vendor comes
to value *that player*, because of what the player did, by what it perceived. Slice 2's scripted value table is the
baseline a Maxim NPC is compared with. Game runs never go on Maxim's ledger.

## 2. What Maxim has and plans (searched)

Searched at `b7380ee7`: `docs/plans/` and `DECISIONS.md` for relief, `CauseRef`, cause rows, satiation and the
relief store; `src/maxim` for `CauseRef`, `cause_entity`, `percept_valence`, `relief_store` and `SocialAttention`.

1. **`embodiment/sem.py::CauseRef` is live** (GL2a): `entity` is "the YAML noun of the causing entity", never the
   sufferer. Nothing in `src/` reads it to act; GL2a is record-only (`autonomic_layer.md` status line: GL2a built,
   GL2b and GL2c not started).
2. **Cause-keyed valence rows are planned** (`autonomic_layer.md` §3.4): beside the sufferer rows of
   `proprioception/pain_bus.py::create_percept_valence_subscriber`, a row keyed on the cause, in its own namespace,
   negative at GL2b(iii), and "satiation or relief caused by an entity (blanket, mother, food) → positive, GL2c only".
   Positive rows get their own key so appetitive and aversive values never net (Namburi et al. 2015).
3. **They are rated oracle attribution** (§3.4, re-tiered by GL1's bio-faithful review SF-6): an engineering prior,
   "never cited as learned stimulus valence, in GL5 or in any claim". GL2b(iii)'s PR files a follow-up for
   Rescorla–Wagner updating (prediction error, extinction) on the cause namespace.
4. **No reader is proposed for positive rows** (§3.4): `get_percept_aversions` treats non-negative values as zero, and
   "an approach reader is a separate mechanism that must be earned; it is not proposed".
5. **Routing is open** (§3.5, `DECISIONS.md` G7): option B sends the relief record to roadmap Phase 5's relief store,
   which is keyed by world or situation cluster, and to nothing else; options A and C add a `Reaction`. The store's rule
   is that no second store is ever created. A satiation is delivered as a prediction error against the store's
   expectation for that cluster (§3.5, Schultz 1997).
6. **Harness-made relief delivers nothing** (G16): a teacher's or the cradle mother's feed is `apparatus`
   (`simulation/cradle_mother.py::reactive_mother_tick`).
7. **Cause rows are cradle and `--sim` only** today (§3.4): Minecraft's damage signal carries no source.
8. **Person re-identification has no home** (OD-C16). `default_network/behaviors/social.py::SocialAttention` tracks
   people and faces for attention; nothing found keys a value to an individual across encounters.

The 1.3.5 lane's answer that nothing reads `CauseRef.entity` is true of `src/` today. §3.4 plans a writer keyed on it,
so this draft asks questions of §3.4 and §3.5, not of an empty space.

## 3. The questions

**Q1. Grain: class or individual?** §3.4's cause key is the causing entity's YAML noun, a class. Two people of one
class share one row, so "values the player" becomes "values humans", and a stranger inherits the regard earned by a
friend. Does the cause namespace admit an individual's key, and where does that key come from? If the world hands
it (an entity path, our intent log's `actor_id`), it is the oracle of item 3, applied to identity as well. If
perception makes it, it needs OD-C16's re-identification first. Overdrive's position: an individual's key must come
from perception, and the review should say whether that is in scope or is a trigger.

**Q2. Attribution: can a positive person value ever be learned?** Under item 3, a §3.4 row is never a learned
valence. Overdrive's bar for R6 is a perception-and-learning bar (an NPC senses and learns the regularity), so §3.4
rows as planned can serve Overdrive only as a second baseline, beside the scripted table. Does the joint review take up
the Rescorla–Wagner follow-up for the positive namespace (cues competing by prediction error, so the person who
put out the fire wins credit over the bucket and the doorway) and name its trigger?

**Q3. Home: which store holds relief a person caused?** §3.4 puts positive cause rows in `percept_valences`; §3.5's
option B puts the same relief record in the cluster-keyed relief store "and nothing else". Those are two homes for one
positive value, against the no-second-store rule. And if the expectation that makes delivery a prediction error is
keyed by cluster, help from a person is expected wherever it happened, not from whom. The review should say which
store holds entity-caused relief and what keys its expectation.

**Q4. Reader: what does the value change?** By item 4, a positive row changes no behaviour. Overdrive's test needs
an observable effect: approaching, following, helping or trusting the person. The review should either scope an
approach reader or name the trigger that brings one in, so the value is measurable through what the NPC does.

**Q5. Provenance of another agent's act.** In Overdrive, the player's act reaches the NPC as a change in the world (the
fire's heat drops), not as the NPC's own tool call. So it is out-of-band, and GL2a's record is tool-path only, with
the out-of-band record after the fence. Under G16, it must count as `experienced`, not `apparatus`. A scripted rescue
is a scripted agent's act, not the harness's. The review should say how the out-of-band cause path classifies relief
another agent caused, and when the out-of-band record is expected.

## 4. What Overdrive brings, and what it won't do

- **A world with real other agents.** Relief comes from measured physics (the heat flux on the vendor, its oxygen),
  caused by a player or a scripted agent, and replays are bit-identical (`CLAUDE.md`, Determinism). Unlike
  Minecraft's bridge, our membrane can carry a cause, because the intent log names each act's `actor_id`
  (`src/simcore/core/intents.py`). That is an oracle (Q1, Q2), so it would be used only as a labelled oracle arm,
  never as the claim.
- **A baseline:** slice 2's scripted value table, so a Maxim NPC's regard is compared against a known policy.
- **No workaround here.** Overdrive will not keep its own person-value store and feed it to Maxim. If the review
  defers Q1 to Q4, the R6 test becomes a strict red gate naming this item and its trigger (`CLAUDE.md`, "A future bar is
  tracked"). The gate comes with a passing test that the membrane hands Maxim the relief and the cue.

## 5. Order

OD-C16 (re-identification) needs its own proposal, which must say why `SocialAttention` and the tracker can't carry
it. It is drafted after this one, because Q1's answer decides whether it is needed for R6 at all. This draft is filed
only on Overdrive's owner's go-ahead, as input to GL2c's joint review, through Maxim's process.
