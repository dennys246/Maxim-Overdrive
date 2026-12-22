# Mass ledger, raw-3 check: Wire integrity

**Checked:** commit `489daea0` (the raw-3 move), its diff alone, against the export at `<scratchpad>/check2/wire`.
Probes are in `<scratchpad>/check2/probe/`. **Run:** `test_tick_digest`, `test_replay`, `test_intent_log`, `test_formats`,
`test_debris`, `test_destroyed_mass`, `test_checkpoint` and `test_determinism` (`-n 8`): 3897 passed, 1 skipped, none
failed.

## Question 1: raw-2 kept in `log_header.SCHEMES`

**Yes, this is right.** It is the same treatment raw-1 already gets. `Header.read`'s docstring says a known older
scheme "is read, so an older log is read whole, and its replay is refused by its world part (`WORLD_KEYS`)", and
`tick_digest` is in `WORLD_KEYS`, so the code matches the claim. I checked it on the real file, not only the test's string
swap. 5b's `alley_raw2.log` reads (40 batches) and replay refuses it with `content_mismatch`: "the replay's world is not the log's:
registry, tick_digest" (`probe/r2.py`). The new test swaps only the scheme string, so it names `tick_digest` alone.
Its comment ("its logs read, and replay refuses them before any tick") is true. A scheme the reader doesn't know
(`raw-4`) is still `bad_version` (`test_intent_log`'s parametrized row).

## Question 2: the re-recorded golden and its neighbours

- **`v2/alley.log` against `alley_raw2.log`** (`probe/hdr.py`): the header differs in exactly two keys, `registry`
  (`90045dad…` → `bcacbc9e…`) and `tick_digest` (`raw-2` → `raw-3`). `environment` is identical. The body has 63 → 64
  lines. The one added line is tick 5's record (actor 9, seq 3, `strike` on `wall_end`, 5e6 J, σ 0.2,
  point (11.6, 2.0, 1.5)). The only other changes are the 40 `tick_digest` lines, whose digests all move, as a scheme
  change must. No lane or other line changed.
- **The 38.4 kg claim:** it holds. At the session's end the pool is 38.4 kg (material id 1) and the air fill 0.0192 kg
  and 289.44 J (`probe/kg.py`). That makes `test_the_session_destroys_solid_mass_so_the_golden_digests_the_debris` reachable.
- **`GOLDEN_TICK_1` and the v2 header fixture:** both are consistent with the code; the tests that compare them pass.
  The fixture's diff touches only `registry` (now the same digest as the golden's header) and `tick_digest: raw-3`.
- **Stale docstrings and citations:** `sim_core.md` §9 now names `sha256/raw-3 (O251)` and lists `debris_pool` and
  `air_fill` in member 4, and `SCHEME`, `TickReport` and `tick_digest.py` agree with it. The roadmap row's claims
  (5b merged in, `raw-3`, the session destroys, Linux re-record, O152) match the tree. I can't verify the Linux
  re-record from here: on this Mac the replay says bits aren't comparable (`blas`, `cpu_features`, `machine`, `os`,
  `python`), which is expected.

## Round 1's W1 (with D1, A-B2)

**fixed.** `SCHEME = "sha256/raw-3"`, §9 states the scheme and its members, the goldens are re-recorded, and the
three tests that had been red now pass. On the same evidence D4 is fixed too, but that is Determinism's to set.

## New findings

### SHOULD-FIX: the raw-2 golden is overwritten, not kept (`tests/fixtures/replay/v2/alley.log`, `tests/test_replay.py::test_a_log_under_the_previous_scheme_reads_but_its_world_is_refused`)

CLAUDE.md says: "Old fixtures stay committed." The raw-1 goldens (`v0/`, `v1/`) are kept byte for byte, and each
has an exact-refusal test. 5b's raw-2 golden is replaced in place, and the reader's raw-2 support is guarded only by
a header made with a string swap of a raw-3 recording.

**Failure scenario:** a later change makes the reader handle a real raw-2 log differently from the synthetic one, for
example by refusing at read on a registry or content detail, or by naming different world keys. Nothing committed
would catch it: the synthetic log carries this tree's registry, so it can't show the real `registry, tick_digest`
refusal.

**Mitigation:** 5b's PRs (2)–(4) are not on `main` yet (the roadmap's 5b row lists only (1) as merged), so the raw-2
golden may never be on `main`. Whether the rule binds a fixture that only lived on a branch is the owner's call.

**Fix (verified for the refusal only):** commit 5b's log beside the new one and assert its exact refusal. On this
tree it is `content_mismatch` with `registry, tick_digest` (`probe/r2.py`).

### NIT: `src/simcore/host/log_header.py::SCHEMES` comment

"raw-1 predates bodies, raw-2 the debris" leaves out the verb for raw-2, so it can read as "raw-2 is the debris
scheme" instead of "raw-2 predates the debris".

### NIT: `docs/design/reviews/mass_ledger/delta1_fold.md`, the A-B2, D1, W1 row

The commit message says it closes D1 (with A-B2, W1) and D4, but the fold table still shows them deferred, with "No
prepush PASS until it folds". This check sets W1 to fixed; the table should record that.

**Not this diff's:** `generation_harness.md` (U8) and `plans/checklists.md`:983 still name `raw-1` as the built
digest. They were already stale under `raw-2`.
