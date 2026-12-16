# Step 5b's code: bodies, held things and needs (`phase1/bodies`)

Step 5b's design merged on paper: `docs/design/bodies.md` (#140, #146), its rounds stopped (O175), its questions ruled
(O172–O176). This step builds it. O177 (planning_3 question 4) gave this brief to the 5b design session; it is written
after every ruling the design needed. Follow [`rules.md`](rules.md).

**Start** when the SEM 5a half (`phase1/sem-5a`, [`sem_5a_half.md`](sem_5a_half.md)) has merged. Under O177 (option
(b)) that half reserves the header's SEM slots, types the lanes and moves `join`, `leave`, the `body_points` container
and the agent lifecycle records into checklist "Step 5b", which are yours. Before planning, re-read what it merged:
the intent log's header version and its lane keys are inputs to every format this step moves, and checklist "Step 5b"
is longer by its moved items. If it hasn't merged, stop and tell the owner. Finish before 6.0b, the content store, K1
and step 7, which all wait on you (the next-steps table).

**Your one job:** a body joins the world, walks, crouches and looks; it holds one thing and uses the acts that thing
offers; it keeps warm through the need registry's first need; the client can draw it. Every part is replayable bit
for bit, verified where it is physics, and refused at the gate where it is input.

## The contract is settled; the code follows it

The contract is `bodies.md` and the owner sections its §13 names. This brief restates none of it. Where the code
shows a contract is wrong, say so first and ask the owner: the paper rounds are closed (O175 R1), so a contract change
now is the owner's ruling, recorded as a decision, never a quiet edit.

**First commit: the owner sections.** `bodies.md` §13 lists the sections 5b edits in place (O172 R1). Diff each against
what fold 3, fold 4 and O176 already wrote on `main`, and make the edits still missing, in place and without growth
(check each document's word count against `origin/main`). Your review's lenses read that commit before any code, as a
design that changes formats is read (CLAUDE.md).

**Then measure and propose a cut.** The scope below is several times the size that made O113 cut 5a's PR 4b in three
(2,000 to 2,500 lines). Count each part's lines and tests as `reviews/planning_step6/audit.md` did, and put a cut into
PRs to the owner before code. Each PR leaves `main` green and its gate passing. Two rules bind the cut:
- **Each format's version moves once in the step.** The intent log, the record, the action vocabulary, the tick
  digest's scheme, scene and `actions.yaml` take their next version in the PR that first changes them, and later PRs
  of the step change only values, each break named in its commit (`sim_core.md` §12). A version is the next after
  whatever merged, never a number this brief guesses: the SEM 5a half may have taken the intent log's next version,
  and the budget step takes `actions.yaml`'s (O178 Q5: v1 for whichever merges first, v2 for the other).
- **Protocol 1 lands with its Godot decoder and wire goldens** in one PR (O172 R4).

A starting shape for the owner, not a ruling: (1) data and loaders: `fields.UNITS`, item numbers, archetypes, items and
need files, each through its file gate, with no world change; (2) the world: the actor table, `join` and `leave`,
motion, walk grids and A\*, postures, gaze, appearance, held things and their acts, action vocabulary v1, with every
log and digest format move; (3) needs and body physics: the registry, warmth's core node, per-point exchange and
radiation, the SEM contract's 5b half, the held-thing rows; (4) the wire: the `bodies` message at protocol 1. Part (2)
alone may exceed the bar: say so with the count.

## Scope

The items are checklist "Step 5b" (`docs/plans/checklists.md`), its one owner: its opening items, the SEM contract's 5b half, the core node, posture, gaze and `regulate`, every line under "From the bodies
design", and the items the SEM 5a half moved there. `bodies.md` §1 says what 5b builds and what it doesn't, and §11
owns the bars. Points the checklist doesn't carry:
- **Physics ships verified.** Each body law (the core node, per-point exchange, body radiation, each need law) has its
  closed form through `simcore.verify`, space and time refined apart (`tests/test_heat.py` is the pattern), and a
  cross-grid test (`tests/test_cross_tier.py`). Bars are derived from the scheme's error at the spacing and written
  before measuring (B30); §11's derived core-node bar is the model. A miss is a strict red gate and a Known gap with
  its numbers, never a loosened band.
- **Validation** against cited data (`bodies.md` §11): walk speed, emissivity, total heat capacity, per-point
  convection and basal 80 W. A miss ships as a Known gap with its numbers.
- **The `kindle` deposit** is a marked, scheduled band-aid: a `TEMPORARY(...)` marker naming 6.1b's step, its file
  listed under that phase in the roadmap, and the four `ignite` red gates' precondition moved onto it (checklist).
- **`douse`:** a player can't put a fire out from 6.1b to Phase 2 (O173 R4). The Known gap is 6.1b's, not yours;
  don't build a water sink.
- **The held-thing rows** are world-side state only (O175 R4): their stimulus model lands with the self-state
  receipts in `phase1/agents`, so no receipt ships before its sense (O174).
- **What K1 reads** (`bodies.md` §9) is a contract K1 builds on; don't build K1's moving regions.
- **Replay:** the v0 golden stays committed as the format-refusal fixture; the new golden is recorded on CI's Linux
  image, never on a Mac (O152, O153; `bodies.md` §12).

**Not yours:** everything `bodies.md` §1 lists under "Doesn't build"; the receipts and their layer-6 mapping
(`phase1/agents`, checklist); the bound lane's key and its refusal (`phase1/agents`); filling the SEM header's
`BoundFrame`, receipt and constants slots; sending the `bodies` message from the host loop (step 7, O175 R2); the
content store's spec ids (its own step, O137); the imagination budget (its own step).

## Files you may touch

- `src/simcore/core/`: the body, item and need modules `bodies.md` §2 composes (a new package, placed by the
  `body-layers` contract), `fields.py`, `refusals.py`, `intents.py`, `applier.py`, `physics.py`, `simulation.py`,
  `frames.py`, `tick_digest.py`, `scene.py`, `checkpoint.py`, `schema.py`, `limits.py`, `topology.py` (only for
  where an item rests and re-rests).
- `src/simcore/adapters/`: `loaders.py` (the new file gates) and `sem/bridge.py` (`ignite` and `extinguish` go, the
  membrane's 5b half). `src/simcore/protocol/` (the `bodies` message, `welcome`, the grammar's new dtypes, the
  registry). `src/simcore/host/` (`intent_log.py`, `recorder.py`, `replay.py`). `src/maxim_overdrive/data.py`.
- `data/` (archetypes, items, needs, `data/world/actions.yaml`), `content/items/type_index.yaml`.
- `client/addons/engine/net/` (the decoder), `client/tests/` (its unit tests and the shared wire fixtures).
- `tests/` and its fixtures (formats, replay, wire), `scripts/gate_rows.py`, `scripts/lint_gates.py`,
  `scripts/wire_fixtures.py`, `pyproject.toml` (the import contracts), `docs/generated/`.
- The owner sections `bodies.md` §13 lists, in place; `docs/design/bodies.md` only to correct itself against the code
  (it doesn't grow); `docs/plans/checklists.md` ("Step 5b" as items close, and the later steps' sections only to
  record an item you hand on); `docs/roadmap.md` (the 5b rows and the band-aid's file under its phase);
  `docs/design/reviews/bodies_code/`.

## Review

Per PR, the charter's three (Executor, Architecture, Wire integrity) and every lens its diff triggers: Physics and
resolution (body laws, postures across grids), Trust boundary (each loader and each intent's stage 1), Determinism
and replay (every format move), Client and rendering (the decoder), Bio-faithful integration (the SEM half, the
held-thing rows, needs) and Performance (`bodies.md` §11's B5 meters). One round, one delta, then stop, per PR
([`rules.md`](rules.md)).

## Ids

None reserved. Each record's id is taken when it is written (O177, `rules.md`'s "Records"). Expect decisions for the
owner's cut and any contract correction, Known gaps for validation misses, and a lesson if the work teaches one about
Maxim.

## Exit test

After the step's last PR:

```bash
set -e
grep -qn '^UNITS' src/simcore/core/fields.py                       # the one unit vocabulary (O176)
test -f content/items/type_index.yaml                              # item numbers, append-only (O176)
! grep -nE '"(ignite|extinguish)"' src/simcore/adapters/sem/bridge.py || exit 1   # bodies.md §6.1
! grep -qn '^PROTOCOL = 0' src/simcore/protocol/messages.py || exit 1             # the bodies message's bump
! grep -qn '^VOCABULARY = 0' src/simcore/host/intent_log.py || exit 1             # action vocabulary v1
! grep -qn 'raw-1"' src/simcore/core/tick_digest.py || exit 1                     # the digest's new members
test -d tests/fixtures/replay/v0                                   # kept as the refusal fixture
.venv/bin/pytest -q tests/test_replay.py tests/test_intent_log.py tests/test_wire.py tests/test_fields.py
MAXIM_OVERDRIVE_GODOT=1 .venv/bin/python scripts/godot_check.py >/dev/null
.venv/bin/python scripts/lint_standards.py --base origin/main >/dev/null
```

Every plant the checklist names is proved red by deletion, in its commit message. Then `prepush: PASS <sha>` for each
PR, every CI job read as `rules.md` says, and the replay golden recorded on CI's Linux image.
