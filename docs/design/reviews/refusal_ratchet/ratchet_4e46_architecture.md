# Architecture delta 2: refusal ratchet fold 2 (4e463f86)

Lens: Architecture (`docs/code_review.md`), last delta round on fold 4e463f86 (parent 262fe656), under the owner's
stop rule: BLOCKER only for a false claim, a broken gate or a shipped-behaviour defect; anything else deferred by this
reader with a trigger. Read from a read-only export of 4e463f86 and the fold-only diff. Mutations ran only in a copy
under `<scratchpad>/d2x`, with the worktree's venv and `PYTHONDONTWRITEBYTECODE=1`. Runs: single test files, the
generator, `records.py index` in the copy, and mypy and ruff on the changed scripts alone. I ran no full suite, no
whole-tree mypy and no `lint_standards`.

## 1. Statuses (set from the tree)

| Id | Status | Evidence |
|---|---|---|
| Ar7 | **fixed** | I reran my round-1 scenario against the fold: base table with one refusal row given an extra cell, tree with `bad_json` and `unknown_kind` swapped. `check_number_ratchet` now returns one finding ("the base's table can't be read here (a row it can't read, or none), so nothing holds its numbers"), where it returned `[]` before. The same tree against the committed base gives 2 findings. A base with its marker removed gives the "no one version marker, v1 expected" finding. `number_problems` prints the note only when the base has no file (`text is None`). Guard proofs in the copy: with the base-unreadable branch put back to `return []`, `tests/test_lint_digest_numbers.py` goes 3 red and `tests/test_lint_standards.py -k unreadable` 1 red, which matches the author's 4. With the version check removed from `digest_numbers`, 3 go red across the two digest test files, which matches the author's 3. The version is `<!-- digest-numbers: v1 -->`, owned by `lint_digest_numbers.VERSION`, and the generator renders it through `marker()`. The tree side refuses an unknown version too. |
| Ar8 | **fixed** (at the two sites it cited) | The guards row now reads "(digest member 5's numbers, O296)", and the lint's module docstring is scoped to member 5. The same overclaim survives at two sites I didn't cite: Ar12. |
| Ar9 | **fixed** | `docs/agents_reference.md` (the layout map) now names `digest_numbers.py`, its artifact and the lint that holds it. The `tick_digest.py` entry still doesn't point to the artifact, which was a sub-point of mine. That's not worth reopening, because the map reaches the artifact through its generator. |
| Ar10 | **deferred, accepted** | `ratchet_notes` and `number_problems`' notes are still two homes for "nothing to compare". The fold changed only the note's wording. The trigger, Ar4's "the next ratchet added to `lint_standards`", is a real event, and that is where the next ratchet will choose a shape. |
| Ar11 | **fixed** | O296 records the three rulings (see §2 for its form). The lint docstring, `published_at`, `number_problems`, the generated header and the guards row now point to it. One residue, `scripts/digest_numbers.py`'s docstring, still cites "the owner's ruling (b)" and restates the rule without O296. It is folded into Ar12. |

## 2. Blocking-only check of the fold, and new findings

**O296 is well formed.** Its front matter has the same keys and order as its siblings O282 and O287: `version`, `id`,
`slug`, `title`, `date`, `who`, `owner_section`. It uses `log: world_model` with a `path` in `sim_core.md`, which is
O282's exact pattern. `owner_section` points to `docs/design/sim_core.md` §9, which exists ("The per-tick digest"), and
its member 5 is the record line that writes the refusal number and the lifecycle reason number. That is the contract
the ruling protects. The body is about 250 words, under the 400-word decision budget (`records_layout.md` §6). Its
three quoted rulings ("also agreed with b", "agreed stack codes stay unfrozen", "agreed with your recommendations on
all four") are marked as relayed. The first two match the round-1 fold note word for word. The third, and the content
of the "four recommendations", appear nowhere else in the tree: the 262f reports raise the topics (Dt7/Ar7, Dt8, Wi6)
but pose no numbered questions. A reader therefore can't check from the tree that the record says what was
recommended, only that it is consistent with the reports and the code. That is how a relayed ruling works, not a
false claim. The record's mechanics claims hold against the code: an unknown version is refused, an unreadable base
is a finding, and `MERGE_HEAD`'s own table is never held (`test_a_stack_parents_own_values_stay_unfrozen` passes).

**B101 is well formed.** It has the same front-matter keys as B98. `lands_with`, "the next change to the item type
index (type_index, O176)", is a real event. `rule` is free text, as in the other rows. The guards row cites B101.

**The generated indexes match the records.** In a scratch git repository holding the export, `scripts/records.py
index` regenerated 17 files from 599 records, and `diff -rq docs` against the export came back identical. The
`world_model.md` log, `decisions_index.md` and `standards_backlog.md` (rows O296 and B101 and their sha headers) are
generator output, not hand edits.

**`digest_numbers.py` importing from `lint_digest_numbers` breaks no rule I can find.** The import-linter contracts
cover `src/` packages only. `scripts/` already has generators importing lint modules (`records_cli.py` imports
`lint_records.HAND_EDIT`, `records_claims.py` imports `lint_ids`). mypy, run on the two scripts alone with the repo's
config, reports no issues. ruff on the five changed Python files passes. Run as documented
(`PYTHONPATH=src python scripts/digest_numbers.py`), the generator output equals the committed table byte for byte.
The test loader's order dependency ("first: the generator imports its marker") is commented and correct, since
`_load` registers the module in `sys.modules`.

**Tests.** `tests/test_lint_digest_numbers.py` 18 passed; `tests/test_digest_numbers.py` 5 passed;
`tests/test_lint_standards.py -k "table or stack or merge_base or number or digest"` 22 passed.

### Ar12 NIT: the member-9 overclaim and an un-pointed restatement survive at two sites the fold didn't touch

**Status:** deferred (this reader). Trigger: the next change to `scripts/digest_numbers.py::numbers` (B101's landing
or a new vocabulary) or to `scripts/lint_standards.py`'s module list (the next check added).

**Defect.**
- `scripts/lint_standards.py`, module docstring item 12: "The tick digest's numbers: every number the base has
  published keeps its value". That covers member 9's item type numbers, which the table doesn't hold (O296, B101).
- `scripts/digest_numbers.py`, docstring line 1: "The numbers the tick digest writes for its position-numbered
  vocabularies". Item types are position-numbered and written by the digest too. Its second paragraph does scope
  itself to member 5. The docstring also restates the freeze rule ("holds every row the base branch has") and cites
  "the owner's ruling (b)" rather than O296.

This is Ar8's and Ar11's pattern at sites my round didn't name. The fold note's "the guards row, docstrings and table
header name member 5's two vocabularies, and point to O296" is true of the docstrings the fold edited, but not of these
two. I don't block on it. It is docstring prose, no gate reads it, and the precise text sits one hop away (O296,
the guards row, the generated header).

**Failure scenario.** A session adding a digest-numbered vocabulary reads `lint_standards`' module list, takes item
types as already held, and doesn't extend the table.

### Ar13 NIT: the freeze rule's contract lives in a decision record, not in its owner section

**Status:** deferred (this reader). Trigger: the next digest `SCHEME` change, the moment O296 itself names for §9's
numbering to change, when §9 is edited anyway.

**Defect.** "A number member 5 writes keeps its value once on main" is a contract that replay and logs depend on.
O296 names `sim_core.md` §9 as its owner section, but §9 member 5 still states only "`refusals.py`'s enum order from
1". That is true today (`tick_digest.py:138`), but it says nothing of the append-only rule or the table. The rule is
stated only in O296, the lint docstring and the generated header. Under "A design document holds the contract" it
belongs in §9, by a pointer to the table at least. Adding it now would grow §9 against the word budget, and it is not
a false claim, a broken gate or a shipped defect.

**Failure scenario.** A future renumbering under a new `SCHEME` is written against §9 alone, and the author learns of
the frozen rows only when the lint fails.

### Checked, not findings

- **Version bumps fail closed.** A future v2 reader that knows only v2 refuses main's v1 table, so the branch that
  bumps the format can't pass until its reader also reads v1. That is the "readers refuse versions they don't know"
  rule working as intended. It is not a lockout.
- **Two markers, or a marker inside the prose,** give `None`, so the table is refused. A parametrized case holds this.
- **Id collisions (O296, B101)** with other branches can't be checked offline. The index conflict detector
  (`records_layout.md`) holds them at merge.

Tally: 0 BLOCKER, 0 SHOULD-FIX, 2 NIT (Ar12, Ar13, both deferred by this reader with triggers); Ar7, Ar8, Ar9, Ar11
fixed; Ar10 deferred, accepted.
