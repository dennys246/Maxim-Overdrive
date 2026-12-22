# Mass ledger, raw-3 check: Determinism and replay

This is a narrow check of `489daea0` (`<scratchpad>/check2/raw3.diff`), done in a private export
(`<scratchpad>/check2/determinism`). Runs used `PYTHONDONTWRITEBYTECODE=1`, `PYTHONPATH=src:.` and the mass-ledger
venv's interpreter. Every mutation was restored and checked with `diff -q` against a saved copy. I used no git and no
network, and touched no sealed or excluded path.

Baseline: 3897 passed and 1 skipped (a tier variable) across `test_replay`, `test_tick_digest`, `test_checkpoint`,
`test_debris`, `test_determinism`, `test_intent_log`, `test_formats` and `test_destroyed_mass`.

## Answers to the coordinator

**1. Should a raw-2 log be read and then refused at its world?** Yes. This is the reader's stated rule
(`log_header.py::Header.read`: "a known older one is read ... its replay is refused by its world part"), and raw-1
is already handled that way. A raw-2 log can't replay bit for bit under raw-3, because every tick digest hashes the
scheme tag and two new members. So refusing it before any tick with `content_mismatch` naming `tick_digest` is the
right outcome. It is also more useful than `bad_version`: the log stays readable as a bug report.

The new test `test_a_log_under_the_previous_scheme_reads_but_its_world_is_refused` pins this and can fail:
- **M-Q1a**, `"sha256/raw-2"` dropped from `SCHEMES`: red at `read_log`, with "this reader knows sha256/raw-1,
  sha256/raw-3".
- **M-Q1b**, `"tick_digest"` dropped from `WORLD_KEYS`: red, "DID NOT RAISE".

The match `not the log's: tick_digest$` also pins `tick_digest` as the only difference.

One caveat: the test makes its raw-2 header by rewriting a raw-3 recording. 5b's raw-2 golden itself was replaced
in place, which §12's "re-records the newest directory" allows. No committed raw-2 bytes remain in the tree. That is
acceptable, because the header shape is otherwise identical.

**2a. Does the new golden's header differ from 5b's only in `registry` and `tick_digest`?** Yes. Comparing
`alley_raw2.log` with the new `v2/alley.log`, those are the only differing keys. `environment` is identical,
including every bit entry and `cpu_features`. There are 64 lines against 63: one more record (tick 5's
5e6 J strike on `wall_end`, actor 9, seq 3), with every other record equal and 40 digest lines in both. The format
fixture `v2/intent_log_header.json` likewise differs only in `tick_digest` and `registry`.

I can't replay the golden on Linux here; on this Mac the golden test compares no digest. As cross-evidence, I
recorded the session here:
- Its 40 raw-3 digests equal the golden's on 39 ticks. Tick 3 differs.
- With `SCHEME` set back to raw-2, the debris members removed and the tick-5 strike commented out, the recording
  equals 5b's raw-2 golden on the same 39 ticks, again all but tick 3.

So the tick-3 mismatch is the existing cross-platform difference (the first strike's record row), not this commit.
The re-record is consistent with the code.

**2b. Does the pool become non-empty on every tick after 5?** Yes. The probe `<scratchpad>/check2/probes/pool.py`
gives a pool of 38.4 kg and 506,880 J, with an air fill of 0.0192 kg and 289.44 J. It is zero at ticks 1–4 and
non-zero at every tick from 5 to 40.

`test_the_session_destroys_solid_mass_so_the_golden_digests_the_debris` can fail: with the tick-5 strike commented
out (**M-D4**), it goes red with `0.0 > 0.0`. Together with `test_the_golden_is_the_scripted_session_recorded_on_linux`,
the golden and the session can't drift apart without a test noticing.

**2c. Does `GOLDEN_TICK_1` still exercise every member?** It exercises every member the code has, but not all with
content:
- At tick 1 the members are cells (member 1), `sources`, `source_exposure`, `regions`/`debris_pool`/`air_fill`
  (member 4), `records`, `pilots`, `actors` and `items`.
- Member 8 (`body_points`) doesn't exist yet ("from 5b PR 3").
- The debris members are the empty pool, so the golden pins their encoding (one row per material id, f64 zeros) but
  no booked value. Non-zero debris bytes are pinned only by the alley golden, and only on CI's Linux image.

The comment claims only what was re-recorded, and that claim is accurate. The golden is sensitive to the new
members: with `debris_pool`'s id column dropped (**M-G1**), it goes red.

## Round 1 statuses (reviewer-set)

| Finding | Status | Read from the tree |
|---|---|---|
| D1: scheme tag unchanged with two new members | **fixed** | `tick_digest.py::SCHEME = "sha256/raw-3"`. The module docstring, `TickReport`'s docstring and §9's heading ("`sha256/raw-3` (O251)") all name it. §9 member 4 lists `debris_pool` then `air_fill`. Three goldens are re-recorded: `GOLDEN_TICK_1`, `v2/intent_log_header.json` and `v2/alley.log`. No `raw-2` is left in `src/` except the `SCHEMES` entry. Not checked: that the commit message names the break, as §12 asks. I can't read git. |
| D4: the replay session destroyed nothing | **fixed** | Tick 5's strike destroys cells, the pool is non-zero from tick 5 through 40, and the new test is proved red by M-D4. |

## New findings

None. The commit changes no booking arithmetic or order, and outside the tick-5 record the golden's records equal
5b's. Two limits remain on what was checked: Linux bit-identity of the new golden is CI's to confirm, and the
commit message's break note is unchecked.
