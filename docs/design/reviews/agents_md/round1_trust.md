# Round 1 (on 19d2cc9c): Trust boundary

The reader's report, as it came back (kept here so the fold table's statuses have a source; O25).

## Trust boundary review: 19d2cc9c (phase1/agents-md)

**Summary: 0 BLOCKER, 5 SHOULD-FIX, 3 NIT.**

**What I checked:**
- The charter, AGENTS.md's two new rules and their byte offsets, `.ignore`, `scripts/lint_agent_docs.py` and `scripts/lint_repo.py::tracked_text_files`.
- The `moves` diff in `scripts/records.py` and `scripts/lint_records.py`, plus `tests/test_records_moves.py` and `tests/test_lint_agent_docs.py`.
- B95 and O292, and which gate code reads the sealed folders (`tests/_spec_corpus.py`).

**What I ran:**
- A loader and lint probe of malformed `moves` values (script at `<scratchpad>/probe_moves.py`).
- `tracked_text_files` and `check_agent_docs` on a temporary git repository of hostile files.
- One schema mutation, then the record and agent-docs tests.

I read nothing under `spikes/specgen1b/`. The sealed-set hook blocked two rg probes because my scratch folder names looked like sealed paths. I did not work around it, so the `.ignore` semantics in NIT 2 are unverified.

**Things that hold:**
- Both new rules sit inside Codex's first 32 KiB: "Sealed sets stay unread" starts at byte 28,133 and "One instructions file" at byte 28,807.
- Trailing whitespace on the marker is refused.
- CRLF passes correctly, because text mode reads `\r\n` as `\n`.
- A symlinked `CLAUDE.md` that points at a real file is refused by name.
- `moves` reaches no filesystem: it only checks membership in the tracked-file map.

---

### SHOULD-FIX 1: `docs/code_review.md` (step 1, "Freeze the diff") and AGENTS.md "Sealed sets stay unread"
The rule lists safe forms for rg, `grep -r` and `git grep`. It says nothing about `git diff`, `git log -p` or `git show`.

The charter, edited in this very diff, still tells every reviewer to read `git diff main...HEAD` with no pathspec exclusion.

**Failure scenario:** B95's own branch replaces the plaintext sealed set with an encrypted archive. Any reviewer on any provider who follows the charter literally prints every deleted line of the sealed set into its context. Any spec-gen branch that touches `runs/` does the same.

`.ignore` has no effect on git commands. This brief only stayed safe because the author added `':!spikes/specgen1b'` by hand.

**Fix (unverified):**
- In step 1 of the charter, write `git diff main...HEAD -- . ':!spikes/specgen1b'`.
- Add `git diff`, `git log -p` and `git show` to the rule's list of excluded forms.

### SHOULD-FIX 2: the "Sealed sets stay unread" Guard line, `lint_guards` counts, the commit message and O292
- The rule's `Guard:` cites `check_sealed_ignore`, so lint_guards counts the rule as *checked*. The commit message reports this as "28 / 26, the two new rules".
- The check only proves that two lines exist in `.ignore`. It does not hold "never read, listed, searched, opened, exported … at any commit".
- The commit message says the rule was "until now held only by a Claude-only hook". That reads as though it is now held for other providers.
- In fact, for Codex, Cursor, Copilot and Antigravity, nothing holds it except prose and rg's default behaviour. None of the following honours `.ignore`:
  - `grep -r`, `find`, `ls -R`, `tree`, `cat`;
  - `git grep`, `git log -p`;
  - cloud agents that clone the public repository;
  - GitHub code search.
- I believe Cursor's semantic index uses `.gitignore`/`.cursorignore`, not `.ignore`, but I did not verify that.
- B95's text is honest ("none of them stops a deliberate read; history keeps the plaintext"). The Guard line and the commit message are stronger than B95.

**Fix (unverified):** keep the check, but word the rule's guard as partial (".ignore only; B95 holds the rule"), so it is not counted as fully checked. Correct the commit and O292 wording so they claim only what holds.

### SHOULD-FIX 3: `scripts/lint_agent_docs.py::check_agent_docs` misses second instructions files
The check matches names, but it runs on `tracked_text_files`. That map silently drops files that are not UTF-8 and links that point nowhere, and the name match is case-sensitive.

I verified this in a temporary repository whose tracked files were:
- a UTF-16 `CLAUDE.md`;
- a dangling symlink `GEMINI.md`;
- `sub/claude.md`;
- `AGENTS.override.md`;
- `.cursor/rules/a.mdc`;
- `.github/instructions/a.instructions.md`;
- a CRLF `AGENTS.md`.

`check_agent_docs` returned `[]`. Not one of these files was refused.

On this Mac's case-insensitive APFS, a tracked `claude.md` would be opened wherever a tool asks for `CLAUDE.md`. From memory of Codex's docs, Codex prefers `AGENTS.override.md` over `AGENTS.md`. Modern Cursor and Copilot read `.cursor/rules/` and `.github/instructions/*.instructions.md`. These tool behaviours are unverified.

**Fix (unverified):**
- Run the name check on the raw `git ls-files -z` name list, not on the decoded content map.
- Compare names with `casefold()`.
- Add `AGENTS.override.md`, and refuse the `.cursor/rules/` and `.github/instructions/` directories.
- Add a test for each.

### SHOULD-FIX 4: `scripts/lint_records.py::_move_problems` and `moved_paths` accept invalid moves
A move needs only `from` to be absent from the tree and `to` to resolve to a tracked file. The `from` value is never checked as a path. I verified the following:
- `{from: /etc/passwd, to: docs/new.md}`, `{from: ../../x, …}` and a `from` naming a path in the sealed tree are all accepted, by both the loader and the lint.
- Two entries with the same `from` and different `to` values are both accepted. `moved_paths` keeps the last one silently, in record order.

**Failure scenario:** a decision with `moves: [{from: docs/design/deleted.md, to: README.md}]` silences every dangling `owner_section` citing the deleted document. `owner_section`'s `cell` is never checked against the new file, so the lint passes a broken tree. A `restates` citation with a section is still caught, because the section must exist in the new file.

The trigger is narrow, since it needs a new decision record, which goes through review.

**Fix (unverified):**
- Hold `from` and `to` to a relative repository path: no leading `/`, no `..` or `.` segments, no `\`.
- Refuse a duplicate `from` by name.
- Consider requiring `from` to exist at the base, or in some commit.

### SHOULD-FIX 5: `scripts/records.py::_MOVES` has no tests for its rejections
The loader does refuse every malformed shape, each by name:
- a string or a dict instead of a list;
- a missing `to`;
- an extra key (`why`);
- an integer `from`;
- an empty `from`;
- 17 items.

These refusals come from the generic schema reader. `tests/test_records_moves.py` tests none of them for `moves`.

I raised `max_items=16` to `100000` and ran `test_records_moves`, `test_records`, `test_records_branches`, `test_records_claims` and `test_lint_agent_docs`. Every test still passed, except the two that call `git ls-files`; those fail in my non-git export without the mutation too. So the limit is unguarded.

**Fix:** add a parametrized refusal test, one case for each shape above.

---

### NIT 1: AGENTS.md "Sealed sets stay unread" versus `tests/_spec_corpus.py::_stage1b`
- The gate itself reads every `spikes/specgen1b/runs/**/*.jsonl` file on each run, and `.ignore` says the sealed set lives in that folder.
- Its assertions print only counts and hashes. An exception raised from `reply.read` or `convert` on a record could still put content into a traceback.
- The rule says "never read" with no exception for code, and B95's "no other code opens the archive" does not name this reader that will have to move.

**Fix:** name the carve-out (code that prints aggregates only) and list `_spec_corpus` in B95's trigger.

### NIT 2: `scripts/lint_agent_docs.py::check_sealed_ignore` (unverified)
The check strips each line and ignores any line it does not recognise. As a result it passes in two cases where rg would not skip the folders:
- a later `!/spikes/specgen1b/runs/` line, which re-includes the folder;
- entries with leading spaces, which gitignore semantics treat as significant.

A `.rgignore` file takes precedence over `.ignore` and is never checked.

### NIT 3: `scripts/lint_agent_docs.py::check_agent_docs` measures size after newline conversion
The size is taken after text mode has turned CRLF into LF. A Windows checkout with `autocrlf` (the Windows PC) is about 375 bytes larger than measured. It is still under the ceiling today, and the sealed rule then starts at about byte 28,449, still well inside the 32 KiB Codex limit.

**Fix:** measure `stat().st_size`, or the raw bytes.

---

**Housekeeping:** I restored my one schema mutation in the export (`diff -q` showed no difference) and wrote nothing in the worktree.
