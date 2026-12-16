# Planning 3, delta round: Executor

Round 1 read tree `65502c6811b37c3f0844f3c8daa49abcef87c280`; this round reads fold 1's tree
`b62f33bf4f92f9fe9d45a7c8ede8e9168d477ba9` (the worktree's index, `git write-tree`, matches it), 2026-12-12. Under the
stop rule this is the last round: a new BLOCKER would go to the owner. There is none.

**What I ran** (on the staged tree at `origin/main` `91120b1`, read-only; this worktree has no `.venv`, so no
`pytest`, `lint_standards` or `-k` selection was run):
- 6.1b: `grep -rlnE 'HeatSource|source_exposure|\bDeposit\b' src/` lists eight files (`world`, `tick_digest`,
  `deposit`, `fields`, `checkpoint`, `heat`, `exposure`, `applier`), and the brief's file list covers all of them. The
  four `def test_…` names in the gate loop exist today (two in `test_cross_tier.py`, two in `test_act_validation.py`),
  so the loop is red before the work. `lint_markers.TEMP_TARGET` checked against `phase2/6.2` (ED-S3).
- Sweep: both `place` greps over the new file set, and the `grep -vFf` line run with no allow file and with an allow
  file that ends in a blank line (ED-S1).
- K2's and the sweep's word loops on today's tree: no output, and a new path takes the 6,000 limit.
- The budget step's `DEFAULT_BUDGET` filter: five lines today (`simulation.py:27`, `:194`, `imagination.py:167`,
  `:274`, `applier.py:104`), with the definition at `imagination.py:62` filtered out.
- The store's `SCHEME` comparison: red today, as it should be (`SCHEME = "sha256/raw-1"` on both sides).
- 6.0b's bounds-gate line: red today (`xfail` at line 198, `def` at 206).
- `git cat-file -e origin/main:tests/<m>.py` for the eight new modules the fold names: none exists.
- `grep -c intent_result docs/generated/protocol.md`: 0.
- O125 is under `docs/design/decisions/boundaries/`.
- Word counts: briefs 551–1,458, README 2,947 (under 3,000), `fold1.md` 2,023.

## Status of my round-1 findings

| Id | Status | Evidence (tree `b62f33b`) |
|---|---|---|
| E-B1 | fixed | `6_1b_torch_pilot.md` item 3 retires `HeatSource`, `sources`, `source_exposure` and `Deposit`. Files: every non-† §10 row, the placement list (with "the removal in `simulation.py`"), `deposit`, `exposure`, `heat`, `world`, `checkpoint`, `physics`, `content/items/torch.yaml`, `sim_core.md` §1, §3, §6, §9 and `boundaries.md` §5. Every `src/` file that holds the four names is in the list (grep above). The replay-golden and marker gaps that remain are new findings (ED-S2, ED-S3), not this one. |
| E-S1 | fixed | The `6b\|history` filter is gone. Kept lines go in an allow file, which the reviewers read. The new filter can pass when nothing was fixed: ED-S1. |
| E-S2 | fixed | Both greps read `docs/roadmap.md`, `long_term_features.md` and `checklists.md`, and `long_term_features.md` is in the files. Grep A now hits `roadmap.md:485`. Grep B hits `long_term_features.md:106` and `checklists.md:931`, `:1112`. |
| E-S3 | fixed | K2: `git cat-file -e` first, and a new file is held to 6,000 words. Sweep: a new design file fails, since the step adds none. Both run clean today. |
| E-S4 | fixed | The loop covers §9.4's four gate names across `tests/` and is red today. |
| E-S5 | fixed | `9_save_v0.md` item 1 now reads "every member `sim_core.md` §9 lists at your base", noting 6.1b's retirements and the pilots member. |
| E-S6 | fixed | `sem_stimuli.md` §4.5 and §6.2, `gate_rows.py` and `lint_gates.py` were added. `npcs_and_sem.md` is no longer needed, because item 9 and the exit grep now name `boundaries.md` §4.4 as BD3's one owner, and §4.4 is in the files. |
| E-S7 | fixed | Item 3: `validate` takes the budget from its caller, with no default. The exit filter covers all of `src/` (ran it; see above). The `specgen1c` files are named and left to stage 1c. The exit grep reads only `spikes/specgen/`, which matches item 4. |
| E-S8 | fixed | All 14 Ids sections say to ask the owner per `rules.md` until question 9 is ruled (grep: no "next free" line lacks the condition). Question 9 is correct and complete: it names the conflict, the unused reservations to release and the job count. Correction 5 says `rules.md`'s "five jobs" stands until that ruling, and every brief names six. |
| E-S9 | fixed | The roadmap's 5b row and README questions 2 and 4 cite the bodies-design draft as uncommitted, at tree `e875376…` and on no ref. The count was dropped. |
| E-S10 | fixed | The 6.1 files add `loaders.py`, `fuel_catalogue.py`, `chemistry.py`, `refusals.py`, `docs/generated/refusals.md`, `gate_rows.py`, `lint_gates.py` and `data/materials/`. |
| E-S11 | fixed | Step 7 item 2 puts the caps behind a `loaders.py` gate, with a versioned `Format`, a row, a refusal test and goldens. The files add `loaders.py`, `lint_inputs.py` and `tests/fixtures/formats/`. |
| E-N1 | fixed | The exit test greps `docs/generated/protocol.md`, which has 0 hits today. |
| E-N2 | fixed | The exit test compares `SCHEME` with `origin/main`'s. It is red today. |
| E-N3 | fixed | The steps named run new modules that are absent on `origin/main`, and the exit test fails if one is already there. |
| E-N4 | fixed | The exit test now asserts the test exists before the flip check. |
| E-N5 | fixed | 6.0b's trigger names the budget step in the brief and in the roadmap row. |
| E-N6 | fixed | `docs/design/decisions/boundaries/`, where O125 is (checked). |
| E-N7 | fixed | K1's files add `adapters/sem/`. If the pose goes on the wire, they also add `protocol/`, `client/addons/engine/net/`, `client/tests/fixtures/wire/` and `wire_fixtures.py`. |
| E-N8 | fixed | README "Merged since" names #131 (`bc66df0`), which changes no Phase 1 step. |

## New findings in fold 1's diff

### SHOULD-FIX

**ED-S1. `planning_sweep.md::Exit test`, the allow-file line.** The line
`` ! grep -nE '`place`' $docs | grep -vFf docs/design/reviews/planning_sweep/place_allowed.txt || exit 1 `` can pass
with every stale line still in place.
- **The file is missing.** `grep -f` exits 2, and the `!` turns that into success.
- **The file has an empty line,** for example a trailing blank line. With `-F`, an empty pattern matches every line,
  so `-v` prints nothing, grep exits 1, and the line passes.

**Ran:** both cases on today's tree, which has 33 `place` hits. Each printed `status=0` (passed).

**Failure:** the session forgets to create the file, or its editor adds a blank last line. The exit test goes green
with all 33 hits untouched.

**Fix:** before the filter, add `test -s "$a"; ! grep -qx '' "$a" || exit 1`, where `$a` is the allow file. Also say
that each entry must hold the line's own text, never the bare word `place`. Verified: I ran the two guards on the two
cases above and both turn red. I did not run the whole line against a corrected allow file.

**ED-S2. `6_1b_torch_pilot.md::Scope` item 3 and the files (also `sem_5a_half.md`, Files and trailer).** The fold
makes 6.1b's break certain: a digest-scheme break, `actions.yaml`'s next version and `content/items/torch.yaml`'s next
version. The header's document digests therefore move, and `tests/fixtures/replay/v0/` must be re-recorded. O152 (4)
and O153 (2) require that recording on CI's ubuntu-26.04 image. 6.0b, step 7, K1, the budget step, the store and
chemistry v1 all say so. 6.1b says nothing, and the SEM half says only "re-recorded with its break named".

**Failure:** the session re-records on macOS, and the exit test's `test_replay.py` passes locally. CI's Linux job then
refuses the golden, because its environment entries don't match the image. That costs a red PR and a second round to
diagnose. A session that doesn't know O152 may also "fix" the mismatch some other way.

**Fix:** in 6.1b item 3, add "the replay golden is re-recorded on CI's Linux image (O152 (4), O153 (2)) and the
break named". Name `tests/fixtures/replay/` in its files (today it is covered only by `tests/fixtures/`). Make the
same edit to the SEM half's trailer. Unverified.

**ED-S3. `6_1b_torch_pilot.md::Scope` item 5.** The fold tells the session to place "the `TEMPORARY(phase2/6.2)`
markers §10 places in `core/solid.py`". `scripts/lint_markers.py::TEMP_TARGET` is
`^phase(\d+)(?:/[a-z0-9][a-z0-9_-]*)?$`, and `.` is not in the step's character class. So `phase2/6.2` is rejected
("must cite a roadmap phase"), and the exit test's `lint_standards.py` line goes red. `lint_markers.py` is not in
6.1b's files, and the spelling comes from an owner ruling (TP2) and `torch_pilot.md` §10.

**Ran:** the regex in Python. `phase2/6.2` gives False; `phase2/6-2`, `phase2` and `phase1/agents` give True.

**Failure:** 6.1b's last step can't pass its own exit test as written. The session must either invent a spelling the
brief doesn't give, or edit a lint outside its list.

**Fix:** have the brief give a spelling the lint accepts, for example `TEMPORARY(phase2/water-sink)` or
`TEMPORARY(phase2)` with "6.2" in the reason. Record the spelling change against TP2 and `torch_pilot.md` §10 as an
open item. The owner's call is whether that needs a ruling. The regex check is verified; the spelling is not.

### NIT

**ED-N1. `planning_sweep.md::Exit test`, grep A.** `` 'imagination\.place|`place\(' `` has no allow filter. Two of
the brief's own cases therefore keep it red:
- History that "may stay" (item 1), such as `generation_harness.md:43`'s "until step 5a makes it". Rewording it as
  `place` without the module prefix works around this.
- A mention left as "Not yours" because rewriting it would change a contract.

Fix: pipe grep A through the same allow file. Unverified.

**ED-N2. `imagination_budget.md::header`.** It says "Finish before step 7 and `phase1/agents`". The next-steps table,
the owner of order since A-S1, says "before 6.0b, 7 and `phase1/agents`", and 6.0b's brief waits on it. A session that
reads only its brief won't know that 6.0b is blocked on it. Fix: add 6.0b. Unverified.

**ED-N3. `agent_line.md::Files you may touch` vs item 2.** BF5 now says "file a Phase 3 item if it discounts a
world-real object", but the files allow only "the agent line's rows" of `docs/roadmap.md`, not its Phase 3 section.
Fix: add "a Phase 3 item for BF5". Unverified.

## Counts

Round-1 statuses: fixed 20, deferred 0, rejected 0, open 0.

New findings: BLOCKER 0, SHOULD-FIX 3 (ED-S1 to ED-S3), NIT 3 (ED-N1 to ED-N3).
