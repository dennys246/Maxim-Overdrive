# Delta round, Wire integrity (W): the fold `ff654e3..1fde825`

## Summary

Round 1: 9 findings. Status from the tree: 9 fixed (W4 fixed for the gap, with one residue below). New findings on
the fold: 1 BLOCKER, 0 SHOULD-FIX, 4 NIT.

The fold's text is right. The grep line now fails when it should (measured), it matches only the four files the
build changes, the live golden is named by version, both stale gaps are in scope, and the zero-rate test has one
owner. The BLOCKER is about delivery, not text: **#164 merged at 859ef99 (origin/main 7cdde39, 22:34) before this
review's commits (ff654e3, 1fde825 at 22:42).** Main carries the unfolded brief, inert `! grep` included
(`origin/main:docs/plans/next_steps/validity_floor_build.md` line 83). The README's premise ("before #164 merges") is
already false.

## Round-1 status

| ID | Status | From the tree |
|---|---|---|
| W1 BLOCKER | fixed | The line ends `|| exit 1`. In a scratch export of 1fde825, under `set -e`, it exits 1 with today's matches. With a pattern that matches nothing, it reaches the next line. |
| W2 SF | fixed | Scope 5 names the live golden as the current `INTENT_LOG.version` directory, says to re-read `test_replay.py`'s `GOLDEN`, freezes older versions and bans hand-resolved golden conflicts. The touch list says the same. The exit test lags the prose (N3). |
| W3 SF | fixed | Scope 6 rewrites the per-kilogram gap's title, body and gate. The deleted test's citation is named, and `docs/known_gaps.md` is regenerated. |
| W4 SF | fixed (gap) | The load-time gap is in scope 6 and the touch list, with a re-measurement or a trigger. The roadmap Load row is not (N2). |
| W5 SF | fixed | validity_floor.md §5 moves the densities test under "6.1, the solid". 6_1_solid.md item 7 names it with n = 0.5 and 1.5 and cites §1 and §5. The brief's scope 2 and "Not yours" point there. No stale copy: a grep of `docs/` for "bit for bit", "every rate zero" and "n = 0.5" outside reviews finds only §1 (the rule), §5, item 7 and fire_solid §6 row 429 (an n = 0.5 depletion to 0, a different test). |
| W6 NIT | fixed | The "content, registry" refusal is stated, with the ask to assert the registry reason alone. |
| W7 NIT | fixed | All four forced test_validation edits are named. |
| W8 NIT | fixed | `formats/v1/chemistry.yaml` is in the exit test's `git diff --quiet` and under "Never". |
| W9 NIT | fixed | There is a `RETIRED` value with a non-empty stage list, a test that the retired codes are exactly `{cutoff_truncates}`, and an exit-test line that checks it. There is a wording slip (N4). |

## New findings

### D1 BLOCKER. Delivery: the fold isn't on main, and main's brief is the round-1 text

`git merge-base --is-ancestor 1fde825 origin/main` is false. Origin/main's tree equals 859ef99 (`git diff --stat
859ef99 origin/main` is empty), and the branch is 2 commits ahead. A builder starting from main reads the brief whose
exit test can't fail (W1/E1), plus validity_floor.md §5 and 6_1_solid.md item 7 as they were before the fold. W5's
consumer, 6.1, would read the old item 7, so the test drops between the two steps again. **Failure scenario:** the
floor build starts from main, leaves `TRUNCATION_WINDOW_S` in `src/`, and passes the exit test. **Fix (unverified):**
land the two commits through a new PR. Per the standing rule (a late ruling goes on a fresh branch from main), that
means cherry-picking ff654e3 and 1fde825 onto a fresh branch from origin/main, and correcting the README's "before
#164 merges". Tell the owner that the merge preceded the review they asked for. My origin/main ref is local, read
without a fetch, so recheck it first.

### N1 NIT. validity_floor.md grows on a design document already on main

The fold takes validity_floor.md from 870 to 876 words. The file is on main, so B24 ("an existing design document
doesn't grow") applies. **Fix (unverified):** cut six words in §5. For example, drop ", the solid", or say "proved by
moving the comparison" once for both rate tests.

### N2 NIT. validity_floor_build.md::Files you may touch: the roadmap Load row can go stale with no licence to edit it

The roadmap's Load row (`docs/roadmap.md` line 129) lists "the per-corner work vectorised" as a cause of the gap that
scope 6 re-measures. If the re-measurement shows that the per-corner cost went with `Feeds.largest`, the row is stale,
and the touch list allows only "the Floor row". rules.md makes that an open item, not silence, so this is a NIT.
**Fix (unverified):** add "and the Load row, if the re-measurement changes its causes".

### N3 NIT. validity_floor_build.md::Exit test: the frozen-directory diff is hard-coded to v0

The prose says every older version's directory is frozen once the live one moves. The exit test's `git diff --quiet`
still names only `replay/v0` and `formats/v0` (plus `formats/v1/chemistry.yaml`). Suppose 6.0b merges first and
freezes v1, and the builder edits `replay/v1/alley.log`. The exit test passes, and only the prose catches it. **Fix
(unverified):** add a line that diffs every `tests/fixtures/replay/v*` directory below `INTENT_LOG.version`. The
alternative is a sentence telling the builder to add the frozen v1 paths to this line if the version moved.

### N4 NIT. validity_floor_build.md::Scope 4: "beside 'built' and 'planned'"

`refusals.py` has `BUILT = "built"` and no "planned" value. Planned codes carry free-text producers (for example
`producer="step 5b (…)"`). As written, a builder could add a `PLANNED` constant nobody asked for. **Fix (unverified):**
"a `RETIRED` producer constant beside `BUILT`".

Not a finding: the widened grep doesn't catch docstring-only remnants (`Feeds.largest` in fuel_feeds' module
docstring, "the truncation bound" in `chemistry.py:221`'s docstring). Scope 3 asks for those edits, and the reviewers
read them, so I leave it.

## What I checked

- I read delta_common.md, my round-1 report, the README, the fold diff and its commit message.
- I exported 1fde825's `src` and `scripts` with `git archive` to the scratch dir and ran the new grep line under
  `bash -c 'set -e; …; echo REACHED'`. It printed status 1 and no REACHED. A no-match pattern reached the next line.
  `grep -rlE` matches exactly chemistry.py, fuel_catalogue.py, fuel_feeds.py and gate_rows.py, and not
  `golden_compare.py::largest_blob`. `_Cut\b` works in macOS grep -E.
- `Feeds.order` is read only by `largest` (fuel_feeds.py:65). `_fed_first` is called only in `Feeds.of`. The fold's
  test name `test_a_melts_solid_can_hold_what_its_liquid_is_fed` exists (test_fuel_catalogue.py:690), and
  `test_chemistry.py::test_a_melts_liquid_can_hold_all_its_solids_share` uses only `largest`, so it goes with it.
- `refusals.CLASSES`, `RefusalClass.producer` and `BUILT` exist. `RETIRED` doesn't yet, so the exit test's import
  fails today, as it should.
- `tests/test_intent_log.py` exists. There's no `test_fuel_feeds.py`; "feeds tests" means the two files above.
- On origin/main, `INTENT_LOG` is at version 1, so the brief's "at #164's merge, v1" holds. The ancestry and tree
  comparisons are in D1.
- I counted words at ff654e3 and 1fde825 for the three documents.
