# Wire integrity delta review: step 5b PR (2), the fold

## What I read and ran

Read: `BRIEF.md`; my first-round report (`tree/docs/design/reviews/bodies_code/pr2_state/wire_integrity.md`); the
author's `fold.md`; O224; and every hunk of `fold.diff` that touches a format, a digest, a refusal code, a header
member or a design document: `refusals.py` and `generated/refusals.md`, `body/digest_rows.py`, `tick_digest.py`
(read in full around `record_member`), `walk.py` (`NAVIGATION`, `PRUNE_AHEAD`), `fields.py` and `generated/fields.md`,
`inputs.py`, `intents.py` (`V0_IGNITE_RADIUS_M`), `recorder.py::_line` against `intent_log.py::_record`, `lines.py`,
`body/stage2.py`, `body/held.py`, `kindle.py`, `simulation.py::step`, `work.py`, both slice sims, both re-recorded
fixtures, `checklists.md`, and the edited sections of boundaries §6.3/§6.4, sim_core §6/§9/§10/§14, tile §2.3/§3.1/
§3.2/§3.4/§4 and sem_stimuli §4.5.

Ran, in my own copy (`<scratchpad>/review-pr2-delta/wire_integrity-copy`; `simcore.__file__` confirmed in the copy;
`PYTHONDONTWRITEBYTECODE=1`):
- `pytest` on test_intent_log, test_replay, test_formats, test_tick_digest, test_refusals, test_fields,
  test_checkpoint, test_wire, test_sem_bridge, test_act_validation, test_bodies, test_bodies_guards and
  test_validation: 4821 passed, 2 skipped, 4 xfailed, 2 failed. The two failures are the `test_validation` tests that
  run `git ls-files` (export artefact, as in round one).
- Plant: dropped `int(b.failed)` from `digest_rows._actor`: `test_every_body_field_reaches_its_digest_row[failed]`
  red; restored (diffed against `tree/`).
- Plant: `stage2.acting`'s `if body.failed:` → `if False:`:
  `test_a_failed_agent_s_body_halts_and_its_acts_are_refused_until_it_readies` red; restored (diffed).
- Probe: after `agent_failed`, `Move(None)` (a stop) from that actor → `agent_down` (finding D-N1).
- Grep of the tree for the old header `registry` and `navigation` digests: none left; the new ones appear only in the
  two re-recorded fixtures.

Not verified here: the claim that `tests/fixtures/replay/v2/alley.log` was recorded twice, byte-identical, in
ubuntu:26.04 on the locked stack. On this Mac its digests aren't asserted (bit entries differ), so only CI's Linux job
checks it.

## Statuses of my first-round findings

| Finding | Author's claim | Status (mine) | Evidence |
|---|---|---|---|
| S1 SHOULD-FIX: boundaries §6.3, sim_core §14 describe header v1 | fixed | **fixed** | boundaries.md:461 "Header v2 (O201): `log_header.py`'s `HEADER`"; sim_core §14 "(v2, O201; …)". O201 (sem_stimuli log) does name "intent log v2". No other "Header v1" or "`intent_log.py`'s `HEADER`" remains in `docs/design/`, `docs/plans/`, README or CLAUDE.md. Doc-only, so no plant. |
| N1 NIT: `TickRule._check_one` admits by kind word | deferred to PR (4) | **deferred; trigger real but unrecorded** | PR (4) exists, but `checklists.md`'s step 5b "still open" list names PR (4)'s pilots `i32` and protocol bump, not this. The trigger lives only in `fold.md`, which PR (4)'s session won't read. `intents.py`'s marker still says the reader and recorder "admit them only at vocabulary 0", which is true in effect but not by the check it implies. Fix: one checklist line under PR (4). |
| N2 NIT: v0 `Ignite.check` reads kindle's floor and no maximum | fixed (O224 R4) | **fixed** | `intents.V0_IGNITE_RADIUS_M = (0.3, 3.0)`, used by `Ignite.check` and both slice sims' `_check_fits_the_limits`. The spikes' `fuel.yaml` comment ("at the action limits' minimum", 0.3) is true again, since v0's minimum is 0.3. |
| N3 NIT: sim_core §9 doesn't state the raw-2 bytes | fixed | **fixed** | §9 now: "trailing counters follow as a last row"; member 6 "live rows, then `(actor_id, ready tick)` rows, then the live count"; members 7 and 9 named `actors` and `items`. Matches `record_member` (the trailer goes through `row_bytes`; shape counts `rows` only) and `digest_rows.members`. One residual ambiguity: "as a last row" could be read as counted in the shape, which it isn't. Too small to reopen. |
| N4 NIT: `type_index` default hard-codes version 1 | fixed | **fixed** | `inputs.py` builds it from `ITEM_TYPE_INDEX.version`. |

No status differs from the author's claim except N1, which is deferred with a trigger that nothing on PR (4)'s path
records.

## The fold's formats, checked

| Change | Version / golden / reader / writer | Verdict |
|---|---|---|
| `agent_down` appended to `RefusalCode`, class stage 2 | appended last, so `REFUSAL_NUMBER` keeps every existing number; `generated/refusals.md` §1 contract line and table regenerated; producer `stage2.acting`; client reads strings only and has no list to extend | in step |
| Member 7 gains `failed` | `digest_rows._actor` adds `int(b.failed)`; §9 names it; `BodySnapshot` carries `Body` whole, so checkpoint and restore keep it; plant red | in step |
| `NAVIGATION` gains `prune_ahead` | header `navigation` digest moves; v2 header fixture and v2 replay golden re-recorded; no other file holds the old digest. v2 isn't on main yet, so re-recording v2 in place breaks no shipped log | in step |
| Header `registry` digest moves | caused by `InputSpec`'s new shape (`appenders`, `enders`, the `pilots` input), which `Simulation.identity` digests. The fixtures carry the new value. The **design** doesn't state the new shape: D-S1 | code in step, doc not |
| Recorder's re-encode check | `recorder._line` now mirrors `intent_log._record`'s rule ("not the line its record writes"), so the writer refuses exactly what the reader would refuse. Test with two cases; the author's plant is stated | in step; a fix with a caller on the shipped path (`Recorder.step`) |
| `WorkCounters.planning` | not a digest member or a log field (sim_core §9 "Not members"). §10's list doesn't name it: D-N2 | code fine, doc stale |
| tile §2.3 pruning (16 waypoints), §3.1 cause, §3.2 pilot per region and douse, sem_stimuli §4.5 | `walk.pruned`, `held.douse` (`pilot_ended` carries the douse's `(actor, seq)`), motion-step expiry and `leave` (the kindle's own `(actor, seq)`), `held.kindle`'s second `pilot_live` (field `point_mm`), `stage2.lifecycle`/`acting` | match, except the stop: D-N1 |
| boundaries §6.4 writer table | "the motion step | … expired pilots, their sources" matches `motion.py` calling `PilotsDraft.expired`, the `kindle` module that the registry names as ender | in step |

## New findings

BLOCKER 0, SHOULD-FIX 1, NIT 3.

### D-S1 SHOULD-FIX: `docs/design/sim_core.md::§6` (and §5.1's flow rule) still state the input registry the fold replaced

The fold changed `fields.InputSpec` from one `appender` to `appenders: tuple`, added `enders`, and added a `pilots`
input. Each of these enters the header's `registry` digest (`Simulation.identity` digests `asdict(i)` for every
input), which is why the v2 header fixture's `registry` moved. sim_core §6 owns the registry contract ("This column is
the writers' one owner"). It still reads: "Inputs are declared beside fields: `sources`, `source_exposure` (§3), the
tick's `loads` and pilots, each with its appender (the applier; `Simulation` for `source_exposure`) and one
resolver". After the fold, `sources` has two appenders (applier, `body.held`) and three enders (applier, `body.held`,
`kindle`), and `pilots` is appended by `body.held`, not the applier. Neither §6 nor §5.1 says an input has enders, or
what an ender may do. The only design text the fold edited is boundaries §6.4's writer table, which is a different
contract: who writes the body store, by phase.

Failure scenario: 6.1b adds the flux input. Its author reads §6, declares the flux with a single appender (the
applier), and has no rule for which module may end it, because "ender" exists only in code and in
`generated/fields.md`. The ownership scan then fails on the shipped writer, or the author widens `ENDERS` to match the
code without a design rule behind it. Meanwhile a second implementation of the header (step 9's save, a cross-check
tool) written from §6 can't reproduce the `registry` digest's input half. This is the stale copy that "one owner per
contract" exists to prevent, and it isn't a design that follows the code: the fold made the change and left the owner
section behind.

Proposed fix (*unverified*): in §6, "each with its appenders and the modules that end its rows before its resolver
does (`fields.INPUTS`; `generated/fields.md` prints them) and one resolver". In §5.1, one clause saying an input's rows
are written only by its declared appenders and enders. Both edits are about the same length as the text they replace,
so §6's word budget holds.

### D-N1 NIT: `src/simcore/core/body/stage2.py::acting` refuses a stop, against tile §3.4's "A stop is never refused"

`Applier._body_act` calls `stage2.acting` before every v1 act, so `move {dir: null}` from a failed agent's actor is
refused `agent_down`. Probe: `AgentFailed` then `Move(None)` → `agent_down`. tile §3.4 (WT-S5) states "A stop is never
refused", and the fold moved that section's test into the checklist unchanged ("A stop is never refused … the body is
still"). Nothing physical breaks: the body is already halted, so it stays still. But the receipt is a refusal where
the contract promises none, and the checklist test, written from §3.4, could come out written to whichever side its
author reads first. Either `acting` lets `move {dir: null}` through (it changes nothing on a halted body), or §3.4
gains "except `no_body` and `agent_down`". The second matches `no_body`, which already refused stops before the fold.
Fix (*unverified*): add the exception to §3.4's bullet, the cheaper and truer of the two.

### D-N2 NIT: `docs/design/sim_core.md::§10` doesn't list the new `planning` counters

`WorkCounters` gained `planning` (`plans`, `astar_nodes`, `clear_calls`). §10 is the counters' list ("Tests hold them
to exact expected values, identical on any replay"), and bar 6 compares them on replay. The list stops at "rebuilds,
per cache". A replay comparison or a B5 budget written from §10 won't know these exist, or that `grid_builds` is left
out on purpose (the `WalkTally` docstring explains why). Fix (*unverified*): add "plans, A\* nodes expanded and
segments pruning tested (not grid builds, which depend on the caches)".

### D-N3 NIT: `docs/design/reviews/bodies_code/pr2_state/fold.md` ("Goldens and formats") names a digest the header doesn't have

The note says the header's "navigation, registry and refusals digests move". The header has no refusals digest
(`log_header.WORLD_KEYS`), and appending `agent_down` moves no header member and no existing refusal number. The
`registry` moved because of `InputSpec`'s new shape (D-S1), which the note doesn't say. This is a record, not a
contract, but it is the place a later session looks to learn why a v2 golden broke. Fix (*unverified*): "the
navigation (`prune_ahead`) and registry (`InputSpec`'s appenders, enders and `pilots`) digests move; `agent_down` is
appended, so no refusal number moves".
