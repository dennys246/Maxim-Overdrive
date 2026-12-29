# Round 1 (on 19d2cc9c): Wire integrity

The reader's report, as it came back (kept here so the fold table's statuses have a source; O25).

## Wire integrity review: 19d2cc9c (phase1/agents-md)

**Summary: 0 BLOCKER, 2 SHOULD-FIX, 3 NIT.** The new check is wired into the gate, and so are the `moves` field and the generated indexes. The two SHOULD-FIX findings are about consumers outside the tree that no lint can see, and about a false claim in the commit message.

**What I ran** (in my export, which I made into a throwaway git repo so the tree-reading checks could run; the export lacks the sealed tree):
- `scripts/lint_standards.py` → `PASS (0 finding(s)); rules enforced by a check: 28, held only by review (backlog): 26`. This matches the commit's 28 / 26.
- `tests/test_lint_agent_docs.py`, `tests/test_records_moves.py`, `tests/test_lint_standards.py` and `tests/test_records.py` → 307 passed, 1 skipped. That includes `test_lint_records_runs_alone_on_this_repository`, which checks that the generated indexes match their regeneration.

### Findings

**SHOULD-FIX W1: `AGENTS.md` (Claude Code consumer): the main checkout's `CLAUDE.md` overrides `AGENTS.md` in every worktree.**
- The Claude Code docs (code.claude.com/docs/en/memory.md, "AGENTS.md") say: "By default, Claude reads `AGENTS.md` only when you have no `CLAUDE.md` in your working directory or above it." They also say reading it "requires Claude Code v2.1.277 or later".
- Every session works in `.worktrees/<name>/`, which sits under the main checkout. I checked: `<home>/Scripts/Maxim-Overdrive/CLAUDE.md` exists right now, with the main checkout on `main`.
- **Failure scenario:** after the merge, until the owner's main checkout is updated, a Claude Code session in a worktree branched from the new main loads the stale `CLAUDE.md` in the parent directory and not the worktree's `AGENTS.md`. It never sees the two new rules ("Sealed sets stay unread", "One instructions file") and follows retired text. The same happens on a client older than v2.1.277, or one before v2.1.281 on Bedrock or with telemetry off.
- `lint_agent_docs` reads only tracked and untracked files inside the repo, so it cannot catch this. Nothing in `AGENTS.md`, `docs/agents_reference.md` or O292 mentions the parent-directory rule or the minimum Claude Code version.
- **Fix (unverified):** update the main checkout immediately after the merge. Then state the rule ("no `CLAUDE.md` in any parent directory; Claude Code ≥ 2.1.277") in `docs/agents_reference.md`, or as a consequence in the hand-off.

**SHOULD-FIX W2: the claim "live text names `AGENTS.md`" is false (commit message, and O292's own record).** Live, operative text still names `CLAUDE.md`:
- `docs/standards_backlog/_header.md`, and so the generated `docs/standards_backlog.md` lines 4–5: "Every rule in CLAUDE.md's 'Engineering standards'… cite the check in CLAUDE.md". This is an instruction that sends readers to a deleted file.
- `docs/known_gaps/_header.md` (generated into `docs/known_gaps.md:7`): "(CLAUDE.md, "Known-broken behaviour…")".
- Known-gap records that are still live:
  - `the-human-archetypes-lean-and-crouch-are-not-from-cited-data.md` (its `gate:` field)
  - `fires-diverge-across-rigs-mid-burn-so-fire-outcomes-don-t.md`
- Backlog records:
  - `B16` title: "Brutal honesty (CLAUDE.md, first principle)"
  - `B67`'s `rule` field and body. Its `rule` is rendered into the index as the rule it holds.
- Design docs, which may be history; the author should decide:
  - `docs/design/world_model.md:45`
  - `verify_harness.md:94`
  - `boundaries.md:767,794-795`
  - `realtime_lanes_coop.md:79,378`
  - `world_v2.md:474`
  - `records_layout.md:272,297,342` (§8/§9, the step-4 wording)
- `spikes/slice/README.md:19` says "(`CLAUDE.md`, Commands)", which now dangles twice. More citations are in `spikes/slice*/` code comments.

**Failure scenario:** an agent following the backlog header looks for `CLAUDE.md`, finds nothing, and the lint now forbids the file. The commit's count of "65 live citations in 45 files" did not cover these.

**Fix (unverified):** reword the two `_header.md` files, then run `scripts/records.py index`. Edit B16, B67 and the two gap records, which are living records, not frozen decisions. Then either fix the design-doc lines or narrow the claim to say which text was left and why.

**NIT W3: `scripts/prepush.sh` (header comment line 7 and the `die` message line 56) say "(AGENTS.md, Commands)".** `AGENTS.md` no longer has a Commands section. Its "Commands and layout" heading only points onward, and the commands now live in `docs/agents_reference.md` under "Commands". A user who hits the `die` message has to jump twice. Fix: cite `docs/agents_reference.md`, Commands (unverified).

**NIT W4: `docs/agents_reference.md` is linked only from `AGENTS.md`** (lines 33, 299, 310, 325). README's quick start (lines 24–25) gives `pytest` commands but links neither `AGENTS.md` nor the reference. This was already true before the commit, but this change was the chance to fix it.

**NIT W5: `scripts/lint_agent_docs.py::check_agent_docs` reads `git ls-files -co --exclude-standard`, which includes untracked files.** `CLAUDE.local.md` is not in `.gitignore`. A developer's personal, untracked `CLAUDE.local.md` therefore fails the local gate. That is arguably the intent ("anywhere in the tree"), but neither the docstring nor the rule says untracked files count. Decide, and either add it to `.gitignore` or say so.

### Wire-integrity table

| Contract | Producers (before → after) | Consumers (before → after) | What each consumer gets |
|---|---|---|---|
| Instructions file path | `CLAUDE.md` → `AGENTS.md` | `lint_standards.main` (`files.get(INSTRUCTIONS)`), `lint_guards.check_guards`/`standards_bullets` | Same rule sections, found; 28/26 counted. OK |
| Same, Claude Code harness (outside the repo) | `CLAUDE.md` → `AGENTS.md` | Claude Code memory loader | Overridden by a parent `CLAUDE.md`; version-gated. **W1** |
| Same, prose citations | 65 updated | backlog and gap headers, B16, B67, 2 gaps, design docs, spikes | Still `CLAUDE.md`. **W2** |
| Standards check 11 (`lint_agent_docs`) | new | `lint_standards.main` → `prepush.sh:107` → `.github/workflows/test.yml:53`, `nightly.yml:46`, `drift.yml:50` | Runs on every gate. OK |
| `.ignore` | new | ripgrep and the tools built on it; ruff (respects `.ignore`); `check_sealed_ignore`. git, mypy, coverage, Godot and Docker don't read it | Ruff skipping a tracked `.py` would be caught by `test_tooling_config.py::test_ruff_lints_every_tracked_python_file` in the gate. I could not confirm the two folders hold no `.py` without reading the sealed set |
| Decision `moves` field | new (`records.py` `_MOVES`; O292) | `lint_records.moved_paths`/`resolve`/`_move_problems`, `_relation_targets` (restates), `_owner_sections` | `claude-md` restates and O244 `owner_section` resolve; the lint passes. `records_index` doesn't render `moves`, which isn't needed. `renumber` and `lint_ids` deal in ids, not paths: no reader missed |
| Owner-section cell `Working, "Branches and commits"` (O244) | `CLAUDE.md` → `AGENTS.md` | index rendering, readers | Heading present at `AGENTS.md:287`. OK |
| O292 owner cell `Working, "One instructions file"` | new | index | Present at `AGENTS.md:322`. OK |
| Commands and Layout sections | `CLAUDE.md` → `docs/agents_reference.md` | `prepush.sh` comment and `die` message, `spikes/slice/README.md` | Point to a section `AGENTS.md` no longer has. **W3, W2** |
| Generated indexes (`decisions_index.md`, `decisions/boundaries.md`, `standards_backlog.md`) | regenerated | `lint_records.generated` | Match (test passed). Header text is stale (**W2**) |
| `pyproject.toml` comments, `src/` and `tests/` docstrings | `CLAUDE.md` → `AGENTS.md` | humans | No remaining `CLAUDE.md` in `src`, `scripts`, `tests`, `client`, `ci`, `.github` or `pyproject` apart from the deliberate lint vocabulary and the synthetic fixture at `tests/test_records.py:117` |
| Review charter: readers without subagents | new sentence | reviewers | Consistent with O292. OK |

Fold status for every finding is `open`. The reviewer sets it after a fold.
