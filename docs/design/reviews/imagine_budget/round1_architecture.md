# Imagination budget, round 1: Architecture

Diff: `origin/main...phase1/imagine-budget` at `748baf9`.

**Verdict:** the wiring is sound and `ActionLimits.imagine` is the right home; no BLOCKER. Three SHOULD-FIX: the
per-actor keying stated in §12 item 4 contradicts §6.1 rule 3; the surviving code copy of a tunable is unmarked and
wider than the brief allows; `boundaries.md` grows. Two NITs.

## What I ran

- `.venv/bin/lint-imports`: 12 contracts kept, 0 broken.
- `git show origin/main:docs/design/boundaries.md | wc -w` → 10,645; at HEAD → 10,674 (+29, as the author says).
- Greps for `DEFAULT_BUDGET`, `Budget(`, `.imagine`, `limits` over `src/`, `spikes/specgen*`, `tests/`; read the
  changed code, the import contracts, `boundaries.md` §6.1, §6.3, §10, §12, O178, O184 and the brief.
- `scripts/lint_standards.py --base origin/main`: PASS, 0 findings (so no lint sees A2's unmarked copy or A3's growth).

## Answers to the author's questions

- **Home.** `ActionLimits.imagine` is right. A checkpoint already carries `ActionLimits`, `restore` already compares
  it (`simulation.py` line 335, the `inputs.limits != checkpoint.limits` check, which now covers the budget through
  `Budget`'s dataclass equality), `World` requires it as a keyword-only argument, and the applier already holds the
  world. Accepted.
- **Layering.** Sound by the contracts: `limits` and `imagination` are both core, there is no cycle (`imagination`
  never imports `limits`; `intents` already imported both), and the skip-layer contract allows the indirect path.
  See A4 for the direction.
- **One owner.** §12 item 4 states it; §10 now links ("`Budget` values: §12 item 4"). §6.3 corrects the list but
  does not link (A5). No other restatement found in `boundaries.md`.
- **`DEFAULT_BUDGET` copy.** The brief allows `DEFAULT_BUDGET` to survive with no `src/` reader, and nothing under
  `src/` reads it (verified by grep). But it is unmarked, and `Budget`'s field defaults go beyond the allowance (A2).
- **Per-actor keying.** It is contract (5b's archetypes and the agent line depend on it), so stating it is right;
  what it states is the problem (A1).
- **`__post_init__`.** Makes sense: the flat schema check can't see a nested value (it would refuse `imagine` as an
  unknown key), `Budget` validates itself, and the exact-type check refuses a mapping a caller passes around mypy
  (`from_document` always builds a `Budget`, so only direct constructors meet it). A `TypeError` fits a programming error. No finding.
- **Word growth.** A3.

## Findings

### A1 SHOULD-FIX: §12 item 4's per-actor keying puts capability inside the ceiling

`docs/design/boundaries.md` §12 item 4: "A per-actor table (O184) will key entries there by body archetype (§6.1 rule
3), and both stages will read the acting record's entry." "There" is the action limits' `imagine:` section. §6.1
rule 3, which it cites, says the opposite split: "`ActionLimits` stays the ceiling (and a refusal, never a clamp);
capability comes from the body." A per-archetype table inside `ActionLimits` turns the shared ceiling into a
capability table, so two contracts in one document disagree about what `ActionLimits` is.

Failure scenario: the agent line (O184) builds what item 4 says: `ActionLimits.imagine` becomes a mapping keyed by
5b's archetype ids. The engine's action-limits format now has to name game content keys (and decide what an unknown
or missing archetype means, which item 4 leaves undefined), every `ActionLimits` consumer that reads one budget
(`Simulation.identity`'s `budget` digest, `restore`'s comparison, `validate`'s callers in `spikes/specgen/`) must
learn the table, and rule 3's "intersected with the actor's capability" has no ceiling left to intersect with. Or the agent line follows rule 3 and item 4 is a
stale contract.

Also: O184 ruled only *when* per-actor values come (the agent line) and that every actor uses the single entry
until then; neither O184 nor O178 rules *how* they key. The brief asked the author to state it, so stating it is in
scope, but it is a new contract choice the owner hasn't seen.

Fix (unverified, the owner's choice): either state item 4 in rule 3's terms (the `imagine:` entry is the shared
ceiling; an actor's budget, when it exists, is its body's capability, held with its archetype, and stage 2 judges
against both, refusing past either; an actor with no capability entry is judged at the ceiling), or, if the owner
wants the table in the actions file, amend rule 3 in the same branch so the two agree, and say what a missing key
does. Either way the text should be shorter than now, which also helps A3.

### A2 SHOULD-FIX: the code copy of the budget is unmarked, and `Budget`'s field defaults outlive the brief's allowance

`src/simcore/core/imagination.py::DEFAULT_BUDGET` and `::Budget` (field defaults `500.0, 3.0, 32, 64`).

The same four tunables are now stated in `data/world/actions.yaml` and in code. That is the band-aid shape CLAUDE.md
names ("Tunables live in `data/` YAML, not code"), held only by `tests/test_imagination.py::
test_the_test_only_budget_is_the_game_datas`. It is scheduled (the roadmap row names stage 1c's next build step as
the trigger), but the one exemption for a scheduled band-aid requires a `TEMPORARY(phaseN[/step])` marker in the code
and its file listed under that phase, so `lint_markers` keeps it visible. There is no marker, so the lint cannot see
it, and once the roadmap row is edited or closed nothing keeps the copy in view.

The brief allowed `DEFAULT_BUDGET` to "survive only as the value a test-only world uses". It did not allow `Budget`'s
field defaults, which are a second, broader survival: any caller can write `Budget()` and silently get the code's
values with no data read, which is what "push invariants into types" exists to prevent. Tests lean on it: 10 test call sites pass `Budget()` to `parse`, `judge` or `validate` (for example `tests/test_imagination.py`
lines 232, 247, 278, 364; `tests/test_validation.py` 635, 795; `tests/test_extremes.py` 148), so they test at the
code copy, not at the world's budget. Failure scenario: someone tunes `max_primitives` in `actions.yaml`; the
equality test goes red, as intended, but the obvious way to green it is to edit the default too, and the code copy
lives on as a second source of truth with no marker pointing at its removal.

Fix (unverified): drop `Budget`'s field defaults (all four required); make `DEFAULT_BUDGET = Budget(500.0, 3.0, 32,
64)` explicit, with a `TEMPORARY(phase1): ...` marker naming stage 1c's readers and the real fix (they read the data's
budget, then `DEFAULT_BUDGET` goes), and list `src/simcore/core/imagination.py` under Phase 1 in `docs/roadmap.md` as
the lint requires. Tests that want the shipped budget read `sim.limits.imagine` or `data.action_limits().imagine`; the
partial ones (`Budget(max_mass_kg=100.0)`) use `dataclasses.replace` on it. I did not check whether `lint_markers`
accepts a marker on this exact line or whether stage 1c's `parts.py` builds `Budget()` itself (grep found only
`DEFAULT_BUDGET` reads there, and one `Budget()` in `spikes/specgen1b/tests/test_specgen1b_loop.py:263`, which this
fix would break; that file is stage 1b's, outside the brief's file list, so the author decides with the owner).

### A3 SHOULD-FIX: `boundaries.md` grows by 29 words

`docs/design/boundaries.md` (§12 item 4). CLAUDE.md (O22, B24): "an existing design document doesn't grow". The
author flags it but does not offset it. The brief limits edits to §12 item 4, §10's line and §6.3's list, so the cut
has to come from those three places or the owner rules the growth. Failure scenario: every step that "only adds a
sentence" grows the document, which is what O22 stops; the owner's rule has no exception for a brief that asks for
text.

Fix (unverified): A1's rewrite in rule 3's terms can be shorter than the current item 4 (the clause "and both stages
will read the acting record's entry" is mechanism the agent line's checklist can hold); count again after it. If it
still grows, ask the owner rather than ship it.

### A4 NIT: the dependency runs from the format owner to the mechanism

`src/simcore/core/limits.py` imports `BUDGET, Budget` from `simcore.core.imagination`. `limits` used to be a leaf
(refusals, schema); now importing it pulls in `imagination`'s `grid`, `topology`, `scene`, `writers` and numpy. Its
sibling `WorldLimits`, also consumed by mechanism code, lives in `limits` and is imported by its consumers, the
other way round. The adapters and the host reach `ActionLimits` through the skip-layer contract's public surface but
may not import `simcore.core.imagination`, so the agent line's host, which O184 says will pass an actor's budget,
will hold a `Budget` whose type it cannot name without breaking that contract. No contract breaks today
(`lint-imports` kept all 12).

Fix (unverified): define `BUDGET` and `Budget` in `limits` beside `WorldLimits`, and have `imagination` import them
(re-exporting `Budget` keeps `spikes/specgen/protocol.py`'s import working). Trigger if left: the agent line's host
passing an actor's budget.

### A5 NIT: §6.3 corrects the list but does not link the owner

`docs/design/boundaries.md` §6.3: "the action limits (with the imagination budget)". The brief says §6.3 is
"corrected in place to link it". The text is no longer wrong, but a reader can't find the budget's contract from
there. Fix (unverified): "(with the imagination budget, §12 item 4)", absorbed by A3's cut.

## Not findings

- The header's `budget` member duplicates what the actions digest covers; O178 Q5 kept its form (owner's ruling).
- `judge` rechecks the counts at the world's budget, so a stage 1 run at a caller's (looser) budget cannot let a
  count past stage 2. Verified by reading `judge`'s first line (`_within_budget(...)`).
