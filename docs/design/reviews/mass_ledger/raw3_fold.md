# Mass ledger, raw-3 check: the fold

Determinism and Wire integrity read `489daea0` (the raw-3 commit, after 5b's code was merged in) on its diff alone,
2026-12-21; their reports are this directory's `raw3_*.md`. They set round 1's D1 (with A-B2, W1) and D4 `fixed`.
Determinism found nothing new; Wire found one SHOULD-FIX and two NITs. Every status below is the author's.

| Finding | Severity | What was done | Status |
|---|---|---|---|
| Wire: 5b's raw-2 golden was overwritten, so raw-2 reading was guarded only by a raw-3 log with its scheme string swapped (Determinism noted the same) | SHOULD-FIX | 5b's v2 golden is kept byte for byte as `tests/fixtures/replay/v2/alley-raw2.log`, as v0's and v1's are; `tests/test_replay.py::test_5bs_raw_2_golden_reads_but_its_world_is_refused` reads its 40 batches and requires the exact refusal (`content_mismatch`, "registry, tick_digest"), replacing the swapped-string test. With raw-2 dropped from `log_header.SCHEMES` it goes red | fixed (author's) |
| Wire: `SCHEMES`' comment lacks a verb | NIT | "raw-2 debris": raw-1 predates bodies, raw-2 debris | fixed (author's) |
| Wire: `delta1_fold.md` still read D1 and D4 as deferred | NIT | Both rows now record the deferral and the readers' `fixed` | fixed (author's) |
| Wire (outside the diff): `generation_harness.md` U8 and `plans/checklists.md` restated the scheme as `raw-1` | NIT | Both now cite `sim_core.md` §9's tick digest without restating its scheme (one owner per contract) | fixed (author's) |

Not checkable off CI: whether the new golden replays bit for bit on CI's Linux runners (both readers).
