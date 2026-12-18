# Determinism and replay review, delta round (validity floor build, fold fd17532..7e96e90)

Reader: the Determinism and replay lens. Export: `<export>`, a git archive of `7e96e90`. The before side is my
round-1 export of `4b4880b`, which has the same code as `fd17532`: `4b4880b..fd17532` adds only review reports under
`docs/`. Python: `<venv>`, run with `PYTHONDONTWRITEBYTECODE=1` and `PYTHONPATH=src:.`.

Result: both round-1 findings are fixed. The fold has no new defect in this lens. The committed goldens don't need
re-recording.

## Round-1 statuses

| Id | Status | Evidence, from the tree |
|---|---|---|
| D1 | fixed | `tests/test_replay.py::test_the_v0_golden_reads_and_migrates_but_its_world_is_refused`'s docstring now reads "so the match is exact: it fails if either reason goes". That is what the assertion does: in round 1, removing either reason turned the test red. The brief's "say in the PR why not" is now met in the test itself. Restating it in the PR body costs nothing, but its absence isn't a defect in the tree. |
| D2 | fixed | `docs/design/reviews/validity_floor_build/README.md` §"The golden's recording" now keeps the procedure in the tree: the `docker run --rm --platform linux/amd64 ... ubuntu:26.04` line, `record.sh` verbatim, and what it printed. It uses placeholders (`<src>`, `<out>`, `<record.sh>`), and a grep finds no home or temp paths. It says plainly that `scripts/check_lock.py` wasn't run, and gives the evidence that stands in for it: numpy and scipy equal the lock, and the environment entries equal main's golden's. I checked that in round 1. Not adding `check_lock.py` is a stated choice for a recording already made, and doesn't make D2 open. |

## New findings in the fold

None.

## What I checked, with evidence

1. **Do the goldens record anything the fold changed? No.**
   - **What the header covers.** `Simulation.identity` builds the header's world part from these:
     - the documents' entries (`inputs.build`: each format's name, version and digest of the document as read);
     - `dx_um`, `config` and the law tuple;
     - `tick_digest`;
     - `registry`, a digest of `fields.FIELDS` and `fields.INPUTS` only;
     - `budget`.
   - `intent_log.world_of` adds `vocabulary` and `protocol`, both integer constants.
   - **What the fold touched.** It edits neither `fields.py` nor any data file, nor any law or the tick loop.
     - `refusals.py`: a comment, and the prose `render()` writes to `docs/generated/refusals.md`. No `RefusalCode`
       value changed, and no header digest covers refusal codes.
     - `chemistry.py`: a docstring.
     - `fuel_feeds.py` and `fuel_catalogue.py`: load-time code that sees a header only through the documents it
       accepts.
   - **Measured on this machine.** `record_golden()` (the scripted session `alley.log` is recorded from) gives
     byte-identical text before and after the fold: sha256 `5dbf9267…` and 5,524 bytes on both sides.
   - `tests/fixtures/replay/v1/alley.log` and `tests/fixtures/formats/v1/intent_log_header.json` are byte-identical
     between the two exports (`cmp`).
   - In the fold's export, `test_replay.py`, `test_intent_log.py` (the `encode_line` header golden among them),
     `test_fuel_catalogue.py`, `test_chemistry.py`, `test_refusals.py` and `test_determinism.py` pass: 475 passed.

2. **`fuel_feeds.py::Feeds.of` and `_downstream` are deterministic.**
   - Sets are used only for membership and difference:
     - `feeds_into` is keyed by `sorted(set(pool.values()))`;
     - the reactions are walked through `sorted(chemistry.reactions.items())`;
     - `_downstream` starts from `sorted(feeds_into)` and pushes `sorted(feeds_into[...] - seen)`;
     - the result holds `frozenset`s, read only through `in`;
     - `reach` is built over `sorted(pool)`, with each tuple in the order of `sorted(...)` liquids.
   - No set's iteration order reaches an output.
   - **Hash-seed run.** A probe (`floorreview/feeds_probe.py`) prints `Feeds.of(...).reach` for three chemistries: the
     fire fixture, E1's two-hop edit, and a variant with a char↔wax cycle. Under `PYTHONHASHSEED=0`, `1` and `12345`
     on the fold, and `7` on the pre-fold code, it printed the same output every time (sha1 `93bb17ee…`). The
     rewrite also didn't change reach on any of the three, the cycle included.
   - **The pool-mate self-edge.** The rewrite drops the old exclusion (`pool[product] != src`), so a reaction whose
     yield lands in its own pool now adds a self-edge. `_downstream` starts each walk with `seen = {start}`, so the
     self-edge is skipped and reach is unchanged.

3. **`fuel_catalogue.py::_melts_retained`'s `held` is deterministic and gives the same floats.**
   - It is a dict comprehension over `sorted(density)`, read only by key (`held[n]`), so its order can't matter.
   - Each value is `_liquid_density(n, feeds, density)`, exactly the call previously made per corner. It is a pure
     function of `n`, the min over `density[...]` of `n`'s reachable liquids or its own density, so `math.fsum` gets
     the same addends in the same `sorted(corner.items())` order.
   - It can't raise where the old code didn't. Every name in a liquids tuple is a melt's product, so it is a
     component and a key of `density`. Computing it for components no recipe uses therefore adds no refusal and
     doesn't change which refusal a recipe hits first.
   - The retention-cap tests pass unchanged.

4. **The new test is deterministic.** `tests/test_fuel_catalogue.py::test_a_liquid_two_reactions_away_is_reached`
   builds a fixed chemistry and compares tuples, with no RNG, clock or ordering dependency. Its guard proof (cut the
   walk at one hop and it goes red) is the Executor's to check, not this lens's.

5. **Nothing in the fold reaches the simulation's tick path.** The fold adds no caller of `Reaction.rate_per_s` (still
   none in `src/`), and the catalogue is built at load. No clock, RNG, thread or builtin `hash()` appears in the
   diff, and `test_determinism.py` passes (the nondeterminism scan and the hash-seed subprocess test).

Not checked here, and only CI can check it: the golden's digest-for-digest replay on GitHub's `ubuntu-26.04` runner.
The fold doesn't move it, since the code-side recording is unchanged (point 1).
