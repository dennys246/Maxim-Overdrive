# R3 round 1: Architecture

Reviewer: Architecture lens. Scope: tree `af9df85f` against `825e75c` (R3's two commits, as tree snapshots). Recorded
verbatim.

I read the diffs of `scripts/records*.py`, `lint_ids.py`, `lint_guards.py`, `lint_records.py`, `lint_standards.py`,
`check_plan.py`, `records_hand.yaml`, the design and rulings diffs, CLAUDE.md, the foundations plan, the roadmap, the
`_header.md` files and the tests. I compared each commit's records using `git archive` of `1f22cf52` into my scratch
directory. I ran:
- the targeted tests (`test_records*.py`, `test_lint_ids.py`, `test_check_plan.py`, `test_lint_standards.py`): 431
  passed;
- `lint_records.py --base 825e75c`: PASS;
- `check_plan.py`: PASS;
- `lint_sizes.check_sizes` over the tracked files: no findings.

I wrote nothing in the worktree. One exception: I ran `git write-tree` once to confirm that the index equals
`af9df85f`. It stores an object in the object database and changes no ref, and that object already existed.

### A1 BLOCKER: scripts/records_decisions.py::cell_document — RL16's `path` is wrong in 11 decision records, and decisions are immutable after merge

`cell_document` takes a cell's document only when the cell *opens* with a code span. Otherwise it uses the log's own
design. In the committed records:
- O6 and O7, boundaries cells `cites \`npcs_and_sem.md\` §6, §7.1` and `cites \`npcs_and_sem.md\` §4.4, §6`, get
  `path: docs/design/boundaries.md`.
- O64, boundaries cell `client_rendering §4.1`, gets `docs/design/boundaries.md`.
- O47, O49, O50, O51, O53, O54, O55 and O58, cells `IG §n`, get `docs/design/inference_placement.md`. That design
  itself defines IG as `inference_gateway.md` (line 19).

RL16 says the path is "the document it was written against", so in each of these the path names the wrong document.
The failure: §4 makes a decision file never change, and `lint_records.changes` refuses any edit, so once this merges
these 11 wrong paths are permanent. Any future reader of `path` cites the wrong design.

I found these with a scratch script that compares each cell's `.md` spans and leading words with its `path`. A fix
could be per-cell hand entries in `records_hand.yaml`, listed in the commit, or a wider rule (unverified).

### A2 SHOULD-FIX: scripts/lint_records.py::relations — `owner_section` entries are not checked: neither `path` exists nor `log` is one of the record's logs

`restates` and `amended_by_external` are checked for existence, but `owner_section` is not. Nothing reads `path` at
all. `records_index.owner_cell` matches only `e["log"] == log`, so an entry whose log is not in
`{record.log} ∪ also_in` is silently never rendered.

I verified this. I changed O47's entry in memory to `log: nosuchlog, path: docs/no/such.md`, regenerated, and ran
`check_records(base=None)`. The result was `[]`, and O47's row rendered `—`. The failure: a new decision written with
a typo in its owner-section log loses its cell from every table, passes the gate, and can never be corrected (A1's
immutability). This is also why A1 went unnoticed.

### A3 BLOCKER: the presentation commit, decisions — three of the nine dropped "second wordings" carry content no field or primary body holds

§8 allows dropping a cross-listed decision's second wording only as "a restatement". I compared each dropped
`legacy.rows[].ruling` in `1f22cf52` with the record's body:
- **O7** (npcs_and_sem): "*Its condition is met: see O7a.*" O7's body doesn't say this, no relation holds it (O7's
  status is `live`), and O7a has no `amends`/`confirms` pointing at O7. The pointer is lost.
- **O3** (npcs_and_sem): "(as refined by O6 and O6a)". The primary says only "Refined by O6".
- **T2** (tile_and_client): "through the one door, logged". The primary is the shorter client_rendering row.
- Also worth the owner's look: **D20** (client_rendering) "every tier receives the same 0.1 m channels", and **O7a**
  "folding the response and its review".
- O6's extra sentence ("supersedes O2's…") is held by `supersedes: [O2]`, so it's fine. O4, O5 and O31 are true
  restatements.

The failure: decision files are immutable, so after merge this text exists only in git history. Listing a drop by
name doesn't make it a restatement. This needs either a fold that keeps the content, or the owner accepting each
named loss.

### A4 SHOULD-FIX: the presentation commit, lessons — lesson 11's "reworded 2026-11-20" is dropped, and nothing holds it

`legacy.heading_tail` was the only holder. The generated heading is now `(2026-11-15)`. I grepped: the lesson body
doesn't contain "2026-11-20" or "reword". This is a dated history fact, which is exactly what RL10's `amended` trail
exists for, not duplicated prose. It is recoverable later, because a lesson may gain an `amended` entry, but the
commit's "presentation only" claim is false for this one removal.

### A5 SHOULD-FIX: lint_records.py (prose check retired) against design §4 and §7 — two facts keep two owners with no check, and the design isn't told

§4 says that from the presentation commit "the field is the one owner: the prose is removed". §7 still lists, as live
checks, "a field that disagrees with the prose it duplicates" and "a `legacy` field written after it". The code
retired `prose_agrees` entirely, but two duplications remain:
- **Backlog.** B11, B21, B29 and B37 keep bold status prose in `lands_with` (`'**done** (first green run…)'`,
  `'**done in part** (…)'`), while `status` also holds it. A later branch that sets `status: open` and leaves
  `lands_with` alone renders a table row that says both "**done**" and "open", and nothing catches it.
- **Gaps.** At `1f22cf52`, `_gap_prose` already stopped holding `closes_at` to the body. Its docstring says "nothing
  in the body duplicates it", which contradicts §4. Bodies still state their closing step:
  `fires-don-t-consume-fuel…` says "lands before the tile's crate scenario is gated", and `a-destroyed-region…` says
  "Ownership per cell … removes it". Both are now free to drift from `closes_at`.

The departures may be named in the commit message, but the design text (§4, §7) now describes checks the code doesn't
have, and no tracked item (backlog row, gap or roadmap row) removes the leftover duplication. A plain later commit
could clean up `lands_with`, since §4 lets it change.

### A6 SHOULD-FIX: scripts/records_hand.py and records_branch.py::migrate_branch — RL17's "deleted with `migrate-branch` once no branch older than the migration remains" has no tracked moment

No `TEMPORARY(...)` marker, roadmap item or backlog row carries this deletion. The roadmap row only says "R4 is each
late branch's own session". The code kept alive only for `migrate-branch` (the hand file and its reader,
`records.py::stated_status`, `records_index.BACKLOG_HEAD` "today's, for the converter", and the old-log parser) will
outlive its purpose by default. CLAUDE.md's rule is that every scheduled removal shows in the roadmap.

### A7 NIT: scripts/records_decisions.py::split_log, through `records_index.DECISION_HEAD`, and scripts/records_migrate.py::backlog, through `BACKLOG_HEAD` — the converter of the old files borrows the generator's constants

`DECISION_HEAD` is now both the frozen old-log header and the live §6 table header. If a later change to §6's decision
table touches it (a new column, say), `migrate-branch` stops parsing the old logs at the last pre-migration base. That
parse is a historical constant, and it belongs with the converter. The same goes for `stated_status` living in
`records.py`, the format's one reader, when only the converter calls it.

### A8 NIT: docs/design/records_layout.md §3 — RL15's tie-break is lost in the design's wording

RL15 says "the first of its logs by name whose row doesn't restate another". §3 now says "the log that made the
ruling, whose row restates no other (RL15)". For O3–O7 and T2, neither row restates, so §3 doesn't settle it. The
code (`primary`) uses alphabetical order. The owner section should state the rule the code applies.

### A9 NIT: dead `legacy` remnants

- `records_fields.Line.allow_empty` has no caller left.
- `tests/test_records.py::test_every_field_refuses_each_value_its_converter_lists` keeps
  `if f.name == "legacy": continue` and a `- 6` slack sized for legacy.
- `records_decisions.who_and_date`'s docstring says "its cell stays in legacy".
- `lint_records.HAND_EDIT` still says `--hand <the migration's hand file>`, though `--hand` now defaults to
  `scripts/records_hand.yaml`.

### A10 NIT: scripts/records_hand.py::read_hand — loose ends in reading the hand file

- The docstring says a duplicate key is "refused by name", but the message names only the section, not the key.
- A `done_in` key with no `statuses` entry is silently ignored, and so is a hand title for a row that has a lead.
- The `isinstance(p, Mapping)` filter would silently drop a malformed entry, though the schema makes that
  unreachable.

A stale hand entry should be refused or listed.

### A11 NIT: no version bump for removing `legacy` (records.py formats stay at 1)

The base's marker comment promised "(a version bump)". I accept no bump, because main never holds `1f22cf52` as a tip
and no committed fixture has `legacy`. A `legacy` key is still refused loudly as an unknown key, which
`test_unknown_is_the_migrations_alone_and_legacy_is_gone` holds. But the commit should name the decision, since
commit 1 and commit 2 are two shapes of "v1" in history.

### A12 NIT: formatting and the review record

- In the design, two edited lines run past the 120-column wrap: §4's "repeats its id … A decision's status (live,"
  and §6's "sealed with its body's SHA-256 (RL19)…".
- The hand file's header line 6 and the foundations plan's §4 sentence are also unwrapped.
- The brief says "the review record cites this paragraph" (its CLAUDE.md amendment), but `r3/README.md` doesn't cite
  it.

### Checked and sound

- RL15–RL19 each land in the owner section the rulings name (§3, §4, §4, §8, §6). §10 is reduced to "all ruled".
  RL14's status derives as "live; amended by RL18" through RL18's `amends`. The design is 4,073 words against 4,080
  before, so it didn't grow.
- The CLAUDE.md edits match §8's RL5 wording plus the brief's amendment text for "A record id names one record". The
  guard names exist.
- `check_plan`'s decision half is retired as §7 says. The `OD-` half still passes. The foundations plan's §4 is the
  one sentence §6 asks for, and `docs/generated/decisions_index.md` exists and is sealed.
- `lint_ids` and `lint_guards` read only records now. The table and heading fallbacks are gone and all
  `TEMPORARY(phase1/records-build)` markers are removed (`git grep`), as the roadmap row claims. `check_lessons` fails
  closed with no lesson records.
- The status proof without `legacy`: `_checked` compares `status(record, row.log, rel)` for every row of every group
  with the original cell, the same value `decision_row(...)[4]` gave before. `also_in` now excludes the primary log,
  consistent with RL15.
- Module split: `records_fields` (converters), `records_hand` (the hand format and reader) and `records.py` (formats
  and reader) form no import cycle. Size tripwires are clean.
- The RL6 gaps and the reason rewrite in commit 2 are sanctioned by §9 R3. The `checklists.md` text moved into the gap
  bodies is preserved (the Tibetan and Hebrew cost included). The red-gate test holds each gate's reason to its slug.
  `_change_problems` still lets gaps be deleted, matching the new header.
