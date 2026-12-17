# Step 5b, delta round 2 (fold 1c122b2 on 2d22500)

Reviewer: one reader for the delta, every lens of delta 1 (Executor, Architecture and Wire integrity, Trust boundary,
Determinism). Tree: the export of 1c122b2 (`<scratchpad>/rev5b_d2/tree`); the diff is
`git -C <worktree> diff 2d22500 1c122b2`, read only. Runs and mutations in copies (`<scratchpad>/rev5b_d2/work`,
`mut/<name>`, `js`), with `<worktree>/.venv` read only, `PYTHONDONTWRITEBYTECODE=1 -p no:cacheprovider`, from
`spikes/`. I did not open any sealed path. No network, API or LLM call.

Baseline: `test_specgen1c_labels.py` and `test_specgen1c_scorer.py` on the export: **88 passed** (85 at delta 1, plus
the fold's three). I did not run the slow `test_specgen1c_scorer_check.py` (needs git; the export has none); its diff is
one env entry, read.

**Summary.** No BLOCKER, no SHOULD-FIX. All five delta-1 findings and the three ids delta 1 left open are settled:
6 `fixed`, 1 `rejected` (reason accepted), 3 `deferred` (S6, E12, D1-N4: one deferral, with reason and trigger). Two new
NITs. The draw's form is now enforced on every reader that reaches the page; nothing else in a header reaches the
script. In a browser-like run (bytes through `arrayBuffer`) the page refuses the BOM, every invalid-UTF-8 form I
tried and reordered keys, and accepts back everything it saves, including U+2028/U+0085/U+2029, C0 controls, DEL,
é, emoji, CJK and a lone surrogate. Each of the static test's pins goes red when its guard is deleted.

## Status (set by this reviewer, from the tree)

| Id | Status | Evidence |
|---|---|---|
| D1-S1 | fixed | `labels.py::DRAW` (`sha256:[0-9a-f]{64}`, `fullmatch`) in `labels.py::rows`, the one header reader: `labelpage.read_items` (items), `read_key` (key) and `read_labels` (labels) all go through it (grep: no other reader of a labels-format header). The page's script takes only `label_set` (bound by `set_batch`'s ASCII regex or `final`) and `draw` from the file: `substitutions` rebuilds `HEADER` from `labels.header(...)`, so no other header key reaches it; item text goes through `json.dumps(...).replace("</", "<\\/")` as before. Mutation (draw-form check off): RED, two tests (`test_a_labels_header_outside_the_format_is_refused[head5-...]`, `test_a_crafted_draw_never_reaches_the_pages_script`). |
| D1-N1 | fixed | `labelpage.py::_LOAD` decodes `await f.arrayBuffer()` with `TextDecoder("utf-8", {fatal: true, ignoreBOM: true})`; each row is compared with `line(own)`, `own` rebuilt in the save's key order. Driven in node with bytes, 11 round trips and 16 refusal cases (table below): BOM, `0xFF`, overlong `C0 AF`, surrogate bytes `ED A0 80`, truncated `E2 82`, UTF-16, a BOM mid-file, reordered row keys, reordered header keys, raw U+2028, `é` escaped all refused by the page; every one `read_labels` refuses the page refuses. |
| D1-N2 | fixed | `labels.py::write_set`'s comment now says what delta 1 measured (empty directory replaced, full one `OSError`, only the race reaches either). The traceback on that race stays; delta 1 offered the comment as a fix. |
| D1-N3 | rejected (author; reason accepted) | Unchanged, with the reason that a lower `max_batches` is another instrument and the case isn't reachable today. Delta 1 raised it as a note for the next instrument edit, not a defect; that remains its trigger. |
| D1-N4 | deferred | See S6. |
| S6 | deferred | Plan step 5 "Deferred here": "a gated run of the label page's script (5b's S6: no node in the gate; a static test pins its guards), then [before step P's labels close] or on the owner's node ruling". Reason: no node in the gate. Trigger: before step P's labels close, or the owner's ruling on node, whichever first. Complete. The static half (`test_the_pages_resume_keeps_its_guards`) is real: each of its 8 deletion mutations went red. Its limit is D2-N1. Note: the owner's ruling is one of two triggers; nothing I found asks the owner for it, so in practice the trigger is step P. |
| E12 | deferred | As S6. |
| Trust N4 | fixed | `test_specgen1c_scorer_check.py`'s `env` (used by both `--draw` children and the `--check` parent) carries `PYTHONDONTWRITEBYTECODE=1`; `scorer.check` already passes it to its grandchildren (`scorer.py` line 202). |

Plan: 2,497 words by delta 1's rule (`len(text.split())`), within 2,500, three words of headroom. (`scripts/check_plan.py`
checks `docs/plans/foundations_plan.md`, not this plan; its budget constant is the same 2,500.)

## Browser-like run (node, `<scratchpad>/rev5b_d2/js/drive2.py`)

The author's harness (`harness.js`, which hands the load handler `arrayBuffer` bytes) over a set built from the export
(`mkset.py`) and the page's extracted save and load (`extract.py`); `read_labels` from the export on each file.

Round trips (save in the page, encode UTF-8, resume in the page, read in Python): notes `a b`, `a\u0085b`,
`a b`; `\x01 \x1f \x7f VT FF FS GS RS TAB CR LF`; `café`; an emoji; CJK; a lone surrogate `\ud800` (JSON.stringify
escapes it); a leading U+FEFF inside a note; NBSP and U+3000; three spaces. **All 11: page loaded both labels with the
note equal (the whitespace-only note is dropped on resume, as before), Python accepted.**

Refusals (page | Python): BOM REFUSED | REFUSED; `0xFF`, overlong, surrogate bytes, truncated sequence, UTF-16 all
REFUSED ("isn't UTF-8") | REFUSED; BOM before line 2 REFUSED | REFUSED; NUL line REFUSED | REFUSED; raw U+2028 in a
note REFUSED | REFUSED; reordered row keys, reordered note position, sorted header keys, `é` escaped REFUSED |
ACCEPTED (page stricter, as intended). Accepted by both: the saved file, a file without a final newline, and a note of
`""` (D2-N2). No case where the page is looser than `read_labels`.

## Mutations (each in its own copy of the export; `test_specgen1c_labels.py`, 41 tests)

| Mutation | Guards | Result |
|---|---|---|
| `labels.rows` draw-form check off | D1-S1 | RED (2 tests, named above) |
| `LINE` without its `.replace` | S1 | RED (`test_the_pages_resume_keeps_its_guards`) |
| `LINE` regex without U+2028 | S1 | RED (same) |
| `f.text()` instead of the strict decoder | D1-N1 | RED (same) |
| `ignoreBOM: false` | D1-N1 | RED (same) |
| header check `if (false)` | S2, S3 | RED (same) |
| row-line check `if (false)` | S2, D1-N1 | RED (same) |
| save writes `JSON.stringify(HEADER)` | S1 | RED (same) |
| save writes `JSON.stringify(row)` | S1 | RED (same) |
| `const own = r;` (pins kept) | D1-N1 (key order) | **GREEN** (41 passed); in node the reordered file is then **loaded** |
| header refusal without its `return;` (pins kept) | S2, S3 | **GREEN** |
| decoder's `catch` falls back to `f.text()` (pins kept) | D1-N1 | **GREEN** |

Every deletion the fold note names goes red, so its claim holds as worded. The last three are D2-N1.

## New findings

### D2-N1. NIT: `test_specgen1c_labels.py::test_the_pages_resume_keeps_its_guards` pins text, not behaviour

The static test asserts each guard's condition line is in the page; a one-line edit that keeps the line but defeats
the guard passes it. **Failure scenario (ran):** replace the two lines that build `own` with `const own = r;`: the
suite is green (41 passed) and the built page, driven in node, loads a row with its keys reordered, which D1-N1's fold
says it refuses. Likewise dropping the `return;` after the header refusal, or a `catch` that falls back to
`f.text()`, stay green. This is the gap S6's deferred run closes, and the plan describes the static test only as
pinning guards, so it is not a defect in the fold; I record it so whoever builds the gated run knows the static test
is not a substitute and checks these three cases. Fix: none now (the deferral covers it); optionally pin
`const own = { id: r.id, value: r.value, reason: r.reason };` too (unverified), which closes the first case only.

### D2-N2. NIT: `labelpage.py` docstring: "exactly the line the save writes for it" accepts `"note":""`

The save adds `note` only when `notes[id]` is truthy, so it never writes `"note":""`; the resume rebuilds `own` with
`note` whenever the key is present, so a hand-written `{"id":"r001","value":"yes","reason":null,"note":""}` is
accepted (ran: page and `read_labels` both accept). Harmless: the empty note is dropped on resume and Python agrees;
only the docstring's "a file this page could have saved" overstates by this case. Fix (unverified): word the docstring
"keys in the save's order", or refuse an empty note in both readers.

## Outside the diff (not a finding)

Item text (`prompt`, ids) reaches the script through `json.dumps(items).replace("</", "<\\/")`, which leaves `<!--`
and `<script` intact; by the HTML parser's script-data double-escaped state a prompt holding `<!--<script>` would make
the page's real `</script>` not close the element (unverified, from the spec). Prompts and ids are ours (frozen sets,
`r\d{3}`), so it is unreachable today; it is stage 1b's escaping, unchanged by this fold.

## What I ran

- `test_specgen1c_labels.py` + `test_specgen1c_scorer.py` on the export: 88 passed.
- `drive2.py` (27 browser-like cases, page vs `read_labels`), and the `const own = r;` page variant in node.
- `mutate.py` (11 labelpage mutations) and `mutate_draw.py` (the draw-form check), each in its own copy.
- Word count of the plan.
