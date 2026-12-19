# Generated indexes and the merge ladder (a note, on paper)

**Status:** proposal for the owner (2026-12-19). Nothing here is ruled. Option B changes `records_layout.md` §5 and
§6, so it would go through a design review (Bio-faithful integration among its lenses) before any code.

## 1. The problem, measured on 2026-12-19

Every branch that adds a decision, lesson, Known gap or backlog row changes the committed generated files
(`records_layout.md` §6): `docs/generated/decisions_index.md`, `docs/lessons_maxim_in_games.md`,
`docs/known_gaps.md`, `docs/standards_backlog.md` and `docs/design/decisions/<design>.md`. By design (RL9, RL21) two
such branches conflict there, and the second merges `main` and runs `scripts/records.py index`.

On 2026-12-19, after #180 merged, the five other open PRs (#182–#185 and the inference fold) conflicted pairwise, and
only in those files. Their content shared nothing. Each re-merge costs a signed commit (a passphrase prompt on the
owner's screen), a gate run on the mini (2–10 min) and a CI run (8–12 min). That day: four re-merges signed before
#180 merged (396ec1c9, 7a810f76, c4ca1e5e, e5273e32), and four more queued, one per remaining PR, merged one at a
time. RL21 says "revisit if merges within a family queue noticeably"; that trigger has fired.

## 2. A finding: GitHub's setting contradicted RL8 (fixed 2026-12-19)

RL8 (owner, 2026-11-24) says GitHub's "require branches to be up to date before merging" stays off. The
`main-protection` ruleset had `strict_required_status_checks_policy: true`, which is that setting, on (ruleset updated
2026-12-12, around the Windows CI change, #132). So every PR had to be current with `main` before it merged, even one
that conflicted with nothing. The same ruleset allowed squash merges, which O238 says a stacked parent must not use.

The owner fixed both on 2026-12-19: the ruleset now reads `strict_required_status_checks_policy: false` and
`allowed_merge_methods: [merge]`, read back through the API. This is option A below, done.

## 3. Options

**A. Match the settings to the rulings.** Turn the strict policy off (RL8) and allow only merge commits (O238).
- Gains: PRs that add no records stop needing an update merge. Costs nothing.
- Leaves: PRs that add records still conflict in the generated files, which was most of the 2026-12-19 cost.

**B. Stop committing generated files; check ids in a merge queue.** `records.py index` still writes them, but into an
ignored path, and CI checks them.
- **Detection moves.** Today a conflict in an id-ordered index stops a duplicate id before the second merge (RL9). Under
  B, `lint_ids` (the duplicate check) runs on the combined tree in GitHub's merge queue, whose `merge_group` run tests
  each PR on top of the ones ahead of it, and refuses to land a duplicate. Ids are still allocated by
  `records.py next-id` (O200), so collisions stay rare.
- **Gains:** record-adding PRs no longer conflict with each other; no re-merge, no signature, no extra gate for an
  index. Merges stop being sequenced by hand.
- **Costs:**
  - Readers on GitHub lose the rendered lessons file, Known gaps list and decisions index on `main`. They'd be published
    another way: a CI artifact, or a Pages site. Locally, `records.py index` builds them on demand.
  - The merge queue's commit is made by GitHub, signed by GitHub, with no local `prepush: PASS` on that exact commit.
    RL8 rejected GitHub-made update merges for this reason. Under B the PR head still carries its PASS, and the queue's
    CI is the check on the combination. That is a change to the rule that the gate names the exact commit handed over,
    and needs the owner's ruling.
  - Every queued merge runs CI on the combined state (8–12 min; the queue can batch PRs).
  - `test.yml` and `golden.yml` add the `merge_group` trigger; the byte comparisons of generated files
    (`lint_records`'s generated check) compare against a fresh regeneration, not a committed file; CLAUDE.md's "that
    conflict is the detector" text and `records_layout.md` §5 and §6 change.
- **Risk:** a session that reads a stale local copy of a generated file. Mitigated by its seal (RL19) and by `index`
  being the only writer.

**C. A merge queue alone, files still committed.** A conflicting PR can't enter the queue, so this doesn't reduce the
re-merges. Rejected.

**D. A bot regenerates the files on `main` after each merge.** A commit to `main` made by neither the owner nor a PR,
outside the gate. Rejected.

## 4. Recommendation

1. **A, done** (owner, 2026-12-19). RL8 and O238 are unchanged; the settings now match them, so no decision is needed.
2. **B as its own step,** through a design review of `records_layout.md` §5–§6, with this note as its input. Measure
   before and after: re-merge commits per merged PR, and signing prompts per merged PR, over two weeks each.

Until B lands, the merge ladder stays: merge one PR, re-merge only the next one in line, repeat.
