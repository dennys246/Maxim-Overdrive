# The validity floor's build (`phase1/validity-floor`)

O197 turned the cutoff into a cited **validity floor** and wrote its contract in `docs/design/validity_floor.md`,
reviewed on paper (`docs/design/reviews/deferred_extent/`). This step builds it: chemistry v2, the rate's floor, and
the retirement of the load-time truncation bounds O197 R6 dropped. **Start when #164 (the floor's design) has merged.**
You must merge before 6.1's code starts (O197 R3); 6.1's brief waits on you. You may run beside 6.0b and the Store.
Follow [`rules.md`](rules.md).

**Your one job:** every reaction's kinetics stop at its cited floor, the chemistry file says so in v2, and nothing in
the catalogue still bounds what the floor leaves out, so 6.1 meets the floor exactly as `validity_floor.md` writes it.

## Scope

1. **Chemistry v2** (`simcore/core/chemistry.py`, `validity_floor.md` §4): each reaction's `t_cut_k` becomes
   `t_valid_k`, with the same bounds and the same refusal below T∞,max + δ, its provenance record unchanged in shape
   (any closed tag loads; `validity_floor.md` §1). The `cutoff:` block keeps its name and fields;
   `Cutoff.lowest_cut_k` becomes `lowest_floor_k`, its gate row in `scripts/gate_rows.py` with it. Every refusal
   whose `field` named `t_cut_k` names `t_valid_k`, and so do `_V0_REFUSED`'s historical reason (its test matches
   only its first words), the comment in `data/materials/chemistry.yaml` and the fire fixture's `cutoff:` comment. v1
   is refused by version with a stated reason that names the floor, not the old key (the exit test's grep would find
   it), as v1 refused v0 (`schema.py`'s repo-only rule), and `tests/fixtures/formats/v1/chemistry.yaml` stays
   committed, unedited, with a test that it is refused (the frozen file's comment names its old holder test; leave
   the file as it is and name the refusal test after the fixture, so a search for its path finds it); a v2 golden
   joins it under `tests/fixtures/formats/v2/`, held to every value it holds. The shipped
   `data/materials/chemistry.yaml` and `tests/fixtures/fire/chemistry.yaml` move to v2 (the fixtures' floors stay
   `engineering`, cited as synthetic). `tests/fixtures/formats/schemas.txt` is regenerated. The bump forces edits in
   `tests/test_validation.py`: the v0 refusal's message (`must be 2, got 0`), `_newer`'s version loop (`(1, 0)`
   cannot see a `version: 2` line), the newer-format row's message, and the v1 golden's holder test, which becomes
   its refusal test.
2. **The floor in the rate** (`validity_floor.md` §1): `Reaction.rate_per_s` is exactly zero below `t_valid_k` and the
   fitted law at and above it. Tests at `nextafter(t_valid_k, 0)` and at `t_valid_k`, each proved by moving the
   comparison. The rule that a node with every rate zero keeps its densities bit for bit is the solid's: 6.1 builds and
   tests it (`validity_floor.md` §5 and `6_1_solid.md` item 7 name it there); build no solid here.
3. **The bounds retire** (`validity_floor.md` §4): `fuel_catalogue._cuts_negligible`, `_truncated`, `_Cut`,
   `TRUNCATION_WINDOW_S`, `MASS_LOST_AT_300_S`, `MAX_TRUNCATED_MASS` and `MAX_TRUNCATED_TEMPERATURE_K` go, with the
   tests that held them. `fuel_feeds.Feeds.largest` goes (its only caller was `_truncated`), and with it
   `Feeds.order` and `_fed_first`, which only it read; their docstrings and gate rows follow. The retention cap and
   `Feeds.liquids_reached` stay, and a test that checks both (`test_a_melts_solid_can_hold_what_its_liquid_is_fed`)
   keeps its `liquids_reached` assertions. `fuel_fields.SURFACE_T_HALF_DIGIT_K` stays (the Hess tolerance reads it);
   its comment stops naming §4.2's truncation bound, and the module docstring stops listing it among tolerances more
   than one fuel module reads.
4. **`cutoff_truncates` retires, not deleted** (`simcore/core/refusals.py`, append-only): a module-level `RETIRED`
   constant beside `BUILT` (a planned code's producer is free text naming its step), stated in the module docstring,
   with a non-empty stage list. `tests/test_refusals.py` holds it: the retired codes are exactly
   `{cutoff_truncates}`, and a retired code has no producer in `src/` (the existing no-producer test alone cannot
   tell retired from planned). `docs/generated/refusals.md` is regenerated; the `refusal.codes` contract
   (`docs/design/contracts.md`) is unchanged, since no code is added or removed.
5. **The header goldens.** Chemistry is a header document, so its v2 changes the chemistry entry every log header
   pins. The live goldens are the current intent-log version's: at #164's merge, `tests/fixtures/replay/v1/alley.log`
   and `tests/fixtures/formats/v1/intent_log_header.json`. If a branch that bumps the intent log (6.0b, say) merges
   first, the live directory moves to its version and v1 freezes: re-read `tests/test_replay.py`'s golden path before
   starting. Re-record only the live ones: the header by `encode_line`, as its test says, and `alley.log` in CI's Linux
   image (ubuntu:26.04, linux/amd64) on the locked stack (O152 (4), O153 (2)), twice, byte-identical, with
   `tests/test_replay.py` passing there under `GITHUB_ACTIONS=true`. Every tick line must equal the old golden's: a
   moved digest means the build changed the physics, and is a stop-and-report. Every older version's directory is
   frozen: `git diff origin/main` on each must be empty. A frozen v0 log, whose header pins chemistry v1, is refused
   against a v2 world with "content, registry" (`content_mismatch`) and its migration test still passes, since it
   matches "registry" (measured by this brief's review); that test then passes for two reasons, so make it assert the
   registry reason on its own, or say in the PR why not. If another branch re-records the same golden while you work,
   merge main and re-record again; never resolve a golden's conflict by hand.
6. **The records it leaves true:** `fire_solid.md` §5.1's chemistry row already says v2; `docs/plans/checklists.md`
   ("Step 6") records the build; the roadmap's Floor row is marked done with the PR and commit. No known gap closes
   here (`validity_floor.md` §3), but two go stale: rewrite `cutoff-heat-bound-is-per-kilogram-of-the-object` (its
   title, body and `gate:`, which describe the bound this step removes and cite a test it deletes) as the verification
   distance 6.1's runs measure, and `fuel-catalogue-load-time-inside-the-file-budgets`, whose cost lay mostly in
   `Feeds.largest` and the bound, re-measured at the budgets' worst case or given a trigger to re-measure.
   `docs/known_gaps.md` is regenerated by `scripts/records.py index`.

**Not yours:** the solid and its zero-rate rule (6.1); §4.6's runs with cited floors (6.1); citing a real floor for
any shipped reaction (data, with a primary or secondhand source, when one is read); the scene's refusal of an
ambient above the cap (6.0b, O179 R1).

## Files you may touch

`src/simcore/core/chemistry.py`, `src/simcore/core/fuel_catalogue.py`, `src/simcore/core/fuel_feeds.py`,
`src/simcore/core/fuel_fields.py` (comments and docstring), `src/simcore/core/refusals.py`,
`docs/generated/refusals.md`, `scripts/gate_rows.py`, `data/materials/chemistry.yaml`, `tests/` (the chemistry,
catalogue, feeds, refusal, validation, formats, replay and intent-log tests), `tests/fixtures/fire/chemistry.yaml`,
`tests/fixtures/formats/v2/`, `tests/fixtures/formats/schemas.txt`, the live intent-log version's header golden and
replay golden (§5), the two known gaps named in §6 and `docs/known_gaps.md`, `docs/plans/checklists.md` ("Step 6"),
`docs/roadmap.md` (the Floor row, and the Load row if §6's re-measurement moves it) and
`docs/design/reviews/validity_floor_build/`. Never a frozen golden directory (`tests/fixtures/replay/v0/`,
`tests/fixtures/formats/v0/`, and any older version's once the live one moves) or
`tests/fixtures/formats/v1/chemistry.yaml`. A design change found along the way goes to the owner, not into
`validity_floor.md` silently.

## Review

Executor, Architecture, Wire integrity, Trust boundary (the chemistry loader is a gate) and Determinism and replay (the
goldens). One round, one delta, then stop ([`rules.md`](rules.md)).

## Ids

None expected. If a ruling is needed, mint at writing time after a fetch and a check of every branch (O177), and tell
the coordinating session.

## Exit test

```bash
set -e
grep -qE '^version: 2' data/materials/chemistry.yaml
PYTHONPATH=src .venv/bin/python -c 'from simcore.core.chemistry import CHEMISTRY as C; assert C.version == 2'
! grep -rnE "t_cut_k|lowest_cut_k|TRUNCATION_WINDOW_S|MAX_TRUNCATED|MASS_LOST_AT_300_S|_cuts_negligible|_truncated|_Cut\b|def largest\(|_fed_first" src scripts || exit 1
test -f tests/fixtures/formats/v2/chemistry.yaml
L=$(PYTHONPATH=src .venv/bin/python -c 'from simcore.host.intent_log import INTENT_LOG as I; print(I.version)')
for d in tests/fixtures/replay/v* tests/fixtures/formats/v*; do [ "${d##*/v}" -lt "$L" ] || continue; git diff --quiet origin/main -- "$d" || exit 1; done
git diff --quiet origin/main -- tests/fixtures/formats/v1/chemistry.yaml
PYTHONPATH=src .venv/bin/python -c 'from simcore.core.refusals import CLASSES, RETIRED, RefusalCode as R; assert {c for c, k in CLASSES.items() if k.producer == RETIRED} == {R.CUTOFF_TRUNCATES}'
.venv/bin/pytest -q tests/test_chemistry.py tests/test_fuel_catalogue.py tests/test_refusals.py tests/test_validation.py tests/test_formats.py tests/test_replay.py tests/test_intent_log.py
.venv/bin/python scripts/lint_standards.py --base origin/main >/dev/null
```

The `|| exit 1` matters: `set -e` ignores a pipeline negated with `!`. Then `prepush: PASS <sha>` and every CI job
read as `rules.md` says (six jobs since O169), the golden job included.
