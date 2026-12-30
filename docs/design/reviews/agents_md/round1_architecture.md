# Round 1 (on 19d2cc9c): Architecture

The reader's report, as it came back (kept here so the fold table's statuses have a source; O25).

## Architecture lens: commit 19d2cc9c, phase1/agents-md

I read the charter, AGENTS.md, docs/agents_reference.md, records_layout §4, and the diffs for lint_agent_docs, lint_records, records.py, lint_guards, lint_standards, prepush.sh, pyproject and O292/B95. I did not open anything under spikes/specgen1b.

### BLOCKER 1: Claude Code may not load AGENTS.md at all (AGENTS.md as a whole; `scripts/lint_agent_docs.py::OTHER_INSTRUCTIONS`)
- **Evidence from this session:** it was started with its working directory in the agents-md worktree, which holds AGENTS.md. The instructions Claude Code put into my context were the main checkout's `/…/Maxim-Overdrive/CLAUDE.md` (a stale copy: `raw-1`, no Chrome). The worktree's AGENTS.md was not loaded. I read it only because the brief told me to.
- **Failure scenario:** the branch merges and the owner pulls `main` into the main checkout. That checkout's CLAUDE.md disappears, so a Claude Code session in any worktree starts with no project instructions at all: no sealed-set rule, no isolation rules, no signing rule. O292's stated goal is that the repo works the same with every agent, Claude Code included. On this harness, Claude Code would get the least.
- **No compensating mechanism:** nothing in the tree makes Claude Code load AGENTS.md. There is no `.claude/` settings and no hook. The lint forbids the usual bridge, a one-line `CLAUDE.md` holding `@AGENTS.md`, anywhere in the tree.
- **Proposed fix (unverified):** the owner should know this before merging. Either allow a CLAUDE.md that consists only of `@AGENTS.md`, with the lint checking it is exactly that one line, or prove on the current Claude Code that AGENTS.md is loaded natively, and say in O292 where that was shown.

### BLOCKER 2: rules moved out of AGENTS.md, so "No rule moved" is false (`docs/agents_reference.md` §Isolation and §Stacked branches; the commit message and O292)
The branch keeps all 54 rule bullets and adds 2; I diffed the bold heads. But the body text of two bullets moved, and that text is rules:
- **Stacked branches:**
  - "A stacked parent merges with a merge commit, never squash or rebase" now exists only in agents_reference.md.
  - "When the parent merges, the child retargets its PR to `main` … regenerates any conflicting index" also exists only there.
  - "independent work branches from `main`" was dropped from AGENTS.md.
- **Isolation:** these now exist only in agents_reference.md:
  - "each with an explicit environment"
  - "in any spelling (aliases, `os.system`, `os.exec*`, `asyncio`)"
  - "Godot only through `godot_check.run_godot` with `godot_env(home)`"
  - "tests run git only through `tests/_gitutil.py`"
  - "never to a fixed temp path or the home directory"

This contradicts the branch's own new rule, "One instructions file": "reference text moves to `docs/agents_reference.md`, never a rule". It also contradicts agents_reference.md's own line, "this file holds no rule of its own". The cost is real:
- Codex, Cursor and Copilot auto-load AGENTS.md only, so these rules now depend on an agent obeying "Read docs/agents_reference.md before your first command".
- `lint_guards` only sees bullets in AGENTS.md, so text that lives in the reference escapes the Guard discipline.
- **Failure scenario:** a Codex session finishes a stacked parent and merges it with squash. Its child's history no longer matches, and the agent never saw the rule that forbids it.

**Proposed fix (unverified for size):** put the rule sentences back into the two bullets. Move only the explanatory parts (the `gh pr edit` command, the list of `os.exec*` spellings) and cut elsewhere to stay under the ceiling. Correct "No rule moved" in O292 before it merges, because records never change after merge.

### BLOCKER (by the charter's definition) 3: records_layout.md grew (docs/design/records_layout.md §4)
It went from 3,931 to 3,959 words (+28, the `moves` bullet). AGENTS.md says "an existing design document doesn't grow" (B24). The fix is trivial: cut at least 28 words elsewhere in the same document. The content is correctly placed: §4 is the owner of the record format.

### SHOULD-FIX 4: the byte ceiling and end marker paper over AGENTS.md being too big for Codex (`lint_agent_docs.py::MAX_BYTES`)
- **Size:** AGENTS.md is 34,395 bytes (`git cat-file -s`). Codex's default load is 32,768.
- **What gets cut:** the cut falls inside "No personal details in the tree". For Codex, "No personal details", "Engine choices get a one-line why", "Teach game engineering as you go" and Licensing are truncated.
- **Why the marker doesn't fix it:** it only helps if the truncated agent notices and obeys the first-lines instruction.
- **Why the ceiling is wrong:** 36 KiB is a round number that sanctions staying over the real limit. The bar should come from its source, Codex's 32 KiB (the AGENTS.md rule on bars).

Root fix (unverified): get AGENTS.md to 32,768 bytes or less and set `MAX_BYTES` there. Moving the explanatory text noted in finding 2 helps. Note that fixing finding 2 makes the file bigger, so the two have to be solved together.

### SHOULD-FIX 5: live text still points at the old file or at sections that no longer exist
- `scripts/prepush.sh` header comment and its `die` message both cite "(AGENTS.md, Commands)". AGENTS.md has no Commands section any more; it is in docs/agents_reference.md. A user who hits the `die` is sent to a section that doesn't exist.
- `docs/standards_backlog/_header.md` is the live template for the generated `docs/standards_backlog.md`, not a historical record. It still says "Every rule in CLAUDE.md's 'Engineering standards'… cite the check in CLAUDE.md".
- `docs/known_gaps/_header.md` is in the same position ("CLAUDE.md, 'Known-broken behaviour…'").
- The commit message claims "live text names AGENTS.md". These two headers are operative instructions that render into every generated index, and they were missed.

### NIT 6: the size is misstated in three places
The commit message, O292's body and the `MAX_BYTES` comment all say "34,380 bytes"; the committed blob is 34,395. O292 can't be corrected after merge.

### NIT 7: the rename resolution in `scripts/lint_records.py::moved_paths` and `::resolve` (design looks right; two gaps)
Putting renames in a decision's `moves`, applied when citations are read, keeps older records unchanged and is stated in its owner section (§4). That fits "a decision never changes". Two gaps:
- Two decisions moving the same `from` collapse silently in the dict; the last one wins.
- A record written after the move that wrongly cites `CLAUDE.md` still passes, because the lookup doesn't compare dates. Low exposure.

### Checked and found sound
- **Bullets:** all 54 rule bullets survive word for word, apart from the two bodies in finding 2. The two new bullets carry `Guard:` lines (`check_sealed_ignore` plus B95, and `check_agent_docs`).
- **Code structure:**
  - `lint_agent_docs.py` is check 11, one module with one job.
  - `lint_guards` and `lint_standards` now take the file name from `lint_agent_docs.INSTRUCTIONS`, so one constant owns it.
  - Functions are well under 40 lines, with no god functions.
- **Remaining citations:** the CLAUDE.md citations left in reviews, decisions, lessons, plans and research notes are historical, and keeping them is correct. The test fixture `tests/test_records.py:117` uses CLAUDE.md as a resolved fixture path; that belongs to the Executor lens.
- **Charter growth:** docs/code_review.md grew by 20 words. It is a charter, not a design document, so the B24 rule doesn't apply; I mention it only for completeness.
- **B95:** honestly records that `.ignore` stops no deliberate read and that git history keeps the plaintext.

**Counts:** 3 BLOCKER (1 of them by the charter's definition), 2 SHOULD-FIX, 2 NIT.
