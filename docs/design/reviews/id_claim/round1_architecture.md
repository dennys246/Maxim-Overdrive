# Round 1, Architecture lens: phase1/id-claim 567cc1c (base a961fda)

## Verdict

No BLOCKER. Four SHOULD-FIX, four NIT. The split is sound: git queries in `records_git.Git`, the claim model in
`records_claims`, rendering in `records_claims.render`, the CLI in `records_cli.claimed`, and the roadmap row grammar
factored into `lint_ids.roadmap_items`. This is a mitigation, not the root fix. It makes the O177 check complete and
cheap, but nothing makes a session run it, and two sessions that run it at the same moment still get the same id.
§5's detect-and-renumber backstop stays the real guarantee. The commit message overstates this ("do the whole
check") and doesn't say it.

## Findings

**A-S1 (SHOULD-FIX): `records_claims` module docstring and commit message: say what the tool doesn't fix.**
The root cause is a shared counter with no reservation. `next-id` reads the state at one moment. Session A runs
`next-id O` and gets O199. Session B runs it a minute later, before A has written its file, and also gets O199.
The disk scan only sees a draft once it exists. So even with the tool used everywhere, collisions drop but don't
stop. Nothing enforces running it either: `docs/plans/next_steps/rules.md` §Records still says "`git ls-tree` over
every local and remote branch", and nothing points at `next-id`. The brief leaves the "run next-id before minting"
rule to the owner, which is right. But the commit and PR should say plainly: (a) the tool is advisory until that
ruling, (b) a narrow race remains by design, (c) §5's index conflict and `renumber` stay the backstop. A real fix for
the race (an atomic claim, such as a ref or claim file written by `next-id --take`) is a design question for the owner.
I'm not proposing it here. Unverified.

**A-S2 (SHOULD-FIX): `docs/design/records_layout.md` §5 "Allocation" contradicts O177. The branch implements the
rule it contradicts.** §5 says a step takes its brief's reserved ids, "Otherwise it takes the next free number in its
own tree". O177 (Q9) replaced reservations with mint-at-writing-time after a fetch and a check of every open branch,
and `rules.md` restates that. So the allocation contract now lives in three places that disagree, and the design
owner holds the stale version. `records_claims`' docstring adds a fourth paraphrase of O177. CLAUDE.md's "one owner
per contract" says to move a contract touched in two places to one owner in the same branch. This branch is the
first code that implements allocation, so it touches that contract. Failure: a session reads the design (the
documented owner), takes "next free in its own tree", and collides. That is exactly today's O194–O196 pattern. Fix
(unverified): make §5's Allocation sentence link O177 (and, once ruled, the tool) without growing the document.
The module docstring should cite O177 rather than paraphrase it. If the owner wants the design untouched until the
ruling, record it as deferred with that ruling as the trigger.

**A-S3 (SHOULD-FIX): `records_claims::row_claims` holds a roadmap row by the first 8 words of its "Item" cell, so
an edited item reads as a collision.** The roadmap's Phase 3 tables are `| Id | Item | Was |`. The second cell is
the whole item text, not a title, and branches edit it routinely (OD-I1 and OD-I3 had "**Moot at v1.3.5**" and
"**Fixed in v1.3.5**" inserted). The test `test_a_roadmap_row_is_held_by_its_id_and_title_not_its_status` only covers
an edit after word 8. I ran this in my export: main `| OD-C17 | Mental map ask | open |` and branch
`| OD-C17 | Mental map ask, filed as #1971 | open |`. It renders `COLLISION OD-C17: held by 2 records`. Any branch
that rewords the start of an existing item produces a false COLLISION, and the same happens for a worktree's
uncommitted edit against its HEAD. This undermines the one output a later gate would key on (A-S4). The column
positions (`row.split("|")[2]`) are also roadmap row grammar parsed outside `lint_ids`, which the commit says now has
the grammar's one owner. Fix direction (unverified): judge an OD id "new" only if main lacks the id, not by its text.
A roadmap item has no slug, so text identity isn't a sound key. A real collision for OD ids then means two branches
adding the same id that main lacks with different text, which still needs a key. If it stays text-based,
`roadmap_items` should return the cell, so the column rule stays in `lint_ids`.

**A-S4 (SHOULD-FIX): `records_cli::claimed`: the interface isn't one a later check can build on.** (1) It exits 0
when it prints `COLLISION`, so a wrapper or hook can't tell a clean state from a collided one without scraping text.
(2) `next-id O` prints the whole report: the header line, notes, and every holder beyond main. A session can't
write `id=$(records.py next-id O)`, which is the natural place to put the owner's proposed rule (a brief line, a
hook). (3) `next-id` and `claimed` differ only in `nargs`, so the "next-id" name promises an output it doesn't give.
The library layer (`all_claims`, `Holdings.collisions`, `Holdings.next_id`) is fine to build on. Suggested
(unverified): `next-id` prints only the id on stdout and the report on stderr; `claimed` exits nonzero (a distinct
code from refusal's 1) when a collision exists. Exit codes are a contract once a hook depends on them, so settle them
before the ruling cites the command.

**A-N1 (NIT): `records_claims::record_claim` restates the file-name rule's inverse.** `records.file_name` owns
`<id>-<slug>.md` / `<slug>.md`. `record_claim` re-derives it with `_LESSON` and the "longest `NUMBERED_ID` head"
scan. The scan is correct only because `_SLUG` is lowercase-only (`records_fields._SLUG`), a coupling stated
nowhere. An inverse (`id_of_file_name`) next to `file_name` in `records.py` would keep one owner, and a round-trip
test over `file_name` would hold it. Ids-from-names is otherwise sound: `read_record` refuses a name that disagrees
with `id`/`slug`, and the gate runs it on every branch before merge. Only a not-yet-gated draft can be misnamed, and
then its name is what would collide (add/add) anyway.

**A-N2 (NIT): `records_claims::Claim` has no family, so series from different families merge.** The series key is
the prefix alone. A decision prefix `B` (decision prefixes are open: O, D, T, TP, UP, RL, OA, S, PH2-S today) would
share a counter with backlog `B`, and a decision `OD-C5` with roadmap `OD-C`. `lint_ids` keeps these as separate
families (§5). Checked: no overlap today (I ran `record_claim` over `docs/`: B is backlog-only). This is latent. A
`family` field, or refusing a series that spans two families, would keep it from drifting.

**A-N3 (NIT): `records_git::Git` is now at 11 of 12 public methods** and mixes repository-shape queries (`refs`,
`worktrees`) with the base/merge helpers `renumber` uses. The next addition hits the tripwire. A split along
"what refs and worktrees exist" vs "file contents at a rev" would land better now than under pressure. Not a
defect yet.

**A-N4 (NIT): `records_claims::all_claims` labels worktrees relative to `worktrees[0]`,** assuming git's first
porcelain entry is the main worktree. That holds for git's current output, but it's undocumented. A bare main repo
gives a `bare` first entry whose path is the git dir. `test_a_detached_worktree_and_one_gone_from_disk_are_reported`
doesn't cover a bare main. This is cosmetic: only the labels are affected.

## What I checked

- Read the full diff, the commit message, O177, `records_layout.md` §4–§6, `rules.md` §Records, `records.py`
  (`family_of`, `file_name`, `read_record`), `records_fields` (`NUMBERED_ID`, `_SLUG`), `lint_ids` (the roadmap
  grammar and family rules), and the roadmap's table headers.
- In my export, with the worktree's venv: ran `row_claims` + `render` for the reworded-item case (A-S3, reproduced
  the false COLLISION); ran `record_claim` over every `docs/**/*.md` to list the series and check for family overlap
  (none today; A-N2); checked a hypothetical decision `B5` against backlog `B5` (same series).
- Counted `Git`'s public methods (11). `records_claims.py` is 194 lines, and no function is near 40 code lines.
- Didn't run the git-backed tests: the export has no `.git`, and the brief forbids running pytest in the worktree.
  The Executor lens owns those.
