# Delta round, Executor: the fold `ff654e3..1fde825` (validity_floor_build.md, validity_floor.md §3/§5, 6_1_solid.md item 7)

## Summary

All 8 round-1 findings are `fixed` in the tree. The delta has 0 BLOCKER, 2 SHOULD-FIX and 3 NIT. The revised exit test
works. Run against today's tree in a scratch archive, each new line stops the script under `set -e` (rc 1). The fixed
`! grep … || exit 1` passes when nothing matches. The pattern hits only `chemistry.py` (11 lines), `fuel_catalogue.py`
(22), `fuel_feeds.py` (3) and `gate_rows.py` (1), so the commit message's "only the four files the build changes" is
true. Every name in the pattern matches code the build removes; I counted each alone. The fold's other code claims also
check out: `test_validation.py`'s `must be 1, got 0`, `_newer`'s `(1, 0)` loop, the newer-format row, the v1 holder
test, `Feeds.order`/`_fed_first` having no other reader, the gate row `Feeds.largest`, and the load-time gap's "most of
it in `Feeds.largest`". There are two problems. The design document grew, against O22. And the exit test hardcodes `v0`
as the frozen golden, while the fold's own W2 text says the live directory can move.

## Round-1 status (read from the tree at 1fde825)

| id | severity | status | evidence |
|---|---|---|---|
| E1 | BLOCKER | fixed | The exit test now reads `! grep -rnE "…" src scripts \|\| exit 1`. On today's tree it exits 1; with a pattern that matches nothing it prints `ok`. |
| E2 | SHOULD-FIX | fixed | Item 6 rewrites the gap's title, body and `gate:`, and `docs/known_gaps.md` is regenerated and listed in Files. |
| E3 | SHOULD-FIX | fixed | `validity_floor.md` §5 moves the n = 0.5/1.5 bit-for-bit test under "6.1, the solid", and `6_1_solid.md` item 7 names it with its section cites. |
| E4 | SHOULD-FIX | fixed | Item 3 retires `Feeds.order` and `_fed_first` with their docstrings and gate rows, and the mixed test keeps its `liquids_reached` assertions. |
| E5 | NIT | fixed | All five names are in the grep. The `RETIRED` set-equality line is added, and it fails today with an ImportError. |
| E6 | NIT | fixed | `_V0_REFUSED`, the shipped file's comment and the fixture's comment are all named. |
| E7 | NIT | fixed | Item 5 states the "content, registry" outcome and asks for the registry-only assertion. |
| E8 | NIT | fixed | Item 3 now names the `fuel_fields` module docstring. |

## New findings

### D-E1 SHOULD-FIX. docs/design/validity_floor.md §5: an existing design document grew (O22, B24)

`git show origin/main:docs/design/validity_floor.md | wc -w` gives 870, and at 1fde825 it gives 876. CLAUDE.md says an
existing design document doesn't grow ("cut or move text rather than raise a limit"). The failure scenario is that the
budget only ratchets if every fold holds it, and this fold is the first breach of this document. Fix (unverified
against B24's exact counter, which is review-held): cut 6 or more words. For example, "6.1, the solid:" can become
"6.1:", and the added "proved by moving the comparison" can go, since the build brief's item 2 already says it.

### D-E2 SHOULD-FIX. validity_floor_build.md::Exit test: the frozen check is hardcoded to v0, so it doesn't follow the fold's own W2 rule

Item 5 and Files now say the live golden is the current intent-log version's directory and every older one is frozen
"once the live one moves" (6.0b, say). The exit test still runs
`git diff --quiet origin/main -- … tests/fixtures/replay/v0 tests/fixtures/formats/v0`. Failure scenario: 6.0b merges
first and bumps `INTENT_LOG` to 2, and the builder, working from an older reading, re-records `replay/v1/alley.log`
and `formats/v1/intent_log_header.json`. Those are now frozen goldens. The exit test stays green, because nothing
checks v1, and `test_replay.py`'s `GOLDEN = v{INTENT_LOG.version}` reads only the live directory. Fix (verified that it
runs and passes on today's tree with L=1, checking `replay/v0` and `formats/v0`; the failure path was not exercised
because I made no edits):

```bash
L=$(PYTHONPATH=src .venv/bin/python -c 'from simcore.host.intent_log import INTENT_LOG as I; print(I.version)')
for d in tests/fixtures/replay/v* tests/fixtures/formats/v*; do [ "${d##*/v}" -lt "$L" ] || continue; git diff --quiet origin/main -- "$d" || exit 1; done
git diff --quiet origin/main -- tests/fixtures/formats/v1/chemistry.yaml
```

### D-E3 NIT. Exit test grep vs. the new v1 refusal reason

Item 1 asks for v1 to be "refused by version with a stated reason". The natural reason names the old field, for
example "v1 named the floor t_cut_k, a cutoff". That string sits in `chemistry.py`, so the negative grep fails a
finished build. The brief warns about `_V0_REFUSED` but not about the reason the build writes itself. Fix: add one
clause saying the v1 reason must not spell `t_cut_k`.

### D-E4 NIT. Item 4: "beside 'built' and 'planned'"

`refusals.py` has only `BUILT = "built"`. A planned producer is free text naming a step
(`producer="step 6 (fire)"`), not a value called "planned". The exit test's `from simcore.core.refusals import RETIRED`
requires a module-level constant named exactly `RETIRED`. Fix: say "a module constant `RETIRED` beside `BUILT`; any
other producer string is a planned step".

### D-E5 NIT. The frozen v1 fixture will cite a test the build renames

`tests/fixtures/formats/v1/chemistry.yaml` lines 1 and 2 say
"`tests/test_validation.py::test_the_committed_v1_chemistry_still_loads` holds the reader to it". Item 1 turns that
test into a refusal test, and the exit test now forbids any byte change to the file. So after the build the fixture
cites a dead test and makes a false claim. v0 already has this defect: it cites
`test_the_committed_fire_v0_files_still_load`, which no longer exists. Fix (unverified): accept it and say so in the
brief, or name the refusal test so a grep for the fixture's comment finds it.

## What I checked

- I archived 1fde825 into the scratch directory and ran the exit test's grep, version, `test -f` and `RETIRED` lines,
  each under `bash -c 'set -e; …'`. All exit 1 on today's tree. The fixed negation idiom passes with an empty match. I
  ran the `git diff --quiet origin/main` line read-only in the worktree (rc 0). The grep was run under ugrep and
  `/usr/bin/grep`; both match `_Cut\b` only at the three `_Cut` sites.
- `lint_gates._row_problems` flags a row naming a removed callable, so the stale `Feeds.largest` and
  `Cutoff.lowest_cut_k` rows are caught by the exit test's `lint_standards` even though the grep's `def largest\(`
  doesn't match the row string.
- `refusals.py` (`BUILT`, `RefusalClass.producer`, `CUTOFF_TRUNCATES: _c(_L)` with a non-empty stage list), and
  `test_validation.py` lines 1078–1147.
- `test_replay.py:57` and `intent_log.py:161` (`INTENT_LOG` at 1). Both known-gap files and their current text.
- The commit message's `largest_blob` claim (`scripts/golden_compare.py:96`).
- Word counts: the brief went from 844 to 1,156 (plan cap 2,500); `6_1_solid.md` from 1,012 to 1,031; `validity_floor.md`
  from 870 to 876, the same as on origin/main before the fold.
