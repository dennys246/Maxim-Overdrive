# OD-C17 mental-map draft: delta round (Bio-faithful integration, Executor, Architecture)

**Commits reviewed:** the fold `93e7e7e` against round 1's `0ffed4c` (`git diff 0ffed4c 93e7e7e`): the draft
`docs/maxim_upstream/mental_map_DRAFT.md`, lesson 70, the OD-C17 row in `docs/roadmap.md`, and the fold table in
`README.md`.
**Maxim commit read:** `ccc57918a`, with `git show` and `git grep` only. Nothing was fetched or run, and Maxim's working
tree was not read. **Overdrive side:** `src/simcore/adapters/sem/bridge.py`, `docs/plans/body_standard_note.md` R2,
O163, and the OD-C11 and OD-C18 rows, all read in this worktree.
**Relay:** the place-map plan is uncommitted. Its content is judged only against the relay that §2 summarises.

Statuses are the reviewer's (O25), set from the tree. The fold table's claims were checked, not adopted.

## Status of round-1 findings

| Finding | Status | Evidence in the tree |
|---|---|---|
| BF1 B | fixed | §2 quotes the 1.2 descope and D45's "Do NOT build allocentric mapping" (verified: `archive/roadmap_1_1_to_1_3.md:592`, `docs/bugs/README.md:143`). Q1 counts it as a reversal and asks whether the carriers will be filled without the world. See DL5 for one gap in how the carrier is described. |
| BF2 S | **open** (partly fixed) | `distance_from_spawn` and the signed offsets are named, but they are attributed to the wrong body (DL1). The author's reason for declining the rest does not hold. `flee` is declared in `src/maxim/_data/components/bodies/minecraft_player.yaml:226` ("retreat to the safe spawn anchor", param-free), and the bridge walks it with `bot.pathfinder.goto(new goals.GoalNearXZ(anchor.x, anchor.z, 2))` at `scripts/minecraft_bridge/index.js:258`. The pathfinder lives in `scripts/`, not `src/`, so a search of `src/` alone could not find it. `mine_block`/`place_block` take absolute `x, y, z` (`minecraft_player.yaml:205–217`). BF2's failure scenario stands: a Minecraft stage that removes `move_to` and offsets but keeps `flee` still has a homing route over the true map. |
| BF3 S | fixed | §3 keeps the pushback, narrowed to E2/T3 and place-keyed recall. |
| BF4 S | fixed | Q1 separates the two reversals from the two extensions, and lesson 70 matches. |
| BF5 S | fixed | Q2 names efference and reafference and their mismatch. §2 cites `place_code.py`'s "path integration from commanded yaw" (verified, lines 25–28) and `last_clamped_axes`, and quotes the whole open question (verified, `retrosplenial_spatial_frames.md:225–227`). |
| BF6 S | fixed | Q2 asks who owns the error. §4 gives the world-side case a data file, an ANALOG tag, a seeded per-NPC stream and a measured size. See DL7 for one contract point. |
| BF7 S | fixed | §4 names `entity_name` and the `structure` target rule (verified: `bridge.py:99,165`, `_TARGET_RULE` at `:115`). The OD-C17 row records the withholding as Overdrive's item. |
| BF8 S | fixed | Q5 assigns no tag and cites the ring-attractor bar. But §4 now misuses ANALOG elsewhere (DL3). |
| BF9 N | fixed | The row no longer says grid cells carry path integration. |
| BF10 N | fixed | The where/how stream is now "optic flow, ego-motion", with no position. |
| BF11 N | fixed | §4: names come from players and NPCs who learned them, never scripted from region ids. |
| BF12 N | fixed | The search terms now include odometry, self-motion, efference, spawn, homing, location and descope. "clamped" is still missing, but `last_clamped_axes` is cited anyway. |
| EX1 B | fixed | §3 asks that oracle-free bind T3 wherever it fires, E2 included, and asks whether T3 fires at E2's design in 1.4. The row keeps the E2 sequencing (T5, relief store). |
| EX2 S | fixed | "Done when" accepts any committed Maxim document and has a branch for a dropped plan. |
| EX3 S | fixed | "No pose on percepts" is gone. §2 states the position oracle and `SITUATION_RANK_ORDER = ("world", "audio")` (verified, `pattern_completer.py:47`). The body attribution is wrong (DL1). |
| EX4 S | fixed; the author's rejection holds | The defect was a misattributed quote, and §2 now quotes §5 verbatim ("Adding a `space` modality changes **EC cluster assignment**", line 184). Asking which rows still bind with no channel is a fair question for a plan that may not take §6 step 2, so declining the proposed rewording holds. |
| EX5 S | fixed | §4 states R2 (verified, `body_standard_note.md:90–94`) and O163 (3)'s end state. "Outside the experiment" is removed. |
| EX6 S | fixed | As BF1. |
| EX7 S | fixed; the author's partial rejection holds | The plan's open question does contain "The retained-axes invariant says commanded, not read-back" (line 226), so citing it as the plan's is accurate. Q2 no longer presents it as the plan's stance. |
| EX8 S | fixed | "1.3.8", "already reconciles" and the relayed E3 claim are gone. Two smaller relay-as-fact phrases remain (DL6). |
| EX9 N | fixed | The row leads with the place-map plan. Lesson 66 is consistent now that the pushback stands. |
| EX10 N | fixed | §2 says "by our reading, `baseline_floors.md`'s `tabular_q`" (verified, lines 28 and 49). |
| AR1 B | fixed | Q2 asks level or events, and what sums the increments between passes. The level/latest-wins description matches `thalamic_relay.md` §5.2. |
| AR2 B | fixed | Q4: "that id is the place identity the plan must earn". |
| AR3 S | fixed | §2 and Q4 cite item (4) (verified, `roadmap_1_4.md:198–203`, under Phase 0 at `:158`). |
| AR4 S | fixed | Q2 lists three carriers and quotes "DISPLACEMENT not elapsed time" (verified). The wording on `efference` is loose (DL4). |
| AR5 S | fixed | Q2 asks whether drift is the receptor's or the body's. §4 makes the world's noise conditional on the answer. |
| AR6 S | **open** (partly fixed) | §4 now states R2's and O163's end state, so the two removal conditions are reconciled. But R2/O163's own shape is still missing from Q4: a body planner restricted to "places the agent knows", and what feeds that restriction (a world-side mask of what the NPC saw, or a channel from Maxim's graph). Q4 offers exit ids, parameterised steps and param-free verbs. A step-5b reader still has no question that tells them how to build R2's end state without the world deciding what the agent remembers. |
| AR7 S | fixed | Q4 asks about E2's pointing response, Q6 asks about the cadence, and §4 names 5b's interim choice (see DL3 on how it is tagged). |
| AR8 S | fixed | The row is cut to a pointer, with the pushback and its sequencing. |
| AR9 N | fixed | The open question is quoted whole. |
| AR10 N | fixed | As EX2. |
| AR11 N | fixed | The venue links #1810. |

**Counts:** 31 fixed (two of them, EX4 and EX7, with the author's rejection judged to hold), 2 open (BF2, AR6),
0 deferred, 0 rejected.

## New findings in the fold's text

No new BLOCKER. 3 SHOULD-FIX, 4 NIT.

### DL1. SHOULD-FIX: §2 attributes `distance_from_spawn` and `move_to` to bench57, which deliberately has neither

**Where:** draft §2 "Code", the "Position is already an oracle" bullet: "The bench57 body's world channel is … (offset_x,
offset_z)", beside `distance_from_spawn`; `move_to {x, z}` is walked by mineflayer's pathfinder …".
**Defect:** at `ccc57918a`, `minecraft_bench57.yaml:21–37` says the world channel is the offsets "and ONLY that", and
that `distance_from_spawn` was **dropped** as a diluting sensor ("Dropping them is the root-cause fix"). Its actions are
the opaque `aff_a..aff_h` under `act`, not `move_to`. `distance_from_spawn` is declared on `minecraft_bench.yaml:64` and
`minecraft_player.yaml:138`. `move_to` is declared on `minecraft_player.yaml:197` and walked at `index.js:203`. Neither
the player YAML nor `index.js` is in §2's search list, though the draft cites what they contain.
**Failure scenario:** Maxim's owner opens bench57, finds the comment that removed `distance_from_spawn`, and discounts
§2's oracle inventory. That is the credibility cost BF12 warned about. Meanwhile the body that does hold
`distance_from_spawn`, `move_to` and `flee` (`minecraft_player`) is never named, so BF2's homing oracle stays invisible
(see BF2, still open).

### DL2. SHOULD-FIX: the header overstates maxim-69's confirmation

**Where:** draft header, "Maxim tree read": "points relayed by that Maxim session on 2026-12-12, which it confirmed this
draft does not misread".
**Defect:** the README records a narrower confirmation: maxim-69 "confirmed the five round-1 questions do not misread
it". The fold rewrote Q1–Q5, added Q6, rewrote the pushback and added relayed scope claims (for example "as relayed it
binds only that plan's own worlds, from 1.5"). Nothing in the tree shows that the folded text was shown to maxim-69.
**Failure scenario:** the issue is filed claiming the relaying session's endorsement of text it never saw. If the
narrowed pushback misreads the plan's oracle-free scope, Maxim's owner meets the error under a "confirmed" label, and
the draft's attribution discipline (which EX8 and the heading correction enforced) is undone in its own header. Either
re-confirm, or say what was confirmed and at which commit.

### DL3. SHOULD-FIX: §4 tags an interim choice ANALOG, against the definition §2 quotes, and commits step 5b without an Overdrive record

**Where:** draft §4: "Until Q4 is answered, step 5b picks its own move surface for OD-C11 and records it as an ANALOG to
revisit then."
**Defect:** §2 quotes Maxim's definition of ANALOG: "implementing the biology is NOT a goal" ("documents the divergence
forever; revisiting requires a new argument", `bio_faithful_roadmap.md:12–13`). Something chosen pending an answer and
meant to be revisited is OPEN by that vocabulary. This is the same misuse BF8 removed from Q5. Separately, the sentence
binds step 5b's move surface. No Overdrive record says so: the OD-C11 row's trigger is "step 5b's movement vocabulary"
and proposes a parameterised `move {forward, turn}`, which item (4) says cannot be selected. Neither R2 nor the OD-C11
row carries this interim rule, so the contract is stated only in an upstream draft. That breaks one owner per contract.
**Failure scenario:** step 5b reads OD-C11 and the body standard, not this draft, and picks `move {forward, turn}` with
no tag. Or it tags it ANALOG, and when the 1.5 answer arrives, Maxim's vocabulary says that revisiting needs "a new
argument". Either way, the promise made to Maxim in §4 is not one Overdrive's own documents keep.

### DL4. NIT: "the relay" means two things, and `efference` was dropped conditionally, not removed

**Where:** Q2's heading ("the relay §5.2") and its body ("an efference copy, which the relay removed"). §2 also says
"removed `efference`".
**Defect:** everywhere else in the draft, "relay" or "relayed" means maxim-69's account of the place-map plan. Here it
means `thalamic_relay.md`. The source also says `efference` is "dropped until a producer exists" (`thalamic_relay.md`,
the `ReceptorClass` comment at about line 671), which names the condition that reopens it.
**Failure scenario:** a Maxim reader takes Q2 to say the place-map plan removed efference, which no relayed point says.
Or they read the efference option as foreclosed, when Maxim's own text says a producer reopens it, and a game body's
commanded move is such a producer.

### DL5. NIT: Q1 describes `SpatialContext` as taking room and zone names; it also takes coordinates "from robot odometry or SEM position sensors"

**Where:** Q1: "`SpatialContext` takes room and zone names".
**Defect:** `memory/spatial.py` documents `SpatialContext` as "from robot odometry, SEM, or campaign scene", with
room/zone and x/y/z/heading fields (D45: "room/zone/x/y/z/heading"). The metric fields are the more direct oracle
carrier.
**Failure scenario:** the first build PR keeps the room/zone fields empty, as Q1 asks, and fills x/y/z/heading from SEM
position sensors as the type's docstring invites. Q1's wording doesn't cover that.

### DL6. NIT: two relayed points sit outside §2's relayed list

**Where:** header "Why now" ("after the vision plan"); §4 "Brings" ("mid-2027 or later, its order").
**Defect:** the fold removed "from mid-2027" and the vision-plan ordering from §2's relayed list, but these two phrases
still assert them. This is EX8's pattern in two smaller places.
**Failure scenario:** the plan's order changes before it is committed, and Overdrive's dates read as Overdrive's claims
about Maxim's schedule.

### DL7. NIT: a per-NPC noise stream needs a derivation that the determinism rule doesn't state

**Where:** §4, "drawn from the world's seeded generator in a stream per NPC, so adding an NPC shifts no other's".
**Defect:** CLAUDE.md's Determinism rule names "one seeded `numpy.random.Generator` owned by `World`". Sequential draws
from one generator are order-dependent, so "adding an NPC shifts no other's" needs streams keyed by NPC identity from
the world's seed. Overdrive's contract says nothing about that today. The draft makes the promise to Maxim ahead of
Overdrive's own owner section.
**Failure scenario:** the build takes "the world's seeded generator" literally and draws in NPC order. Adding an NPC
then shifts every later NPC's drift, and replay can't detect it, which is AR5's scenario. This is a mechanism, so it is
deferred to the build step that adds world-side self-motion error, which should state the keyed derivation in its
owner document.

## What was checked and found sound

The following were verified verbatim at `ccc57918a`:

- the 1.2 descope paragraph and D45's status column;
- `spatial.py`'s "Dormant since 2026-12-05";
- `place_code.py`'s ring-attractor bar;
- `bio_faithful_roadmap.md`'s EARN/ANALOG/OPEN definitions and rows 42 (OPEN) and 87 ("ANALOG for now");
- `roadmap_1_4.md`: E2 MECHANISM-GATED (`:305`), T3 "fires at E2's DESIGN" (`:456`), T5 conditional (`:676`), item (4);
- the retrosplenial §3 quotes, T1–T4, §5's reason and the full open question;
- `SITUATION_RANK_ORDER`;
- `last_clamped_axes`, with one caveat: it records axes the controller clamped before dispatch, which is not quite "a
  motion the hardware did not carry out". This is too small to file.

Overdrive side: `entity_name=self._region`, `_TARGET_RULE`, R2's text and O163 (3) match how §4 quotes them.

The draft is 1,967 words (plan budget 2,500), and lesson 70 is inside its record budget.

**Stop rule:** the fold added no new BLOCKER. The open items (BF2, AR6, DL1–DL3) are SHOULD-FIX text corrections, and
none is a contract BLOCKER.
