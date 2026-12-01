# Stage 1b build, delta round 1: Architecture

Reviewed: the fold 04837f2..1de3889. Lens: root cause or band-aid, layer and owner, one owner per contract, separation of
concerns in `runset.py`, `provenance.py` and the reworked scorer, and whether the brief and plan edits match the
owner's rulings and stay within budget.

**A correction to round 1.** A1's fix said to leave "the host side (`serve.py`, the CLI wiring)" out of the freeze; the
author did, and put `run.py` in `UNFROZEN`. But `run.py` isn't only CLI wiring: it chooses each run's prompts and
writes the header the scorer groups runs by, and nothing at scoring checks either. The suggested fix was unverified and
incomplete; AD1 is the result.

`pytest spikes/specgen1b/tests`: 283 passed. Budgets hold: the brief 2,499 words (2,492 before), the plan 2,032 (2,010
before), both under 2,500. Nothing edited in the worktree; scratch under `<scratchpad>/review/delta/arch/`.

## Round 1 statuses (set from the tree)

| Id | Status | Reason |
|---|---|---|
| A1 | fixed | `freeze.FROZEN` names plan §7's instrument; `UNFROZEN` the host side, page and tools; a root file in neither is refused. Building C2 or fixing the page no longer voids the freeze. The new gap is AD1, from round 1's own suggested fix |
| A2 | open (part 3) | "may touch" and "never overlap" now held for every pack (round 1's pack_02 mutation is refused); every example's r1 and r1_h3 forms must convert to its r0 spec. But `read_pack` doesn't require `$functions`: pack_01 copied as pack_03 with "one of $functions" replaced by "one of chair, leg" was accepted, round 1's own scenario. Fix (gap verified, fix unverified): `_check_instructions` requires the H1 delta to name `$functions` |
| A3 | fixed | `instrument.yaml::subcell_solids.readings` holds all three; `run.header` copies `inst.subcell_solids`, so every header carries them; O102 records the owner's ruling on the two open points; the `src/` cross-check is an open checklist line triggered by the S steps |
| A4 | fixed | `--decide-skip` gone; the key header records `cut`; `labels.read_key` refuses anything but `[]` or `["S"]`, `["S"]` only on the test set; `--decide` reads the cut from the key |
| A5 | fixed, see AD2 | Plan §4 states the filter with an owner line; its count is wrong (AD2) |
| A6 | fixed | `prompts.POSSIBLE` is `labelling.POSSIBLE`; `read_instrument` refuses any rule arm outside `B_ARMS`; the sentence numbers are tested against their owners. The reason for keeping `check._world`'s three lines is accepted: `protocol.classify` takes raw content, not a converted spec, and stage 1 can't be edited |
| A7 | open (NIT) | The rejection ("appended, never prepended, so an installed module always wins") is the failure scenario described, not an answer: an installed `protocol`, `score`, `geometry` or `generate` silently replaces stage 1's. Scope the path, or give a reason the scenario can't happen |
| A8 | fixed | Brief §7 says "(sentences frozen apart, O101)", and §4's feedback line cites O101 for `plan_ref` |
| DA7 (fold 2) | fixed except A2 part 3 | Fair-arms invariants enforced on every pack, except the function list |

## New findings

### SHOULD-FIX

**AD1. `run.py::choose_prompts`, `run.py::header` (now in `freeze.UNFROZEN`), and `runset.py::load`: decisions that
belong to the instrument sit in an unfrozen module, and the scorer doesn't recheck them.** Plan §9 schedules an edit to
`run.py` after the freeze (C2's client). `run.py` does more than parse arguments: `choose_prompts` decides which prompts
a run samples (iteration k's slice, the dev pool, the sealed test ids); `header` writes `run.split` and `run.iteration`,
which `runset._context` groups by, and `prompts.ids`; it passes `constrained` to the loop. At scoring, `runset.load`
re-derives every verdict but never compares a run's prompts with `prompts.slice_ids(iteration)` or with its own
header's `prompts.ids`; `score` computes cell metrics and the objective over every sample in the files; only `--draw`
filters to the slice. `provenance.COMPARED` leaves out `spike_tree.stage1b`, so "each run still records them"
(`freeze.py`'s docstring) is a record nothing reads; likewise `__init__.py`, unfrozen though it sets the import path the
frozen modules resolve against. Verified with a scratch test (`<scratchpad>/review/delta/arch/test_ad1_probe.py`, with
the package's fixtures): a run written with `run.run_cell` under a header saying tuning, iteration 1, with samples for
f01 and f06, not iteration 1's slice, was accepted by `runset.load` as `Context(split='tuning', iteration=1)`; the
header's own `prompts.ids` (`["f01", "f02"]`) disagree with its samples, also not refused. Failure scenario: C2's
client is built in `run.py` after the freeze, a change to `choose_prompts` or its pool (an off-by-one k, a pool keeping
impossible prompts) produces runs over a different slice, the scorer reports the objective on them, and the next pack
is chosen on the wrong population. Before the fold `run.py` was frozen, so this was guaranteed. Fix (unverified), root
cause first: move `header`, `choose_prompts` and `run_cell` into a frozen module, leaving `run.py` as argument parsing
and `serve` calls. Also have `runset.load` check that each B-arm tuning header's `prompts.ids` equals
`slice_ids(iteration)`, a dev A3 rerun's ids are the dev pool's, a test run's ids are the sealed file's, and every
sample's prompt id is in its header's ids. Consider freezing `__init__.py`.

**AD2. `stage1b_plan.md` §4 (the fold's owner-attributed line): "from the 120 possible ones" is false; the dev pool holds
127 possible prompts.** Measured with `prompts.tuning_pool()`: mixed 38, furniture 37, barriers 30, glass 22 (127
possible), plus 23 impossible, of 150. The plan is the pre-registration; anyone checking the line against the pool
finds a different count, and if the owner ruled with 120 in mind, the ruling rested on a wrong number. The fold account
(A5 row) repeats it. Fix (count verified): correct it to 127; the line carries the owner's name, so the owner confirms
the corrected line.

### NIT

**AD3. `feedback.yaml::spec_faults.out_of_range.domain`, `reply.py::convert` (`plan_form`), `README.md`,
`instrument.yaml::coordinate_limit_um`: contract points the brief doesn't hold.** `out_of_range` now has two causes and
two sentences, against brief §4's "a fixed sentence per code (`plan_ref`: per cause, O101)". `plan_form` is a new S2
code (`bad_shape` before), recorded only in code and the README. The README and the commit call 100 m "§2.1's"; §2.1
states the rule, and 10⁸ is only proposed, in `subcell_solids.md`'s data table (`instrument.yaml`'s comment says this
correctly). Both new paths are reachable mostly without the grammar (C2), so the stakes are low. Fix (unverified): feed
`domain` with `reach`'s sentence, or record the second sentence beside O101; fix the README wording.

**AD4. `README.md` "How the cited laws are read": the readings restated in a third place, one stale.** The two O102
readings live in O102, `instrument.yaml` and the README's own prose; the README still lists the slice filter as a build
reading citing "plan §3", though plan §4 now holds it as an owner line. Fix: cite O102 and plan §4 instead of restating.

**AD5. `scorer.py::estimable`: a second owner of the draw design.** It infers which composites a cell's draw supports
from the label set's name and the arm (test plus a B arm, or A3), restating what `labelsets.iteration_items` and
`labelsets.test_items` draw. If the draw changes (a fault sample added for C2, say), `estimable` silently reports a wrong
estimate or a wrong None. Fix (unverified): record each cell's draw frame (which candidates were drawable, at what rate)
in the key header at draw time, and have `estimable` read it.

**AD6. `instrument.py::_check_rule_arms`: a function-local import with `# noqa: PLC0415` nothing needs.** The noqa's own
reason says there's no cycle, and the import graph agrees (`arms` imports `reply`, `reply` imports `faults`; none imports
`instrument`). Fix: import `B_ARMS` at module top and drop the noqa.

## Checked with no finding

- `runset.py` has one job, one run set per scoring: context, one pack per cell, the frozen and drift checks, then
  re-derivation.
- `provenance.py` is cohesive; `drift` compares only what re-derivation depends on.
- The scorer keeps `objective`, `decision`, `labelled` and the CLI apart; the cut is read from the key; `--decide`
  refuses outside the test context.
- O102 says what the owner ruled, and the index is regenerated.
- The brief's three-sentence swap and the plan's two lines say what the fold account says the owner ruled (except
  AD2's number).
- `checklists.md` marks done only what the tree holds and leaves the `src/` cross-check open with its trigger.
