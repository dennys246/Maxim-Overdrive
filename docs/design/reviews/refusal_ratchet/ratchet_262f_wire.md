# Wire integrity delta: refusal ratchet fold (262fe656)

Lens: Wire integrity (`docs/code_review.md`), delta round on fold 262fe656 (parent d41ae1c3), fold diff only. Read
from the read-only export. Experiments ran in a copy at `<scratchpad>/rev2-wire/repo`, a fresh git repository whose
`main` is the export, with the worktree's venv, `PYTHONDONTWRITEBYTECODE=1`, `PYTHONPATH=<copy>/src`, and single
test files only. No full suite, whole-tree mypy or `lint_standards` run.

## 1. Status of round 1's findings

| Id | Severity | Status (reviewer) | Evidence |
|---|---|---|---|
| Wi1 | SHOULD-FIX | **fixed** | Failure reasons are now `failure_reason` rows of `docs/generated/digest_numbers.md`, rendered from `AgentFailed.reason_number` over `FAILURE_REASONS` (`scripts/digest_numbers.py::numbers`). In the copy, I rendered the table with `FAILURE_REASONS` reordered to `("crashed", "hung", ...)` and checked it against the committed table: `check_number_ratchet` returned two findings (`'hung' is number 1 on the base and number 2 here`, and the reverse for `crashed`). With a fifth reason appended, it returned `[]`. `tests/test_digest_numbers.py::test_a_failure_reason_moved_changes_the_table` holds the render side. The old self-pin at `tests/test_intent_log.py` no longer carries this alone. |
| Wi2 | NIT | **deferred, accepted** | The reason is sound: the header naming the table's digest is defence in depth, and a header field needs a header version. The trigger is concrete: the next `INTENT_LOG` version. A NIT is the author's call (charter step 4), so no backlog row is required. Note, though, that the trigger is recorded only in the fold note, which whoever bumps the header is unlikely to read. |
| Wi3 | NIT | **fixed** | `scripts/lint_digest_numbers.py` docstring: "A value that exists only on an unmerged branch is not yet published and may still move". `lint_standards.py::published_at` docstring (Dt2). Guards row: "keeps its value once it is on main". The definition is now stated where it lives, and in the claim. |
| Wi4 | NIT | **fixed** | `number_problems` returns a `note:` for each merge base whose table is missing or unreadable (`digest_numbers(text) is None`), and `main` prints the number notes even when `base_problems` suppresses the others. A renamed or moved table on the base is said aloud. `tests/test_lint_standards.py::test_a_base_with_no_table_is_said_aloud` passed (31 passed with `-k "table or number or merge or base"`). |

### As1 reproduced end to end against the fold

1. **Resolver reorder, committed.** On a branch of the copy, I moved `AGENT_DOWN` after `BINDINGS_INVALID` in
   `RefusalCode` and reordered `CLASSES` and `tests/test_refusals.py::SHIPPED` to match. I regenerated
   `docs/generated/refusals.md` and `docs/generated/digest_numbers.md` with their documented commands, as a resolver
   would, and committed. `tests/test_refusals.py`, `test_digest_numbers.py`, `test_tick_digest.py` and
   `test_lint_digest_numbers.py`: **71 passed**. `lint_standards.number_problems(files, root, "main")` returned
   `refusal 'agent_down' is number 64 on the base and number 65 here` and `refusal 'bindings_invalid' is number 65 on
   the base and number 64 here`, with no notes.
2. **The real As1 shape, two appends and a merge.** On `main`, I appended `main_code` (66) and regenerated both
   tables. On a branch from the old base, I appended `branch_code` (66). I merged `main` and resolved every conflict
   "ours first" (`branch_code` 66, `main_code` 67), merging `SHIPPED` the same way, then regenerated both tables.
   `test_refusals.py`, `test_digest_numbers.py` and `test_tick_digest.py`: 55 passed and 1 failed. The failure is
   `test_a_built_code_has_a_producer_in_src_...`, an artifact of my synthetic codes, which have no producer. It is
   not a guard on numbering. The lint returned `refusal 'main_code' is number 66 on the base and number 67 here`
   both during the uncommitted merge (the `MERGE_HEAD` path) and after the merge commit.

The As1 hole is closed for member 5's two vocabularies on both paths.

## 2. New findings

### Wi5: SHOULD-FIX: `docs/standards_guards.md` (Replays row), `scripts/digest_numbers.py::render` header, commit 262fe656's title

**Defect.** The guards row now claims that `check_number_ratchet` holds that "a number the tick digest writes keeps
its value once it is on main". The check holds only member 5's two position-numbered vocabularies, refusal codes and
failure reasons. The digest writes other numbers that are position-derived. Some move by design, and none is in the
table:
- **Member 7 (`actors`).** `archetype` is `BodyContent.number_of`, "the archetype's 1-based number in name order"
  (`core/body/world.py`), so adding an archetype whose name sorts earlier renumbers every later one. `posture` is
  `postures.index(act.name) + 1` in authored order (`core/body/stage2.py::posture`).
- **Member 9 (`items`).** `type_number` is the line in `content/items/type_index.yaml` (see Wi6).
- **Member 4 (`debris_pool`).** Rows are numbered by material id, which is the material table's order.
- **Member 1.** The cell members follow the field registry's order.
- **The body part's needs table.** It numbers stores by `enumerate(registry.stores(), start=1)`
  (`core/body/part.py::_needs`). It is not a digest member, but it carries a number of the same kind.

Each of these is bound some other way: the archetype set, the type index, the materials and the need files are
`content` entries of the header and the checkpoint's `Identity`, and `registry` is a header digest. A change to any
of them is therefore refused loudly (`content_mismatch`) rather than replayed silently. They are not the As1 hole.
But the row states a rule for all of them that no check holds, and for archetypes and postures the rule is false by
design.

The table's own header has the same problem in milder form: "the numbers the tick digest writes
(`docs/design/sim_core.md` §9, member 5)" reads as all of member 5's numbers. Member 5's rows also carry the batch
index, the effect counts and `actor_id`, none of which belongs in the table. The commit title ("ratchet the numbers
the tick digest writes") has the same scope, but commits are history; the row and the header are the live claims.

**Failure scenario.** A later reader takes the guards row at its word and adds an archetype, or reorders an item
type, expecting `lint_digest_numbers` to refuse anything that renumbers the digest. The lint passes. The first sign
is a `content_mismatch` on every kept log. A reader auditing guards counts the Replays rule as checked for numbering
it doesn't hold. Fold tables overstated five times before O25. This is the same failure mode in a guards row.

**Evidence.** I read `core/body/world.py::number_of`, `core/body/stage2.py::posture`,
`core/body/digest_rows.py::_actor`/`_items`, `core/tick_digest.py::_debris_pool` and `host/log_header.py::WORLD_KEYS`
(for `content` and `registry`). `scripts/digest_numbers.py::numbers` reads only `REFUSAL_NUMBER` and
`AgentFailed.reason_number`.

**Proposed fix (unverified).** Scope the claim: for example, "a refusal code or agent failure reason keeps its
number in digest member 5 once it is on main (`docs/generated/digest_numbers.md`)". Data-ordered numbers would then
be named as bound by the header's `content` and `registry` entries.

**Status:** open.

### Wi6: NIT (pre-existing, outside ruling (b)'s scope): `tests/test_item_types.py::test_the_type_index_only_ever_grows_at_its_end`, `content/items/type_index.yaml`

**Defect.** O176 and `bodies.md` §5.1 call an item type's number permanent: "append-only ... no number is reused".
It is written into digest member 9 (`items`, `type_number`) and into the body part's items table (`item`), and
reaches the wire when the `bodies` message lands (5b PR 4). It is held only by two self-pins that live in the tree
a resolver edits: the golden `tests/fixtures/items/type_index_golden.txt` and the literal
`{"torch": 1, "extinguisher": 2}` in `test_the_shipped_item_types_load_with_their_numbers_acts_and_consumables`.
That is the As1 shape for a third position-numbered vocabulary. Unlike member 5's two, it is not silent: the type
index is a header `content` entry and part of a checkpoint's `Identity`, so every older log and checkpoint is
refused with `content_mismatch` rather than diverging.

**Failure scenario.** Two branches each append an item type, for example during 6.x tool work. The resolver keeps
its own first and edits the golden and the dict literal to match. Every test passes, the "permanent" number of
main's type moves, and every log and checkpoint recorded on main since that type landed stops replaying. It is
refused loudly, but the save-format promise O176 makes is broken.

**Evidence.** In the copy, I swapped the two types in `type_index.yaml` and in the golden: the order test passed,
and only the literal number test failed, which a resolver would edit too (`tests/test_item_types.py`: 1 failed,
23 passed, and the failure was the literal).

**Proposed fix (unverified).** Add an `item_type` vocabulary to `digest_numbers.render`, read from the shipped index
through the loader, so the lint holds it against main like the other two. The alternative is a backlog row naming
the gap. Either is the owner's or the author's call. It is outside ruling (b)'s "member 5" scope.

**Status:** open.

### Survey: other position-numbered values that reach a digest, log, save or the wire

| Value | Where | Held by | As1 hole? |
|---|---|---|---|
| Refusal number | `tick_digest.py::REFUSAL_NUMBER`, member 5 | table + lint | closed (reproduced above) |
| Failure-reason number | `lines.py::AgentFailed.reason_number`, member 5 | table + lint | closed (Wi1) |
| `AgentReady.reason_number` = 0 | member 5 | constant; `tests/test_intent_log.py` | no (literal) |
| Line `rank` ClassVars (0–3), `KIND_RANK` | log key, batch order → member 5 index | explicit literals; contract `ordering.key` in `boundaries.md` §6.2; the log reader refuses records out of key order | no (explicit literals, contract-registered, loud) |
| `motion`, `path_state` | `body/store.py` literals; member 7, wire actors table | explicit literals, tile §2.2 | no |
| Archetype number (name order), posture number (authored order) | member 7 | header `content` (archetype set) | moves by design, loud; Wi5's claim only |
| Item type number | member 9, items table | self-pins; header `content` | yes in shape, loud (Wi6) |
| Debris pool and material ids, cell member order | members 4 and 1 | header `content` and `registry` | loud; Wi5's claim only |
| Needs-store place | body part's needs table (wire, 5b PR 4) | need files in `content`; `welcome` lists stores (per `part.py`) | self-describing; no |
| `WorkerRefusal` (64–70) | worker exit status | explicit IntEnum literals, host-only | no (not a digest, log or wire value) |
| `Stage`, `ReceiptKind`, `Role`, `Cadence`, `Tag` | various | `StrEnum`s: strings cross, not positions | no |

**Tally:** 0 BLOCKER, 1 SHOULD-FIX (Wi5), 1 NIT (Wi6) new; Wi1 fixed, Wi2 deferred (accepted), Wi3 fixed, Wi4 fixed.
