# Step 8: the tile, the exit script and the playtest (`phase1/tile`)

Step 8 is Phase 1's exit (the roadmap's Phase 1, "Exit": walk into the alley, light a slab with the torch, watch it
char, burn and flame out, the same apart from detail at the laptop and rig profiles). The cell shader, its goldens and
the fuel pass are merged (#31, #40, #46, #56); the rest is `checklists.md`'s "Step 8". **Start when 6.1b and step 7
have merged;** if either hasn't, stop and tell the owner. Step 9 follows you. Follow [`rules.md`](rules.md).

**Your one job:** the game package launches the host and a client that draws the alley from the host's frames, the
exit script plays the slab's beats stepped and unpaced with each control proved by deletion, the goldens hold per
tier, and the owner plays it.

## First: measure and cut

Before code, count the remaining items as `reviews/planning_step6/audit.md` did, and propose a cut to the owner if it
passes about 1,500 lines. A natural cut: **8a** the game package, `main.tscn` and the live client (items 1, 2, 5, 6);
**8b** the fuel pass's remaining items and the stick-stability measure (item 3); **8c** the exit script, goldens and
the golden image (items 4, 7); the playtest last. The audit also answers the 5b design's `bodies.md` §14 Q5, open at
`0e8a025`: if the exit script or the playtest needs a working `douse`, 6.2's water sink is pulled forward, a fire step's
decision the owner makes, not yours; read Q5's ruling in the tree, and if none exists, ask.

## What depends on the 5b design's questions 1 and 4 (planning_3 question 2)

- **Its Q1, widened:** `client_rendering.md` §4.1 and `tile_and_client.md` §6.2 are as 5b's design left them, and you
  edit them in place. **Not widened:** 5b's code moved them; if `bodies.md` still holds a client contract, stop and
  ask.
- **Its Q4, a binary `bodies` message in 5b:** bodies are drawn from 5b's decoder. **Waited for `tick`:** bodies are
  decoded from step 7's `tick` tables. The figure itself is yours either way (the body standard, `docs/plans/
  body_standard_note.md`; 5b's design input 1 left the client's figure to step 8).

## Scope

1. **The game package and its `content/`** (AR-S6); `NetClient.open` taking the host's address, port and token
   (O155 (4)), first called by `main.tscn`, refusing any address but `127.0.0.1` until `boundaries.md` §5.3's bind
   changes, each refusal tested.
2. **The live client:** the decoder fills `CellSnapshot` (choosing one axis order for `WireFrame.index` and
   `CellSnapshot.index`), the 65th queued packet measured, bodies drawn as above.
3. **The fuel pass's remaining items** and **the stick-stability measure** (S7), as the checklist states them,
   including the 120 px/m zoom (owner, 2026-11-22).
4. **The exit script** (G1–G5 mapped onto `torch_pilot.md` §9's beats), driving a launched host over the socket
   through `main.tscn`'s `NetClient.open` (the shipped path), its test `tests/test_exit_script.py`, run stepped and
   unpaced; each control proved
   by deletion (PH-S3); the stage-2 refusal scripts; the cut-away at ≥ 95%, five scenario goldens per tier, staleness
   digests, `update_goldens.sh` (EX-S13); CR-B3's open half.
5. **Direct control** (O171 R3; checklist "Step 8"), unless an earlier step already sent a held thing's act:
   `client_rendering.md` §3 edited in place (WASD moves; M1, M2 and shift+M1 do the held thing's acts at the cursor;
   left click stops sending `move_to`; F's `kindle` is a held thing's act), and the exit script and the playtest use
   those bindings. Whether the player keeps click-to-move is not ruled: ask the owner before item 4's script needs it.
6. **Inputs, pending the owner's rulings on #135** (`docs/plans/dev_velocity.md` §4, open in #135; planning_3 question
   11): debug keys on the function keys (F1 to F12, not `client_rendering.md` §3's F row, which O171 gives a held
   thing's act) as InputMap actions, gameplay reading `_unhandled_input` so a focused note box takes
   keys first; jump to a note's tick and camera; a bundle key packing the log, documents, notes and screenshots; a
   replayed log written as snapshots the fixture viewer scrubs; release exports strip the debug UI. Build only what is
   ruled in.
7. **The golden image from a registry** (B7): `client_rendering.md` §6.5's design note first, then the publishing
   workflow and pull by digest, keeping T12; `test_every_workflow_reads_the_repository_and_nothing_more` changes only
   as that note rules.
8. **Budgets** (planning_3 question 10, EC4, if ruled in): snapshot size per profile, with a regression gate (B5).
9. **The human playtest,** last, its logs handled under O139's rule (redacted copies only in the repository).

**Not yours:** save v0 (step 9); remote guests (Phase 9); the crate (Phase 2).

## Files you may touch

`client/`, `src/maxim_overdrive/`, `content/` (game content, all rights reserved; `content/poc/` stays CC BY 4.0 and
holds no canon, O151), `data/`, `scripts/golden_run.py`, `scripts/golden_compare.py`, `scripts/golden_measures.py`,
`scripts/client_fixtures.py`, `ci/godot-golden/`, `.github/workflows/golden.yml` and the publishing workflow,
`tests/`, `docs/design/client_rendering.md` §4–§7, `client_objects.md` §7 and `tile_and_client.md` §6 (in place),
`docs/known_gaps/`, `docs/plans/checklists.md` ("Step 8", as state), `docs/roadmap.md` (the step 8 row and Phase 1's
exit), and `docs/design/reviews/tile/`.

## Review

Executor, Architecture, Wire integrity, Client and rendering, Determinism and replay, Performance, Trust boundary (the
address and the debug grant). One round, one delta, then stop ([`rules.md`](rules.md)), per part if cut.

## Ids

For each id you need, ask the owner for it, as `rules.md` ("Records") says, until planning_3 question 9 is ruled; if it
is ruled as recommended, take the next free id at writing time, checked against `main` and every open branch.

## Exit test

```bash
set -e
grep -rqn 'NetClient' client/main.tscn client/game/ 2>/dev/null || grep -rqn 'NetClient' client/*.tscn
test -x scripts/update_goldens.sh || test -x client/tests/update_goldens.sh
.venv/bin/python scripts/godot_check.py
test -f tests/test_exit_script.py; git cat-file -e origin/main:tests/test_exit_script.py 2>/dev/null && exit 1   # new
MAXIM_OVERDRIVE_GODOT=1 MAXIM_OVERDRIVE_ALL_TIERS=1 .venv/bin/pytest -q tests/test_exit_script.py   # against a launched host
MAXIM_OVERDRIVE_GODOT=1 .venv/bin/pytest -q -k 'golden or cutaway' tests/
.venv/bin/python scripts/lint_standards.py --base origin/main >/dev/null
```

Then `prepush: PASS <sha>`, every CI job read as `rules.md` says (six jobs since O169; the golden job's result counts
only on CI, T12), and the owner's playtest recorded.
