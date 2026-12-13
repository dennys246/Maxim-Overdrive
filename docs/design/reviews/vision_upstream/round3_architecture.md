# OD-C18 vision draft, round 3 (owner-requested): Architecture lens

**Reviewed:** `git diff 4d717f2 36864b0 -- docs/`, the post-delta fold: the draft, the review README's table and
lesson 68. Maxim read at `1e5df996e` only: `substrate_native_orienting.md` (banner, "Phased sequence"),
`docs/plans/README.md`, and `thalamic_relay.md` §9.

**Counts:** 0 BLOCKER, 1 SHOULD-FIX, 3 NIT. All four of my delta findings are fixed.

## Statuses of my delta findings (from the tree at `36864b0`)

| Finding | Status | Reason |
|---|---|---|
| D1 S | **fixed** | Q1 routes the receptor "through the registry rather than a `PerceptSource`". It keeps the motor half on G4's physical trigger and names the phase-level trigger as part of the ask. Q6 says "turns toward people" needs a world-side bearing, "so it serves the Reachy, not the game". §2 names the `PerceptSource` as "the ingress before the registry". |
| D2 S | **fixed** | §4: the ground truth stays "outside the agent: never a record written into it". `apparatus` is named as not applying, with G16's meaning stated correctly. |
| D3 N | **fixed** | §4: "beside `BoundFrame` or as a new version of it". |
| D4 N | **fixed** | Q5 asks which side resamples when the encoder's input size differs. §4 Brings already puts the cost measurement before any resolution is fixed. R3-3 qualifies the premise Q5 now states. |

## New findings in the folded text

### R3-1 (SHOULD-FIX): Q1 puts an offline experiment that needs no robot on a trigger that gates `src/`

**Location:** draft §3 ("P1, which is offline clustering of images and needs no robot") and Q1 ("putting P1 and a
visual receptor ... on the capability trigger ... (GL3.B1 ships)"). Maxim `substrate_native_orienting.md` Phase 2:
"P1 (vision-encoder category clustering on real skier-vs-object *images*, Exp 43 prerequisite, no robot)".

**Defect.** The split pairs two things with different dependencies:
- The receptor needs GL3.B1, because it lives in the registry, which is behind the fence, the resume stage and G8's
  provenance consumer.
- P1 needs none of that. §3 itself says P1 is offline, needs no robot and is an Exp 43 prerequisite, so it is an
  experiment under Maxim's pre-registration process, not a `src/` stage.

Gating P1 on GL3.B1 delays the one piece that could produce evidence now: whether a non-label encoder (Q2's answer)
clusters images usefully. Yet the receptor's design depends on P1's result (which encoder, which geometry).

**Failure scenario.** The owner takes Q1 as written. P1 waits for GL3.B1 behind the fence. When GL3.B1 ships, the
receptor's sub-plan opens with no evidence about the encoder and picks one on paper. P1 then runs and finds that the
chosen self-supervised encoder doesn't separate the game's crate from its canister. Now the receptor's encoder kind,
geometry and persisted stamp need redesigning after review, the churn the header's "paper before code" argument meant to avoid.

**Fix (unverified):** split Q1 in two. P1 becomes an experiment whose only precondition is Q2's answer, through
Maxim's pre-registration. The receptor goes on GL3.B1, with P1's result as an input to its sub-plan.

### R3-2 (NIT): a per-phase trigger is not a new convention in Maxim

**Location:** draft Q1 ("A trigger for one phase of a deferred plan is a new convention in Maxim, so this asks for
that too"). Maxim `docs/plans/README.md`: `archive/roadmap_1_3.md` "Phase 1b is deferred on its trigger";
`hf_hive_repository.md` "Phase 2 ... stays deferred until ..." while Phase 1 revived.

**Defect.** Maxim already defers single phases on their own triggers. Asking for a "new convention" turns a precedent
into a process change Maxim's owner must rule on first.

**Failure scenario.** The issue is triaged as a process proposal and routed to a plans-README rule review. Q1 then
waits on a rule Maxim already applies.

**Fix (unverified):** cite the precedents; drop "new convention".

### R3-3 (NIT): Q5's resampling premise conflicts with Overdrive's own site rule, and "the embedder declares" names the wrong owner

**Location:** draft Q5 ("the embedder declares its eye's resolution and rate ... a host-side resample is a world-side
processing step"). Overdrive `sem_stimuli.md` §0, §1 (stimulus at the receptor's site; pooling is Maxim's; sites are
anatomy the body declares).

**Defect.** Under Overdrive's split, a resolution is a photoreceptor layout: anatomy, declared by the body, as skin
sites and depths are. Rendering, or area-averaging, onto that declared layout is the world computing irradiance at
receptor sites, which is allowed and is not "world-side processing". Resampling to an *encoder's* input size is
pooling, which is Maxim's. Q5's premise merges the two cases. Its owner, "the embedder", also differs from the body
declaration that owns every other site set. **Correction of my own delta round:** I accepted "the embedder declares"
as AR5's fix and didn't check it against `sem_stimuli.md` §1. It should have been "the body declares".

**Failure scenario.** Maxim answers Q5 with "the embedder resamples to the receptor's minimum". Overdrive's renderer
design then treats resolution as a host setting instead of body anatomy. Two NPC bodies with different eyes can't be declared.

**Fix (unverified):** "the body declares its eye's sampling (as it declares other site sets); rendering onto it is the
world's; resampling to an encoder's input is the receptor's pooling".

### R3-4 (NIT): lesson 68 records two lessons in one file

**Location:** `docs/lessons/68-a-frozen-encoder-s-training-signal-is-what-an-agent-can-see.md`, the last two sentences
("The same review round found that a capability can be gated by a second plan ..." and "And before arguing against a
trigger, read every plan a decision re-keyed and every plan it kept").

**Defect.** CLAUDE.md asks for one file per lesson. The second consequence (read the plans a decision kept as well as
those it re-keyed) is unrelated to the title; it generalises DX1 and lesson 44's miss.

**Failure scenario.** A later draft searching the index by title misses the plan-reading rule.

**Fix (unverified):** move the second consequence into its own lesson, or amend the record lesson 44 already holds.

## Checked with no finding

§2's G4 quote matches `1e5df996e`. Q3's placement clause is asked, not stated. §4's wording adds no conflicting
contract. Nothing folded works around Maxim.
