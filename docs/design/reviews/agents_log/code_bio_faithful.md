# Code round: Bio-faithful integration (agent line part 4, `phase1/agents-log`)

## What I checked

I read `AGENTS.md` and `docs/code_review.md`, plus `CODE_DIFF.patch` whole and the parts of `REVIEW_DIFF.patch` that touch
the lanes. Design text: `docs/plans/next_steps/agents_4_log.md`, `docs/design/npc_lanes.md` whole,
`sem_stimuli.md` §5, `boundaries.md` §6.3, `npcs_and_sem.md` §3.4 and its §6 table rows, and `agent_channel.md` §9.
Decisions: O271, O272 and O273. Reviews: `reviews/agents_log/s5_bio_faithful.md` and `s5_delta_bio_faithful.md`.
Checklists: `checklists.md` rows 754–762, 780–786, 834–836 and 1159–1164.

Code: `core/stimuli/{npc_lanes,standing,lane_names,receipts,lanes}.py`, `core/batch.py`,
`core/body/stage2.py::_check_bindings`, `core/simulation.py` (`restore`, `_window`, the quiet-tick path),
`core/intents.py::check_pid`, `host/replay.py::_Lanes`, `host/log_header.py::sem_of`, `host/environment.py`,
`host/agent_channel.py::hash_seed` and `tests/test_agents_log.py`.

Maxim: the installed pymaxim **1.3.5** (`importlib.metadata.version('pymaxim')`), read only:
`utils/seeding.py` (`seed_all`, `make_agent_rng`), `embodiment/sem.py::SensorReading` and `mesh/identity.py`. I also
grepped the whole package for `PhysicalEventId`, `EventSequencer`, `receptor` and `pooling`.

Runs, all inside my export: `tests/test_agents_log.py` gave 75 passed and 1 xfailed (O268's strict gate). I wrote a
throwaway probe module, ran it and deleted it. The probes covered:
- (a) leave and rejoin under the same `body_key`, recorded and then replayed;
- (b) a second life that diverges one quantum;
- (c) a producer that returns NaN per-site values;
- (d) a producer that reads nothing;
- (e) `Simulation.restore` without `tables`, recorded and then replayed;
- (f) replay against another producer, and against none;
- the real `_bound_key` document under the test world's laws.

## Checked, no finding

- **The NPC's values come from declared reads.** `BodyReading` opens exactly the bound rows' `reads`, and any other
  read raises `UndeclaredRead` (the test's plant holds this). The producer runs under `grid.reading(reads=())`, so it
  reads no cell. Under the shipped laws, the bound key's closure for `core_temperature` is `need/warmth` v1 and
  `tissue` v1 (probe). That is right today, because tissue exchanges with the fixed reservoir, whose digest is in the
  world part, and not with cell air.
- **No NPC binds to nothing.** If the world has no producer, a table is refused `bindings_invalid` at stage 2
  (`stage2._check_bindings`, through `BodyTick.binds`). The join is logged, consumes its id and opens no lanes.
- **The producer is in the world part.** Replay against another producer, or against none, is refused
  `content_mismatch`, naming `producer` (probe f).
- **Receipts follow §3 and O271.** Only logged records produce receipts (`batch.apply_batch`). Each receipt is
  decided where its stage 2 ends, so `no_igniter`'s hand is the hand that refused it. It is digested at the same
  tick's step 4, in `seq` order, and a null pid is digested as a zero length. The join-only codes have no kind. A
  body that leaves in the tick digests its receipts alone. A same-tick leave and rejoin can't collide on a lane name,
  because a `join` is rank 0, so a live holder of the key refuses it `duplicate_id`.
- **Rejoin (probe a, b).** A rejoin opens fresh lanes. Its replay is exact, and a divergence in the second life is
  refused. It is refused as "no `lane_chains` line names it", not by the lane's name, which O191 allows between
  `lane_chains` lines.
- **Maxim's types and pooling.** Maxim 1.3.5 has no receptor or pooling mechanism; the grep finds nothing outside
  `utils/http.py`. `SensorReading` is one value per sensor. So pooling per receptor class in the core, before the
  reading, gives Maxim what its type expects and doesn't caricature anything. It is `sem_stimuli.md` §3.2's recorded
  design. Nothing in the diff touches `SensorReading`, `ModulatorResult`, `AffordanceSchema`, `Entity` or `_compat.py`.
- **The pid against Maxim.** Maxim 1.3.5 has no `PhysicalEventId` or `EventSequencer`; the grep finds nothing. That
  matches `agent_channel.md` §9 and the roadmap's G17 note: real Maxim sends a null pid, and only the double mints
  one. `check_pid` holds the join form `{agent_id}:{session_id}:{seq}`. Splitting on `:` into exactly three parts
  agrees with the rule that an `npc_key` has no `:` (`checks.identity_key`, `npcs_and_sem.md` §3.4). The 32-hex
  session id agrees with `boundaries.md` §6.3's derivation, and with Maxim's own `uuid.uuid4().hex` session ids
  (`advisor/_session.py:806`) should G17 mint its own. No Maxim change beyond OD-A7 and OD-A18 (already in
  Phase 3) is needed.
- **The run seed (O272).** `make_agent_rng(base_seed, agent_id)` hashes `f"{base_seed}:{agent_id}"`
  (`utils/seeding.py`) and takes any integer, so a run seed below 2⁵³ is fine. `SeedSequence` is fine too.
  `hash_seed` maps the seed into PYTHONHASHSEED's valid range, never 0. Dropping the host's `hash_seed` is right: it
  described the host process, not the run. Maxim's `seed_all` would raise for any seed of 2³² or more
  (`np.random.seed`; verified: `ValueError: Seed must be between 0 and 2**32 - 1`). But nothing here calls it, and
  `npcs_and_sem.md`'s table already records it as BD-13 under OD-A7, so this is no finding.
- **Lane names** can't collide with row lanes (`LaneName` and its `bad` list).

## Findings

### SHOULD-FIX

**BF-1. `Simulation.restore` silently unbinds every NPC when `tables` is left out.**
`src/simcore/core/simulation.py::Simulation.restore` (`tables: Mapping[int, BindingTable] = MappingProxyType({})`).

The parameter is new in this diff, and its default is the dangerous value. With a producer and a standing bound body,
a restore that omits `tables` builds every standing body as `Joined(body_key, None)`. From then on the producer is
never called for that body, and its bound lane digests receipts only. Probe e showed this. Restoring a bound session
without `tables` records a segment whose `sem.standing` key for `runner_a:bound` is `0ca4188e…` (null table). The
same body's join key in segment 0 is `2aa77554…`. Replaying that segment against a restore that also omits `tables`
is **exact**.

**Failure scenario.** Part 8 or part 11 wires a load path and forgets `tables`. Every NPC wakes from the load with no
senses: from §6's "one computation at step 4", its `BoundFrame` values are empty. Replay certifies the segment as
exact, and nothing compares segment 1's standing key with segment 0's join key. The NPC lived a different life, and
the lane, whose job is to catch exactly that, vouches for it. Part 11 owns carrying tables across a restore (W8/D6).
But this diff chose the silent default, and AGENTS.md's "push invariants into types" rule says a collaborator that
must be passed is a required keyword.

**Fix (unverified).** Make `tables` keyword-only with no default, so every restore says what its bodies were bound
to, `{}` included. Or refuse a restore whose world has a producer and standing bodies when `tables` is not given.
Either way, add the probe as a test. A cross-segment check (segment 1's standing key equals the join key its body
had) is part 11's; say so in its checklist row.

**BF-2. The per-site values the seam returns are neither checked nor digested, so the D-2 rule ("a row lane a logged
NPC's table binds is bound") holds nothing yet, and no step is named to make it hold.**
`src/simcore/core/stimuli/npc_lanes.py::_check_produced` and `src/simcore/host/replay.py::_Lanes.joined`
(`self.bound.update(b.row …)`).

`npc_lanes.md` §4 says the producer returns "the body's per-site values of each bound row, the `BodyFrame` values its
row lanes digest". `_check_produced` checks only that `produced.sites` has the right key set. Probe c returned
`{"core_temperature": (nan, 1e300, -5.0)}` with a valid pooled value, and the run recorded and replayed without
complaint. Nothing digests those values; they are dropped after the check.

Replay marks the bound rows' names (`core_temperature`) as bound lanes. But a world's row lanes are its grid `Row`s,
and no row lane over an NPC's site set exists. So the name matches no lane, and the bound set's only effect is to be
non-empty. That is the S5 delta D-2 scenario. With max pooling (`noci_heat`), or with a sub-half-quantum shift of a
mean, a per-site difference is certified by nothing. The fold made the rule contract text, and the code can't hold it
yet.

The checklist's stimulus-laws row (`checklists.md:1159-1164`) tests "each bound value is its binding's pooling of that
tick's digested per-site values". That presupposes per-site digests, but no row says which step builds row lanes over
NPC site sets (`sem_stimuli.md` §5's "(`phase1/agents`)" names a line, not a step).

**Failure scenario.** The stimulus-laws step builds `reduce.py` against this seam. Its test compares bound values with
`produced.sites`, which the producer itself returns, so it compares the producer with itself. The per-site row lanes
never get built, because no row names them. An NPC whose `noci_heat` site value differed in replay, under an equal
pooled count, is certified as having lived the same life.

**Fix (unverified).**
- (1) In `_check_produced`, refuse non-finite site values, and refuse a tuple whose length isn't the row's site
  count for that body. That's cheap, and it makes the returned sites mean something now.
- (2) Add a line to `checklists.md` row 1159: "row lanes over each joined body's site sets for every bound row,
  digested from the producer's `sites`, which the D-3 test compares the bound values against".
- (3) Until then, either say in the replay docstring that the bound-row half of the rule is vacuous, or record it as a
  Known gap with its numbers. A rule that reads as enforced and isn't is what the word-budget lesson warns about.

### NIT

**BF-3. `test_shipped_worlds_build_no_producer` guards a pattern in the source, not the shipped path.**
`tests/test_agents_log.py::test_shipped_worlds_build_no_producer`. It checks the header of `tests._log.start()`, a
test helper, and greps `src/` for `def produce(`. No shipped construction site exists yet (`grep` finds none outside
`simulation.py`), so it can't hold the path BIO-3 worried about. That path is part 8's host building
`Simulation.from_documents(..., producer=…)`. **Trigger:** part 8's first shipped `Simulation` construction. Then the
test should build through that path and assert `identity["producer"] is None`. Put this in part 8's brief, next to
`checklists.md:836`.

**BF-4. The pid's `agent_id` is never compared with the actor's `body_key` in the log.** `core/intents.py::check_pid`
holds only the grammar, and leaves "which agent" to the channel (`agent_channel.md` §9). The bound lane digests the
pid as given. So a receipt can enter the record that one NPC lived carrying a pid that names another NPC's event, if
the channel's check ever regresses. Stage 2 knows the actor's `body_key` and could refuse a mismatch for one string
compare. **Trigger:** OD-A18 or G17, when real pids first appear.

**BF-5. The run seed sits in the session part, and the World will draw from it.** `npcs_and_sem.md` §3.4 roots the
World's generator in the same run seed (`spawn_key=(NS_WORLD,)`). Once it does, `run_seed` is world content, and a
replay that ignores it would rebuild a different world. Today `run_seed` sits in `recorder.header_of`'s `session` and
no world draw reads it, so nothing breaks. **Trigger:** the first `World` randomness. Move `run_seed` into the world
part, or check it in replay.

**BF-6. No lesson was recorded.** The branch teaches two things about putting Maxim into a game: replay certifies an
NPC's stimuli only to half a quantum while Maxim is pushed float64 (O271), and a log can vouch for an NPC's life only
through a producer seam whose identity sits in the world part. AGENTS.md wants such things in `docs/lessons/` in the
same commit. Neither is there; `REVIEW_DIFF.patch` adds no lesson.

**BF-7. No test names replay's refusal of another producer.** Probe f shows it works ("the replay's world is not the
log's: producer"). But no test in `tests/` asserts it by name, and `npc_lanes.md` §4 states it as contract. A
generic world-key test may cover it. One parametrized case would make the guard explicit.

## Maxim: change or pushback

None is needed from this diff. The divergences are pooling in the core, a pid that waits on G17 and OD-A7, and
`seed_all` never being called (BD-13). Each is named in this repo's docs, and the installed 1.3.5 code agrees with
how they are described.

**Counts: BLOCKER 0, SHOULD-FIX 2 (BF-1, BF-2), NIT 5 (BF-3 to BF-7).**
