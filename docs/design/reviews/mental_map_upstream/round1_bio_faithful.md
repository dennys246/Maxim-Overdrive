# Mental-map upstream draft (OD-C17): Bio-faithful integration review, round 1

**Lens:** Bio-faithful integration (`docs/code_review.md`).
**Reviewed:** `docs/maxim_upstream/mental_map_DRAFT.md` at `0ffed4c`, with lesson 70, the OD-C17 row in
`docs/roadmap.md`, `docs/maxim_upstream/README.md`, and lesson 66.
**Maxim revision read:** `ccc57918a`, via `git show` and `git grep` only; nothing run, nothing fetched. The place-map
plan is uncommitted, so its text was not read; this review judges only how the draft represents it.

## Summary

These §2 facts are correct: D45 (the bridge reads `observations["position"]`, which nothing writes),
`concept_extractor.py:190` (`location`), the dormant `spatial.py`, the pitch-only harness (`minecraft_harness.py:134`),
`_on_captured_frame` with no pose, rows 42 (OPEN) and 87 ("ANALOG for now"), the retrosplenial plan's §3 quotes, its
FUNCTIONAL tag, its triggers, its §5 registry and its commanded-or-achieved open question, and `roadmap_1_4.md:456`
("T3 trigger IS E2's question"). The draft labels the place-map plan as relayed throughout, and it says plainly that the
plan's text was not read.

The draft gets two things wrong. Its search missed Maxim's own **spatial descope decision** and D45's **"Do NOT build
allocentric mapping"**, and both carriers that the first build PR would "fix" are oracle carriers by design (BF1). It
also declares the pathfinder point converged while the Minecraft body still holds a homing-distance sensor and a
retreat-to-spawn action over the pathfinder (BF2, BF3). Its neuroscience is mostly right. Q2's commanded-or-achieved
question is a false choice, because animals use both signals and compare them (BF5). The game's proposed self-motion
percept would act as a perfect odometer unless its noise is designed and tagged (BF6).

Totals: one BLOCKER, seven SHOULD-FIX, four NITs.

## Findings

### BF1. BLOCKER: the search missed the 1.2 spatial descope and D45's "do not build", and the carriers to be "fixed" are oracle carriers

**Where:** §2 "What exists" (D45 bullet) and "Rides on" ("The D45 bridge and the dead `location` key are fixed in the
first build PR"); Q1. Maxim `ccc57918a`: `docs/plans/archive/roadmap_1_1_to_1_3.md` ("Spatial — descoped,
deliberately", about line 592); `docs/bugs/README.md:143` (D45, Status column); `src/maxim/memory/spatial.py:22–41`.

**Defect.** §2 says `archive/` was searched for "spatial". But it doesn't cite the 1.2 decision found there: "The
smallest scientifically meaningful version is **landmark-anchored symbolic location**: `SpatialContext(room/zone)` …
and Minecraft supplies coordinates directly. Allocentric mapping … is a research program". D45's status column is a
recorded stance too: "**Do NOT build allocentric mapping**: the Reachy Mini cannot translate". The draft cites D45
only for the dead bridge. The carriers that the relayed plan "fixes" are built to take world-supplied labels and
positions. D45's first listed fix is "write `position` into percept metadata at the producing seam". `SpatialContext`
is documented as coming "from robot odometry, SEM, or campaign scene", with metric coordinates "from robot odometry or
SEM position sensors", a symbolic `room`/`zone`, and `source: "sem" | "campaign" | "user"`. `ConceptExtractor` reads
`location`, then `room`, as a string concept.

**Failure scenario.** Q1 asks Maxim's owner to record three amendments. The descope and D45's "do not build" are not
among them, so they stand unamended, and two texts govern again: the very failure lesson 70 names. The first build
PR then "fixes" D45 and the `location` key the way their own documents describe, with a position and a room name
written into percepts by the world. That is GPS and a place label at the agent's input, against the plan's own
oracle-free condition. Nobody objects, because no question asks how these keys get filled. Overdrive, as the third
world, would be asked to write `position`/`room` into percepts, which §4's "won't do" refuses, and the conflict
would surface only at integration.

**Fix (unverified):** add the descope and D45's stance to the stances that need an amendment record, and ask in a
question what writes `position`, `location` and `SpatialContext` under oracle-free worlds: the agent's own
path-integrated estimate and learned place nodes, or the world.

### BF2. SHOULD-FIX: the Minecraft body's other spatial oracles are not named

**Where:** §2 ("the Minecraft body's `move_to {x, z}` is walked by mineflayer's pathfinder"); §3 "Converged"; §2
"Worlds" ("live Minecraft with `move_to` and offsets removed"). Maxim `ccc57918a`:
`src/maxim/_data/components/bodies/minecraft_player.yaml:138` (`distance_from_spawn`, a `world`-modality sensor), `:55`
(`y_altitude`), `:222–235` (`flee`: "retreat to the safe spawn anchor", walked by the pathfinder), `:205–217`
(`mine_block`/`place_block` with absolute `x, y, z`); `minecraft_harness.py:132` (`distance_from_spawn`).

**Defect.** `distance_from_spawn` gives the size of the home vector as a sensor reading. In animals, a home vector
is what path integration *computes* (the desert-ant homing literature is the classic case), never something sensed.
`flee` is a hard-wired homing route over the true map. The draft names only `move_to`, and it never says what
"offsets" means, so a reader can't tell whether these channels are covered.

**Failure scenario.** The plan's Minecraft stage removes `move_to` and keeps `distance_from_spawn` and `flee`. Its
E2 (pointing to an unseen landmark), E3 (shortcut) and any return-to-place score can then be met by reading the
sensor or calling `flee`, which measures the body and not the map: lesson 66's confound under another name.

### BF3. SHOULD-FIX: §3 withdraws lesson 66's pushback on the strength of relayed, uncommitted text

**Where:** §3 "Converged: the pathfinder … No pushback is left on that point"; compare §4's last "won't do" and the
header's "relayed" framing.

**Defect.** The draft says elsewhere that the relayed points are not Maxim's decision. Yet §3 closes the one
pushback this draft exists to carry, on the strength of those points. The "Done when" line doesn't require the
oracle-free condition to be recorded.

**Failure scenario.** The sub-plan's paper session narrows "oracle-free" (it keeps `flee`, per BF2, or scores
coordinates only "where practical"). Overdrive's record shows the point as converged, so nobody re-raises it, and
lesson 66 leaves no trace in Maxim. Keep it as a condition to be recorded, with the scope BF1 and BF2 give it
(fix unverified).

### BF4. SHOULD-FIX: Q1 calls two of the three departures reversals, and lesson 70 repeats it

**Where:** Q1; lesson 70 ("departs from three of the deferred plan's §3 stances").

**Defect.** The retrosplenial §3 text reads "Range/position come later, if ever". A persisted position is the
"later" that the deferred plan allowed for, not the reversal of a stance. And a graph whose edges carry a rough
heading and distance is closer to what the human-navigation literature calls a *labelled graph* or *cognitive
graph*: local metric labels on a topology, not a global metric map (Warren and colleagues; Peer et al. 2021, from
memory, citations unverified). That makes "against 'not a metric map'" doubtful. "Not a new bio-system with its own
store" described the transform layer, and the same plan's §6 step 6 already puts place-conditioned recall in the
hippocampus. Whether a "hub-owned" graph is a new bio-system depends on which hub is meant, and that can't be
checked against an uncommitted plan. Only the dropped `space` channel is a clear reversal, and it is the one §5's
registry rests on.

**Failure scenario.** Maxim's owner reads Q1 as a misreading of their own plan. Amendment records are written for
things the deferred plan allowed for, while the real unamended stances in BF1 go unrecorded.

### BF5. SHOULD-FIX: Q2's "achieved or commanded" is a false binary, and the draft gives the deferred plan's question only in part

**Where:** Q2 ("And is it the achieved motion or the commanded one? The retrosplenial plan's retained-axes invariant
says commanded"). Maxim `ccc57918a`: the retrosplenial plan's open questions; `similarity/place_code.py` docstring;
`archive/roadmap_1_1_to_1_3.md` (the microduck paragraph on `last_clamped_axes`).

**Defect.** Animals integrate with both signals. The motor efference copy carries the commanded move; vestibular and
proprioceptive reafference carry the achieved one. A mismatch between them is itself the signal that the move
failed. Passive transport (the efference copy removed) degrades head-direction path integration in rats (Stackman
et al. 2003, from memory). The retrosplenial plan's open question already says "(The retained-axes invariant says
commanded, not read-back; a *memory* key may want achieved instead.)". The draft quotes the first half as the plan's
position. Maxim also has its own material on this that the draft doesn't cite: `place_code.py` names "path
integration from commanded yaw" as part of a head-direction MECHANISM bar, and the archived roadmap records that
`last_clamped_axes`, a commanded-versus-applied divergence, "reaches no learner", with a `PainDetector` comparator
proposed for it.

**Failure scenario.** Maxim answers the binary as asked. "Achieved" throws away the efference copy, and with it the
comparator that tells an NPC its step into a closed door failed. "Commanded" reproduces the draft's own door
failure. Either answer is less faithful than the question should have allowed.

### BF6. SHOULD-FIX: the game's self-motion percept is a perfect odometer unless its noise is designed, sized and tagged

**Where:** §4 "Brings" ("achieved increments with the body's own noise"); the OD-C17 roadmap row ("the divergences
each get an EARN, ANALOG or OPEN tag in the draft").

**Defect.** A simulated body has no noise of its own. The game's motion is deterministic over a 0.1 m walk grid
(`docs/design/tile_and_client.md:162`), and slice 2's kinematics move in fixed steps (from the session notes, not
re-read here). Exact turn and step increments integrate to exact position and heading: a GPS and a compass handed
over in instalments. Real path integration drifts. That drift is why landmark correction exists, and why
head-direction cells re-anchor to visual cues. Any noise the game adds is an authored tunable that sets how hard E2
and E5 are. It needs a named source and a tag (an ANALOG for a sampled error model), a data-file home, World's seeded
generator, and a size derived from measured animal or human path-integration error (B30's rule), not one chosen to
make a bar pass. The draft tags only the A\*, though the roadmap row promises tags for the divergences in the draft.

**Failure scenario.** Overdrive ships noise-free increments, or picks a noise level by feel. E5 (cue conflict) then
can't arise, or is tuned, and an E2 pass in Overdrive measures arithmetic rather than a map. If the noise is too
small, the game's evidence would inflate the very rung it is supposed to test.

### BF7. SHOULD-FIX: Overdrive's own membrane hands NPCs region names today, and §4 doesn't name that channel

**Where:** §4 "Won't do" ("a landmark label as perception"); `src/simcore/adapters/sem/bridge.py:62–100`
(`RegionInstrument` readings carry `entity_name=self._region`) and `:119–165` (the `structure` modulator targets a
region by name).

**Defect.** The world's authored region names reach Maxim today as entity names. Those are place labels.
`RegionInstrument` is declared an ANALOG lab instrument, but §4 doesn't say that region-named entities and modulators
are excluded from a place-map NPC, and it doesn't say which body replaces them.

**Failure scenario.** A place-map NPC receives readings keyed `entity_name="stall"`. E1 and E6 then score recognition
by label, which is the oracle the plan's second condition forbids, and it comes from this repo.

### BF8. SHOULD-FIX: Q5 misuses Maxim's tag vocabulary and skips the head-direction text Maxim already has

**Where:** Q5. Maxim `ccc57918a`: `bio_faithful_roadmap.md:11–15` (gap-intent vocabulary); `place_code.py` docstring.

**Defect.** Maxim's definition: "**ANALOG** — deliberate engineering analog; implementing the biology is NOT a goal
(the tag documents the divergence forever; revisiting requires a new argument)". "ANALOG pending that debate" is
therefore a contradiction; "pending" is what **OPEN** means. Q5 also writes in "(ANALOG)" for the heading estimate,
which is Maxim's decision to make. And it doesn't cite `place_code.py`, which the draft lists as read. That file
already states the head-direction ring attractor and its MECHANISM bar ("bump persistence, path integration from
commanded yaw, and landmark correction, each measured"). That is the bar the skipped attractor would be tagged
against. On the science, Q5's grid-cell sentence is fair: grid cells are established in rodents and recorded in
humans, and their necessity for path integration has evidence on both sides. Disrupted grid cells impaired path
integration in mice (Gil et al. 2018), and place fields survived the loss of grid periodicity (Koenig et al. 2011;
Brandon et al. 2011). All citations from memory, unverified.

**Failure scenario.** The reconciled rows tag grid cells "ANALOG pending …". Read by its own definition, that closes
the door Q5 means to keep open, and a later grid-cell rung has to argue against a tag that was never meant.

### BF9. NIT: the roadmap row this commit edits still states grid cells as the path integrator

**Where:** `docs/roadmap.md` OD-C17 ("path integration, which grid and head-direction cells carry and place cells
read"). This contradicts Q5's "debated". "Place cells read" also leaves out their landmark and boundary inputs.
Failure scenario: a reader of the row takes the contested claim as settled, and the next draft builds on it.

### BF10. NIT: the relayed "where/how … heading and position" is carried without comment

**Where:** §2 "Architecture". Optic flow yields self-motion velocity and heading direction. Position is its
integral, not a visual-stream output. "Where" (Ungerleider and Mishkin) and "how" (Goodale and Milner) are also
different accounts of the dorsal stream. Failure scenario: the sub-plan wires position as a direct visual percept and
skips integration, the state the plan itself calls new.

### BF11. NIT: "spoken place names from … other NPCs" needs its source named

**Where:** §4 "Brings". If scripted speakers name places from region ids, the naming is a teacher signal keyed to
ground truth. That is ecological (caregivers name places), but it is supervision, and E6 scores navigation by a heard
name. Failure scenario: E6's names come from the same ids that score it, and the confound goes undeclared.

### BF12. NIT: the search terms miss the words that would have found BF1, BF2 and BF5

**Where:** §2 "Searched". The list lacks odometry, spawn, home or homing, location, self-motion, efference, clamped
and descope. Every one of them hits a source cited above at `ccc57918a`. Failure scenario: the "searched" line
certifies a search that a reviewer of the filed issue can show was incomplete, which weakens the draft's other
citations.

## What was checked and found sound

- The retrosplenial plan's §3 quotes, FUNCTIONAL tag, T1–T4, the §5 rationale, and its pose and anchor questions.
- D45's mechanism, `concept_extractor.py:190`, `spatial.py`'s dormancy (#1856), and the harness's `look_pitch` with no
  yaw (the body YAML does carry a `turn {degrees}` affordance, an egocentric command, which is fine).
- `roadmap_1_4.md:456`. Row 42 is OPEN and row 87 is "ANALOG for now"; the draft is right that these disagree, and
  row 87 is also a misuse of ANALOG.
- `place_code.py` is FUNCTIONAL (Exp 46). `hybrid_arbitration.md` tags routine action as ANALOG (dorsolateral
  striatum), consistent with "route habits".
- Q2's idiothetic framing (vestibular, proprioceptive, efference; drift corrected by landmarks) is right. Optic flow
  also contributes, and the relayed where/how stream covers it.
- Q4 asks rather than designs, and it notes that an exit needs the world to name exits only the NPC has perceived.
- The draft represents the place-map plan as relayed, not as fact, everywhere except §3's convergence claim (BF3).
