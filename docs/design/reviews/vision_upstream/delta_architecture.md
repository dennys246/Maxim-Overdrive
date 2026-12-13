# OD-C18 vision draft, delta round: Architecture lens

**Reviewed:** `git diff 489f66e 5b28969 -- docs/` (the fold of round 1), the folded `vision_DRAFT.md` and the fold
table in `README.md`. Maxim read at `1e5df996e` only (`git show`): `deferred/substrate_native_orienting.md`
(banner, the EC modalities bullet, "Phased sequence"), `DECISIONS.md` G16 (via `thalamic_relay.md`'s G6
amendment), and the round-1 sources again where a fold cites them.

**Counts:** 0 new BLOCKER, 2 new SHOULD-FIX, 2 new NIT. Round 1: 8 fixed, 2 deferred, 1 rejected, 0 open.

## Statuses of round-1 findings (set by this reader, from the tree)

| Finding | Status | Reason, read from `5b28969` |
|---|---|---|
| AR1 B | **fixed** | Q3 asks for the encoder kind, push or pull, the embedder's public call with no thread of Maxim's own, the cut for an embedder in another process, and pid per frame or per pass. §4's last paragraph names Overdrive's side (the renderer's design) and the two documents it amends. See D3. |
| AR2 B | **fixed** | §2 cites both other plans G4 re-keyed, with their triggers. Q3 goes to placement and Q4 to modality resolution, including the `"vision"` threshold and centroid policy. |
| AR3 S | **fixed** | There is one trigger now (Q1). Q6 asks for a consumer after GL3.B1, and §2 states G8's consumer *of provenance* correctly. |
| AR4 S | **fixed** | §2 says Stage 0c builds the foveal encoder, on the Reachy. Q5 separates the fovea as a receptor parameter from where it points (§B). |
| AR5 S | **fixed** | Q5 proposes that the embedder declares resolution and rate and the receptor sets a minimum and a format, which matches O159. Q3 keeps only the open part of the clock question (pid per frame or per pass). D4 is a residual NIT. |
| AR6 S | **fixed** | Won't-do bars "a depth buffer". Q5 asks where the photometric line falls, between radiance at the eye and a camera response. |
| AR7 S | **fixed** | §4 now promises "bit-identical on one recording environment, the same outcome class across machines and grid spacings", and the last paragraph gives grid independence and the digest lane to the renderer's design. |
| AR8 S | **deferred** | Reason: the contract's owner, the renderer's design, doesn't exist yet, so there is nothing to move the copies into. **Trigger:** the third planning session's renderer design. In that branch, the design becomes the one owner, O159, `creator_content_note.md` §4 and its Q8 row, the roadmap row and draft §4 link to it, and `sem_stimuli.md` §2.2's radiance and `luminance` rows are amended. **Until then:** a `sem_stimuli.md` fold that adds a light row must cite O159. The fold added two restatements, so the move grows while it waits. |
| AR9 S | **deferred** | The interim half is fixed: won't-do now carries O162's "no appearance until sight", with no stand-in classifier, and the roadmap row rechecks when GL3.B1 merges. The strict red gate is deferred because no perception bar exists for it to hold. **Trigger:** the renderer's design writes the first perception bar for sight, and the red gate with its Phase 3 row lands with that bar. |
| AR10 N | **rejected** | My reason, not the author's: the fold no longer proposes amending G4's shared trigger wording. Q1 re-keys `substrate_native_orienting.md`, whose trigger is its own banner, so the multi-site edit the finding counted is no longer proposed. |
| AR11 N | **fixed** | The roadmap row cites `1e5df996e`, links the draft for its asks, and no longer paraphrases them. |

## New findings in the folded text

### D1 (SHOULD-FIX): Q1 re-keys a phase whose way in is the pre-relay `PerceptSource`, which leaves Q3's crossing undecided, and Q6's "turns toward people" consumer needs a bearing the game refuses to send

**Location:** draft Q1 ("re-key the orienting plan's Phase 2 (the visual encoder and `PerceptSource`)"), Q3, Q6
("Phase 2's 'turns toward people'"), §4 won't-do; Maxim `substrate_native_orienting.md` "Phase 2 — sim → hardware,
VISUAL" ("wire the visual `PerceptSource` (bearing → motor loop; category → valuation)") and its banner;
`thalamic_relay.md` §5.1 principle 1, M39.

**Defect.** Three problems with what Q1 asks to re-key:
- **It re-keys a way in, not only an encoder.** Phase 2 as written wires a `PerceptSource`, the pull protocol in
  `simulation/sources.py` (the placement plan's "Depends on"). That design predates GL3 and has no registry, no
  encoder kind and no provenance. Under M39 every percept must enter through the relay. If Phase 2 is re-keyed as
  written, it brings back the ingress Q3 asks Maxim to decide, and Q3 stays unasked in practice.
- **Its consumer needs a world-side bearing.** Phase 2's motor half takes a *bearing* from vision ("bearing → motor
  loop"). On the Reachy that bearing comes from a detector. In the game it would be a person's bearing computed by
  the world, which §4's won't-do bars. So the Q6 candidate "turns toward people" can't be earned on the game body
  without breaking the draft's own rule.
- **It is a phase-level trigger.** The orienting plan has one revive trigger, in its banner. Re-keying one phase of
  one deferred plan creates a trigger at phase level, a structure the plan has nowhere to record. The draft doesn't
  name the edit.

**Failure scenario.** The owner takes Q1 as written. The sub-plan builds Phase 2's visual `PerceptSource` with a
detector bearing and a category embedding, and it ships on the Reachy. For the game to supply evidence it has to
emit a bearing to each person, a world-side reduction, so the game can't take part. The alternative is that M39 lands
at GL3.B1 and finds a new unregistered percept source, so the work is redone through the registry.

**Fix (unverified):** narrow Q1 to P1 and the encoder ("vision-encoder category clustering", Phase 2's first clause),
entering through the registry as Q3 settles it. Name the banner edit (a phase-level trigger line). In Q6, say that
"turns toward people" needs a bearing receptor of its own, which the game can't supply from the world.

### D2 (SHOULD-FIX): calling the game's ground truth `apparatus` misuses a persisted Maxim provenance kind

**Location:** draft §4 Brings ("The ground truth is `apparatus` (G16): an evaluation key, never a training target,
never credit, never on the agent's side"); Maxim G16 as amended into `thalamic_relay.md`'s G6 bullet and §5.2
`ProvenanceKind`.

**Defect.** `apparatus` is a kind stamped on **records written into the agent**: "harness writes to a drive: rescue,
heal, respawn, teacher and mother feeds", which are recorded and never trained on or credited. It is a member of
`ProvenanceKind`, which is persisted per EC node. A key that is "never on the agent's side" has no provenance kind
at all, because nothing in the agent carries it. The draft calls it an agent-side kind and says it never reaches the
agent in the same sentence.

**Failure scenario.** A Maxim reviewer reads that the game's ground truth is `apparatus`. The sub-plan adds a route
that stamps game ground-truth records `apparatus` inside the agent. Now the labels sit in the agent's stores, kept
out only by a credit flag, the label-in-memory leak O159 prevents. Under TR20,
`apparatus` credits "as today" until GL3.B1's credit flag flips; the exclusion waits for it.

**Fix (unverified):** drop the G16 reference. Say that the ground truth is evaluation data held by the harness
outside the agent, with no provenance kind because it never enters.

### D3 (NIT): §4 decides Overdrive's channel shape, which its stated owner hasn't designed

**Location:** draft §4 last paragraph ("the channel beside `BoundFrame`"); roadmap OD-C18.

**Defect.** "Beside `BoundFrame`" is one of two shapes (the other is a new `BoundFrame` version) that the renderer's
design hasn't chosen yet. The paragraph states it as fact in an upstream document that sits outside the
one-owner chain (AR8). Failure: the design picks a versioned `BoundFrame`, and Maxim answers Q3 for a side channel.

**Fix (unverified):** write "a channel the renderer's design chooses, beside or inside `BoundFrame`".

### D4 (NIT): Q5's "minimum" doesn't say who resamples, or against what it is set

**Location:** draft Q5 ("the receptor's contract is a minimum and a format"); O159.

**Defect.** If Maxim sets the minimum to its encoder's input size, AR5's scenario returns: the game either pays a
cost it measured as unaffordable, or resamples on the host. Q5 doesn't ask whether the minimum is set against the
embedders' measured costs (§4 Brings promises Overdrive's) or which side resamples between the declared resolution
and the encoder's input.

**Failure scenario.** The receptor fixes a 224-pixel minimum before Overdrive's cost measurement exists. The game's
measured budget is lower, and the conflict surfaces only after both designs are frozen.

**Fix (unverified):** add to Q5 "set against the embedders' measured costs; resampling to the encoder's input is the
receptor's".

## Checked with no finding

Q3's thread clause answers AR1's scenario (`sem_stimuli.md` §4.4). §2's orienting quotes and "G4 did not re-key it"
are accurate at `1e5df996e`. "Done when" leaves a decline path. Nothing proposes working around Maxim.
