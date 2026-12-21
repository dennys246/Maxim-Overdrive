# Step 5b's code: bodies, held things and needs (`phase1/bodies`)

Step 5b's design merged on paper: `docs/design/bodies.md` (#140, #146), its rounds stopped (O175), its questions ruled
(O172–O176). This step builds it. O177 (planning_3 question 4) gave this brief to the 5b design session; it is written
after every ruling the design needed. Follow [`rules.md`](rules.md).

**Start** when the SEM 5a half (`phase1/sem-5a`, [`sem_5a_half.md`](sem_5a_half.md)) has merged. Under O177 (option
(b)) that half reserves the header's SEM slots, types the lanes and moves `join`, `leave`, the `body_points` container
and the agent lifecycle records into checklist "Step 5b", which are yours. Before planning, re-read what it merged:
the intent log's header version and its lane keys are inputs to every format this step moves, and checklist "Step 5b"
is longer by its moved items. Check with `git fetch origin && git log origin/main --oneline | grep -i 'sem-5a'`; if it hasn't merged, stop and tell
the owner. Finish before 6.0b, the content store, K1 and step 7, which wait on you. The agent line no longer waits
on all of you (O228): its parts 0, 2 and 6 start earlier, in the order `docs/design/reviews/agents_audit/audit.md` §3
gives, and parts 1 and 4 wait on your PR (2), part 1 on PR (3) too.

**Your one job:** a body joins the world, walks, crouches and looks; it holds one thing and uses the acts that thing
offers; it keeps warm through the need registry's first need; the client can decode it. Every part is replayable bit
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
PRs to the owner before code. Each PR has its own branch (`phase1/bodies-<part>`), its own review round and a gate
PASS, leaves `main` green, and closes its checklist items as state; the roadmap's 5b row says which parts have merged.
Two rules of this brief (the owner may overrule them when ruling the cut) bind it:
- **Each format's shape moves once in the step.** A format here is any versioned thing 5b creates or changes: the
  intent log and its header members (`boundaries.md` §6.3), the record and its kinds (the agent lifecycle records
  included), the action vocabulary, the tick digest's scheme and members (`sim_core.md` §9), scene, `actions.yaml`,
  the body instance, and the archetype, item, item-number, need and coupling files (the wire protocol has its own
  bullet below). Every change to a format's shape (a member,
  a record kind, a field) lands in the one PR that takes its next version; later PRs change only the values those
  members carry, each break named in its commit (`sim_core.md` §12). A member whose content comes later exists from
  that PR, empty in the form its owner section gives; if the owner section gives no empty form, ask the owner. A
  version is the next after whatever merged: where the checklist or `bodies.md` §12 names one (`v1/`, `raw-2`, intent
  log v1), read "the next". The SEM 5a half may have taken the intent log's next version, and the budget step takes
  `actions.yaml`'s (O178 Q5: v1 for whichever merges first, v2 for the other).
- **Protocol 1 lands with its Godot decoder and wire goldens** in one PR (O172 R4), the pilots table's `i32` with it.

A starting shape for the owner, not a ruling: (1) data and loaders: `fields.UNITS`, item numbers, archetypes, items and
need files, each through its file gate, with no world change; (2) the world and every format's shape: the actor
table, `join` and `leave`, the lifecycle record kinds, motion, walk grids and A\*, postures, gaze, appearance, held
things and their acts, action vocabulary v1, and the need, coupling and `body_points` members and digest rows
reserved empty; (3) needs and body physics, filling those members: the registry, warmth's core node, per-point
exchange and radiation, the SEM contract's 5b half, the held-thing rows, `regulate`'s ceilings; (4) the wire: the
`bodies` message at protocol 1. Part (2) alone may exceed the bar: say so with the count.

## Scope

The items are checklist "Step 5b" (`docs/plans/checklists.md`), its one owner: its opening items, the SEM contract's 5b half, the core node, posture, gaze and `regulate`, every line under "From the bodies
design", and the items the SEM 5a half moved there. `bodies.md` §1 says what 5b builds and what it doesn't, and §11
owns the bars. Points the checklist doesn't carry:
- **Physics ships verified.** Each body law (the core node, per-point exchange, body radiation, each need law) has its
  closed form through `simcore.verify`, space and time refined apart (`tests/test_heat.py` is the pattern), and a
  cross-grid test (`tests/test_cross_tier.py`). Bars are derived from the scheme's error at the spacing and written
  before measuring (B30); §11's derived core-node bar is the model. A miss is a strict red gate and a Known gap with
  its numbers, never a loosened band.
- **Validation:** each line `bodies.md` §11 lists, against cited data. A miss ships as a Known gap with its numbers.
- **The `kindle` deposit** is a marked, scheduled band-aid: `TEMPORARY(phase1/torch-pilot)`, in a module of its own (`core/kindle.py`) so
  the roadmap's file entry flags nothing permanent, and the four `ignite` red gates' precondition moved onto it (checklist).
- **`douse`:** a player can't put a fire out from 6.1b to Phase 2 (O173 R4). The Known gap is 6.1b's, not yours;
  don't build a water sink.
- **The held-thing rows** are world-side state only (O175 R4): their stimulus model lands with the self-state
  receipts in `phase1/agents`, so no receipt ships before its sense (O174).
- **What K1 reads** (`bodies.md` §9) is a contract K1 builds on; don't build K1's moving regions.
- **Replay:** 5a's `v1/` golden (O191) migrates to v2 and is refused by its vocabulary (`bodies.md` §6.1), so it
  stays committed as that refusal fixture beside `v0/`; 5b records `v2/` on CI's Linux image, never on a Mac (O152,
  O153; `bodies.md` §12), and a step merging after 5b re-records the newest directory, never an older one.

**Not yours:** everything `bodies.md` §1 lists under "Doesn't build"; the receipts and their layer-6 mapping
(`phase1/agents`, checklist); the bound lane's key and its refusal (`phase1/agents`); filling the SEM header's
`BoundFrame`, receipt and constants slots; sending the `bodies` message from the host loop (step 7, O175 R2): 5b's encoder takes the viewing actor as a required
keyword parameter and tests each session's view (`bodies.md` §7.2); step 7's checklist holds the push loop to it; the
content store's spec ids (its own step, O137); the imagination budget (its own step); binding tables and their refusal,
and per-actor budget values (`phase1/agents`, O184).

## Files you may touch

- `src/simcore/core/`: `body/` (bodies, needs and their store, placed by the `body-layers` contract),
  `item_types.py` and `items.py`, outside `core/body` and `body-protected` so K1's and fire's laws may read resting
  items (`bodies.md` §2), each a separate module; and `fields.py`, `refusals.py`, `intents.py`, `applier.py`,
  `physics.py`, `law.py`,
  `stepping.py`, `writers.py` (the store's writer and its token), `simulation.py`, `frames.py`, `tick_digest.py`,
  `scene.py`, `inputs.py` (the header's world part names the new documents), `checkpoint.py`, `schema.py`,
  `limits.py`, `world.py`, `deposit.py`, `exposure.py` and `kindle.py` (`kindle`'s interim deposit, `ignite` retired),
  `topology.py` (only where an item rests and re-rests), and `stimuli/` if the SEM 5a half created it.
- `src/simcore/adapters/`: `loaders.py` (the new file gates) and `sem/bridge.py` (`ignite` and `extinguish` go, the
  membrane's 5b half). `src/simcore/protocol/` (the `bodies` message, `welcome`, the grammar's new dtypes, the
  registry). `src/simcore/host/` (`intent_log.py`, `recorder.py`, `replay.py`). `src/maxim_overdrive/data.py`.
- `data/` (archetypes, needs, `data/world/actions.yaml`) and `content/items/` (item types and `type_index.yaml`,
  `bodies.md` §5.1). Nothing locates `content/` for the game yet (`data.py`, the wheel's `force-include`); if
  loading item types needs that, propose where with the cut.
- `client/addons/engine/net/` (the decoder), `client/tests/` (its unit tests and the shared wire fixtures).
- `tests/` and its fixtures (formats, replay, wire), `scripts/gate_rows.py`, `scripts/lint_gates.py`,
  `scripts/wire_fixtures.py`, a `scripts/lint_*.py` for the literal-name check and its line in `lint_standards.py`,
  `pyproject.toml` (the import contracts), `docs/generated/`.
- The owner sections `bodies.md` §13 lists, in place; `docs/design/contracts.md` where a registered vocabulary moves;
  `docs/design/bodies.md` only to correct itself against the code (it doesn't grow); `docs/plans/checklists.md`
  ("Step 5b" as items close, and a later step's section only to record an item you hand on); `docs/roadmap.md` (the
  5b rows and the band-aid's file under its phase); `docs/design/reviews/bodies_code/`; and, always, the records you
  write and their indexes (`rules.md`, "Scope").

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

Run on the step's last PR's branch, before it merges. The test files are named here so the check can fail; a PR may
split one further, keeping the name for its main module:

```bash
set -e
git fetch -q origin
grep -qn '^UNITS' src/simcore/core/fields.py                       # the one unit vocabulary (O176)
test -f content/items/type_index.yaml                              # item numbers, append-only (O176)
! grep -nE '"(ignite|extinguish)"' src/simcore/adapters/sem/bridge.py || exit 1   # bodies.md §6.1
! grep -qn '^PROTOCOL = 0' src/simcore/protocol/messages.py || exit 1             # the bodies message's bump
! grep -qn '^VOCABULARY = 0' src/simcore/host/intent_log.py || exit 1             # action vocabulary v1
! grep -qn 'raw-1"' src/simcore/core/tick_digest.py || exit 1                     # the digest's new members
for d in $(git ls-tree -d --name-only origin/main tests/fixtures/replay/); do test -d "$d"; done   # every old golden kept
test "$(ls -d tests/fixtures/replay/*/ | wc -l)" -gt "$(git ls-tree -d --name-only origin/main tests/fixtures/replay/ | wc -l)"  # one new
grep -rqwE 'agent_ready|agent_failed' src/simcore                # the lifecycle record kinds
grep -rqE '"(join|leave)"' src/simcore                           # join and leave
for t in tests/test_bodies.py tests/test_item_types.py tests/test_needs.py tests/test_core_node.py \
         client/tests/unit/net/test_bodies_decoder.gd; do
  test -f "$t"; git cat-file -e "origin/main:$t" 2>/dev/null && exit 1   # each new in this step
done
MAXIM_OVERDRIVE_ALL_TIERS=1 .venv/bin/pytest -q tests/test_bodies.py tests/test_item_types.py tests/test_needs.py tests/test_core_node.py \
  tests/test_replay.py tests/test_intent_log.py tests/test_wire.py tests/test_fields.py tests/test_cross_tier.py
.venv/bin/python scripts/godot_check.py >/dev/null                 # the decoder's tests run here
.venv/bin/python scripts/lint_standards.py --base origin/main >/dev/null
```

Every plant the checklist names is proved red by deletion, in its commit message. Then `prepush: PASS <sha>` for each
PR, every CI job read as `rules.md` says, and the replay golden recorded on CI's Linux image.
