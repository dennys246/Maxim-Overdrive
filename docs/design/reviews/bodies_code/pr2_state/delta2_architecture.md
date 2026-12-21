# Architecture delta 2 review: step 5b PR (2), fold 2

## What I read and ran

- Read: `BRIEF.md`, `commits.txt`, `fold.diff` (all `src/`, `tests/test_ownership.py`, and the design, checklist and
  record edits), my first-delta report `delta_architecture.md`, `fold.md` "Fold 2", O237 and O224. In the tree:
  `kindle.py`, `body/stage2.py`, `body/held.py`, `body/motion.py`, `body/world.py`, `walk.py` (`WalkTally`),
  `work.py`, `fields.py`, `scene.py`; `torch_pilot.md` §2; `tile_and_client.md` §1.3, §2.3, §3.1, §3.2, §3.4;
  `boundaries.md` §6.4; `sim_core.md` §6, §9 member 6, §10; `bodies.md` §6.2; `checklists.md` step 5b, 6.1b, 8, 9;
  `5b_code.md`'s PR shape.
- Ran, in my own copy (`<scratchpad>/review-pr2-delta2/architecture-copy`, `PYTHONPATH=<copy>/src:<copy>`,
  `PYTHONDONTWRITEBYTECODE=1`, `simcore.__file__` confirmed as the copy's; every plant restored and `diff -r src` against
  `tree/src` clean afterwards):
  - `lint-imports --no-cache`: 13 contracts kept. `ruff check src/simcore/core tests/test_ownership.py`: clean.
    `lint_sizes.check_sizes` over `src/` and `scripts/`: no problems (scene.py 438 lines).
  - `pytest tests/test_tooling_config.py tests/test_fields.py tests/test_ownership.py`: 157 pass; 3 fail on `git
    ls-files` (export artefacts, no repository).
  - Plants on `test_every_row_write_to_an_input_is_in_a_module_the_registry_declares`:

| Plant | Result |
|---|---|
| author's: `motion` dropped from `pilots`' enders in `fields.INPUTS` | **red**, reproduced |
| author's: `sources.update({})` in `body/motion.py` | **red**, reproduced |
| `t.pilots.end(0, 0, sources)` in a function in `body/paths.py` (my old plant (c), moved to an undeclared module) | **red** |
| `sources.clear()` in `body/paths.py` (old (d), moved) | **red** |
| `t.pilots.live[0] = p` in `body/paths.py` | **red** |
| `pilots.end(0, 0, sources)` where `pilots` is a parameter, in `body/paths.py` | **green** |
| a new `PilotsDraft.reset(self, sources)` (`self.live.clear(); sources.clear()`) called as `t.pilots.reset(sources)` from `body/paths.py` | **green** |
| `sources \|= {}` in `body/paths.py` | **green** |

## Statuses of my first-delta findings

| Finding | Status | Evidence |
|---|---|---|
| D1 input-writer scan can't see who ends a pilot | **fixed**, with residual holes filed as A1 | Calls of `.pilots.end`/`.expired` are now the caller's write; `kindle` is no writer; `clear`, `popitem`, `update`, `setdefault` scanned; the table's own classes skipped. The author's two plants and my old (c)/(d) moved to an undeclared module all go red. But a new table method, a table reached through a parameter, and `\|=` all pass (A1). |
| D2 two owners for pilot ending | **fixed** as to the count (tile §3.2 now links to `torch_pilot.md` §2, which lists leave and douse), but the move created A2: the one owner doesn't describe what 5b ships | tile §3.2 line 219; torch_pilot §2 lines 83–88 |
| D3 §6.4 and sim_core §6 stale | **fixed** | §6.4's applier row names lifecycle (`failed`, motion state) and a leaver's pilots and sources; sim_core §6 states appenders, enders and one resolver. One wrong citation in the new text (A4). |
| D4 store writer scan (A3-S6) untagged | **deferred** to step 5b PR (4); trigger real | `checklists.md` step 5b, "Deferred from PR (2)'s review rounds", PR (4) bullet. The checklist is step 5b's scope owner (`5b_code.md` "Scope"), so 5b can't close with it open. Odd home (the wire PR) but a real moment. |
| D5 S4's marker trigger not in the plan | **fixed** | the same PR (4) bullet types the `bodies` members of `checkpoint.py`/`frames.py` and removes the markers. |
| D6 scan covers half the inputs, matches by bare name | **open** | `fold.md` claims fixed. The superset check still exempts `("simulation", "source_exposure")` and `("applier", "loads")` with no word in the docstring saying those two inputs are never scanned, and any container named `live` or `ready` in `simcore/core` still counts as a pilots write. NIT, unchanged. |
| (first round) S4 opaque body types | **deferred**, trigger now real (D5) | |
| (first round) N2, N3 | **deferred** to PR (3); trigger now in the checklist | step 5b PR (3) bullet |
| (first round) N5 second half (`body-layers` order) | **deferred** to PR (3); trigger real | PR (3) bullet: "the body layers' `sem_stimuli.md` §7.3 seal" |
| (first round) N6 `FAILURE_REASONS` append-only in its owner | **open** | Neither fold touched it; `npcs_and_sem.md` §6.6's contract marker and `contracts.md`'s `agent_failed.reasons` row still don't say append-only. `fold.md` lists it "Fixed" under fold 1. |

Statuses that differ from the author's: D2 (the count is fixed, the owner is wrong for 5b: A2), D6 (open, claimed
fixed), N6 (open, claimed fixed). D1 is fixed as claimed; "the scan can fail" holds for the cases planted, not for
the class (A1).

## New findings in fold 2

Counts: BLOCKER 0, SHOULD-FIX 3, NIT 4.

### A1. SHOULD-FIX: the scan skips the pilots table's internals but only knows two of its methods, so a new table method ends pilots undeclared

`tests/test_ownership.py::_called`, `::_input_writes` (`_TABLE`, `_TABLE_ENDS`); `src/simcore/core/kindle.py::PilotsDraft`.

Fold 2 makes the table's own classes invisible to the scan (correctly: they are mechanism), and attributes a write to
the caller only for `end` and `expired`. Any other mutating method added to `PilotsDraft` is therefore skipped at its
definition and not recognised at its call. That is B1's defect class again: B1 was exactly "a table method ends
pilots from a module nothing declares". Also missed: a table reached through a name rather than an attribute
(`def f(pilots, sources): pilots.end(...)`, an ordinary parameter, not the alias the docstring excuses) and an
in-place `sources |= {...}` (an `AugAssign` whose target is a `Name`, not a `Subscript`).

Failure scenario, measured: PR (3)'s need laws or 6.1b add `PilotsDraft.reset(sources)` (or a helper taking
`pilots: PilotsDraft`) and call it from `body.paths` or a new module; the test stays green (plants in the table above).
The registry then says `body.held`, `body.stage2` and `body.motion` end pilots while a fourth module does, and
`fields.md`, §6.4 and the header's `registry` digest all record the wrong writers.

Fix (*verified* for the first two holes): in `_called`, treat every call on an owner whose name is `pilots` (an
`ast.Attribute` with `.attr == "pilots"` or an `ast.Name` with `.id == "pilots"`) as an end unless the method is in a
non-writing allowlist `{"due", "draft", "commit"}`. Ran in my copy: the clean tree stays green (1 passed); the
`reset` plant and the parameter plant both go red. For `|=`, yield an append for an `AugAssign` whose target is a
container name (*unverified*).

### A2. SHOULD-FIX: pilot ending's one owner is now `torch_pilot.md` §2, which states 6.1b's mechanism, not what 5b ships or what `fields.ENDERS` declares

`docs/design/tile_and_client.md` §3.2 ("Lifecycle"); `docs/design/torch_pilot.md` §2 ("Cut short", "Removed");
`src/simcore/core/fields.py::INPUTS`; `docs/plans/checklists.md` step 6.1b (line 343).

Fold 2 replaced tile §3.2's "it ends on expiry, leave or douse (O224)" with "its ending is `torch_pilot.md` §2's",
with no 5b qualifier, while the lines beside it (deposit, target) keep "at 5b … from 6.1b …". §2 says a cut sets the
end tick and the row is "Removed by `Simulation` at the end of the first physics step at a tick ≥ the end tick − 1
… No law deletes its own input." The 5b code does something else, and fold 2's own registry says so:
`PilotsDraft.end` pops the row and its source at once, called by `body.held` (douse), `body.stage2` (leave) and
`body.motion` (expiry in step 2, `end_tick <= tick`); `fields.INPUTS` names those three as `pilots`' enders, not
`Simulation`. So the contract's one owner contradicts both the shipped code and the registry that fold 2 made
authoritative. The difference is digest-visible: under §2 a cut row stays in member 6 (`sim_core.md` §9, which
cites §2) with its new end tick until removal; under 5b it is gone in the same tick.

Second effect: §2 is 6.1b's design. Writing "Cut short on `leave` or a `douse` of its region (O224 R3)" there,
unqualified, decides for 6.1b the question that `checklists.md` step 6.1b still holds open ("rule whether a `douse`
still ends a pilot, which O224 R3 made it do at 5b and §2 doesn't list"), and that checklist line is now false about
§2. O224 R3's `owner_section` still names tile §3.2, which no longer states it.

Failure scenario: PR (3)/(4), or step 9's save ("a round trip … between a record's end tick and its removal",
checklist line 564), is built from §2, the section both tile §3.2 and sim_core §9 point to, and either keeps cut rows
until a physics step (changing member 6 and every replay golden) or moves the ending to `Simulation`, against
`fields.ENDERS`. Or 6.1b ships douse-ends-pilot without the ruling its checklist asks for.

Fix (*unverified*): give the 5b interim one sentence in one place, e.g. tile §3.2: "at 5b it ends at once on expiry
(step 2), `leave` or `douse`, its row and source removed (`fields.md`'s enders); from 6.1b, `torch_pilot.md` §2's",
and either mark §2's douse clause "(5b, O224 R3; 6.1b rules whether it stays)" or rule it and drop the checklist
question. Word-neutral if §2's clause shortens.

### A3. SHOULD-FIX: `sim_core.md` §10 now lists walk-grid builds as a work counter, which the code deliberately keeps out because it isn't replay-identical

`docs/design/sim_core.md` §10 (the `planning` bullet); `src/simcore/core/walk.py::WalkTally`;
`src/simcore/core/work.py::WorkCounters.planning`.

Fold 2 (Perf SF-2 / Wire D-N2) added "`planning`: plans, A\* nodes, walk-grid builds and clear calls" to §10, the
work counters' owner, which ends "Tests hold them to exact values, identical on any replay (§2)". `WalkTally.planning()`
returns only `astar_nodes`, `clear_calls` and `plans`; its docstring says `grid_builds` "depends on what the caches
held, so it stays out of them (a restored run starts with none)". `grep grid_builds src` finds it only in `walk.py`.
Failure scenario: the B5 budget pass (which the checklist now names for several planning items) writes a budget
against `WorkCounters.planning["grid_builds"]` from §10 and finds no such key; or someone adds it to match the
design and a restored run's report differs from the live run's, breaking §2's replay identity.

Fix (*unverified*): "`planning`: plans, A\* nodes and clear calls (walk-grid builds are counted outside, since a
restored run starts with no cache)", or drop "walk-grid builds".

### A4. NIT: `sim_core.md` §6 cites O237 for a rule O237 doesn't contain

`docs/design/sim_core.md` §6, "a table's callers are its writers (O237)". O237's rulings are R1 footprint support,
R2 items on authored shapes, R3 reach through walls, R4 the last round; none is about input writers. The rule came
from the delta review's D1, folded by the author. Cite the review finding, or record the rule; don't cite a decision
that doesn't hold it.

### A5. NIT: `applier._params` was added beside two inline copies of the same expression

`src/simcore/core/applier.py::_params` (line 70) and the inline
`MappingProxyType({k: list(v) if isinstance(v, tuple) else v for k, v in asdict(...).items()})` at lines 132 and 163.
How an outcome carries its parameters now has three spellings in one module, and the new one needs a
`type: ignore[call-overload]`. Use `_params` at the other two sites.

### A6. NIT: two design documents grew

Counting words added minus removed in `fold.diff`: `boundaries.md` +3, `sim_core.md` +2 (bodies −6, tile −3,
torch_pilot −2). The rule (B24) is that an existing design document doesn't grow. Trivially recoverable; A2's and
A3's fixes are a chance to cut.

### A7. NIT: `checklists.md` step 6.1b line 343 is stale after fold 2

"which O224 R3 made it do at 5b and §2 doesn't list": §2 lists it now. Folded into A2's fix.

## Checked, no finding

- `scene.py::Scene._check_items_in_open_space`: called once in `build`, after `_check_no_solid_overlaps` and before
  the grid exists, so it is grid-independent as O237 R2 requires; it uses the module's existing "not `air`" notion
  of solid (as `_check_no_solid_overlaps` does). `paths.check_placements` keeps only spawns, which tile §1.3 still
  judges on cells (AR-S9). Each check has one home, and tile §1.3 says which basis each uses.
- `boundaries.md` §6.4's rows now match `fields.INPUTS` (`stage2` leave and lifecycle under the applier row; expiry
  under the motion row).
- tile §2.3 (footprint support, pruning wording), §3.1 (cause per row kind) and §3.4 (stop refused only `no_body` or
  `agent_down`) match `motion.py`, `walk.support_z`, `stage2.lifecycle` and `stage2.acting`/`down`.
- `bodies.md` §6.2 states R9 (`duplicate_id` for a live `body_key`), matching `stage2.join`.
- `stage2.down` is the one rule for `agent_down`; the applier asks it for v0 records, `acting` for body and held
  acts. No new import breaks a layer (13 contracts kept).
- Deferral triggers: PR (3) and PR (4) are step 5b's named PRs in `checklists.md` (the scope owner) and
  `5b_code.md`; step 8's "Line of reach" item flips a named strict red gate; the B5 budget pass is an existing
  backlog item. All real.
