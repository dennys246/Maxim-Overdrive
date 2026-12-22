# Executor delta 2 review: step 5b PR (2), fold 2

## What I read and ran

- Read: `BRIEF.md`, `commits.txt` (5939c8da), every `src/` and `tests/` hunk of `fold.diff`, `fold.md` "Fold 2", O237,
  my first-delta report (`delta_executor.md`), and `src/simcore/core/walk.py`, `kindle.py` (`PilotsDraft`),
  `body/held.py::douse`, `applier.py::Applier.apply_record` and the scan in `tests/test_ownership.py` at the tree.
- Copies: `executor-copy` for plants, `executor-copy2` for probes and a second plant batch, both in
  `<scratchpad>/review-pr2-delta2`. `simcore` imports from the copy (checked). Interpreter: `<worktree>/.venv`. Every
  plant was applied by a script that checks the string is unique, runs pytest and restores the file. At the end,
  `diff -rq` of `src` and `tests` against `tree/` is clean for both copies.
- Baseline: `test_bodies`, `test_bodies_guards`, `test_walk`, `test_ownership`, `test_act_validation`,
  `test_rest_cross_grid` and `test_walk_perf` gave 477 passed, 11 skipped and 5 xfailed. `test_rest_cross_grid` under
  `MAXIM_OVERDRIVE_ALL_TIERS=1` (three grids) gave 12 passed.
- Probe: the walking body in `test_rest_cross_grid._lowest`'s scene, at 0.2 m and 0.1 m, for holes of 0.26, 0.3 and
  0.84 m. The no-drop cases end at x = 4240, past the far edge at z = 400. The 0.84 m case falls to z = 0. So the
  no-drop cases do cross the hole: they don't pass because the walk stopped early.

## Statuses of my first-delta findings

| Finding | Status | Evidence (plants run in my copy) |
|---|---|---|
| S4 (the part left open): a pilot's end leaving its source | **fixed** | `PilotsDraft.end`'s `sources.pop` replaced by `pass` is red. The same-shape wrong-row plant (`source_key(actor_id) + 'x'`), which stayed green on 605 tests last round, is now red too. Both go red on `test_a_pilot_covers_exactly_its_duration...` (expiry) and `test_a_leave_ends_its_pilot...` (leave). |
| S-A: failing mid-path | **fixed** | `failed_halts_held_only` (keep `motion=PATH` and its waypoints when failing) is red on `test_an_agent_that_fails_mid_path_stops_where_it_is_with_no_path`. Dropping the new `cause=None` is red on the same test. |
| S-B: the bodies half of the rest gate | **fixed** | `if not resting or ...` is red on `test_a_crater_wider_than_the_body_drops_it_unharmed_into_open_space`. `_padded` now has `items: []`, so the gate can't open through an item. |
| S-C: the scan's write forms | **fixed** for the forms S-C named; the alias exclusion is stated (author's narrowing, accepted); a residue is filed below as N-1 | Each of these, put under `if False:` in `body/paths.py` (no declared writer), is red on `test_every_row_write_to_an_input_is_in_a_module_the_registry_declares`: `sources.clear()`, `sources.update({})`, `sources.setdefault(...)`, `sources.popitem()`, `t.pilots.live.clear()`, `t.pilots.end(...)` and `sources["x"] += 1`. An alias stays green, and the scan's docstring now says so. |
| S-D: a body sinks into a narrower pit and is stuck; the trigger is global | **fixed** (O237 R1) | Centre rest planted back in `_rest` is red on `test_a_crater_narrower_than_the_body...`. Because that plant goes red, the crater really opens under the body, so the test can't pass vacuously. The walking settle removed is red on 6 cases of `test_rest_cross_grid` (all drop cases). The walking settle made centre-only is red on 6 (all no-drop cases), as `fold.md` claims. A disc of half the radius is red on both files. A body now settles on every step, so it can no longer walk onto a crater on air and then fall at an unrelated edit. The wide-crater test asserts `crouch` succeeds, so the body doesn't end up inside a solid. |
| N-A: douse margin and reach | **fixed** | `douse_margin0` is red, `douse_reach` is red, and `<=` changed to `<` is red, all on `test_a_douse_takes_a_source_out_to_its_radius_plus_50_mm_and_needs_reach`. |
| N-B: `blocked_at`'s window | **fixed** | `window = 2 * r // d + 1` is red on `test_blocked_at_s_window_holds_the_last_square_the_disc_can_touch`. |
| N-C: R4's numbers | **fixed** | `(0.3, 30.0)` and `(0.2, 3.0)` each make `test_act_validation.py` fail at collection on the module-level `assert`. That is red, though as a collection error, not as a test failure. |
| S1–S3, S5–S9, N1–N5 (first round) | unchanged: **fixed** | The first delta set these from the tree. Fold 2 doesn't touch their mechanisms, and the baseline is green. |
| N3's restrike floor, N6 | unchanged: **deferred** | Same triggers as the first delta (PR (3)'s limits; step 7's host). Both triggers are real. |

None of these statuses differs from the author's claim.

Other fold-2 claims I reran in `executor-copy2`, all on `test_bodies.py`:
- Trust N4(b): the `npc != body_key` check dropped is red.
- Bio SF-A: the `stage2.down` branch in `apply_record` dropped is red.
- O237 R2: the item check removed is red on 7 tests, as claimed. Also red: air no longer carving (the door case); the first holder used in place of the last; a cylinder's `<` widened; a box's top bound closed.
- Trust NIT 3: the `dangling_reference` check dropped is red.

## New findings

Counts: BLOCKER 0, SHOULD-FIX 0, NIT 3.

### N-1 NIT: `tests/test_ownership.py::_input_writes` still misses `|=` and unbound-method writes, while `fields.py` says the scan "holds every write"

I put each of these under `if False:` in `body/paths.py`, which no registry entry declares. All stay green:
- `sources |= {}`: `_assigned` handles `AugAssign` only on a subscript target, so an in-place merge of a container
  name, which appends rows exactly as `update` does, is unseen. The fold says AugAssign is now handled.
- `dict.clear(sources)` and `sources.__setitem__("x", None)`.
- `pilots = t.pilots; pilots.end(1, 0, sources)`: `_called` needs the owner to be an attribute named `pilots`. This
  one is the alias the docstring states.

Failure scenario: a later step merges sources in an undeclared module with `sources |= new`, and the registry scan
passes. The `fields.py` comment ("An ownership scan holds every write and every table call to them") and `fold.md`
("reads assignments ...") read as complete. The scan's docstring is honest about aliases only.

Fix (*unverified*): in `_assigned`, also yield when an `AugAssign` target is itself a container (`_container(t)`),
as an append. Name the unbound-method and alias forms in the `fields.py` comment as review's, beside aliases.

### N-2 NIT: `walk.support_z`'s disc test (`<`) is unpinned, and the case is reachable on the shipped path

Plant: `<` to `<=` in `support_z`'s disc-against-square test. It stays green on `test_rest_cross_grid` (fast grids),
`test_bodies` and `test_walk`. The docstring says it uses "`blocked`'s disc against square", and `blocked` is strict.

The mutant is not equivalent. At 0.2 m with the human's 250 mm radius, a body at x = 550 is exactly 250 mm from the
square [800, 1000). x = 550 is a walk-node centre (50 mod 100), so a body that lands on a waypoint can sit there. With
`<=`, a square that only touches the disc at one point would hold the body up over a hole that `blocked`'s geometry
says it overhangs. This is a boundary NIT, like N-B was.

Fix (*unverified*): add one explicit `support_z` case in `test_walk.py`, built like N-B's: a solid column at i = 4
only, the point (550, 1000), and expect it to rest at 0.

### N-3 NIT: `body/paths.py::check_placements`'s `and content.archetypes` exemption has no witness

Plant: `if archetype is None:` (the exemption dropped). It stays green on `test_bodies`, `test_simulation`,
`test_replay`, `test_intent_log`, `test_inputs`, `test_formats` and `test_checkpoint`. So no test builds a world with
spawns and no body documents, which the comment gives as the reason for the exemption.

Either the exemption is dead code, or it silently accepts a scene whose spawns all dangle (Trust NIT 3's case, in a
world without archetype documents). Each join there is later refused `no_spawn`. Neither outcome is pinned.

Fix (*unverified*): one test that builds a scene with a spawn and no archetype documents and asserts the outcome
intended. Otherwise drop the exemption.
