# Code review, SEM 5a half, Executor lens (phase1/sem-5a at f3c0090, diff vs origin/main 6e48771)

**Summary.** The shipped path works and is tested. `Simulation.step` computes lane digests at §4.1's step 4 (after the
per-tick laws, before physics) and `TickReport` carries them. `Recorder` writes `sem_of(simulation)`. `read_log` reads
v1 and migrates v0 in each version's own form. `replay` compares the world's slots and chains. In shipped worlds,
which have no rows, every lane member is null, and the v1 golden replays. Ten of eleven plants I ran went red,
including the four the checklist names: comparing no lanes, comparing `lane_chains` only, `EMPTY_SEM` back in replay or
the recorder, and lanes digested after physics. The eleventh stayed green. The writer's lane-sized tick-line reserve
can be reverted with the whole suite green, which contradicts both the checklist's "tested at the 64 MiB bound" and
the plant commit ae196b2 claims. I also found a replay case where an equal-keyed lane diverges and the replay still
says `exact`, against `sem_stimuli.md` §5. Producers miss laws that reach a row through Topology. The per-tick slot
never runs a law's `prepare`. DE N6, re-measuring the known gap on `v1/`, is not built. New modules are 100% branch
covered by their tests. **Counts: 0 BLOCKER, 5 SHOULD-FIX, 3 NIT.**

### E1 SHOULD-FIX: src/simcore/host/recorder.py::Recorder.__init__: nothing guards the lane-sized per-line reserve on the writer's path
**Claim:** checklist "Step 5a" says the reserve is "tested at the 64 MiB bound with the toy rows" (DE N5, DW D5).
Commit ae196b2 lists "a fixed tick-line reserve" among plants that went red. The only test,
`test_sem_lanes.py::test_the_writers_reserve_covers_a_tick_line_with_every_lanes_chain`, checks the arithmetic of
`tick_line_bytes`. It does not check that `Recorder` uses it, and it does not run at the bound.

**Failure scenario:** a refactor sets `self._line_bytes = tick_line_bytes(())`, for example by hoisting it to a module
constant as `_TICK_LINE_BYTES` was before. The suite stays green. A log with N lanes then nears 64 MiB, and its next
published line that carries `lane_chains` is about 150·N bytes larger than the reserve. The writer writes the log past
`MAX_LOG_BYTES`, and `loaders.read_log_text` refuses the whole file. That is the bug report a crash leaves.

**Evidence (mutation, in my export):** I replaced `tick_line_bytes(header.lanes)` with `tick_line_bytes(())` in
`Recorder.__init__` and ran `pytest tests/test_sem_lanes.py tests/test_intent_log.py tests/test_replay.py`:
**155 passed**.

**Fix (unverified):** follow `test_intent_log.py::test_a_tick_that_could_take_the_log_past_its_budget_is_refused_before_anything_happens`
with `rows=(ProbeRow(),)`. Set `MAX_LOG_BYTES` to the header's size plus `tick_line_bytes(("probe",))` minus 1.
Assert that the first step is refused `over_budget`, and that it fits at exactly the reserve.

### E2 SHOULD-FIX: src/simcore/host/replay.py::_Lanes.compare: an equal-keyed lane that diverges leaves the replay `exact` when another lane's key differs
**Contract:** `sem_stimuli.md` §5 says "differing chains under an equal key make the replay inexact". The code compares
the combined chain only when every key matches (`_same`). Otherwise it compares only on lines that carry
`lane_chains`, at the first published tick and then every 100 or more ticks. A divergence after the last such line is
never seen. Because `_same` is false, the "counts as bound" fallback (`lane_difference` set, `lanes` empty) never fires
either.

**Failure scenario:** a log is recorded with rows `probe` and `zz`. It is replayed with `zz`'s `derivation_version`
bumped, an unbound row the policy only reports, and with `probe`'s reduction moved one quantum from tick 50. Once the
agent line refuses bound lanes, a bound `probe` that diverges passes replay whenever an unrelated unbound row changed
its version.

**Evidence (probe script run against my export):**
```
60 ticks, zz bumped:  exact True  lane_difference None lanes ()        sem ('lanes.zz',)
60 ticks, same keys:  exact False lane_difference 50   lanes ()
105 ticks, zz bumped: exact False lane_difference 101  lanes ('probe',)   # tick 101, not 50
```
**Fix (unverified):** the format can't recover the combined chain over equal-keyed lanes alone. So when keys differ,
replay should say that the equal-keyed lanes went uncompared after the last `lane_chains` line, for example
`lane_difference` set to the first unverifiable tick, or `exact` false. Otherwise the contract should state the limit
and extend "counts as bound" to it. Either way, add a test with the 60-tick case.

### E3 SHOULD-FIX: src/simcore/core/stimuli/lanes.py::lane_key: producers leave out laws that change a row's reads through Topology requests
`damage.loads` and `damage.thermal` change `material` by making Topology requests. The registry names only `topology`,
`construction` and `loader` as writers of `material`, and the laws declare `writes=("integrity",)`. The closure follows
declared `writes` only, so the code meets the contract's words ("declared reads and writes"). It misses their purpose,
`producers say which lanes [a law change] reaches (D13)`.

**Evidence (run):** with `DEFAULT_LAWS`, `lane_key(ProbeRow(reads=("material",)))` has producers `()`.
`ProbeRow(reads=("temperature",))` has only `heat`, although a change to `damage.thermal` moves which cells are
destroyed and so the temperature the row reads. `ProbeRow(reads=("integrity",))` does list all three laws.

**Failure scenario:** a row that reads `material`, such as a sight row, keeps one key across a bump of
`damage.thermal`. D13's report of "lanes a law change reaches" names none. The world part refuses the change first,
which limits the harm today. The A3-S5 test plants only a chain of direct writes, so it can't show this.

**Fix (unverified):** treat a law's declared topology request kinds as writes of the fields Topology writes, which
needs a contract line at §5. Otherwise record the limit there. It is a contract choice: it goes to the owner, and is
not this lens's to settle.

### E4 SHOULD-FIX: src/simcore/core/physics.py::Physics.run_tick: a per-tick law gets no `prepare` and its `Changes` are dropped
`run_tick` passes `LawInputs()` and never calls `law.prepare`. `run(...)` calls `_prepare` on the first substep and
after edits. `run_law`'s returned `(changes, destroyed)` is discarded, so a per-tick law's load effects and its count of
destroyed cells vanish with no check like `resolve_loads`'s. `check_laws` now accepts `per_tick` (it is in `_RUN`), so
5b's body law can be put in the slot and runs with empty inputs, and nothing signals it.

**Why tests miss it:** the test law in `test_simulation.py::_Logged` returns `LawInputs()` from `prepare`, so whether
`prepare` ran can't change its result.

**Failure scenario:** 5b's body law builds its inputs in `prepare`, as the `sim_core.md` §5 seam says order-sensitive
reductions do. In the slot it steps every tick on empty inputs, a silent no-op of the kind CLAUDE.md forbids.

**Fix (unverified):** call `prepare` for the per-tick group with the tick's exposure, and test it with a law whose
`prepare` returns a sentinel. Otherwise refuse, in `check_laws`, a per-tick law until 5b states its inputs. Either way,
handle or refuse the `Changes` and the destroyed count as `resolve_loads` does.

### E5 SHOULD-FIX: docs/known_gaps/replay-across-environments-checks-no-outcome-class.md: DE N6 is not built
The checklist's migration item says "the cross-environment known gap's measurements are rerun on `v1/` (DE N6)". The
gap still reads "Measured so far, on `v0/alley.log`". `tests/test_replay.py::test_the_committed_golden_replays_digest_for_digest_where_its_bits_match`
did not change, so its docstring's "recorded … under emulation dispatching numpy at X86_V3 … X86_V2 and X86_V3 gave
equal digests on every tick" now describes `GOLDEN = v1/alley.log` without anyone having measured it there. The commit
messages for the v1 golden (6ba33bb, f3c0090) don't mention a re-measurement.

**Evidence:** I measured the arm64 half on v1 myself. I recorded the scripted session on this Mac (arm64, macOS,
locked stack) and compared it with `v1/alley.log`: 14 ticks, **only tick 3 differs**, the same as v0. The arm64 number
holds on v1. The X86_V2/V3 dispatch equality and the 24.04-versus-26.04 equality remain unmeasured on v1.

**Fix:** rerun the two x86 measurements on `v1/`, record them in the gap with "on `v1/`", and mark the checklist item.

### N1 NIT: src/simcore/host/intent_log.py::MAX_LANES: "each well under 1 KiB" is false at the schema's bounds, and the writer doesn't check its header line
At the schema's bounds (64 producers with 64-character names, int32 versions) one lane entry is 6,265 bytes, and 1,024
of them make a 6.4 MB header. `Recorder.__init__` writes the header without checking `MAX_LINE_BYTES`, and `read_log`
refuses it, so the writer can write a header its own reader refuses. Realistic headers are far smaller: three short
producers give 223 bytes per entry and 229 KB at 1,024 lanes. I measured with `canonical()`. Fix: bound the header
line in `header_of`, or correct the comment.

### N2 NIT: src/simcore/core/stimuli/lanes.py::_quanta: a count past int64 raises `struct.error`, not `ValueError`
Its sibling refusals are `ValueError`. A row value past about 9.2e18 quanta, such as 1e16 K at 1e-3, raises
`struct.error` inside the window. The tick rolls back correctly, but the error type is not the one the rest of the
module raises. The comment acknowledges it. Fix: an explicit range check that raises `ValueError`.

### N3 NIT: pyproject.toml::host-reaches-no-maxim: the new log modules aren't listed
The contract's comment says each module on the log path is "listed, not covered by accident". The new modules
`simcore.host.lane_chains`, `simcore.host.intent_log_v0` and `simcore.core.stimuli.lanes` are covered only through
`intent_log`'s and the simulation's imports. They are covered today, but only by that accident. Add them to the
contract and to `test_replay_and_its_log_reach_no_agent_indirectly_included`.

## What I checked
- **Diff and commit claims:** all of `src/`, `scripts/gate_rows.py`, `pyproject.toml` and the tests, plus the commit
  messages for ae196b2, 42a694e, 6ba33bb and f3c0090. The plant claims in ae196b2 hold except the reserve (E1).
- **Tests in my export:** test_sem_lanes, test_intent_log, test_replay, test_simulation, test_fields, test_formats:
  2,777 passed. test_ownership, test_input_allowlist, test_lint_gates, test_laws, test_checkpoint, test_tick_digest and
  test_determinism passed too. Three tooling tests fail only because an export has no `.git`.
- **Branch coverage:** lanes.py, lane_chains.py, intent_log.py, intent_log_v0.py, recorder.py and replay.py each have
  no missed line or branch under these tests. In simulation.py and physics.py the missed lines predate this diff.
- **Plants, red (each restored):**
  - replay's SEM slots set to all null (5 tests red; the first try, with an unimported `EMPTY_SEM`, was a NameError and
    didn't count);
  - the recorder's SEM slots set to all null (12 red);
  - no `lanes.compare` (2 red);
  - `_same = False`, comparing `lane_chains` only (2 red);
  - lane digests taken after physics (3 red);
  - `runs` without `_ticking` (1 red);
  - `cells` without `_ticking` (2 red);
  - `from_v0` without its refusal (2 red);
  - `Chains.placed` without its name check (1 red);
  - the reader not calling `placed` (6 red).
- **Plant, green:** the recorder's reserve at `tick_line_bytes(())` (E1).
- **Probes:**
  - an unpublished tick in a log with lanes writes null lane members, the next published line carries `lane_chains`,
    and replay agrees (`unchecked=(1,)`, no lane difference);
  - divergence with another lane's key changed (E2);
  - `lane_key` over the shipped laws (E3);
  - arm64 against `v1/alley.log` (E5).
- **Checklist "Step 5a", SEM half:**
  - built and tested: lane keys and closure (with E3's limit), per-tick digests in `TickReport`, chains and their
    placement, the hex format fixture with ties, the reader refusing names the header doesn't list, v1 slots with
    `binding_vocabulary`, the world's slots in both `Recorder` and replay, the v0 migration and its refusal with gate
    rows, the v0 golden refused `content_mismatch: registry`, the v1 golden, the reserved `contact_exchange` and
    `radiant_emitters`, the `per_tick` slot (E4), and the recursive `forbidden` lists with `as_packages = false` and
    equality tests;
  - only claimed: the 64 MiB-bound test (E1) and the rerun on `v1/` (DE N6, E5);
  - present in docs: `receipt_version` at §6.2, BD3 at `boundaries.md` §4.4, and the refuse-on-bound branch moved to
    "The agent line's PR".
