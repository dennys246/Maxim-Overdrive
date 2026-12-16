# Person re-ID follow-up, round 1: Bio-faithful integration

**Lens:** Bio-faithful integration (the science; labels or oracles handed to an agent; claims held within what the
probe shows). **Reviewed:** the staged, uncommitted change on `phase3/person-reid-followup` (new
`docs/maxim_upstream/person_reid_followup_DRAFT.md`, the OD-C16 row in `docs/roadmap.md`, a row in
`docs/maxim_upstream/README.md`). **Maxim read:** `24c8c6847`, via `git show` only (`deferred/cross_modal_perception_fabric.md`
§B). **Also read:** `person_reid_DRAFT.md`, probe `results.md` and `protocol.md` §7, `mental_map_DRAFT.md`,
O159, O162, `src/simcore/adapters/sem/bridge.py`, and Maxim #1810's and #1967's comments (`gh issue view`, read only).

Verdict: one BLOCKER, five SHOULD-FIX, three NITs. The draft hands no agent a label or oracle, and the
evaluation-side ground truth line is correct. The defects are in how the probe's method is restated, the place
analogy, and two factual claims about Overdrive's own side.

## BLOCKER

**BF1. The merge bar is restated one-sided.** `person_reid_followup_DRAFT.md`, "What the probe still supports":
"we ask that the person threshold be pre-registered ... against a merge rate at a stated population". The probe's
game bar (`protocol.md` §7, owner 2026-11-25) is two-sided: per-person merge ≤ 0.10 **and** miss ≤ 0.20 at P = 20.
The draft calls the method "what carries over", then drops its second half.
*Failure scenario:* Maxim pre-registers a person threshold against merge rate alone. A threshold near 1.0 meets it by
splitting every return into a new person: no merges, no recognition. The vendor never re-identifies the player, and
OD-C15's valence has nothing to attach to. That is the error the original draft's "errors are the point" bullet
(#1810 §4: merges *and* splits) warned against, and the human comparison data (Megreya & Burton 2006) also have both
error kinds. The comment's one substantive ask would steer a pre-registration toward a bar that admits a recogniser
that never recognises anyone. *Fix (unverified):* state the bar as the protocol does, merge and miss at the
stated P, at one threshold.

## SHOULD-FIX

**BF2. The scope of the 0.98 result is dropped, including the condition pixels will be in.** Same paragraph. The
draft gives 0.95 → 0.31 and 0.98 → 0.06, but none of the limits the posted results comment (#1810, 2026-11-28) and
`results.md` "What this is, and isn't" attach to them. The bar was met only at σ_w 0.1, in 10 conditions, and never at
σ_w 0.4. Within a condition it held in 1 to 8 mechanism combinations, so "robustness across the EC's settings is
unsettled". Under clothing stress every cell read row 1 (Stage 1: miss 0.41–0.85, a changed coat outvotes a body).
*Failure scenario:* the comment's premise is that a method carries to an image embedding. Pixel embeddings of people
are dominated by large within-person variance: pose, light, occlusion, and above all clothing. Cloth-changing re-ID is a
standing problem for generic image encoders. That is the probe's stress and σ_w 0.4 regime, where its threshold method
failed. A Maxim reader takes "about 0.98" as the working number for the person path, and the draft never mentions the
regime where it didn't hold. "No number in it binds an image encoder" is true, but the next sentences still present the
number as the evidence. *Fix (unverified):* carry the σ_w 0.1 / never under stress / 1–8 combinations qualifiers in
one clause, or point to the posted comment for them.

**BF3. Q3's measurement half is narrowed to a threshold, and the centroid half is dropped.** #1810 Q3 asked for "a
measured centroid policy ... and a threshold of its own", and it cited Burton et al. 2005 because familiar-face
robustness comes from a learned average over a person's variability, not from a stricter global cut. The follow-up
says Q3's measurement half "stays here", but it then argues only the threshold.
*Failure scenario:* human familiar-face recognition is per-identity tolerance learned from exposure (Burton 2005;
Jenkins et al. 2011, on within-person variability). A single global threshold models unfamiliar matching. A comment
that presents a stricter global threshold as the carried-over method moves Maxim toward the unfamiliar-face regime for
the regulars, the people an NPC should come to know best. With pixels, where within-person variability is large (BF2),
that matters more, not less. *Fix (unverified):* keep the centroid policy beside the threshold, as #1810 Q3 had it.

**BF4. "Place re-identification is person re-identification" is extended without its disanalogies.** "Q1, extended to
places": "a scene's appearance completing into the cluster it formed last time, or separating as somewhere new".
Three disanalogies matter.
(a) §B's mechanism (read at `24c8c6847`, §B) is correspondence by orienting: identity is what is foveated "at
centre". A place is not foveated. It is the surround, so §B's fixed-cardinality, at-centre decision has no
direct place analogue.
(b) Biologically, place identity is not appearance-only. Hippocampal place coding combines self-motion (path
integration) with landmarks. Scene appearance is recognised in parahippocampal and retrosplenial cortex, and aliased
places are told apart by context and path, not by look.
(c) The relayed plan itself (`mental_map_DRAFT.md`: multimodal signatures, a where/how stream, path integration,
clone nodes for aliased places) does not treat a place as an appearance cluster. The draft's own Q4 bullet cites clone
nodes, which disambiguate by graph context, not appearance.
*Failure scenario:* posted as is, the question invites the plan that answers Q1 (§B, a single-modality EC cluster)
to take places as appearance clusters. In Overdrive's aliased-corridor scenes (#1971 §4 promises them), appearance-only
place re-ID merges look-alike corridors by construction, the same way twins merged in the probe. Asking the question is
right. Asking it as "the same decision" leaves those three points out. *Fix (unverified):* ask whether §B covers places
at all given (a), and note (b)/(c) as the reason the place case may differ.

**BF5. "Unchanged from #1810 §4, except the source" keeps what O162 removed.** Last paragraph. #1810 §4 promises
declared body features ("height, build, clothing colour, voice pitch, gait") read as the observer's sense readings,
"beside a passing test that the membrane hands Maxim the features". O162 (via OD-C18) rules no declared appearance and
nothing standing in for it, and the comment's own first paragraph says so ("no declared features, no stand-in").
*Failure scenario:* a Maxim reader takes §4's feature list and its membrane test as still Overdrive's offer and
plans an identity test on handed feature vectors. That is the JP1 "handed, not sensed" route O162 closed. The comment
contradicts itself across its first and last paragraphs. *Fix (unverified):* say which §4 bullets stand (no person
table, continuity only as perceived, observer-chosen attention, oracle baseline as a control, errors expected) and that
the feature list and its membrane test are withdrawn.

**BF6. The `structure` target claim is false as written.** "the `structure` modulator accepts a target only by that
name". `bridge.py::StructureModulator.execute` and `_is_this_region` accept no target at all, or a Maxim `Entity`
whose `structure` modulator is this one (identity, not name), or a string that resolves to the region's name. The
name-bearing channels that really reach an agent are `RegionInstrument.read`'s `entity_name=self._region`,
`to_maxim_entity`'s `Entity(region, ...)` (`Entity.name`), and `_TARGET_RULE`'s "by its name" in the affordance
description. *Failure scenario:* a Maxim maintainer checks "Overdrive's own evidence" against the bridge and finds the
cited mechanism misstated. The Q6 extension, which is sound, loses credibility on its one concrete exhibit. *Fix
(unverified):* name the three channels that are there.

## NIT

**BF7. Sight-only framing of person re-ID.** "a person is re-identified from what an image encoder makes of them".
People are re-identified by voice and gait too, especially at distance or out of view, and §B is cross-modal by design
(its encoder table has `"audio_content"` for identity). O162 rules on appearance, not voice. *Failure scenario:* the
comment narrows #1810 to vision when the plan it questions is about binding across modalities. *Fix (unverified):*
"from what its senses make of them, sight first".

**BF8. Q4 for places omits the biology that points the other way.** The bullet sets "value widens matching"
(absorbing look-alikes) against clone nodes. In rodents, goal locations are over-represented by place fields (Hollup et
al. 2001; Dupret et al. 2010): more resolution near reward, not wider matching. *Failure scenario:* the question frames
Maxim's choice without the evidence most relevant to it, after #1810 Q4 claimed "biology on both sides". Citations
are from memory, unverified here.

**BF9. "Place codes" in the header.** "§B ... has place codes and place-coded azimuth". In the fabric plan, "place
code" is PR #499's population code over bearing (place coding in the labelled-line sense), not spatial place.
*Failure scenario:* a reader of the Overdrive header thinks §B touches spatial place. *Fix (unverified):* "a
population (place) code for bearing".

## Also checked, no finding

- No request hands an agent a label or oracle. Ground-truth person and place ids are kept on the evaluation side, and
  the Q6 extension pushes the right way.
- The probe's figures (0.95: false-match 0.027, miss 0, P = 20 merge 0.31; about 0.98: merge 0.06) match `results.md`
  "What this is, and isn't" item 1 and the posted comment.
- "Q2 and Q3's routing half moved to #1967, as its comment here says" matches the owner-posted comment on #1810.
  However, #1967's text has no mention of the `world`/A4 gain finding, so "goes with Q3's routing half to #1967"
  moves a point that no comment there carries. Under pixels it may also be moot, because a visual receptor is not
  `world`. This is not a science defect. It is flagged for the Wire integrity or Executor lens to check.
- The roadmap and README rows match the draft and state "not posted; the owner decides".
