# Architecture delta review: step 5b PR (2), the fold

## What I read and ran

- Read: `BRIEF.md`; `commits.txt`; `fold.diff` for every `src/` module, `tests/test_ownership.py`, `pyproject.toml`,
  `scripts/gate_rows.py`, `CLAUDE.md`, and the design edits (`boundaries.md` §6.3/§6.4, `sim_core.md` §6/§9/§14,
  `tile_and_client.md` §2.3/§3.1/§3.2/§3.4/§4, `sem_stimuli.md` §4.5), `docs/roadmap.md`'s 5b row, `checklists.md`'s
  step 5b and 6.1b additions; my first-round report; `fold.md`; O224. In the tree I also read `torch_pilot.md` §2,
  `sim_core.md` §6 lines 160–172, `sem_stimuli.md` §7.3's table and `npcs_and_sem.md` §6.6's contract marker.
- Ran, in my own copy (`<scratchpad>/review-pr2-delta/architecture-copy`, `PYTHONPATH` and `PYTHONDONTWRITEBYTECODE=1`
  set, `simcore.__file__` confirmed as the copy's):
  - `lint-imports --no-cache`: 13 contracts kept.
  - `pytest tests/test_ownership.py tests/test_fields.py tests/test_laws.py tests/test_tooling_config.py`: all pass
    except two git-dependent tests (export artefacts).
  - `lint_markers.check_markers` over src, scripts, tests, docs and spikes against the roadmap: no problems.
  - `Ignite(1000.0, 500.0).check(action_limits(), ...)`: now refused "between 0.3 and 3" (S2).
  - Plants on the new input-writer scan, `test_every_row_write_to_an_input_is_in_a_module_the_registry_declares`,
    each restored and diffed clean afterwards:
    - author's plant (a): `sources.pop('x', None)` in `body/motion.py::step`: **red**, reproduced.
    - author's plant (b): `pilots`' enders emptied in `fields.INPUTS`: **red**, reproduced.
    - mine (c): `motion.step` calls `t.pilots.end(a, t.tick, sources)` for every live pilot: **green**.
    - mine (d): `sources.clear()` in `motion.step`: **green**.
    - mine (e): `sources.update({})` in `motion.step`: **green**.
    - (c) and (d) together behind `if t.tick < 0` (so behaviour tests don't fire): `test_ownership.py`,
      `test_fields.py` and `test_laws.py`, 179 tests, all **green**.

## Statuses of my first-round findings

| Finding | Status | Evidence |
|---|---|---|
| B1 motion step writes `sources` and pilots undeclared | **fixed** (the declaration); the guard is weaker than claimed, filed below as D1; the store-writer-scan half is D4 | `fields.INPUTS` has a `pilots` row and `sources` lists `body.held` and `kindle`; §6.4's motion row lists "expired pilots, their sources". Plants (a) and (b) reproduced red. But the scan only sees which module holds the container write, so the B1 defect class (a new module ending pilots through `kindle`) still passes: plant (c). |
| S1 TEMPORARY module holds permanent state; deposit unmarked | **fixed** (by another route) | `held.py:75` and `applier.py:226` are marked, the roadmap row lists both files, and the lint is clean. `kindle.py` still holds `Pilot*`, but its docstring now says 6.1b removes the sphere sources and the box rule and keeps the pilots table. That addresses the deletion risk without the move I proposed. |
| S2 v0 `ignite` radius ceiling removed | **fixed** (O224 R4) | `intents.V0_IGNITE_RADIUS_M = (0.3, 3.0)` is used by `Ignite.check` and both spikes; my 500 m probe is refused. |
| S3 douse ends a pilot without a ruling | **fixed** (O224 R3) in code and tile §3.2; the stale copy in `torch_pilot.md` §2 is new finding D2 | `held.douse` ends the pilot and emits `pilot_ended` with the douse's cause. |
| S4 opaque body types on the core's surface | **deferred**, marked. The trigger is real but recorded only in the marker and the roadmap row; see D5 | `TEMPORARY(phase1/bodies)` on `checkpoint.py` and `frames.py`. Phase `phase1/bodies` is open, and the lint holds the files to the row. |
| S5 PR (2) closes no checklist item | **fixed** | checklists.md step 5b has a "Landed in PR (2)" / "Still open" paragraph. It omits the A3-S6 store writer scan (D4). |
| N1 `host-reaches-no-maxim` missing two log modules | **fixed** | `pyproject.toml` and `test_tooling_config.py:516` both list `intent_log_v1` and `log_header`. |
| N2 `Applier.apply` public, `_region_act` scan-shaped | **deferred** to PR (3) | The trigger is plausible: PR (3) adds `regulate` and posture to the applier. It is recorded only in `fold.md`, not in the checklist. |
| N3 two dispatches in `_body_act` | **deferred** to PR (3) | Same trigger, also recorded only in `fold.md`. |
| N4 `BodyMember`, `Row` defined twice | **fixed** | `body/digest_rows.py` imports both from `tick_digest`. |
| N5 docs not updated for the split and the new modules | **open** (half fixed) | The CLAUDE.md and `gate_rows.py` docstring half is fixed. The second bullet is not: `sem_stimuli.md` §7.3's `body-layers` order still doesn't place `world`, `stage2`, `held`, `motion`, `paths`, `part` or `digest_rows`, and the checklist's `body-layers` item (lines 149–150) doesn't either. My trigger was PR (3); `fold.md` claims N5 fixed without mentioning this half. |
| N6 `FAILURE_REASONS` order is digest-bearing | **open** (half fixed) | A code comment was added in `lines.py`. The fix asked for the vocabulary's owner section to say so, and it doesn't: neither `npcs_and_sem.md` §6.6 nor `contracts.md`'s `agent_failed.reasons` row says append-only. The new comment also repeats the comment line above it. |

Statuses that differ from the author's: B1 (fixed, but its guard doesn't hold its own failure class: D1), S3 (fixed in
code, but a contradicting copy remains: D2), S4 (deferred rather than "fixed as marked"), N5 and N6 (open, not
fixed).

## New findings in the fold

Counts: BLOCKER 0, SHOULD-FIX 3, NIT 3.

### D1. SHOULD-FIX: the input-writer scan only holds the container's own module, so it can't see who ends a pilot

`tests/test_ownership.py::_input_writes`, `::test_every_row_write_to_an_input_is_in_a_module_the_registry_declares`;
`src/simcore/core/fields.py::INPUTS` (`ENDERS`, `KINDLE`).

The scan attributes a write to the module where the subscript assignment, `del` or `.pop` sits. For pilots, that
module is always `kindle.py`, because `PilotsDraft.end` and `expired` are the table's own methods. So `pilots`'
declared ender, `kindle`, is the table itself, and the modules that actually decide to end a pilot are not in the
registry at all: `body.motion` (expiry), `body.stage2` (leave) and `body.held` (douse). They appear only in a
`fields.py` comment and partly in §6.4. Declaring the container's module as the writer is like declaring `grid.py` as
the writer of every cell field: it can never fail. The scan also misses `clear`, `update`, `setdefault` and `popitem`.

Failure scenario, measured: plant (c), a `t.pilots.end(...)` loop in `motion.step`, and plant (d), `sources.clear()`
in the same function, pass the scan, and all 179 tests of `test_ownership.py`, `test_fields.py` and `test_laws.py`
stay green. A PR (3) need law or a future hazard that ends a pilot, or wipes the sources, through these methods ships
undeclared. That is exactly B1's defect (step 2 ending pilots with no declaration), and the test's own comment cites
B1. The commit and `fold.md` say the scan holds "every row write"; it doesn't.

Fix (*unverified*): declare the deciders, not the container. Either treat a call to `PilotsDraft.end` or `expired`
(and to any `sources` mutator) as a write by the calling module, and list `body.motion`, `body.stage2` and `body.held`
as `pilots`' and `sources`' enders; or have `end` and `expired` take the writer as a required token that the scan
reads. Add `clear`, `update`, `setdefault` and `popitem` to the mutator set. Then prove it with plants (c) and (d).

### D2. SHOULD-FIX: who ends a pilot now has two owners that disagree, and the fold left the stale one

`docs/design/tile_and_client.md` §3.2 ("Lifecycle"); `docs/design/torch_pilot.md` §2 ("Cut short only on `leave` …
Nothing else ends a pilot early"); `docs/plans/checklists.md` (6.1b item).

The fold rewrote tile §3.2's lifecycle line. It used to cite `torch_pilot.md` §2; now it states the rule itself:
"ends on expiry, leave or douse (O224)". It left §2, which `sim_core.md` §9 member 6 still cites as the pilots'
owner, saying nothing but `leave` cuts a pilot short. Two design sections now state one contract with different
content. The fold records the contradiction as "open for 6.1b" in `fold.md` and a 6.1b checklist line. But CLAUDE.md's
one-owner rule says a change touching a contract stated in two places moves it to one owner in the same branch.
O224 R3 already decides the 5b behaviour, so nothing is waiting on 6.1b except the post-6.1b question. Failure
scenario: PR (3) or PR (4) implements pilot ending from `torch_pilot.md` §2, the section the digest member cites, and
drops douse's `pilot_ended`, breaking R3 and the replay golden.

Fix (*unverified*): put the rule in one place. Either add "or a douse that takes its source (5b's sphere, O224 R3)"
to §2's "Cut short" bullet and make tile §3.2 link to it, or make §2 link to tile §3.2 for the 5b interim. Leave
only the post-6.1b question open on the 6.1b checklist.

### D3. SHOULD-FIX: §6.4 and `sim_core.md` §6 still don't name the writers the fold added

`docs/design/boundaries.md` §6.4; `docs/design/sim_core.md` §6 (line 171); `src/simcore/core/body/stage2.py::leave`,
`::lifecycle`.

The fold made §6.4 "their one owner" (it dropped "held by an ownership scan"), but its rows don't match the code
after the fold:
- `stage2.leave` ends the leaver's pilot and removes its source. §6.4's "join, leave …" row writes only "body and item
  rows, holds, charges, pose, effectors", and the "kindle, douse" row is the only one listing pilots and sources.
- `stage2.lifecycle`, new in this fold (O224 R2), writes `Body.failed`, `motion`, `held_dir`, `waypoints` and
  `path_state` from an `agent_failed` or `agent_ready` line. No §6.4 row names the lifecycle lines as a body-store
  writer.
- `sim_core.md` §6, which owns the declaration of inputs ("each with its appender (the applier; `Simulation` for
  `source_exposure`)"), was not touched. It now contradicts `fields.INPUTS`, where `body.held` appends and `kindle`
  ends. The fold's new concept, an input's *enders*, has no design owner at all: it exists only in `fields.py` and
  the generated `fields.md`.

Failure scenario: the body-store writer scan that 5b still owes (sem_stimuli §7.3: "the store's writer scan"; checklist
A3-S6) is built "from that table alone", as the checklist's DE8 says. It then flags shipped code (`leave` ending
pilots, the lifecycle lines halting bodies), or someone widens the table to match the code after the fact. That is the
scenario B1 described, moved one row over.

Fix (*unverified*): add "its pilot and that pilot's source" to the leave row, and add a row (or extend the row) for
the lifecycle lines writing `failed` and motion state. In `sim_core.md` §6, state that inputs have appenders and
enders and point to `fields.md` for who they are, replacing the stale parenthetical. That is a word-neutral edit.

### D4. NIT: the store writer scan (A3-S6) lost its claim in §6.4 and still has no PR

`docs/design/boundaries.md` §6.4; `docs/plans/checklists.md` lines 154–155 and the new "Still open" paragraph.

Removing an unbacked "held by an ownership scan" from the design is right. But `sem_stimuli.md` §7.3 (line 496) and
the checklist (line 155) still put the scan in 5b, and the new "Still open in step 5b" list, which is meant to say
what PR (3) and PR (4) inherit, doesn't mention it. My first-round B1 and S5 asked for it to be built or tagged. Tag it
with its PR.

### D5. NIT: S4's marker names a trigger the PR (4) plan doesn't carry

`src/simcore/core/checkpoint.py`, `src/simcore/core/frames.py` (`TEMPORARY(phase1/bodies)`);
`docs/plans/next_steps/5b_code.md` (PR 4's scope); `checklists.md` "Still open".

CLAUDE.md allows a marked band-aid "only when the plan already has a moment that removes it". The marker says PR (4)
places the body types for the protocol encoder and the save. PR (4)'s scope in `5b_code.md` and the checklist's
"Still open" list (wire `i32`, protocol bump) don't include it, so the moment exists only in the marker and the
roadmap row. Add it to the checklist's PR (4) items.

### D6. NIT: the scan covers half the inputs and matches by bare name

`tests/test_ownership.py::_input_writes` and the test's final assertion.

The superset check hard-codes `("simulation", "source_exposure")` and `("applier", "loads")` as exceptions, because
the scan can't see those inputs. Two of the four inputs are therefore declared but never scanned. Separately, any
container named `live` or `ready` anywhere in `simcore/core` counts as a pilots write, so an unrelated `live` dict
fails it with a misleading message. Say in the test's docstring which inputs it covers. If D1's token route is taken,
key the scan on the token instead of names.

## Checked, no finding

- Layers: the fold adds `stage2 → walk.open_point`, `simulation → body.paths.check_placements` and
  `body.world → walk.WalkTally`. All are downward or within layer 6, and lint-imports keeps all 13 contracts.
- `stage2.acting` is called once in `Applier._body_act` before the dispatch, so `agent_down` (R2) covers every body
  act at one point, not per act.
- R6's one-pilot-per-region check is in `held.kindle` before `_spend`. R9's `body_key` check comes after
  `last_actor_id` is raised, as the docstring says.
- The planning meter is host-side work (`WorkCounters`), not state, and isn't digested.
- The v0 bounds constant lives beside the marked `Ignite` and goes with it.
