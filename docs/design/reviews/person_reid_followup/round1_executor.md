# Person re-ID follow-up, round 1: Executor

**Lens:** Executor (is each factual claim true against the tree, the issues and Maxim?).
**Change reviewed:** the staged, uncommitted diff on `phase3/person-reid-followup` (`git diff --cached`): new
`docs/maxim_upstream/person_reid_followup_DRAFT.md`, the OD-C16 row in `docs/roadmap.md`, and a row in
`docs/maxim_upstream/README.md`.
**Maxim read:** `24c8c6847` (2026-12-13), with `git show` and `git diff 0dd412e4 24c8c6847` only. Issues #1810, #1967
and #1971 were read with `gh issue view` (read only).

## Verified true

- The probe numbers (0.95, false match 0.027, miss 0, non-twin merge at P = 20 of 0.31, about 0.98 with merge 0.06)
  match `results.md` ("What this is, and isn't, for #1810", item 1) and the posted probe comment.
- `deferred/cross_modal_perception_fabric.md` has no diff between `0dd412e4` and `24c8c6847`. §B (lines 234–258)
  contains no place, landmark or scene, so "no place identity" holds.
- `memory/atl.py` changed in `5097c1cb8` (#1866 PR 1b). `similarity/ec.py` changed one line, the agent-id carrier
  (`5350694cb`, #1227). `ATL.activate_substrate_node`, `EntorhinalCortex.pattern_complete_or_separate` and
  `register_substrate_node` are all still present.
- #1967's body says it "carries #1810's Q2 forward" and "takes over the routing half of #1810's Q3". The 2026-12-13
  comment on #1810 says the same, and says Q1, Q3's measurement half and Q4 onward stand.
- #1971 lists "perception first (place re-identification is person re-identification)" among the place-map plan's
  conditions, and mentions clone nodes for aliased places. Its §4 makes withholding region names Overdrive's item.
- `RegionInstrument.read` sets `entity_name=self._region`, and so does `StructureModulator`'s result.
- O159 says pixels per NPC eye. O162 (Q2) says "Until sight exists, NPCs perceive no appearance."
- The README and roadmap rows match the draft's scope.

## Findings

**EX1 SHOULD-FIX: the structure target rule is misstated.** Location: the draft's Q6 paragraph, "the `structure`
modulator accepts a target only by that name". In `bridge.py`, `StructureModulator.execute` accepts an absent target.
`_is_this_region` accepts a Maxim `Entity` by identity (`target.modulators.get("structure") is self`, not by name), or
a string equal to the region's name under `entity_key`. A namesake Entity is refused. **Failure scenario:** a Maxim
reader checks the cited bridge and finds that an Entity target is matched by object, not by name. The evidence offered
for Q6 then looks careless, and #1971 §4 ("targets a region by it") is the more accurate wording. The defensible claim
is narrower: a string target is matched by the authored name, and `_TARGET_RULE` tells the agent to give "its name".
Fix: unverified.

**EX2 SHOULD-FIX: "breaks the same rule for places today" overstates what NPCs receive.** Location: the Q6
paragraph. `RegionInstrument`'s docstring says it "is not a percept … never an NPC's input". NPC senses "arrive with
the first NPC body". `grep -rn "to_maxim_entity|region_parts|RegionInstrument" src scripts` (outside `bridge.py`)
finds no caller. So today no NPC receives a region name through a reading. **Failure scenario:** the comment tells
Maxim that Overdrive currently leaks place labels to agents, which the bridge's own documentation contradicts. A
reader who checks loses trust in the rest of the Q6 evidence. What is true is that the bridge's shape names regions in
`entity_name`, `Entity.name` and target strings. A place-map NPC built on it would get the label, and the region's
`Entity.name` (`to_maxim_entity`) is Q6's own field, which the draft doesn't mention. Fix: unverified.

**EX3 SHOULD-FIX: the gain point is sent to #1967, which doesn't carry it.** Location: the end of "What the probe
still supports", "goes with Q3's routing half to #1967". I grepped #1967's body and comments for gain, A4, probe and
merge and found nothing relevant. `vision_DRAFT.md` has no such text either. **Failure scenario:** #1810 says the
point moved, #1967 never raises it, and the probe's second finding (the 26 cells where `world`'s A4 gain alone breaks
separation) falls between the two issues. Either it stays on #1810 or a comment on #1967 carries it. Fix: unverified.

**EX4 SHOULD-FIX: "What Overdrive brings is unchanged from #1810 §4, except the source" contradicts the draft's own
first paragraph.** #1810 §4 promised "physical, perceivable features (height, build, clothing colour, voice pitch,
gait) … as readings of the observer's own senses". It also promised a passing test "that the membrane hands Maxim the
features". The draft's opening says "no declared features, no stand-in" (O162). Voice pitch and gait are not
appearance. O162 says nothing about them, and the draft doesn't say whether they're withheld too. **Failure
scenario:** a Maxim reader gets two answers to whether Overdrive will hand feature readings before the receptor
exists. The future-bar evidence test (#1810 §4's membrane test) has silently changed meaning, from features to
pixels. Fix: unverified.

**EX5 SHOULD-FIX: "Done when" is partly false, and it doesn't cover what the comment adds.**
1. "Unchanged from #1810": #1810's body has no "Done when" line (`gh issue view 1810 --json body`, grep for
   done/answered). Neither does `person_reid_DRAFT.md`.
2. The narrowed condition covers only the person questions. The comment's own new questions are not in it: places
   under Q1, Q4, Q5 and Q7 for places, and Q6 extended to places. **Failure scenario:** OD-C16 could be marked done
   while every place question is unanswered, and no other "Done when" tracks them (#1971's doesn't name #1810's
   questions).
3. "The plan that takes the person case" is unnamed. The condition can still be checked, because any answer recorded
   in a Maxim plan counts.

Fix: unverified.

**EX6 NIT: the header misplaces where place codes are.** The header says "§B … has place codes and place-coded
azimuth". Those terms are at lines 84 ("What changed in rev 4", PR #499's place code) and 156 ("Representation"),
both outside §B (lines 234–258). **Failure scenario:** a reader looks in §B and finds neither, and the sentence
misdescribes the search. The posted comment's own sentence ("§B, as written, has no place identity") is correct.

**EX7 NIT: the header's list of what changed since #1810's read is incomplete.** Between `0dd412e4` and `24c8c6847`,
these files from #1810 §2 also changed:
- `agents/memory_agent.py` (+56/−10) and `memory/concept_extractor.py` (item 3)
- `runtime/substrate_proposal.py` (item 4, +17: the `origin=InputSource.SELF` move)
- `similarity/encoder.py` (offline loading)
- `DECISIONS.md` (+36, a #1729 voice-origin decision)

My spot checks found #1810's claims still hold: `memory_agent.py` still defaults the label to `"person"` (lines 295
and 1689), and the `substrate_proposal` change is about origin, not channels. But the header reads as if it lists
every change. **Failure scenario:** the re-check looks complete and isn't. A later reader trusts the list and skips
those files. Fix: name them, or say "others changed; their #1810 claims re-checked". Unverified.

**EX8 NIT: the probe comment's date disagrees between the draft and the roadmap.** The draft says 2026-11-29. The
OD-C16 row says "posted to #1810 on 2026-11-28 (JP13)". GitHub's createdAt is 2026-11-29T00:23:54Z, which is
2026-11-28 at -0700. **Failure scenario:** the two records disagree on one event. Fix: pick one clock in both.
