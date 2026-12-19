# Bio-faithful integration, delta round: step 5b PR (1)'s fold (d13fdff)

**Read:** `fold.diff`, `fold_message.txt`, `tree/` at d13fdff (`body/need_files.py`, `body/archetype.py`,
`bodies.md` §3.2 and §8.2, `sem_stimuli.md` §3.1 and §4.5, `checklists.md` "Step 5b", `known_gaps/`), O214, and
round 1's `bio_faithful.md` and `fold.md`. **Ran**, in my copy `<scratchpad>/review-pr1-delta/bio_copy` with the
worktree's venv, `PYTHONPATH=src`, `PYTHONDONTWRITEBYTECODE=1`: `pytest tests/test_needs.py tests/test_body_spec.py`
(77 passed), and `bio_probe2.py` (in the delta folder), which builds the probe need file with six edits (output
quoted below).

**Count:** round 1 in scope: 6 (SF-1, SF-2, SF-3, N-1, N-2, N-3). Fixed 3 (SF-1's shape, SF-2's shape, SF-3's
statement), deferred 3 parts (SF-2's test, SF-3's test, N-2), open 2 (N-1, N-3's reach part). New: BLOCKER 0,
SHOULD-FIX 2, NIT 3.

## Fold status (set from the tree, O25)

| Finding | Status | Evidence |
|---|---|---|
| SF-1: no driver for effectors between `join` and the first command, or after `agent_failed` | **fixed** (the format), with two gaps filed as new SF-A and SF-B below | `_EFFECTOR` now requires `initial` (per archetype, held in its range by `_initial`); omitting it is refused `missing_field` (probe: `initial omitted: REFUSED ... missing key(s) ['initial']`); `test_an_effector_needs_an_initial_value_list`, plant noted. This is what O214 R2 rules. But the contract owner doesn't say it (SF-A), and nothing makes an archetype that joins have an initial (SF-B). |
| SF-2: stand-in and plant parameters in one map | **fixed** (shape); the test **deferred**, agreed | `NEED_FILE.stand_in`, commented ANALOG, read only by the stand-in, moving into Maxim at M20. Deferral: checklist "Step 5b", "no plant law reads `stand_in` (plant: a recording reader; ... PR 3)". Trigger PR 3 is right: that is where the first stand-in and plant law exist to be read. See NIT-2 for what the test can't see. |
| SF-3: bands are cues only, stated nowhere in code | **fixed** (statement); the test **deferred**, agreed | `NEED_FILE` comment: "the player's cues only (bodies.md §8.2): no law and no stand-in reads a band"; `Band` docstring "No law reads it". Same checklist line, PR 3. NIT: `Band`'s docstring names laws only, not the stand-in, which is the reader round 1's scenario was about; the `NEED_FILE` comment does name it. |
| N-1: whole-body effectors an unnamed divergence | **open** | The fold added a code comment above `_EFFECTOR` ("whole-body ... ANALOG"). Round 1 asked for the label where the contract is (`sem_stimuli.md` §3.1, "per body", line 93) or a Known gap. §3.1 is unchanged, and no gap names it, so a reader of the contract still sees "per body" as a fact. One word, "(ANALOG: real control is regional)" or a link, closes it. |
| N-2: `metabolic_rate`'s floor below basal | **deferred**, agreed | Checklist: "a per-archetype floor on `metabolic_rate` at basal (Bio-faithful N-2; PR 3)". The trigger is the first warmth data, which is right. Note that R2's initials make this more pressing: a `metabolic_rate` initial is now authored per archetype, and nothing stops it sitting below basal either. The PR 3 check should cover the initial as well as the range. |
| N-3 (a): reach's "fixed envelope, not a moving arm" Known gap | **open**, and the fold's edit made the text wrong | `bodies.md` §3.2 went from "ANALOG, a Known gap entered with 5b's code" to "ANALOG, a Known gap", which reads as if the gap exists. The one new gap (`the-human-archetypes-lean-and-crouch-are-not-from-cited-data`) is about the lean, crouch and width numbers, not the fixed envelope. `grep -il 'envelope\|moving arm' docs/known_gaps/*` finds nothing. See NIT-1. |
| N-3 (b): the reserved reason was circular | **fixed** | Now "whether an agent regulates this body arrives with regulate's grant (sem_stimuli.md §3.1)". Not circular. NIT-3 covers its wording. |

## New findings

### SF-A (SHOULD-FIX) `docs/design/bodies.md` §8.2 (effectors) and `checklists.md` "Step 5b" (D-BF4): O214 R2's contract is in the code and the decision record, but not in its owner section

R2 changes the need file's effector contract: each effector has a per-archetype initial value, held from `join` until
a controller first sets it, and again after `agent_failed`. The section that owns the need file's shape, `bodies.md`
§8.2, still lists an effector as "(a name, unit, range and wire scale)", while the store line just above it lists its
initial per archetype. `sem_stimuli.md` §3.1 (the effector commands' contract) and §4.5's `agent_failed` row ("tissue
goes on") don't say what the effectors hold either. O214's `owner_section` names only §7.3, so the lint can't point
at the stale section. The checklist's D-BF4 item ("a regulated body's effectors when its agent is inert or failed;
trigger: M20") is still open as if nothing were decided, though R2 now answers the value half of it.

Failure scenario: at M20 the session that builds agent regulation reads §3.1, §4.5 and §8.2, the owners, and finds
no rule for effectors after `agent_failed`. D-BF4 tells it the question is open. It designs "hold the last command",
which a crash during heat stress freezes at a high sweat rate, or "the stand-in resumes". Either contradicts R2, and
the only record of R2 is a decision log entry filed under §7.3 and a code comment. That is the stale-copy failure the
one-owner rule exists to prevent (CLAUDE.md "One owner per contract").

R2 also leaves a residual, by the owner's ruling ("who regulates is unchanged"). After `agent_failed`, a regulated
body's effectors go back to fixed initials, not to regulation. A worker crash during heat or cold stress still
changes the NPC's physiology: sweat goes to its authored initial and the core drifts at the unregulated rate (3.5 to
4.7 K/h, per the checklist's measurement). That is the owner's call and I'm not reopening it. It should be stated
where D-BF4 tracks it, so M20 inherits the residual knowingly rather than rediscovering it.

Fix (unverified): put R2 in `bodies.md` §8.2's effector line ("a per-archetype initial value, held from `join` until
a controller sets it and again after `agent_failed`, O214 R2"), within the no-growth budget by trimming. Add §8.2
to O214's `owner_section`. Have D-BF4 cite R2 and keep only what is still open: the residual, and per-body against
per-need regulation.

### SF-B (SHOULD-FIX) `need_files.py::_initial` / `_EFFECTOR` (and `_STORE`): R2's guarantee holds only for archetypes the file happens to list, and no check or checklist item closes that

R2 says "a body's effectors hold a value from `join`". The loader requires the `initial` key but accepts any list.
An empty list, a list missing an archetype, and one naming an archetype that doesn't exist all load. Probe output:

```
empty effector initial: LOADED {'draw': {}}
probe archetype missing: LOADED {'draw': {'human': 1.0}}
unknown archetype: LOADED {'draw': {'nosuch': 1.0}}
```

`test_a_wire_scale_..._is_refused` relies on `initial: []` loading. The cross-file check (every archetype that can
join has an initial for every store and effector of every registered need, and every archetype named exists) can't
live in this loader, which knows no archetypes. But `grep -n -i initial checklists.md` finds only Trust S6's item,
which holds a body instance's overrides to the registry, not the need files' coverage of archetypes.

Failure scenario: PR 3 lands warmth with `metabolic_rate.initial: [{archetype: human, value: 80}]`. A later archetype
(or the test-only `probe` archetype in a warmth test) joins. Its effector has no value at `join`, which is exactly
SF-1's state 1: a body with no defined metabolic rate, and if that reads as 0 W, no basal heat from its first tick.
Nothing goes red, because the format loaded and the guarantee was never checked. The same gap exists for stores
(before this fold), where a missing initial means a body with no core temperature.

Fix (unverified): a checklist item, triggered by PR 3's registry: at world construction (or registration), every
archetype in `content/bodies/` has an initial for every registered need's stores and effectors, and every archetype
an initial names exists, each refusal tested (plant: drop `probe` from one effector's list).

### NIT-1 `docs/design/bodies.md` §3.2: "ANALOG, a Known gap" names a gap that doesn't exist

As in N-3 (a) above. Either enter the gap (reach as a fixed sphere about a shoulder site, so no arm segment,
occlusion by the body or joint limit; closes at a moving-arm model) or restore the trigger the fold deleted ("entered
with PR 2's `out_of_reach`", which is reach's first consumer) and put it in the checklist.

### NIT-2 `need_files.py::NEED_FILE` (`stand_in`, store `params`) and `test_needs.py::test_the_stand_in_s_and_the_plant_s_parameters_are_kept_apart`: the split is only as strong as the name, and the test asserts a disjointness the loader doesn't hold

- The loader accepts the same name in `params` and `stand_in` (probe: `ambient_draw` in both loads). The test's
  `isdisjoint` line checks the fixture, not a rule, so it can't fail on any mechanism. Its name says "kept apart",
  which is true only of the maps, not their keys. Either refuse a name in both maps (`duplicate_key`) or drop that
  line.
- The fold added per-store `params` (Arch A9) with no stand-in counterpart. A controller parameter that is naturally
  per store (a set point on the core store) has an unmarked home there: probe `set point in store params` loads. PR 3's
  deferred test, "no plant law reads `stand_in`", can't see a set point written into `params` or a store's `params`.
  That needs a review question at PR 3 (is every `params` entry a plant quantity with a cited source?), and the
  checklist line could say so.

### NIT-3 `archetype.py::BODY_INSTANCE` (reserved `regulation`): "regulate's grant" is defined nowhere

`grep -i grant` over `sem_stimuli.md` and `bodies.md` finds no "grant". An author who hits the refusal learns neither
what waits (M20, Maxim driving the effectors) nor what drives meanwhile (the need's stand-in). Suggested (unverified):
"agent regulation waits on M20, when Maxim drives the effectors; until then each need's stand-in controller sets them
(sem_stimuli.md §3.1)".

## Held (checked, no finding)

- Nothing in the fold gives the membrane or a stimulus model body data. `pyproject.toml`'s forbidden list adds
  `body.archetype` and `body.need_files` beside `body`, and `item_types` joins the surface only through §7.3's line
  (O214 R4).
- The effector initial is a world-side default the plant applies, not an NPC drive or threshold, so it doesn't put
  the mind in the world. It is the analogue of a store's initial. Its range check against the effector's `range` is
  tested at both ends and for repeats (`test_an_initial_value_outside_its_bounds_or_given_twice_is_refused`).
- No need, store or effector name entered engine code in the fold; the names stay in fixtures and data.
