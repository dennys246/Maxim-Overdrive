# SEM 5a code round, delta 2: Architecture lens

Diff `cd165af..078f79a`, read in the tree at `078f79a`. I ran probes in my own export, never in the worktree. The
commands were `git archive 078f79a | tar -x`, then pytest with `PYTHONDONTWRITEBYTECODE=1` and `PYTHONPATH=<copy>/src:<copy>`,
using the worktree's venv. The probe file is `tests/test_zz_probe.py`, and it lives only in the copy.

**Counts:** original findings: 6 fixed, 1 deferred (accepted). New: BLOCKER 0, SHOULD-FIX 1, NIT 3.

## Fold status of my findings

| Id | Status | Evidence from the tree |
|---|---|---|
| A1 | **fixed** | `replay._Lanes` now chains only the log's lanes that kept their keys (`kept`). It compares the combined hash whenever those are all of the log's lanes (`_whole`), and `lanes_unchecked_from` marks the tail, which `Replay.exact` now holds. I reran my original repro: an added row plus a nudge at tick 120 of 150 gives `exact=False lane_difference=120`, where it used to give `exact=True`. The reverse case, a dropped row plus a nudge at 120, gives `exact=False lanes_unchecked_from=102`, the tick after the line at 101 that carries `lane_chains`. Both are verified by run. `sem_stimuli.md` §5 and lesson 74 now say the same thing. |
| A2 | **fixed** (in O195's ruled form) | `Simulation._ticking_cells` checks each per-tick law's declared writes against `fields.cell_fields()`, and its requests too. `Physics.run_tick(cells=False)` steps the law under `grid.reading`. The test `test_a_per_tick_law_that_edits_no_cell_leaves_a_quiet_tick_s_cells_uncopied` holds `(windows_opened, cells_copied) == (0, 0)`, and its plant is named. My fix's second part, which said where to state whether such a tick publishes a frame, was not done. See N1. |
| A3 | **fixed** | `intent_log.FORMS` is one table, keyed by version, of the header back-form and the tick schema. `read_log` no longer peeks for `version == 0`. `_TICK` is now v1's own schema built on `STATUSES`, and `TICK_V0` stays frozen. `test_every_version_the_log_reads_has_its_line_forms` checks the table's keys against `INTENT_LOG`. |
| A4 | **fixed** | The `intent_log_v0` docstring now cites `to_v0`. |
| A5 | **fixed** | `recorder.header_of` refuses with `over_budget` past `MAX_LINE_BYTES`, its gate row moved to "meets", the recorder test runs at the budget, and the `MAX_LANES` comment is corrected. |
| A6 | **deferred** (accepted) | Reason: the lane plumbing in `Simulation` is one named step today. Trigger: "when a second stimulus concern joins it". That trigger is concrete: it is 5b's or the agent line's body frames at §4.1 step 4, and whichever comes first should pick it up. |
| A7 | **fixed** | The comment on `if runs:` now describes the branch it sits on. |

## New findings

### N1 SHOULD-FIX: `docs/design/decisions/boundaries/O195-*.md` item 3 and `src/simcore/core/simulation.py::Simulation.step`: the quiet-tick rule has no owner section, and O195's wording contradicts the code

O195 says items 1–3 are "Stated in `sem_stimuli.md` §5, `boundaries.md` §6.3 and the field registry". Items 1 and 2
are stated there: §5's replay and producers sentences, and the generated "may request of Topology" table. Item 3 is
stated in none of them. The diff touches no section of `sim_core.md` §4/§5 or `sem_stimuli.md` §4.1. The rule now
lives only in code comments, the decision record and a checklist line. `sim_core.md` §5 line 149 ("One cell window
serves the apply phase, opened only when a handle is needed") is the nearest existing home, and it says nothing about
per-tick laws.

The wording also conflicts. O195 item 3 says a per-tick law that writes no cell field "leaves the tick quiet". In the
code, `runs = bool(batch) or physics or self._ticking` still makes that tick run:
- it opens a cell-less window;
- it publishes a frame (`frames_published == 1` every tick, asserted by
  `test_a_per_tick_law_runs_once_each_tick_quiet_ones_included_and_each_publishes`);
- `step`'s own docstring says such a tick is not quiet.

The new checklist line ("leaves a quiet tick's cell window unopened") uses a third meaning of "quiet".

Publishing a frame every tick costs little, because `CellFrame.of` takes views and copies only the region table. It is
still a cadence the client and protocol depend on (frame `sequence` and wire traffic per tick), so by the
design-holds-contract rule it is contract.

**Failure scenario:** 5b registers its first per-tick body law. A reader of O195 expects idle ticks to publish
nothing, as `tile_and_client`'s quiet tick did. A client-side or performance budget written from the design sees a
new frame every tick at T3, a `physics_every`-fold rise in idle frame rate. No design section says this is
intended, so the next reviewer can't tell a bug from the rule.

**Fix (unverified):**
1. State item 3 in one owner section (`sim_core.md` §5's cell-window sentence, or §4.1 step 3), including whether a
   tick that ran only per-tick laws publishes.
2. Correct O195's "quiet" to "opens no cell window".

### N2 NIT: `src/simcore/core/topology.py::kind_of`: anything not `Destroy` or `Paint` is called `name_region`, and nothing ties the kinds it returns to `fields.REQUEST_KINDS`

`kind_of` ends in `return "paint" if isinstance(request, Paint) else "name_region"`. The vocabulary now has two
spellings: the `Request` union with its literals in `kind_of`, and `fields.REQUEST_KINDS`.
`test_only_the_laws_the_registry_lists_may_request_world_edits_and_only_of_known_kinds` checks `REQUESTS ⊆
REQUEST_KINDS` but never checks `kind_of`.

**Failure scenario:** a fourth request type joins `Request`. `kind_of` reports it as `name_region`. Any law the
registry allows `name_region` can then issue it without `physics._declared` refusing it, and the generated registry
table never shows the new kind.

**Fix (unverified):** one `isinstance` per kind, raising on anything else, plus a test that `{kind_of(r) for r in one
of each Request member} == set(REQUEST_KINDS)`.

### N3 NIT: `src/simcore/host/log_step.py::Ending`, `raised_name`: the split is mostly along a responsibility, but it takes two pieces of the line vocabulary with it

Moving `step_tick` and `TickRaised` out is a real seam. Stepping a `Simulation` and classifying how the tick ended is
not the format's concern, and both the recorder and replay use it.

`Ending` and `raised_name` are different. `Ending` is the value a tick line carries (status, digest, raised), and
`raised_name` is the line's wire-name rule (no `:`, `"` or `\`, at most 64 characters). `intent_log.TickRule.close`
and `_close` take `Ending`, so the format module now imports its own line type from the stepping module
(`intent_log.py:40`). A section banner (`# -- stepping a logged tick ---`) also remains at the end of `intent_log.py`
with nothing under it.

**Failure scenario:** the v2 format (`bodies.md` §12) changes what a tick line's ending carries. The edit lands in
`log_step.py`, a module whose docstring says it is about stepping. The format's one owner in code is split across two
modules.

`Ending` and `raised_name` would sit naturally in `intent_log`. That costs about 20
lines against the 472 now used. I have not checked that it stays under 500.

### N4 NIT: `src/simcore/core/physics.py::Physics.run_tick`: the cell-less branch bypasses `_step_with`, so a per-tick law's checks depend on the tick's other contents

`run_tick` has two paths for the same law:
- On a tick where a record or physics opened the cell window, the law runs through `run_law`, which means its writer
  token and `_step_with`'s `law.reads is None` refusal.
- Otherwise it runs under `grid.reading(reads=law.reads)` with no token. A `None` reads there means "any field"
  (`writers.narrow`), so the declared-reads refusal is skipped.

I verified that the branch is needed today. My plant forced the token path on cell-less ticks, and it raised
`WindowClosed` ("a narrowed writer changes only inside the write window"), because a narrowed writer needs the grid's
window. So this is not dead code.

**Failure scenario:** a 5b per-tick law with `reads=None` slips past typing, for example through a `cast`. It runs
unrefused on idle ticks and is refused only on ticks that carry a strike. The same law behaves differently depending
on unrelated records.

**Fix (unverified):** apply the `reads is None` refusal in both paths, at `Physics` construction rather than per step.

## What I checked

- O195 items 1 and 2 against the code. `fields.REQUESTS` is the declaration authority. The law objects themselves
  declare nothing, so O195's "each law declares" means "the registry declares per law". That is consistent with how
  writers are registered, and the fold notes say so.
- `lanes._writes` and `Simulation._ticking_cells` read the same `requests_of`, so the producers closure and the
  window decision can't disagree.
- `Chains`' `lane_chains` schedule is the same for the recorder (over all lanes) and replay (over `kept`), so the
  `mine` lookup in `_Lanes.compare` never misses a due line.
- The `contact_exchange` saved and digested flip (BF-3) is a registry-only change, and its test was updated.
- The new `host-reaches-no-maxim` source list covers `log_step`, `lane_chains` and `intent_log_v0`.
- Sizes: `intent_log.py` is 472 lines, `log_step.py` 53, `simulation.py` 384 and `physics.py` 231. I did not rerun
  `lint_sizes`.
