# Stage 1c build piece 1, round 1: Executor

Scope: `git diff --cached 9e63720` in the specgen1c-build worktree, read against `stage1c_brief.md` §4, §5, §7 and §9, and against the plan's §3. Mutations ran on a copy under the scratchpad (`exec1c/m/`). After each run I checked that copy against the tree with `diff -r`, and it matched. Nothing in the tree was written.

**The author's claims hold:**
- **Test count:** 165 tests pass (`pytest spikes/specgen1c/tests --cov-branch`).
- **Coverage:** every package module is at 100% branch coverage. The one partial branch is in `tests/conftest.py`, a test helper.
- **The three named guards:** each one fails when broken. Summing the step 5 and list counts in `rounds.replaces` turns `test_a_revision_that_trades_a_step_5_fault_for_a_list_fault_is_not_kept` red. A cell-centre rule in `grids._meets` turns the view tests red. Moving the seed offsets (`LIST_OFFSET = 300`, `ROUND_STRIDE = 100`) turns the seed and records tests red.

Six of my own mutations survived, though (SHOULD-FIX 2).

## BLOCKER

None.

## SHOULD-FIX

**1. `parts.py::insert` always parses as "A3" and rewrites the reply, which breaks the unconstrained and hosted read path.**

Stage 1b's step 1 parses with `"A3" if grammar else "A0"` (`reply.read`), and C2 runs with `constrained=False` (`loop.run_sample`). `insert` always calls `protocol.parse_reply(content, "A3")`, then re-serializes the reply with `json.dumps`.

- **A fenced reply loses a good object.** I ran a good stool `r1p` reply, wrapped in a json code fence, through `insert` and then `check_attempt(..., grammar=False)` (scratchpad `exec1c/probe1.py`). `insert` cannot parse the fenced text, so it passes it through unchanged. Step 1's A0 reader then finds the `r1p` object without its plan, and the result is `plan_form`. In the final test's hosted lane (step 6), or any unconstrained arm, every fenced object would be scored as an M1 failure. That biases the lane.
- **A repeated key gets laundered.** `json.dumps` of the parsed dict drops repeated keys. In the probe, an `r1p` reply with `"name"` twice comes out of `insert` as a clean r1 and passes M1. O110's repeated-key refusal runs `_repeats(content)` on whatever text `check_attempt` receives. After `insert`, that text no longer holds the repeat. I verified the collapse; I did not run the hosted schema path end to end.
- **The cost:** a later step that calls `insert` as written inherits both problems silently.
- **Proposed fix (unverified):** give `insert` the read mode (`grammar`), and parse exactly as `reply.read` does. On the hosted path, hold the raw reply to the `r1p` schema and to `_repeats` before inserting. Add a test of a fenced reply under `grammar=False`. Plan §3 item 7 describes `insert`'s behaviour but does not mention that it is A3-only.

**2. Six mechanisms the brief and plan state are untested: deleting or changing each one leaves the suite green.**

I ran each mutation against the full `specgen1c` suite (`exec1c/mut.py`):

| # | Mutation | Result |
|---|---|---|
| a | `grids.py::_meets`: replace the disc test with `if False:`, so a cylinder from above is drawn as its bounding square | survived |
| a | `grids.py::_meets`: change `<` to `<=` in the disc test | survived |
| b | `grids.py::VIEWS`: Front `from_high` changed to `True`, so the far face shows instead of the near one | survived |
| c | `view.py::_adjacent` and `chains`: reverse the sort order (`reverse=True`) | survived |
| d | `records.py::read_run`: compare only `key.step` with the header, not the pipeline and prompt set | survived |
| e | `feedback.py::_filled`: check that the slots are a subset instead of equal, so a fault carrying an extra index is accepted silently | survived |
| f | `view.py::_pair`: print `min(depths)` instead of `max(depths)` | survived |

What each one means:
- **(a)** Brief §5 item 4 requires that a part marks only cells its projection overlaps by a positive area. No test holds this for a disc whose bounding square reaches a cell the disc does not. Example: radius 50 cm centred at (50, 50); the corner cell (90..100, 90..100) must stay `.`.
- **(b)** The `twins` and stool fixtures never put two parts at different y depths in one front cell.
- **(c)** The plan's "ties to the lowest index" is untested (see NIT 1).
- **(d)** This is a trust-boundary reader, and the gate wants every rejection path tested. Two of the three causes behind "a sample of another run" have no test.
- **(e)** The only test of this check only covers missing slots.
- **(f)** No fixture has two overlapping primitive pairs between one pair of parts.

**Proposed fix (unverified):** one test per row, each shown red under its mutation before folding.

**3. `records.py::check_sample` accepts calls the seed schedule says cannot happen.**

With `exec1c/probe6.py`, `read_run` accepted all three of these:
- (i) two `geometry` attempt-0 calls, which share seed 7, plus a round 3 call with no rounds 1 or 2, scored 0;
- (ii) a sample whose only call is a round, scored as that round;
- (iii) a sample with no calls and `scored: null`.

`seeds.py`'s docstring promises "no two calls of one sample can share one", and plan §3 item 16 says `null` means "the list never passed". The reader enforces neither.

- **Failure scenario:** a runner bug that records a retry twice, or drops a sample's calls, passes the format gate. The scorer then re-derives from a malformed call history.
- **Proposed fix (unverified):** refuse a repeated (role, attempt, round), and require attempts and rounds to be contiguous from their first. Allow a round only after a geometry call. Allow `scored: null` only when at least one list call exists and no geometry call does.

## NIT

1. **The chain tie rule in plan §3 item 11 does not match the code.** The plan says "ties to the lowest index". `view.py::chains` picks the parent found first in a breadth-first search seeded from the floor. To check, I built parts 0 and 1 on the floor, 5 on 0, 3 on 1, and 7 resting on both 3 and 5 (`exec1c/probe2.py`). The view prints `part 7: 7 -> 5 -> 0 -> floor`. The lowest next hop would be 3. The output is deterministic, so this is a mismatch between the words and the code, not nondeterminism. Fix either the plan's wording or the code, which would pick the parent as the lowest-index neighbour one level closer to the floor (unverified).
2. **The tests only build objects in B2's min/max form, while the baseline is B3 (H3, corner and size).** I ran `insert`, `check_attempt` with `ARMS["B3"]`, `list_faults` and `render` on a B3-form stool (`exec1c/probe4.py`). It passes M1, has no list faults, and gives the same view text. So the code works, but no test covers the arm later steps will actually call. Add one B3-form case.
3. **The reader allows `scored: null` more widely than plan §3 item 16 states.** It accepts null for any sample with no geometry call, including a T1 sample with no calls at all. This overlaps with SHOULD-FIX 3.
4. **A missing key in an `r1p` reply comes back as `plan_form`.** Example: no `intent` (`probe1.py`). The feedback then blames the plan, not the form. Under a grammar this can't happen; unconstrained, it can.
5. **`test_specgen1c_parts.py`:** the `# type: ignore[arg-type]` on the last `listcheck.passes(...)` line is there only because `STOOL` was narrowed in an earlier assertion. Narrowing it locally would remove the ignore.
6. **Type checking:** `mypy --strict` on the package modules reports only stage 1b's existing `jsonschema` stub error. I could not get a clean `mypy --strict` run over the tests directory, because of module mapping (`_support1c` is found under two names). So the hand-off's claim that the tests are type-clean is unverified by me.

## What I checked

**Seeds**
- The seeds match brief §7 exactly.
- `geometry` delegates to `protocol.retry_seed`.
- `bool` and `float` inputs are refused for the base seed, the attempt and the round.
- All 1,100 allowed inputs give distinct seeds, held by a test that fails when an offset moves.

**`parts-1`**
- The schema copies pack 4's part-name pattern and the instrument's function list, and the reader refuses a drift in either.
- `on` is quoted, so YAML 1.1 does not read it as `True`.
- The causes run in the brief's order; one mutation reordering them was caught.
- The strict hooks give `form` for NaN, 2⁵³+1, a repeated key and deep nesting.
- `parts_budget` takes 12 and the engine's limit of 32 from code.
- A duplicated `on` entry inserts and passes stage 1b's plan check.

**`insert`**
- Its output key order is `R1_KEY_ORDER`.
- A reply's own plan never enters in any form I tried: `r1` with parts, `r1p` plus parts, and `r1p` relabelled `r1`.
- A reply that doesn't parse, including an integer past Python's digit limit, is passed through to step 1.

**List check**
- It runs only where step 5 ran, which is every M1 pass.
- Every short part is reported, in order.
- `passes` combines stage 1b's pass with no list fault.

**Rounds**
- Flags are compared as sets and counts separately; the summed and length-based mutations were both caught.
- The Hypothesis property test holds that M1 and C1 candidates never fall.
- `run_rounds` refuses replies after the loop ends and a start that failed M1.

**View**
- Projection orientation is right-handed for all three views: I checked right = view direction × up.
- Distances are exact for upright prisms, and the depth mutations were caught.
- Gaps are shown up to 5 cm inclusive (mutation caught).
- An object at 300 cm renders, and 301 cm is refused upstream at step 2 (`probe3.py`), so the 30-cell limit can't trip on an M1 pass.
- The two-process `PYTHONHASHSEED` test fails when a set of names is printed (`mut3.py`), so it can go red.

**Records**
- Every refusal in the parametrized table matches its own message.
- The pipeline digest is re-derived.

**Tooling and the plan**
- Running stage 1b's tests, stage 1c's tests, `tests/test_isolation.py` and `tests/test_tooling_config.py` together gives 730 passed.
- ruff check and format are clean.
- The `pyproject.toml`, `prepush.sh` and `ALLOWED_SPAWNS` edits match plan §2.
- Plan §3 items 1–10 and 12–17 match the code, except where items 7, 11 and 16 are noted above.
