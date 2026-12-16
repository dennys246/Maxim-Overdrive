# Architecture lens: `docs/plans/next_steps/5b_code.md` and the roadmap diff (bfa78e4)

Read: the brief, `git diff origin/main -- docs/roadmap.md`, CLAUDE.md, `rules.md`, `bodies.md` §1, §2, §5.1, §6, §7,
§11–§13, `sim_core.md` §9, §12, §14, `boundaries.md` §6.3, `sem_stimuli.md` §2.2, §7.1, §7.3, `tile_and_client.md`
§3.2, O172–O178, O180, checklist "Step 5b", `sem_5a_half.md`, `pyproject.toml [tool.importlinter]`,
`scripts/lint_markers.py`, `src/simcore/core/` listing, `src/maxim_overdrive/data.py`, `git log` for #146/#147.

## SHOULD-FIX

**A-S1. `5b_code.md::Then measure and propose a cut` — the "version moves once" rule and the starting shape
contradict each other on header and digest shape.** The rule says each format takes its next version in the PR that
first changes it and "later PRs of the step change only values". The starting shape puts "every log and digest
format move" in part (2) but builds needs and couplings in part (3). `boundaries.md` §6.3 adds header members for the
need and coupling files and "each body, need and coupling law's name, version and cadence", and `sim_core.md` §9
member 8 carries the need stores' `body_points` fields. Those are new header keys and new digest content, not values.
The brief never says part (2) must reserve them, or how (null or empty, a choice §6.3 owns). Failure: part (2) merges
`intent log` vN without the need and coupling members. Part (3) adds them. A log recorded on `main` between the two
merges is then either refused as malformed at the same version, or read by a reader made lenient so vN has two
meanings. The first breaks the brief's own rule. The second breaks CLAUDE.md's "a format change that breaks one needs
a migration or a version bump". The rule also cites `sim_core.md` §12, which says only that each break is named in
its commit, not that it moves once. So the rule is the brief's own, and it should say so instead of reading as §12's.
Its list of formats also omits ones §6.3 versions that 5b creates or moves: the body instance and the archetype, item,
need and `type_index` formats.

**A-S2. `5b_code.md::Files you may touch` puts item types in `data/` against their owner.** `bodies.md` §5.1 and
`tile_and_client.md` §3.2 place item types at `content/items/<name>.yaml` (the torch at `content/items/torch.yaml`).
The list says "`data/` (archetypes, items, needs …)" and names only `content/items/type_index.yaml` under `content/`.
Two other things in the tree bear on this. `pyproject.toml`'s wheel `force-include` ships only `data`. The only
locator, `data.py`, hands out `DataPath` under `data/`, and its `fuel_catalogue` docstring defers `content/` to step 8.
The brief doesn't say who locates `content/` in 5b. Failure: the session follows the brief, puts `torch.yaml` in
`data/` and so moves a contract quietly. Or it follows §5.1, and `rules.md` ("touch only the files your brief lists")
makes `content/items/*.yaml` out of scope. Either way the shipped wheel has no item types unless the locator question
is settled, which is the owner's call, not this lens's to design.

**A-S3. `5b_code.md::Files you may touch` leaves out core modules the scope requires.** Under `rules.md`, an
unlisted file is an open item, not work.
- `core/inputs.py`: `WorldDocuments` and `Identity` are how the header names a world's documents (6c's
  Executor and Architecture BLOCKER). §6.3's new archetype, item, need, coupling and spawn digests have to enter
  there.
- `core/writers.py`: CLAUDE.md requires every write under a declared writer's token, and the checklist requires the
  store's writer allowlist.
- `core/world.py` and `core/deposit.py`: `kindle`'s interim sphere-overlap deposit and its source, where `ignite`'s
  source lives today. CLAUDE.md's layout gives "where a source's power lands" to `deposit.py`.
- `core/law.py` and `core/stepping.py`, for body and need laws with their own cadences.
- `core/stimuli/`, if the SEM 5a half creates it, for the held-thing rows (`sem_stimuli.md` §2.2, §7.1).

Failure: the session either stops at the first tick that needs `inputs.py`, or it puts the deposit in `applier.py` or
a body module, which mixes a physics concern into the applier.

**A-S4. `5b_code.md::Files you may touch`, first bullet: "a new package, placed by the `body-layers` contract"
covers the item module too.** `bodies.md` §2 puts `Items` at `core/items.py`, outside `core/body` and
`body-protected`, so that K1's law and fire's can read resting items. Grouping it with "the body, item and need
modules … a new package" invites `core/body/items.py`. Failure: `body-protected` then forbids K1's and 6.1's laws from
importing items, and K1 (next in the table) finds its read refused by import-linter, or else widens the protected
contract. Name `core/items.py` and `core/body/` separately.

## NIT

**A-N1. `docs/roadmap.md`, row "5b design".** Its Done list includes #147 (`7ce0a8e`), which is
`phase3/vital-drift-upstream` (OD-C20). It touches no `bodies.md` text, and O172–O176 were all added by #146
(`git log --diff-filter=A` on each record). The brief's own opening cites only #140 and #146, so the two disagree.

**A-N2. `5b_code.md::Scope`, "Validation …".** It lists §11's validation items and its number ("basal 80 W"). That
is a restatement of `bodies.md` §11, which owns the bars, a few words after the brief links §11. It goes stale if §11
is corrected against the code, which this very step may do. Linking §11 alone is enough.

**A-N3. `5b_code.md::Scope`, `kindle` band-aid.** "A `TEMPORARY(...)` marker naming 6.1b's step" leaves the
spelling to inference. `lint_markers.TEMP_TARGET` accepts `phase1` or `phase1/<slug>`, and 6.1b's branch is
`phase1/torch-pilot` (roadmap table). The checklist says "its file listed under Phase 1". The brief is consistent
with both, but it doesn't say which file. If the deposit shares a file with permanent code (`deposit.py`,
`applier.py`), the roadmap entry flags the whole file. Not a defect, a precision gap. Q13's `phase2/6-2` precedent
shows the spelling has been ruled before.

**A-N4. `5b_code.md::Files you may touch` leaves out `docs/design/contracts.md`.** 5b moves registered
vocabularies: `server.messages` gains `bodies`, `record.kinds` gains `join` and `leave`, `receipt.kinds` is
referenced, and `refusal.codes` grows. A restates-at count whose justification moves (the "references that set the
counts") would need an edit there, which the list doesn't allow.

## Checked, no finding
- Order: the next-steps table (5a SEM, then 5b code, then 6.0b, the store, K1 and 7, with the budget unordered under
  O178 Q5) matches the brief's start and finish lines.
- O178 Q5 is mirrored correctly ("v1 for whichever merges first"). The exit test's negative greps (`PROTOCOL = 0`,
  `VOCABULARY = 0`, `raw-1"`) don't hard-code a version, so they hold whoever bumps first. The constants are present
  at `messages.py:46`, `intent_log.py:58` and `tick_digest.py:31`.
- Protocol 1 with its decoder and goldens in one PR matches O172 R4, and it doesn't conflict with A-S1 as long as the
  pilots table's wire bump rides the same PR. The checklist ties `i32` to the pilots table, and that table is in part
  (2), so the cut must keep its wire half in part (4).
- The import contracts are listed (`pyproject.toml`), and `CORE_PUBLIC_SURFACE` lives in
  `tests/test_tooling_config.py`, so it is covered by `tests/`.
- The brief's own word count is 1,408, under the plan budget of 2,500.
