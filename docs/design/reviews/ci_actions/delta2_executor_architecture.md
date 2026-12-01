# CI actions review, Delta 2: Executor and Architecture (2026-11-30)

Verbatim, except scratch paths redacted to `<scratchpad>`. Reviewed: `c1e512d` against `410a5ee`. Its fold table sets delta 1's statuses (O25); its two NITs stay here (O80).

---

Fold table (read from the tree at c1e512d)

| Finding | Status | Evidence |
|---|---|---|
| SF: line scan reconciled with the parse by a total count | fixed | `_workflow_uses` now walks `yaml.compose` nodes and checks the count per file. I ran the test's own helpers on the delta's three cases, each with a run-block decoy: a flow-style step, a quoted key and an alias step. All three are refused (bad value `actions/checkout@v4`). The merge-key and quoted-value refusals are the author's claims; I did not re-run them. |
| N: count assert named neither file nor reference | fixed | The count assert carries `path.name`. Each value assert carries `(name, value[, rest])`. |
| Arch N3: CI-wide tests in test_client_project.py | deferred | Moving three tests now is churn. Trigger: the next CI-wide test, which goes into a new `tests/test_workflows.py` together with these three. |
| Arch N4: drift.yml's token unchecked | fixed | `PERMISSIONS` names all three workflows and holds every job to its file's entry. I added `packages: write` to drift's job and the test went red. File restored. |
| NIT: fold.md lists S2W-N2 as "Not folded" | rejected | docs/code_review.md:99 keeps review records verbatim. O101 states that it folds S2W-N2, so the trail is intact. |

New findings

NIT `tests/test_client_project.py::_uses_nodes` / `_parsed_uses`: the per-file count can be fooled, but only by shapes I believe the runner refuses. That belief is unverified against GitHub.
- (a) Duplicate `jobs:` key. The walk reads the first block and `safe_load` reads the last. Test case: a first `jobs` block with one pinned step and a second with `checkout@v4`. Result: green, walk 1, load 1.
- (b) An extra `uses:` key in one step balances a `<<:` merge-key step carrying `checkout@v4` elsewhere. Result: green, walk 2, load 2.

Both depend on the runner rejecting duplicate keys ("'x' is already defined") and merge keys. I am fairly confident it rejects both, but have not confirmed it. Fix (unverified): in the walk, refuse by name any mapping with duplicate keys or a `<<` key. With that in place the count check only guards aliases, which the node walk already follows.

NIT `tests/test_client_project.py::_workflow_uses`: several shapes crash with errors that name neither the file nor the problem. All of them fail red, so nothing gets through.
- No `jobs` key, and `jobs` given through a merge key: `IndexError`.
- Empty file: `AttributeError` on None.
- A scalar step: `ValueError: not enough values to unpack`.
- A sequence step: `TypeError`.
- A block-scalar `uses:` on the file's last line: `IndexError`, because `end_mark.line` runs past `splitlines()`.

The runner rejects all of these except the block scalar, so this only costs a confusing message. Fix (unverified): wrap the body of each per-file loop iteration so a failure is reported with `path.name`, or assert the shape (`jobs` present, steps are mappings) with the name attached.

Probed and clean:
- An alias as the whole `jobs` value (`jobs: *j`): the walk follows it. Green when pinned.
- `uses:` with its value and comment on the next line: read correctly.
- CRLF: `read_text` normalises it, and PyYAML and `splitlines` agree on line numbers.
- Tab before `#`: PyYAML raises a scanner error, so it is refused (stricter than needed, not a hole).
- Multiple YAML documents: `compose` raises "expected a single document". Clear enough.
- Folded block-scalar value: refused, because `PINNED` fails on the embedded comment text.
- U+2028 in a run block: refused by a parse error.
- Lower-case key only: `Uses:` slips past both the walk and the count. If GitHub's keys are case-sensitive, as I believe, the runner rejects it anyway. Unverified.

Permissions semantics: `job.get("permissions", workflow.get("permissions"))` matches GitHub.
- A job-level block replaces the workflow-level one.
- With neither present, the lookup returns None, which never equals the table, so the repository default is refused. That is the right outcome.
- `permissions:` with no value at job level is present-but-None and is also refused.
- `read-all` and `{}` are refused (strict).

No BLOCKER or SHOULD-FIX. Tests run: the two target tests pass on the tree. The ad-hoc probes used the test's own helpers from a scratchpad script: <scratchpad>/probe.py. The one file mutation (drift.yml) was restored byte for byte, and `git status` is clean.
