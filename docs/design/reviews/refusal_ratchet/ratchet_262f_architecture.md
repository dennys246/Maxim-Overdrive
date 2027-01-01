# Architecture delta: refusal ratchet fold (262fe656)

Lens: Architecture (`docs/code_review.md`), delta round on fold 262fe656 (parent d41ae1c3). Read from the read-only
export of 262fe656 and the fold-only diff. Mutations ran only in a copy under `<scratchpad>/rev2-arch/x`, with the
worktree's venv (`PYTHONPATH=src`, `PYTHONDONTWRITEBYTECODE=1`) and single test files or direct calls to the lint's
functions. I ran no whole-tree lint, no mypy and no full suite.

## 1. Round-1 findings: status set from the tree

| Id | Status | Evidence |
|---|---|---|
| Ar1 | **fixed** | I reran my round-1 mutation in the copy: `tick_digest.py:138` became `enumerate([*list(RefusalCode)[:-2], *list(RefusalCode)[:-3:-1]], start=1)`. Result: `tests/test_digest_numbers.py::test_the_committed_table_is_the_digests_numbering` goes red (1 failed, 3 passed). With the table regenerated from the mutated code, `check_number_ratchet(new, committed)` names `agent_down` 64→65 and `bindings_invalid` 65→64. The table is rendered from `REFUSAL_NUMBER`, the mapping that `tick_digest.py:165` writes, not from the enum's spelling. |
| Ar2 | **fixed** | For member 5: in the copy, `FAILURE_REASONS` became `("hung", "crashed", "timeout", "protocol", "build")`. After regenerating, the ratchet names `protocol` 3→4 and `build` 4→5. I also closed the third sequence I left open in round 1, `content/items/type_index.yaml`. Its number does reach the digest (`core/body/digest_rows.py:76` writes `type_number` into member 9). But the number comes from a world document (`inputs.WorldDocuments.type_index`), and a log's header names that document's digest. A moved line therefore changes the world's identity loudly instead of silently shifting a code-derived number. It is not the As1 hole, and leaving it out of the table is right. The wording that still claims more than the table covers is Ar8. |
| Ar3 | **fixed** | `scripts/lint_standards.py` module item 12, the `--base` help, and `number_problems` printing a note for each merge base with no table it can read. A base given as `None` stays silent, as it does for `ratchet_notes`. |
| Ar4 | **deferred, accepted** | This is a NIT, and the base resolution and comparison points predate the branch. Trigger: "the next ratchet added to `lint_standards`". The fold made it slightly worse: `number_problems` still verifies `--base` itself, and `ratchet_notes` and `number_notes` are now two homes for "what could not compare" (Ar10). The trigger stands. |
| Ar5 | **deferred, accepted** | `number_problems` still builds `Git(root, os.environ)`, the same pattern as `record_problems`. The fold's new tests in `tests/test_lint_standards.py` extend that pattern rather than introduce it. The trigger ("a change to how `lint_standards` builds `Git`") is concrete enough. |
| Ar6 | **fixed** | The `refusals.py` docstring no longer describes a script's mechanism. It says "a code's place is its number in the tick digest, listed in `docs/generated/digest_numbers.md`", which points to a generated artifact that can't go stale against the code. One residue remains and is not worth a new finding: the sentence still paraphrases sim_core §9 member 5 without citing it. |

## 2. New findings

### Ar7 SHOULD-FIX: `scripts/lint_digest_numbers.py::check_number_ratchet` and `scripts/lint_standards.py::number_problems` treat a base table they can't read as one with nothing to compare, and the table has no format version

**Status:** open

**Defect.** `digest_numbers()`'s docstring says it returns `None` on an unreadable table "so a table this check can't
read is never taken as one that moved nothing". That holds only on the tree side. On the base side,
`check_number_ratchet` returns `[]` when `digest_numbers(base_text)` is `None`, and `number_problems` prints the same
`note: ... has no ... it can read, so the digest-number ratchet has nothing to compare there yet` whether the base has
no table at all (the expected state until this branch merges) or has a table this tree's parser rejects. The second
case is a reader meeting a format it doesn't know. AGENTS.md ("Every format is versioned … Readers refuse versions
they don't know, loudly") wants a refusal there. The table is now a format read across commits: the base's text is
parsed by the branch's `ROW`. It carries no version line, so the reader has nothing to refuse on.

**Failure scenario.** A later branch adds a vocabulary whose name `ROW`'s `[a-z_]+` rejects (a digit, say), or adds a
column. It changes `digest_numbers.render` and `ROW` together. The round-trip test
(`test_the_table_reads_back_as_every_number_the_digest_writes`) passes on the branch. Main's table, in the old shape, now
parses to `None` under the branch's `ROW`, so the ratchet compares nothing for exactly the branch that touched the
numbering machinery. If that branch also renumbers a published code, the gate prints PASS plus a note that every
pre-merge gate printed for weeks. A related point the note hides: the note is the documented "until this branch is on
main" message, so readers have learned to skip it.

**Evidence (run).** I built a base table from the committed one with one row given an extra cell, and a tree table
with `bad_json` and `unknown_kind` swapped. `digest_numbers(base)` returns `None` and
`check_number_ratchet(tree, base)` returns `[]`. With the unmodified base, the same tree gives two findings.

**Not designing it.** The defect is that "absent" and "present but unreadable" share one path. The fix is a direction,
unverified: the note for a missing file, a finding for an unreadable one, and a version line that the reader checks.

### Ar8 NIT: `docs/standards_guards.md` ("Replays are first-class" row) and `scripts/lint_digest_numbers.py` (module docstring) claim more than the table covers

**Status:** open

**Defect.** The guards row says the lint holds "a number the tick digest writes keeps its value once it is on main".
The lint's docstring says the table lists "each number the tick digest writes for a position-numbered vocabulary". The
table covers member 5's two code-numbered vocabularies only. Member 9 writes item type numbers, which are
position-numbered by `type_index.yaml`, and the table doesn't hold them. They are guarded differently, by document
identity (see Ar2). The generated table's own header is accurate: it scopes itself to "§9, member 5".

**Failure scenario.** A reader or a later ratchet trusts the guards row and assumes every digest-written number is
under this lint. That is the same overclaim the author's correction retracted for d41ae1c3's row.

**Evidence.** `docs/standards_guards.md` line 35; `scripts/lint_digest_numbers.py` lines 3–4;
`src/simcore/core/body/digest_rows.py:76`.

### Ar9 NIT: the new generator and artifact are missing from the layout index

**Status:** open

**Defect.** The layout section of `docs/agents_reference.md` (AGENTS.md's Layout) names each artifact generator in
`scripts/` (`wire_fixtures.py`, `client_fixtures.py`, `records.py index`) and names engine artifacts at their owners
(`fields.py` "its artifact is `docs/generated/fields.md`", `registry.py`). It names neither `scripts/digest_numbers.py`
nor `docs/generated/digest_numbers.md`, and the `tick_digest.py` entry doesn't point to its new artifact.
`.gitattributes` (`docs/generated/* text eol=lf`) already covers the file, and `tests/test_records_branches.py` takes
`docs/generated/` as a prefix, so no enumerating check is broken. Only the index is.

**Failure scenario.** A session that adds a digest-numbered vocabulary reads the layout to find where numbering is
held, finds nothing, and doesn't extend `numbers()`. The read-back test catches that only for the vocabularies
already in the table.

**Evidence.** `grep digest_numbers` over the export's `docs/`, `AGENTS.md`, `src/` and `scripts/` finds only the
generator, the lint, `lint_standards.py`, the `refusals.py` docstring and the guards row.

### Ar10 NIT: `scripts/lint_standards.py::number_problems` makes a second owner of "what the ratchets could not compare"

**Status:** open

**Defect.** `ratchet_notes` exists, per its docstring, as the place that says "what the ratchets could not compare".
`number_problems` now returns its own notes as the second half of a tuple, and `main` concatenates the two lists. The
function both checks and phrases notes, and `ratchet_notes`' docstring is no longer true of the module. This belongs
with Ar4 (base resolution with no single owner). It is new in this fold.

**Failure scenario.** The next ratchet copies whichever of the two shapes it finds first, and a change to how
"nothing to compare" is reported (Ar7, for instance) lands in one and not the other.

**Evidence.** `scripts/lint_standards.py` lines 70–84 and 96–108, and `main`'s
`ratchet_notes(...) + number_notes`.

### Ar11 NIT: the owner's two rulings live only in a fold note and four restatements

**Status:** open

**Defect.** "A value is frozen only once it is on main" (Dt2, "agreed stack codes stay unfrozen") and ruling (b)
decide what every branch and stack may do with digest numbers. In the tree they appear in the fold note, in
`published_at`'s docstring, in the lint docstring, in the generated table's header ("holds every row the base branch
has") and in the guards row ("once it is on main"). None of these is a decision record (`docs/design/decisions/`, an
O-number), and none points to one. AGENTS.md permits fold tables in `docs/design/reviews/`, so this is not a contract
fork. But the usual practice for an owner ruling of this reach is a numbered decision, and five prose copies with no
owner is the B36 drift pattern.

**Failure scenario.** The owner later rules that stack parents publish. `published_at` changes, and the table header,
the guards row and the lint docstring keep the old rule. No check sees prose.

**Evidence.** The fold's diff adds no file under `docs/design/decisions/`. `grep ratchet` over that directory finds
nothing.

## Checked, not findings

- **The generator's home (`scripts/`, importing `simcore`).** Precedent is mixed. Engine artifacts render in `src`
  (`fields.render`, `refusals.render`, `registry.render`), while fixture and record generators live in `scripts/` and
  import `simcore` (`wire_fixtures.py`, `client_fixtures.py`, `records.py`). This artifact spans two core modules
  (`tick_digest`, `lines`) that neither owns alone, and putting a doc renderer in the sealed core to join them would add
  a concern there. `scripts/` is defensible. One smell: `numbers()` builds a dummy `AgentFailed(apply_tick=1,
  actor_id=1, npc="a", ...)` to read `reason_number`, because reasons have no module-level mapping like
  `REFUSAL_NUMBER`. If `AgentFailed` gains validation, this breaks loudly, so it can't fail silently. Its
  monkeypatch-shaped attribute access is commented.
- **One owner per contract for the vocabularies.** `digest_numbers.md` lists every member of `refusal.codes` (owner
  `generated/refusals.md` §1) and `agent_failed.reasons` (owner `agent_channel.md` §11). `lint_contracts.SCOPE` excludes
  `docs/generated/` except as an owner, so the lint doesn't see this. The copy is generated and held byte for byte to
  the code, so it can't go stale, and its header points to sim_core §9 rather than restating the numbering rule. No
  defect.
- **The "nothing to compare" note.** For a base with no table, this is the established pattern (`ratchet_notes`, and
  AGENTS.md's size ratchet "until the base carries the table the lint says it has nothing to compare"). It is not a
  band-aid. The problem is that the unreadable case shares it (Ar7).
- **Sizes and shape.** `lint_digest_numbers.py` is 51 lines, `digest_numbers.py` 53, `lint_standards.py` 156.
  `published_at` (2-line body) and `number_problems` (about 11 lines) are well under the limits. `published_at`'s
  split from `number_problems` is a clean cut along one decision (where a number was published).
- **Coverage of the As1 paths.** During an uncommitted merge, `merge_base(base, MERGE_HEAD)` is main's tip, which has
  the table. After a committed merge, `merge_base(base, HEAD)` is main's tip too. Branches cut before this merges get
  only the note until they merge main, which is inherent and harmless: the resolver's moment is the merge itself.

Tally: 0 BLOCKER, 1 SHOULD-FIX (Ar7), 4 NIT (Ar8–Ar11), all open; round 1: Ar1, Ar2, Ar3, Ar6 fixed; Ar4, Ar5
deferred, accepted.
