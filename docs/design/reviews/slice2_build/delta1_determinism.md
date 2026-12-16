# Slice 2 build, delta round 1: Determinism and replay

Reader: Determinism and replay lens (`docs/code_review.md`). Diff: the fold commit `f576dac` against `fc818ac`.
Experiments ran in an export of `f576dac` under the session scratchpad, one export per plant, with the worktree's
interpreter, `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`. Note: the machine's load average was about 25 during
the runs, so the timings below are upper bounds.

Counts: BLOCKER 0, SHOULD-FIX 2, NIT 1. Round 1's D1, D2 and D3: fixed (D1's line-of-sight remainder is DL1).

## Plants on the new committed log (`session_slice2-log-4.jsonl`)

Baseline: `session_metrics` prints MATCH, `kindles_ok 2`, `rack_trips 1`, `intake_max_c 588.80`, `room_max_c 205.81`,
`rack_max_c 83.54`, `douses 1`. Each plant in its own export:

| Plant | Replay | `test_the_committed_session_log_still_replays` |
|---|---|---|
| `los.clear` returns `True` (round 1's) | **MATCH** | passes |
| `room.intake_c` returns `outdoor_c` (round 1's) | MATCH | fails (`intake_max_c` 20.0, under the 400 bar) |
| `room.draws` sees `total = 0` (the shipped intake path) | MISMATCH, `rack_trips 0` | fails |
| `HESKESTAD` one ulp up | MISMATCH | fails |
| `WIDTH` one ulp up | MATCH | passes (see "Checked") |
| the draw not debited from `Ignite` | MISMATCH | fails |
| a trip stops the fan (the pre-O134 rule) | MISMATCH | fails |

So the log now reaches the plume, the fan's draw and the rack's trip, and a last-bit change on that path moves the
replay. Line of sight is still outside it, and round 1's intake plant now lands on a function the simulation no
longer uses for its state (DL3).

## Findings

### DL1 SHOULD-FIX: the committed log still never blocks a ray, so line of sight is outside the replay golden

Location: `spikes/slice2/tests/test_slice2_metrics.py::_script` (with the scene in `alley.py`).

Round 1's D1 asked for a blocked ray in the golden and for both of its plants to be rerun and to print MISMATCH. The
`los.clear`-always-`True` plant still prints MATCH, and the test passes. Counting the calls through the fixture's
2,600 ticks: 12,558 calls to `los.clear`, all `True`, none `False`. The commit message lists D1 as folded without
saying that this part was not done or that the plant was rerun.

Failure scenario: a later change alters `los.cells_on_segment`'s tie-break, or `clear`'s `own` rule, so that a ray
the wall should block passes (or the reverse). The gate stays green; the first slice 2 playtest log in which the
vendor or the body stands behind the wall from a fire replays MISMATCH, and the verdict reads it as nondeterminism.
The unit tests in `test_slice2_los.py` do guard the law itself; what is unguarded is drift on the shipped replay path,
which is what the fixture's comment promises ("A change to the engine that moves the slice's replay turns this red").

Proposed fix (unverified): add a leg to `_script` in which a solid stands between a burning fuel and the body (round 1
found no shipped position that does it by accident, so it must be scripted), assert in the test that the replay
counted at least one blocked ray (a counter in the Observer, or a dedicated assertion), and rerun the `los` plant to
see MISMATCH. If the owner prefers to leave line of sight to its unit tests, say so in the fixture's comment, so it
no longer claims the replay covers every engine change.

### DL2 SHOULD-FIX: three tests now each replay 2,600 ticks, about 8 s apiece, unmarked

Location: `spikes/slice2/tests/test_slice2_metrics.py::test_the_committed_session_log_still_replays`,
`::test_a_replay_runs_on_the_data_the_session_was_played_on`, `::test_the_replay_command_runs_on_the_logged_data`.

`FIXTURE_TICKS` went from 200 to 2,600, and each of these three tests replays the whole log. `--durations` measured
8.14 s, 8.68 s and 8.77 s; the module took 28 s. A single replay outside pytest took 8.2 s of user CPU (load average
25, so the quiet figure will be lower, but round 1 measured 0.77 s for 1,200 ticks on a quieter box, which scales to
about 1.7 s, still three times over). CLAUDE.md: "Mark anything over a few seconds `slow` and gate it behind a tier
variable." None is marked. The commit message reports the redaction test's speed-up (8 s to 0.3 s) but not these.

Failure scenario: every gate run, local and on the mini, pays about 25 s of serial replay for one golden, and the
next fixture extension (DL1's blocked ray) adds more.

Proposed fix (unverified): replay the committed log once, in a module-scoped fixture whose result the golden test and
the `replay` command test both read (the command test can run `main(["replay", ...])` once and keep its result); give
`test_a_replay_runs_on_the_data_the_session_was_played_on` a short log built as `test_slice2_redact.py::_short_session`
builds one, since what it checks (the logged data is used, not the files on disk) does not need the trip. Or mark the
full replay `slow` behind the tier variable, keeping one short golden unmarked.

### DL3 NIT: the intake the client and the metrics report is not the intake the room received

Location: `spikes/slice2/slice2_server/sim.py::Sim.intake_c` against `Sim._ventilate`.

After the fold, the room is fed `outdoor_c + sum(draws) / (ṁ c_p)`, where `room.draws` caps each fire's share at its
convective power. `Sim.intake_c()`, which `view.client_state` sends and `metrics.Observer` records as `intake_max_c`,
recomputes the intake with `room.intake_c`, which has no such cap. Through the fixture they differ by up to
14.65 K: at tick 360 the reported intake is 87.53 C while the room received 72.88 C (the dumpster's convective power
was 26.6 kW, under `ṁ c_p ΔT`). In determinism terms, the replay's reported figure sits outside the digest's causal
chain: round 1's intake plant now leaves the digest matching and is caught only by the test's `> 400` bar, and a
change that makes the reported intake wrong in the growth phase (where the bar does not look) would pass. Mostly a
Wire and Physics matter; recorded here because it changes what the replay measures.

Proposed fix (unverified): `_ventilate` stores the intake it fed the room, and `Sim.intake_c` returns that stored
value, so the wire, the Observer and the state read one computation; if the fan is off, decide what the reading means
(the plume's air at the duct, or nothing drawn) and say so in one place.

## Checked, no finding

- **The digest after the fold** (`sim.py::Sim.digest`). The new piece of state carried between ticks is
  `Sim._plumes`; it is rewritten in `_ventilate` every tick before anything in the step reads it (`_take`, the body
  and vendor steps and `fire.step` don't touch it; only `view` and the Observer read it, after the step), so it is a
  per-tick derived value, not state. The draws are not stored: each is debited from that tick's `Ignite`, whose power
  lands in `self.sources[...].power_w`, which the digest covers; the no-debit plant moves the digest. `fan_on`,
  `room_c` and the whole `Rack` stay in it. The removal of `fan_running()` removes no state.
- **Order.** `_ventilate` now runs before `_apply` (it was after); both read only that tick's `decisions`, so the order
  change is in the rules (RULES_VERSION 4), not a hidden dependency. `decisions` come from `fire.fuels`, built sorted,
  so `sum(drawn)` and `draws`' sums add in a fixed order.
- **`WIDTH` one ulp up prints MATCH.** Not a gap: the intake sits at r = 0.0 over the dumpster, so the Gaussian is
  exactly 1 there, and the crate's term at r = 3.354 m is many orders below the last bit of 588 K. The coefficient has
  no effect on this scene; its unit test holds it.
- **Hash seeds.** The new log replays MATCH under `PYTHONHASHSEED` 0, 1, 7 and 12345. The new code iterates no set or
  dict whose order depends on hashing. The spikes still have no cross-process hash-seed test (inherited, noted in
  round 1).
- **Versions.** `WIRE_VERSION` `slice2-1` (and every data file's `version`, which `config._top` holds to it, and the
  client's `net.gd`), `LOG_VERSION` `slice2-log-4`, `RULES_VERSION` `slice2-rules-4`. `session_slice2-log-3.jsonl` is kept
  and added to `OLD_FIXTURES`, refused by its version before its data are parsed. `test_slice2_config.py` refuses a
  `room.yaml` at `slice2-0`. The `LOG_VERSION` comment no longer says a rules change leaves the layout alone.
- **The trip window.** The trip at tick 2482 lasts `trip_s` past the fixture's end, so the restart is not replayed;
  the tripfan plant still moves the digest, since the fan's effect is felt within the trip.

## Fold status of round 1's Determinism findings

| Finding | Status | Read from the tree |
|---|---|---|
| D1 (golden blind to slice 2's additions) | fixed | the log lights the dumpster, reaches the intake (588.8 C), the room (205.8 C) and the trip; the test asserts `kindles_ok 2`, `rack_trips 1`, `intake_max_c > 400`; the plume, draw, debit and trip-rule plants go MISMATCH. The blocked-ray part is not done: DL1 |
| D2 (`LOG_VERSION` comment) | fixed | `__init__.py`: "Each of slice 2's rule changes so far also changed a data file's layout, so each bumped LOG_VERSION too." |
| D3 (`room.yaml`'s version names two layouts) | fixed | `room.yaml` is `slice2-1` with the new layout; `WIRE_VERSION`'s comment says it versions the wire and every data file; a `slice2-0` `room.yaml` is refused by version (`test_slice2_config.py`) |
