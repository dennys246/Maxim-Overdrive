# id-claim round 1: Executor lens (567cc1c against a961fda)

## Verdict

No BLOCKER. The command does what the commit claims on the shipped path. On the real repository it gives the right
next id for every series, and every guard proof in the commit message reproduces. There is one SHOULD-FIX: the
roadmap "same item" rule raises false COLLISION alarms, and the docstring's claim about status edits is false for
real rows. There are three NITs (one false alarm, one reused deleted id, two mechanisms no test pins).

## Findings

**SHOULD-FIX 1: `scripts/records_claims.py::row_claims`.** A row edited on a branch or in a worktree is reported as
a COLLISION with main.
- How it works: an item's identity is its id plus the first eight words of its description cell. The docstring says
  "a row whose status is edited later still reads as the same item", but in this roadmap the status is written into
  that same cell (for example "**Done** ...", "**Moot at v1.3.5**").
- Main has four rows whose description has eight words or fewer: OD-A13, OD-C4, OD-C5 and OD-C10. OD-C10 reads
  "`world_set_axis` for sub-sensors (unverified)". A branch that appends "**Done**" to any of those four, or changes
  "(unverified)", changes the record's identity.
- Any edit within the first eight words of any row does the same.
- Probe (in my export): a branch `edit` commits the roadmap with OD-C1 retitled "Reworded first item". `next-id OD-C`
  then prints `COLLISION OD-C1: held by 2 records: Reworded first item (edit) / The first item (origin/main)`.
- Effect: the next id is still right, but COLLISION is the tool's alarm. False ones on ordinary row edits teach
  sessions to ignore the line that catches real collisions.
- No test pins the status claim. The only row test checks the truncation to eight words.

**NIT 2: `scripts/records_claims.py::worktree_claims` and `Holdings.collisions`.** Renaming a record's slug before
committing it shows as a COLLISION of the record with itself.
- Probe: in worktree `local`, `git mv O3-local.md O3-retitled.md`. The output is `COLLISION O3: held by 2 records:
  O3-local (local) / O3-retitled (worktree .worktrees/local (local, uncommitted))`.
- The same happens between a local branch that retitled a record and its stale `origin/<branch>`.
- The real run already shows the pattern: 19 COLLISION lines come from the detached `.worktrees/rulings-draft`
  migration drafts (D1-D15, O91, PH2-S2, S4, lesson 49). Those are accurate but noisy. Lower severity than finding 1
  because the cause is visible in the output.

**NIT 3: `scripts/records_claims.py::ref_claims`.** The tool would hand out an id again after main deleted the record
that held it.
- The rule "a branch main contains can claim nothing new" assumes main never deletes or renumbers a merged record.
  When it does, the merged branch that still holds the id is skipped, and the id comes back as free if it was the
  highest.
- Probe: branch `big` adds O50 and is merged into main, then main runs `git rm` on O50 and both are pushed.
  `next-id O` says O5, not O51.
- Whether ids may ever be reused is a rule for the owner. I don't know of any precedent for retiring an id on main.
  Raised so the assumption is a decision, not an accident.

**NIT 4: two mechanisms no test pins.**
- `scripts/records_claims.py::reading`: removing `GIT_OPTIONAL_LOCKS=0` leaves all 26 tests green. The commit
  message admits this ("no command it runs takes optional locks today").
- `scripts/records_claims.py::worktree_claims`: the roadmap read from the index can be removed (replace `index_text`
  with `""`) and all 26 tests stay green. That path matters only for a row that is staged but then removed from disk,
  which is rare. The equivalent path for records is pinned (`test_a_record_staged_then_deleted_from_disk_is_still_held`).

## What I ran

- **Tests in the export:** `tests/test_records_claims.py`, 26 passed. Branch coverage of `records_claims.py` is 100%
  from that file alone.
- **The command on the real repository** (read-only, from the worktree, no `--fetch`, `PYTHONDONTWRITEBYTECODE=1`):
  - `records.py claimed` took 1.55 s and returned rc 0.
  - Next free ids: B73, D39, O199, OA6, OD-A26, OD-B18, OD-C21, OD-H7, OD-I15, PH2-S3, RL22, S5, T19, TP12, UP9,
    lesson number 77.
  - O198 is held only by the local `phase6/specgen1c-node-gate`.
  - O136 is held beyond main by `phase1/slice2`. Checked: main has O135 and O137 but no O136, so that is correct.
- **Independent cross-check:** my own script ran `ls-tree` and the roadmap row regex over all 68 local and remote
  refs, merged ones included. Every series' maximum matches the tool's, including the holders: O198 on
  specgen1c-node-gate, B72 on hypothesis-seed, lesson number 76 on slice2, OD-C20 on exact-catchup, OD-I14 on bodies-design.
- **Worktree check:** `GIT_OPTIONAL_LOCKS=0 git -C <wt> status --porcelain -uall` over the record dirs and the roadmap
  in all 20 worktrees. Only `rulings-draft` has uncommitted records, and the tool reports it. Local `main` is an
  ancestor of `origin/main`, so it is rightly left out.
- **Guard proofs:** each mechanism broken in my export, then restored from backup. Failures out of 26 tests:

  | Mechanism broken | Failed |
  |---|---|
  | No worktree scan | 8 |
  | No local branches | 2 |
  | Merged branches read | 1 |
  | `GIT_DIR` kept | 1 |
  | No index read | 2 (the commit says 1) |
  | No disk read | 6 |
  | `HEAD` not subtracted | 2 |
  | Main's holders listed | 1 |
  | Shortest id head | 1 |
  | Roadmap rows not subtracted from `HEAD` | 1 |
  | Roadmap not read from disk | 3 |
  | `texts_at` "missing" handling removed | 2 |
  | `GIT_OPTIONAL_LOCKS` dropped | 0 |
  | Roadmap not read from the index | 0 |

- **Edge probes** (a temporary test file in the export, since deleted):
  - Unborn worktree (`worktree add --orphan`): its uncommitted O40 is held and the next id is O41. Pass.
  - Branch retitles a roadmap row: false COLLISION (finding 1).
  - Uncommitted slug rename in a worktree: false COLLISION (finding 2).
  - Main deletes a merged record: the id is reused (finding 3).
- **By reading the code and the existing tests:**
  - Ids with a suffix letter (O7a), the PH2-S prefix, slug-id decisions, gaps and headers are covered by the
    parametrized test.
  - Detached worktrees, worktrees deleted from disk, and worktrees outside the main checkout are tested.
  - A remote and a local branch with the same name are merged into one holder line.
  - `origin/HEAD` is excluded because it is a symbolic ref.
- **Nothing written:** I wrote nothing outside the export and the scratchpad, and ran no state-changing git in the
  real repository.
