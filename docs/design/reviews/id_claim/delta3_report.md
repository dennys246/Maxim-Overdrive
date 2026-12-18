# id-claim delta 3: `2481fb8..e44c919` (O200 Q1 and Q2)

Lenses: Executor, Architecture, Wire integrity. Read-only in <worktree>; mutations ran in my own export
(<scratchpad>/idc-delta3/exp, from `git archive e44c919` with the sealed set and `runs/` left out).

Counts: 0 BLOCKER, 3 SHOULD-FIX, 6 NIT.

## SHOULD-FIX

### SF1: `docs/design/records_layout.md` §5 "A family": its definition now points back at a pointer

§5 still says "**A family** is what CLAUDE.md's "A record id names one record" and `lint_ids` define". At e44c919
CLAUDE.md's rule no longer defines anything. It sends the reader to §5 ("as `records_layout.md` §5, its one owner,
says"). So the two documents cite each other. The content survives: §5's own list (decision prefix across logs, lesson
numbers, `OD-` in the roadmap, `B`, `also_in`) is what CLAUDE.md said at 2481fb8. But the sentence names a source that
doesn't hold it. That breaks one owner per contract (B36): a reader who follows the citation finds only a pointer.
Failure: a session that edits the family definition can't tell which text is the contract. Fix (unverified, same
word count or fewer): "**A family** is one id series `lint_ids` checks: …".

### SF2: the O200 record says CLAUDE.md states the rule, but the tree puts it in records_layout §5

`docs/design/decisions/boundaries/O200-…md`, Q1 says: "This amends O177 Q9's … and CLAUDE.md's "A record id names
one record" says it." This commit puts the rule in records_layout §5 "Allocation". CLAUDE.md only points there. The
record (`who: owner`) and the tree now disagree about where the rule lives. Failure: a later "one owner" check or
reviewer reads O200, goes to CLAUDE.md for the minting rule, and finds a pointer. Or they "restore" the text to
CLAUDE.md as the ruling's letter. Either way the contract is stated twice again. The record is this branch's paraphrase
and isn't merged yet. Fix (unverified): change it to "records_layout §5 states it, and CLAUDE.md's rule points there".
Mark the edit as the author's (O25), or ask the coordinator whether the owner's acceptance covered the placement.

### SF3: fifteen briefs on main still restate the old minting procedure

"Take the next free id at writing time, checked against `main` and every open branch" appears in
`docs/plans/next_steps/` in these files: `6_0b_fuel_objects.md:90`, `6_1_solid.md:76`, `6_1b_torch_pilot.md:69`,
`7_protocol.md:90`, `8_tile.md:79`, `9_save_v0.md:60`, `agent_line.md:51`, `chemistry_v1.md:75`,
`content_store.md:62`, `imagination_budget.md:72`, `k1_shift.md:69`, `k2_poses.md:45`, `planning_sweep.md:61`,
`sem_5a_half.md:113`. `validity_floor_build.md:74` says "mint at writing time after a fetch and a check of every branch
(O177)". These are planning 3's briefs (3a14d22) and the floor brief (9f1f3be), all from other sessions. They predate
O200, and every one is weaker than §5: no `next-id`, no worktrees, no stub. CLAUDE.md says "When a change touches a
contract stated in two places, move it to one owner in the same branch." Failure: a session started from `k1_shift.md`
follows its brief and checks branches by hand. It misses an id staged in another worktree, which is the 2026-12-17
failure O200 exists to stop. Ownership: in the local and origin refs I checked, only `phase1/exact-catchup` and
`phase1/floor-brief-fix` touch any of these files (`6_1_solid.md` and `validity_floor_build.md`). The other 13 files
are touched by no open branch I could see, so pointer edits here wouldn't conflict. Leave the two contested files to
their session, or ask the coordinator. Fix (unverified): replace each sentence with "mint as `rules.md` "Records"
says". Most of these lines also say "ask the owner … until planning_3 question 9 is ruled", which is stale since O177.

## NIT

- **N1 `CLAUDE.md:435`:** the new Guard line is 121 characters. No lint enforces 120 on Markdown, and other CLAUDE.md
  lines are already longer, but you asked for ≤ 120. Rewrap `check_roadmap_ids` onto the next line.
- **N2 `CLAUDE.md` "A record id names one record":** the pointer names §5 only. The "regenerate the index, never a hand
  edit" half of the rule CLAUDE.md used to state is in §6 ("resolved by regenerating it, never by hand"). `rules.md`
  correctly cites "§5 and §6"; CLAUDE.md should match.
- **N3 dropped from the design: "a green check doesn't prove a listed citation moved"** (CLAUDE.md at 2481fb8). §5
  doesn't say it now. The rule isn't lost: `records_cli.py:87` prints it after every `renumber`, and
  `scripts/lint_ids.py:19` and `docs/plans/next_steps/4_records_build.md:52` carry it. Record it as a deliberate move
  to the tool's output, or add it to §5 "Resolution".
- **N4 `records_layout.md` §5, residual-risk sentence:** "A citation the branch made in a line it didn't edit" reads
  as a contradiction now that "(a stacked branch, say)" is gone: how does a branch make a citation in a line it didn't
  edit? Put the example back or rephrase. Word cost about 3; §5 has 3 words of headroom against main (3928 vs 3931).
- **N5 stale "read-only" and `--fetch` text in this branch's own files:** `docs/design/reviews/id_claim/README.md`
  "What the author flags" still says "The rule isn't changed" and "`--fetch` refreshes them; the command never fetches
  unasked". O200 overturns both. `tests/test_records_claims.py`'s module docstring still says "read without writing".
  `records_claims.py::reading` says "made to read only", yet `records_cli.claimed` now runs `fetch` through the `Git`
  it returns. `GIT_OPTIONAL_LOCKS=0` doesn't stop fetch writes. Mark the README line as superseded by O200 and reword
  the two docstrings. (`records_claims.py:4` quoting O177 as motivation is history, and fine.)
- **N6 `records_cli.py::claimed`, concurrent fetch:** two sessions running `next-id` at the same moment can collide on
  the shared `refs/remotes/origin/*` lock. One fetch fails with "cannot lock ref" and exits 1, and its message suggests
  `--no-fetch`, which is the stale read O200 Q2 rejects. It's rare and transient, and the safe answer is to rerun. Say
  "rerun, or …" in the message (unverified). Also, the fetch has no `--prune`, so a remote branch deleted unmerged keeps
  counting. That's conservative for `next-id` and predates this diff; mention only.
- (Rules.md tension, folded in here.) `rules.md` "Records" keeps "Write them last", while §5 says "Write the file at
  once, a stub if need be". They're compatible if "last" means "when you write it". But a session that cites a new id
  in code before its records commit should mint and stub then. One clause would remove the ambiguity, or drop "Write
  them last".

## What I checked that holds

- **Guard proofs, run in my export (`PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`), on the four new or changed
  tests plus `test_reading_writes_nothing…`:**
  - M1, `fetch=False` at dispatch: 4 red (default fetch, failed-fetch refusal, fetch-writes, header under `GIT_DIR`).
  - M2, the failed-fetch `return 1` replaced by `pass`: the refusal test is red.
  - M3, an extra `update-ref refs/heads/mut` after the fetch: `test_the_default_fetch_writes_only_origins_refs_and_objects`
    is red, so the allow-list bites.
  - M4, the header always saying "fetched now": the refusal test is red.

  The commit message's proofs (M1, M2) reproduce.
- **Whole module:** `tests/test_records_claims.py` passes at e44c919 (50 passed, 95 s and 107 s). At 2481fb8 it passed
  48 in 87 s. The default fetch against the local bare origin adds little.
- **No `origin` remote** (a probe repository): `next-id O` exits 1 and names the git error and `--no-fetch`.
  `--no-fetch` then refuses the unknown counter as before. That is honest, not silent.
- **Fetch under `GIT_DIR`:** `test_the_header_reads_the_repository_the_scan_reads` now needs the fetch to reach the
  scanned repository. M1 turns it red, and a fetch that ran in the stray repository would fail with no origin and empty
  the output. The fetch runs on `reading(git)`, with the repository variables dropped.
- **Callers:** nothing in `tests/` (outside this module), `scripts/`, `.github/` or `ci/` calls `claimed` or `next-id`.
  So no CI job fetches through it, and nothing still passes `--fetch`. Tree-wide, `--fetch` survives only in review
  reports (`round1_concurrency.md`, the README, see N5).
- **Every flag, name and section in the diff resolves:** `--no-fetch`, `git_failure`, `subprocess` (already imported),
  O200, O177, RL1, RL12, records_layout §5 and §6, and every `Guard:` name. `lint_standards` passes in the export
  (git-initialised): 0 findings, 25 enforced, 26 review-only.
- **Sentence-by-sentence placement of the cut text:**
  - "defined once", families and `also_in` are in §5 "A family" and "The duplicate check".
  - The index conflict as detector is in §5 "Detection".
  - "Never a hand edit" is in §6.
  - "The branch merged second renumbers its own record and citations; rewrites only its lines, lists the rest" is in §5
    "Resolution".
  - From `rules.md`: fetch and `ls-tree` minting is replaced by §5 "Allocation"; `index`, never by hand, is in §6;
    renumbering is in §5.

  Nothing else is unowned (N3 is the exception). Apart from SF3, nothing in the tree states the procedure twice.
- **Word budgets:** `records_layout.md` 3928 against 3931 on `origin/main` (b9028a9, an ancestor of e44c919).
  `rules.md` 1015 against 1078. `CLAUDE.md` 5713 against 5820. None grew. No other added line is over 120 characters.
