# Slice 2 build, O199 fix pass, round 1: Architecture and Bio-faithful integration

Reader: one independent reviewer holding two lenses, Architecture and Bio-faithful integration (`docs/code_review.md`).
Diff: `git diff 5efc895 302b0c1 -- spikes/slice2 tests/test_playtest_logs.py docs/plans/slice2.md
docs/design/reviews/slice2_build/playtests.md docs/lessons docs/design/decisions`, and the messages of 994de1d, f08cbfc,
93ad3ff and 302b0c1 read as claims. The merge commits in the range (main's SEM 5a) are not reviewed here.

Method: an export of 302b0c1 (`git archive`, excluding the sealed paths) under `<scratchpad>/review-arch/x`, the
worktree's `.venv`, `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`, HOME and the XDG directories in
`<scratchpad>/review-arch/home`. Probes are scripts in `<scratchpad>/review-arch/probes` run against the export; nothing
in the worktree was written but this file. `tests/test_slice2_{nav,ai_server,npc,sim_vendor,intents,config}.py`:
239 passed, 3 skipped (the nav floor sweep, tier-gated by `MAXIM_OVERDRIVE_ALL_TIERS`). Maxim read at `origin/main`
fb34a4b0d with `git grep` only; nothing fetched.

**Counts: 0 BLOCKER, 4 SHOULD-FIX (AR1, BF1, BF2, BF3), 6 NIT.**

## Findings

### AR1 SHOULD-FIX `spikes/slice2/tests/test_slice2_sim_vendor.py::test_from_a_grown_fire_the_vendor_flees_unpinned_until_the_flux_falls_then_watches`: the dumpster case, session 1's headline vendor bug, is green for the reason playtests.md calls a defect

The `[dumpster]` case is the regression test for session 1's vendor, which stood pinned beside the burning dumpster.
It asserts the vendor flees, then watches, with the flux on its chest under `flee_exit_flux_w_m2` at the end. Probe
(`dumpster_case.py`: the test's own set-up, 300 ticks, then the gap from the vendor to the fire's footprint):

| Fire | Vendor ends at | Gap to the fire | Fire's power | Flux read at the chest |
|---|---|---|---|---|
| stall | (7.54, 2.11) | 3.14 m | 415 kW | 808 W/m² |
| dumpster | (4.82, 2.83) | **1.44 m** | 412 kW | **0 W/m²** |
| crate | (3.59, 1.53) | 2.64 m | 296 kW | 728 W/m² |

The dumpster case passes because the stall's counter cuts the single centroid-to-chest ray, so flee ends 1.44 m from
a 412 kW fire. The probe started from the stall with the dumpster burning and the vendor stopped in the same shadow,
at (4.84, 2.82). `playtests.md` ("A finding the fix pass exposed, not fixed") and the commit message both name this,
with the unshielded figure, 2.5 kW/m². The test doesn't name it. Its comment reads "stops only once the flux on it is
under the exit threshold", which is literally true, and nothing in `spikes/slice2/tests` mentions the counter, the
shielding or an xfail (`grep -i "counter\|shield\|shadow\|xfail"`: no hits).

Failure scenario: the verdict note, or the session that fixes the radiation's single ray, reads a green `[dumpster]`
case as "the vendor now flees the dumpster". When the ray is fixed, the case may go red or move. Nobody will know
whether that change is the fix working or a regression, because no assertion holds the defect. CLAUDE.md: "Known-broken
behaviour gets a strict red gate". This is a validation miss in spike physics, which the rules allow to ship as a
named gap. But the test that encodes the outcome has to say so.

The same finding also shows something structural. The vendor's one danger is modelled three ways: flee reads the
sensed flux (shielded by one ray), the route's danger reads distance from the fire's footprint (`danger_m`), and the
refuge choice reads distance from each refuge to the fires. Only the first is a percept, and it is the one that ends
the flee here.

Fix (unverified): in the `[dumpster]` case, assert what the defect produces (the end gap under 1.5 m with the read flux
under 1 W/m²), with a comment citing playtests.md. Alternatively, add a strict xfail beside it on a bar written from
the unshielded law, naming the verdict item that fixes it.

### AR2 NIT `spikes/slice2/slice2_server/hearing.py::record`, `metrics.py::said_to`: the log holds "the AI heard" twice, and nothing checks the two agree

A say `to: ai` carries `heard`, and when it is true an `ask` follows. `metrics` reports both: "heard the player N
times" counts the asks replayed (the `ai_heard` event in `Observer`), and "said: to the ai X (Y heard)" counts `heard`.
The server always writes them together, but no reader checks it. Neither `logbook.read` nor `metrics` pairs an `ask`
with a heard say (`grep -n "ask" slice2_server/logbook.py`: none). A log edited or written by a buggy server, with
`{"type":"say","to":"ai","heard":true}` and no ask, replays MATCH and reports two different numbers for one fact.
Fix (unverified): derive one count from the other in `metrics`, or have the reader refuse an unpaired record.

### AR3 NIT `docs/design/decisions/boundaries/O196-*.md`, `spikes/slice2/godot/scripts/main.gd::_on_message`: O196's mechanism sentence is stale, and the client gets the same fact twice

O196 says the client shows "AI heard: …" "when the server's `ai_heard` event arrives (`main.gd::_show_heard`)". At
302b0c1 the display comes from the new `heard` message. The `ai_heard` event is still sent (`sim.py::_take`) and only
logged as JSON, and O199 doesn't say it replaces that sentence. One say to the AI now puts two lines in the client's
event list: `_log_event(shown)` and the event's JSON. Fix: a line in O199 (or the playtests record) noting the
mechanism moved. Optionally, stop sending `ai_heard` to the client.

### AR4 NIT `spikes/slice2/slice2_server/nav.py::DANGER_COST`, `::LOOKAHEAD`: behaviour tunables in code

`danger_m` is in `npc.yaml`, but how much a detour round a fire is worth (`DANGER_COST`, "a detour of up to 1.2 m a
square") is a module constant. The tuning method ("one change per play session") records its changes through the data
files the log's header carries. A change to `DANGER_COST` would show only as a rules bump. CLAUDE.md: "Tunables live
in `data/` YAML, not code."

### AR5 NIT `spikes/slice2/slice2_server/nav.py::Nav.waypoint`: the no-route fallback is session 1's straight steering, silently

With no reached square near the body, `waypoint` falls back to `_straight`, the steering that pinned the vendor, and
emits nothing. On the shipped path it is reached only from a goal square: `Sim.__init__` now checks the stall and both
refuges are standable, and slice 2 adds no solids at runtime. If an edit or a future object makes a refuge unreachable,
the vendor silently reverts to session 1's behaviour. Fix (unverified): emit an event when the fallback is taken
outside a goal square, so a session's metrics can count it.

### AR6 NIT `spikes/slice2/slice2_server/server.py::Server._hear`, `npc.py::Perception.state`: implicit roles

`_hear` takes `heard.heard and heard.ask is None` to mean "the vendor heard"; branching on `said.to` would say so.
`Perception.state` is the tree's own state from the last tick, which is memory, not something perceived. It works, but
it puts the hysteresis memory inside the oracle percepts record.

### BF1 SHOULD-FIX `spikes/slice2/slice2_server/hearing.py::in_range`, `docs/plans/slice2.md` §3.4: the addressee-filtered speech model is stated as the design, not named as a divergence from Overdrive's own speech contract

What the code does: a say reaches only the listener the player named (`to`). "No one else hears them"
(`hearing.py`'s docstring), however near they are. Plan §3.4: "it reaches that listener within its own range only".

What Overdrive's design says:
- `npcs_and_sem.md` §5.2: speech is "logged, as a world input other actors perceive: replay must reproduce who heard
  what". Another NPC "hears it through a B-13 sound channel".
- `boundaries.md` §4.4 (B-13): percepts come only through physical channels at the perceiver.
- The `speak` kind carries the text and nothing about an addressee.

In that design the words reach everyone in earshot, and each listener decides whether it was addressed. The slice
turns this around: the player's UI decides, and the other listener receives nothing.

That is a reasonable slice simplification. Sound is out of slice 2 (plan §3.3), and O199 is the owner's ruling. But
nothing calls it a simplification. No ANALOG tag, no pointer to §5.2 or B-13 in `hearing.py` or plan §3.4, and O199
routes only "the Maxim side of the addressee question" onward.

Failure scenario: the player stands 1.0 m from the camera and 1.5 m from the vendor, with the Tab toggle on "vendor",
and says "AI, spray the stall". The AI's microphone is in range, and in Overdrive's design it would hear and could
judge itself addressed. Here it gets nothing: the log says `to: vendor, heard: true`, and the vendor's voice answers a
request it can't act on. If the verdict reads "the player names the listener" as the validated model, it carries an
addressee field into the protocol step (`speak`) with no design review against §5.2.

The game's evidence also bears on Overdrive's own contract, not only on Maxim. Neither the `speak` kind nor any NPC
side says who decides "was I addressed". That question belongs in the speech contract's one owner (`npcs_and_sem.md`
§5.2), and nothing routes it there.

Fix (unverified): one sentence in `hearing.py` and in plan §3.4 naming the divergence (addressee chosen by the
player's UI where the design has physical delivery and the listener deciding), with a pointer to §5.2 and B-13. Then
record the game-side question (does `speak` carry an addressee hint, and who decides being addressed) where this lane
may: in the playtests record for the verdict, alongside the Maxim ask. The brief keeps Phase 3 asks out of this lane,
and the verdict is where they go.

### BF2 SHOULD-FIX `docs/design/decisions/boundaries/O199-*.md`, `docs/design/reviews/slice2_build/playtests.md`: the evidence for "an addressee that nothing in the stack decides", including the Maxim search, is not in the tree

O199 and playtests.md rest on "three parallel reviews (session forensics, the talk pipeline's code, and Maxim at
fb34a4b0d)". None of the three is committed: `docs/design/reviews/slice2_build/` holds no session-1 review, and
"addressee" appears in the tree only in O199 and its index row (`git grep -il addressee` over `docs/`, outside
`reviews/`).

The Maxim half matters most. The verdict's Phase 3 ask will have to cite what Maxim's `origin/main` has on the topic
(CLAUDE.md "Search Maxim before proposing to it", B22). The search that found nothing lives only in a session's
scratchpad, which a reboot clears.

My own check at fb34a4b0d: `git grep -il "addressee\|addressed to\|directed_at" origin/main -- src docs` finds only
`docs/bugs/sim_embodiment_followups.md`. Its hit is unrelated: an orchestrator probe "addressed to the AUT as if it were
a human". Nothing turns up in `src/`. Speech-related modules do exist (`embodiment/audio_localization.py`,
`embodiment/percepts.py`, `runtime/loop_perception.py`, by `git grep -l "utterance\|speech_event\|SpeechEvent"`). I did
not read whether any of them carries a speaker-to-listener relation. The ask should check those before it claims
"nothing decides".

Fix: commit the three reports (or the Maxim one at least, with its commit, its search terms and what it found) under
`docs/design/reviews/slice2_build/`, and cite them from playtests.md.

### BF3 SHOULD-FIX `docs/lessons/`: the session's main Maxim-in-games finding has no lesson

Lesson 78 records why week 2's tests missed the unreachable AI: a test at one point is not a sweep. The root cause O199
names is different, and it is a finding about putting Maxim into a game: no layer decides whom speech is addressed to.
Not the client, not Overdrive's `speak` contract, and, by the session's own Maxim review, not Maxim.

Session 1 measured what that gap costs: 8 of 8 lines went to the wrong listener, and the AI was reachable at 0 of 221
floor points. The fix pass then showed the slice could only close it by moving the decision to the player's UI.
CLAUDE.md ("Record lessons as they're learned … in the same commit as the work that taught it") asks for a lesson,
with this evidence and its consequence for Maxim NPCs (each listener needs to judge whether it was addressed, or the
game supplies an addressee). As things stand, the finding lives only in a decision record, which is the wrong home for
evidence that a later pushback to Maxim will cite.

### BF4 NIT `spikes/slice2/slice2_server/npc.py` (module docstring), `nav.py::Nav`: the new oracle reads are unnamed

The docstring lists the vendor's oracle reads as "the fires, the flux and the player's core temperature". The fix pass
adds three more:
- the whole alley's solid occupancy at body height (`Nav` built from `cells.solid`), a floor map the vendor never
  perceives;
- the footprint of every burning fire, whether in its sight or not, for the route's danger band;
- the same footprints for choosing a refuge.

A baked navigation map is normal game practice, and the plan allows the vendor its oracles. Still, under B-13 each read
is an ANALOG divergence ("known without being perceived") and should be listed with the others. That way, when Phase 4
replaces the vendor with a Maxim agent, the list of what it must sense or be given is complete.

## Checked, no finding

- **Root cause vs band-aid.** The hearing fix removes the distance guess rather than retuning it (the old
  `to_camera < to_vendor` is gone; each listener has its own range). The vendor's movement replaces straight steering
  with a field, and the hysteresis is checked in the loader (`config._check_hysteresis`, entry vs exit). Both answer
  O199's list item for item.
- **The refuge choice** (`npc._refuge`, distance from each refuge to the nearest fire, ignoring the vendor's position).
  I suspected it could send the vendor past a fire. Probe `alt_refuge.py`, with the dumpster and crate grown and the
  vendor at the stall: shipped (it chose the end) gives a 9.5 kJ/m² dose and 24 ticks over the entry flux; forcing the
  mouth gives 60.1 kJ/m² and 29 ticks. With the dumpster and crate_far, and with the crate and pallet, the vendor ended
  watching without a second flee. No defect shown.
- **Layering.** Hearing stays in `hearing.py`, and the server only sends the result (`_tell_heard`). Navigation is its
  own module with one job, and the NPC tree calls it through `Way`/`Goal`. Collision's own `body.blocked` is reused
  rather than re-derived (the commit's "vectorised mask disagreed" note bears this out). Data: `hear_range_m`,
  `safe_end_*`, `danger_m`, `flee_exit_flux_w_m2` and `warn_hold_range_m` are in `npc.yaml` with bounds in
  `config.BOUNDS` (except AR4). Sizes: `nav.py` is 213 lines, `Nav` has three public methods.
- **Cost.** `nav.standable` takes 67 ms per recompute on this Mac. A field takes 5.2 ms, a cached `waypoint` 0.5 ms,
  and `update` with no change 0.06 ms. 200 Overdrive strikes from the crate's side triggered no recompute (tick max
  38.5 ms). A burn-away or breakage that does trigger one costs about two-thirds of a 100 ms tick, once. Recorded for
  the Performance lens, not a finding here.
- **Versions.** `WIRE_VERSION` slice2-3 matches all five data files, `net.gd::VERSION` and `wire.py`'s docstring.
  `LOG_VERSION` slice2-log-6 has a new fixture, and log-5 stays among `OLD_FIXTURES`, refused by name. `RULES_VERSION`
  slice2-rules-6 is right: the vendor's movement and hysteresis change the digest. The vendor's `hear_range_m` changes
  no digest (its hearing reaches only its voice), so it needs no rules bump. The bumps are complete.
- **Trust.** `parse_client` refuses a client's `heard`, and `_say` takes a closed `to`. Redaction blanks only `text`,
  keeping `to` and `heard`, closed words that `tests/test_playtest_logs.py::WORDS` lists. That list restates
  `intents.LISTENERS`, but it fails closed: a new listener turns the scan red, not green.
- **Scope.** The branch's own commits (994de1d, f08cbfc, 93ad3ff, 302b0c1) touch no `src/`. All of `src/` in the range
  comes from the main merges. `tests/test_playtest_logs.py` lies outside the brief's file list, but it has been this
  branch's since f576dac and slice 2's logs need it. Lessons and decisions are CLAUDE.md's.
- **Docs honesty.** Plan §3.4 and §3.6 describe the code (2,218 words, under 2,500). playtests.md's fix-pass section
  matches the code and names the shielding finding. The commit's claims about thresholds, refuges, versions and
  standable spots match the tree.
- **Speech never becomes an act.** `test_words_change_no_act` now carries `to` and `heard`, and the sim still ignores a
  say. The AI acts only through the logged `ask`.
