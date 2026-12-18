# Slice 2 build, week 2, delta round 1: all six lenses

Reader: one delta reviewer across Executor, Architecture, Wire integrity, Client and rendering, Determinism and
replay, Physics and resolution (`docs/code_review.md`, step 5). Diff: the folds, `git diff 1aec19c 9c5b4bc -- .
':!docs/design/reviews'` (5bb008f and 9c5b4bc); bfb5665 merges main and touches nothing of the slice. Statuses below
are read from the tree at bfb5665, not from the fold messages.

Method: an export of HEAD (`git archive`) under `<scratchpad>/delta/export`, the worktree's `.venv`,
`PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`; HOME and the XDG directories moved into `<scratchpad>/delta/home`.
`spikes/slice2/tests` under `MAXIM_OVERDRIVE_ALL_TIERS=1`: **556 passed**. Probes and mutations were edits to the
export only, each restored and compared with `cmp` against the worktree. Godot 4.7.2 captures: see "Captures". Nothing
in the worktree was written but this file.

**Round 1: 54 findings. Fixed 39, open 12, deferred 2, rejected 1. New in this round: 0 BLOCKER, 2 SHOULD-FIX (D2 is
Client SF3 reopened with new evidence), 6 NIT.**

## New findings

### D1 SHOULD-FIX `spikes/slice2/slice2_server/ai.py::scores` and `::decide`: the EX9 fold lets a bare request drive the fan

The fold rounds scores to 1e-9 and makes the threshold "at or over". With the shipped table a fan switch worth nothing
asked for by the player scores `0 - 0.1 (exposure) + 0.3 (heed) = 0.2`, which now reaches `act_threshold` 0.2. Probe
on the shipped path (export, `Sim(config.load())`, player at (7.0, 2.2) under the camera, nothing burning, room and
intake both 20.0 C): `hearing.hear(sim, "turn the fan off please", voice_free=True)` gives `Ask('fan_off',
answered=True)`; on the next tick the AI emits `{"what": "ai", "state": "fan_off", "score": 0.2}` and switches the fan
off. The same probe at 1aec19c (after the 5.2 s start-up wait) leaves the fan on, no `ai` event. With the fan off the
rack warms the room, so a later "fan on" is worth more than zero and is obeyed too: the player now drives the fan by
words alone.

Plan S2-3: "The player is a character in the world who influences the AI, never drives it." `ai.py`'s own docstring:
"a request only adds ``heed`` ... it is never obeyed by construction." EX9 offered two readings and asked the author
to write the intended one as a margin; the fold took the other one and the commit message says only "a sum that
equals the threshold reaches it". `test_a_score_that_sums_to_the_threshold_reaches_it` uses a table with `stall=0`,
so it encodes the new behaviour without naming the consequence on the shipped values. Fix (unverified): decide whether
a bare request may move a zero-worth act. If not (S2-3), make the table say it with a margin (`heed` below
`exposure + act_threshold`, or a rule that a request only adds to an act worth more than zero) and add a shipped-values
test that a bare "fan off" in a calm room leaves the fan on. If yes, that is an owner's change to S2-3, recorded.

### D2 SHOULD-FIX (SF3 reopened) `spikes/slice2/godot/scripts/voxels.gd::_fill_glass`, `::_grow_box`: a crack still draws seams across the whole pane

The fold merges intact glass into boxes by growing volumes (x, then y, then z). Boxes that abut still draw their
shared faces, which are front-facing to a camera above them and get the Fresnel alpha. Capture (`--orbit=20
--look=4.4,3.0,1.9`), with two glass cells cracked by a client-side plant in the export (crack bytes 13 and 200 on
`_glass_cells[10]` and `[57]`): the pane shows two bright horizontal bands across its full width and a lit vertical
edge at its west end, none of which the intact capture from the same camera has. Neither cracked cube reads as a
distinct frosted cell at that range. So one crack still changes the look of the whole pane, now as seams instead of
stripes: smaller, same class. The docstring calls this "the voxel engines' usual merge", but that one merges exposed
*faces* per plane and never emits a face between two solid regions; merging volumes does. Fix (unverified): emit only
the pane's outer faces (per axis-aligned plane, greedy quads over exposed faces), or keep one box and draw the cracked
cells as separate cubes over it with depth off for the box's interior. Recheck with the same plant and camera.

### D3 NIT `spikes/slice2/slice2_server/server.py::_hear` (with `data_center.py::hear`): a canned voice is never busy, so one talk a tick

`answered` is limited to one a tick and, with a model, one per generation. With canned voices (`--no-llm`, or Ollama
absent) `busy()` is always false. Measured: one `Ask(None, answered=True)` a tick trips the rack at tick 421 (42 s,
exposure 421, 421 spoken replies); one a second takes the core to 75.6 C in 600 s. Every charge is now a reply actually
spoken, so WP5's defect is gone; what is left is the rate. Say in `ai.yaml` that a held Enter can trip the rack, or
bound answers by a cooldown in ticks.

### D4 NIT `spikes/slice2/slice2_server/ai.py::request_from`: "put out" is still a substring, and "first target named" misreads common phrasing

Probes: "I will put outside the bin later" gives `spray_dumpster` (`"put out" in " ".join(said)`); "the dumpster is
fine, water the stall" gives `spray_dumpster`; "no water on the stall, spray the dumpster" gives `spray_stall`. The
docstring's "a fixed map over whole words" is false for the phrase. Match the phrase as consecutive words; the target
rule is gamey and logged, so name its limits in the docstring.

### D5 NIT `spikes/slice2/slice2_server/__init__.py`: `slice2-log-5` now names a third layout

The ask gained a required `answered`, and `room.yaml`'s tank lost `evaporated_fraction`, both under `slice2-log-5`.
Wire SF1 asked for a bump with the format change. The branch is unpublished (`git for-each-ref refs/remotes` holds no
slice2 ref), so only a local log recorded at 1aec19c is affected; it is now refused as `keys` or by `config.parse`, not
by its version name. The version-history comment doesn't mention either change. Either bump, or add both to the comment
and say in the hand-off that no such log was kept (Wire N3 is the same point).

### D6 NIT `spikes/slice2/tests/test_slice2_metrics.py::_heard`: the fixture builder applies the busy rule, not the one-a-tick rule

`_heard` passes `voice_free=True` for every say; the server's one-answer-a-tick check lives in `Server._hear`
(`answering`), not in `hearing.hear`. For the committed fixture (one say) the log is what the server would write:
replaying it to tick 1300, `hearing.hear` on the replayed state gives `Ask('spray_stall', answered=True)`, the logged
record. A script with two says in a tick (the redact test reuses `_build_fixture`) would log two answered asks the
server never writes. The builder also writes the line after the tick's intents; the server writes it first (`_send_line`
at arrival, intents at `_tick`). Moving the one-a-tick rule into `hearing` would give both callers one rule.

### D7 NIT `spikes/slice2/slice2_server/metrics.py::report`: the vendor's replies are counted against every say

`said` counts all `say`s, including those the AI heard, and the report prints "{vendor replies} answering the player
(of {said} said)". A session that talks to the AI looks like a vendor that ignores the player. Count the says each
speaker heard (an `ask` follows the AI's).

### D8 NIT `spikes/slice2/tests/`: three fold mechanisms no test holds

M7, M8 and M13 stay green. The redact test's log has no vendor line, so pooling the speakers' lines changes nothing
there (Wire SF3's split is unguarded); no test acts at exactly `cooldown_s` after an act through `DataCenter.think`
(EX8's whole-tick count); and nothing checks that an unanswered say still reaches the AI's next prompt. One case each.

## Round 1 findings, statuses

Statuses are this reviewer's, from the tree; a one-line reason each.

### Executor

| Id | Status | Reason |
|---|---|---|
| EX1 | fixed | `hearing.ai_hears` adds "nearer the camera than the vendor"; `test_words_beside_the_vendor_reach_the_vendor...` stands at (4.6, 2.4); M1 red |
| EX2 | fixed | `hearing.hear` sets `answered` false while tripped and the server speaks only an answered ask; M3 red |
| EX3 | fixed | only an answered ask is charged, one a tick; a 450-say burst costs one talk (M2 red). Residual rate: D3 |
| EX4 | open | WP1's test now holds `critical_flux_w_m2`, but the threat `_ai_step` hands the AI is still unguarded: M10 (threat 0) green on every tier |
| EX5 | open | the new test catches round 1's M16 and M18; M9 (an `ai` event every tick, round 1's M5) is green on every tier |
| EX6 | fixed | the dead branch is gone; the test is renamed to what it checks |
| EX7 | fixed | `hear(None)` leaves a request standing; M4 red |
| EX8 | fixed | `ticks_since_act` counts whole ticks; the AI may act from tick 0 (said in the comment) |
| EX9 | fixed | the rounding is gone as a hazard; its behavioural consequence is D1 |
| EX10 | fixed | whole words and first target, tested; residue D4 |
| EX11 | fixed | the `ask` refusal rows are parametrized; `exposure` 3 in the state test (M12 below) |

### Architecture

| Id | Status | Reason |
|---|---|---|
| A1 | fixed | as EX1; plan §3.4 now states "the nearer hears" and names `hearing.py` |
| A2 | deferred | B68's row now says the parsers are open and differ by design; trigger: step 10 deletes both spikes |
| A3 | fixed | one owner: `hearing.hear` decides `answered`, `DataCenter.hear` charges it, the server speaks only it |
| A4 | open | the code is right (the AI skips the vendor's target; a missing douser raises), but no test holds it: M6 green on every tier |
| A5 | fixed | `parse_client` refuses `ask` in the parser; the server calls only it |
| N1 | open | `spend`'s result is asserted; `_cost` and `_carry_out` still write `rack.core_c`/`tripped_s` directly |
| N2 | deferred | the NIT's own condition: split the mind's state when `DataCenter` grows |
| N3 | open | the test's name and plan §5's "only through the applier" are unchanged |
| N4 | open | fuel names are still hard-coded in `ai.scores` and `Sim._ai_step`, with no config check |
| N5 | fixed | `voice.py`'s docstring names both speakers; `LINE_STATES` is A2's matter |

### Wire integrity

| Id | Status | Reason |
|---|---|---|
| B1 | fixed | as EX1 |
| SF1 | fixed | `answered` is logged, required by `parse`, and charged only when true; the version bump it asked for is D5 |
| SF2 | open | the redact test with an `ask` and the fixture's provenance are fixed; `redact.py`'s docstring still says "a vendor line's text" and the request's privacy ruling is not recorded |
| SF3 | fixed | `voice` and `ai_voice` are split by speaker (M7 below) |
| SF4 | fixed | the fixture carries an AI line with `speaker`; no vendor line with one (minor) |
| N1 | open | `Ask` and `DataCenter.hear` docstrings fixed; `redact.py`'s is SF2's open half |
| N2 | fixed | the README names both listeners |
| N3 | open | no hand-off yet says whether a local log was kept; the folds added two more layouts (D5) |
| N4 | fixed | B68's row records the slice-1 `speaker` as a decision |

### Client and rendering

| Id | Status | Reason |
|---|---|---|
| SF1 | fixed | panel meshes on layer 2, both lights `light_cull_mask` to it; shown by capture, red with the mask deleted |
| SF2 | fixed | LEDs and fan in the sight lines from the window (captures); not from the spawn views, see "Captures" |
| SF3 | open | reopened as D2 with a capture |
| N1 | fixed | comments state the half-space rule and that glass and panel walls go whole |
| N2 | fixed | the depth comment now says what `depth_draw_always` does |
| N3 | fixed | the camera is drawn (a box with an emissive lens), seen in every capture facing the wall |
| N4 | fixed | `test_the_client_reads_exactly_the_welcome_keys_the_server_sends` |
| N5 | fixed | the blink is scaled from the room's air; the fan turns at 1.3 rev/s |
| N6 | fixed | `--look` needs three numbers; the label stands 0.4 m off the wall |

### Determinism and replay

| Id | Status | Reason |
|---|---|---|
| WD1 | fixed | the builder routes says through `hearing.hear`; replaying to tick 1300 reproduces the logged ask exactly (probe) |
| WD2 | fixed | the digest tests perturb every `DataCenter`, rack and tank attribute (M14 below) |
| WD3 | rejected | kept: the room tests read `plumes`, and the digest test exempts it by name. Accepted as reasoned |
| WD4 | fixed | `test_a_log_whose_player_asked_the_ai_redacts_and_replays...`, red with the ask stripped |
| WD5 | open | `FIXTURE_TICKS`'s comment still stops at "the plume peaks"; the fixture comment still says "until the rack trips" while the test asserts no trip |

### Physics and resolution

| Id | Status | Reason |
|---|---|---|
| WP1 | fixed | the stall test calls `critical_flux_w_m2`; the skin rate is zero at ignition and negative under |
| WP2 | fixed | the edge is bracketed at 0.96158 m ± 1 mm, derived from the scheme's 0.1 mm |
| WP3 | fixed | the half-cell bar is replaced by the χ ±10% and ambient 10 to 35 C corners, including the worst |
| WP4 | fixed | evaporation removed; a weighted mean with no clamp, Hypothesis balance over the whole range |
| WP5 | fixed | as EX3; residual rate D3 |
| WP6 | fixed | the docstring gives 412 kW and the lag; the fuel.yaml sentence on 8.8 against 12 kW/m² was not added (minor) |
| WP7 | fixed | the alley's tick held within one of the open air's |
| WP8 | open | `Perception`'s comment is relabelled; `ai.yaml`'s `inputs.stall_threat` still says "the flux that lights it" |
| WP9 | fixed | the known gap `slice-2-s-window-passes-no-heat` records the rulings with numbers (2.0 kW at U 5.8 over 1.92 m² and 180 K, checked), and `room.py` names the glass |
| PN3 | fixed | `test_the_dumpster_to_stall_ray_clears_by_a_cell`; `los.py`'s sentence on the extended flame not added (minor) |

## Mutations of the fold

Each one exact replacement in the export, `spikes/slice2/tests` fast tier; the green ones rerun against the slow
fixture replay (`MAXIM_OVERDRIVE_ALL_TIERS=1`). All restored and compared with `cmp`.

| # | Plant | Result |
|---|---|---|
| M1 | `hearing.ai_hears` without "nearer than the vendor" | RED |
| M2 | `_hear` without the one-answer-a-tick check | RED |
| M3 | a tripped rack may answer | RED |
| M4 | words that ask nothing cancel the request | RED |
| M5 | scores not rounded | RED |
| M6 | the AI may spray the fire the vendor douses | **GREEN**, fixture too (A4) |
| M7 | `ai_voice` pools both speakers' lines | **GREEN** (D8) |
| M8 | the cooldown one tick late | **GREEN**, fixture too (D8) |
| M9 | an `ai` event every tick | **GREEN**, fixture too (EX5) |
| M10 | the stall's threat 0 in `_ai_step` | **GREEN**, fixture too (EX4) |
| M11 | a busy voice ignored | RED |
| M12 | `exposure` 0 in the state | RED |
| M13 | an unanswered say not passed to `Voice.heard` | **GREEN** (D8) |
| M14 | `ticks_since_act` out of the digest | RED |
| M15 | the AI blind until its first cooldown | RED |
| M16 | the last target named wins | RED |

## Captures

Server `python -m slice2_server serve --no-llm` and Godot 4.7.2, windowed at 1280x720, `-- --capture --frames=30`,
a fresh server per capture, after `--headless --import`. No `SCRIPT ERROR`, `SHADER ERROR` or `Parse Error` in any of
the nine runs, so both changed shaders compile and run; the glass shader's crack branch ran in the crack plant.
`godot_check.py --project spikes/slice2/godot` with `client/tests/load_all.gd` copied in: import and load clean; it
fails only on that copied file's new `.uid` and the spike's missing `tests/run.gd` (B62, as in round 1).

What the PNGs show (I looked at each):

- **True default** (no args: orbit -90, looking east from the spawn): the window is seen edge-on on the left wall;
  no part of the panel shows. The AI's camera box shows, high on the wall.
- **`--orbit=0`, body at spawn**: through the glass, the room's floor and the rack's dark edge; no LED, no fan. The
  vendor stands in front of the window.
- **`--orbit=0 --look=4.4,3.0,1.9`** (target 0.6 m from the wall): three lit LEDs on the rack's face, clearly; the
  fan only as a blade's tip at the window's top edge.
- **`--orbit=0 --look=4.4,1.6,1.4`** (2 m out): four lit LEDs and the whole fan, above the vendor's head; the vendor's
  body hides the fan's lower half.
- **`--look=4.4,9.0,-1.0`** (inside the room): LEDs lit and dark, the fan, both as built.

So Client SF2 holds where the player stands at the window to look; from the spawn the panel's cues don't show, which
SF2 didn't ask for. The vendor, at its stall in front of the window, hides part of the panel in every window view
(layout, not a fold defect).

- **SF1 plant** (the round-1 reviewer's: `_air.light_energy` + 3.0): with the cull masks, the alley matches the
  unplanted frame; with both masks deleted, the alley floor, the crates' sides and the window's reveal turn
  orange-pink. The guard is shown by deleting it.
- **SF3 plant**: D2.
