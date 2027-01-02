# Step P judge, round 1: Architecture

Reviewed: `<scratchpad>/diff.patch` (520f583d against 1de93bb1) and the exported tree's `spikes/specgen1c/` (judgepage,
chains, panelpage, labels, labelpage, records, rescore, runsets), O293, the commit message. No suite was run. I didn't
run ruff either: the only ruff on this machine is in a worktree's venv, and the brief bars that path.

## Findings

### S1. SHOULD-FIX: `spikes/specgen1c/judgepage.py::read_verdicts` / `_strict_json` / `JUDGE_JS` (`jline`): a second JSONL reader, writer and header convention beside the ones stage 1c already has

Stage 1c already reads a page-saved JSONL file one way. `labels.rows` uses `specgen1b.strict.read_jsonl`, then
`exact_keys` on a `labels.header(...)` header (`{"kind": "header", "format", "version", ...}`). `labelpage.LINE` is the
browser-side line writer that escapes U+0085, U+2028 and U+2029, from review 5b S1. `judgepage` builds its own copy of
each:
- `_strict_json`, a `json.loads` with its own repeated-key hook;
- its own `read_text(...).splitlines()`, with its own UTF-8 refusal;
- a header with no `kind`, checked by dict equality instead of `exact_keys`;
- `jline` in `JUDGE_JS`, a hand copy of `labelpage.LINE` (same regex, character order changed).

Failure scenario: someone tightens the strict reader for every stage 1c file, for example by refusing a BOM, a blank
line or `1.0` the way the label page's resume does (labelpage docstring, S2 and S3). `judgements.jsonl` doesn't get the
change. Or someone fixes a newly found line-separator character in `labelpage.LINE` and `jline` keeps the bug. That is
one contract, "a JSONL line the browser saves and Python reads back", with two owners in one package. If
`read_jsonl` lacks something `_strict_json` adds (repeated keys), the fix goes in the shared reader, not in a second
one. Unverified: `read_jsonl` lives in stage 1b, which isn't in the export, so I couldn't check whether it already
refuses repeated keys.

### S2. SHOULD-FIX: `judgepage.py::blind_order` (labels) vs `panelpage.py::page_data` (`out_rows[...]["label"]`): the row label is the join key between the saved file and the decoder, and it is built in two places

The page's JS keys verdicts on `ROWS[r].label`, which `panelpage.page_data` builds and `blind` passes through
unchanged (`{**row, "cols": cols}`). `read_verdicts` checks each saved row against `b.labels`, which `blind_order`
builds on its own with the same f-string, `f"{row['id']} at seed {seed}"`. Failure scenario: someone edits the panel
page's row caption, say to `f44 s1`, to match the item ids. Every new judging page then saves labels that `read_verdicts`
refuses as "not a row of this panel". The failure is loud, but the contract has two owners. Take the labels from the
rows `page_data` returns (or from one helper both call), so the decoder reads the same key the page writes.

### N1. NIT: `judgepage.py::_MAIN_STRIP`, the `.empty {...}\n:root {` anchor in `substitutions`: anchors copied by hand from `panelpage`'s private literals

`panelpage` exports `GUIDE` for the judging page to replace, but `_MAIN_STRIP` copies the strip markup that
`panelpage.substitutions` inserts, and the CSS anchor copies the tail of `panelpage._CSS`. Drift fails loudly in
`render` (count != 1), so nothing breaks silently. Still, the judging page depends on panelpage's output in two ways:
one export and two hand copies. Exporting the anchors the same way as `GUIDE` would give each literal one owner.

### N2. NIT: `panelpage.py::render`: the refusal text for an `extra` substitution names the wrong page

`render` applies `extra` to the panel's page after the panel's own substitutions. A missing anchor still reports
"stage 1's page has N copies of ...; the delta needs one". Scenario: N1's drift happens and the operator goes looking in
stage 1b's template, but the missing text is panelpage's.

### N3. NIT: `chains.py::chain`: reuses `rescore.scored_object` with a placeholder `row={}` and an index that isn't the scored one

`scored_object(r, calls, n, {}, seed)` runs for every `n`. That is right only because the `alone.Setting` branch
ignores `row` and treats `scored` as nothing more than an index. `chain`'s own `isinstance` guard repeats that
precondition. Failure scenario: rescore's alone branch starts reading the prompt, for example a prompt-aware check.
`chains` then checks every attempt against an empty row and fails with a KeyError, or worse, scores differently from
the scorer without saying so, while its docstring still claims "as the scorer checks one". A rescore entry point
named for "an attempt as its loop checked it", which `scored_object` would call too, keeps the reuse honest. It's
spike code, so NIT.

### N4. NIT: `judgepage.py::Blinding.digest`: covers the side names and labels, not the runs

`rank` uses `rs.digests[name]`, which is the pipeline digest, not the run file's. Rerun the same two pipelines into
new panel files and the sides and the digest come out identical. An old `judgements.jsonl` then decodes against
objects the owner never saw, with no refusal. O293 records the run files' sha256s, so today's evidence is pinned,
but the tool's "decodes only against the blinding that made it" claim is weaker than it reads.

### N5. NIT: `chains.py::main` catches `FileRefused` only, while `panelpage.main` and `judgepage.main` also turn `OSError` into a refusal

A run file that `is_file()` accepts but can't be read (permissions) gives a traceback here and a clean refusal in the
two sibling tools.

## Checked and sound

- **Layering:** `judgepage` → `panelpage` → stage 1b's `labelpage` template. `panelpage.render(items, rows, extra)`
  is a real split along a responsibility: data assembly stays in `page_data`, page building is in `render`, and
  `panel_rows` is named once. It isn't a line-count cut. `build` still reads as three steps.
- **Sizes:** modules are 348 (judgepage), 169 (chains) and 279 (panelpage) lines. No function body is anywhere near
  40 code lines (`main` and `read_verdicts` are the largest, around 20 to 25). `Tally` is a plain record, and `add` and
  `report` keep counting and printing apart.
- **The scroll fix is a root fix, not a band-aid.** `scrollIntoView` scrolls every scrollable ancestor, the window
  included. Setting the strip's own `scrollLeft` removes that cause. Inside the judge card's wrapping strip
  (`overflow-x: visible`) it does nothing, which is correct.
- **`chains` rechecks through rescore, not a parser of its own.** It refuses T2 and T3 pipelines instead of modelling
  them, and its docstring says so.
- **The verdict vocabulary has one owner** (`VERDICTS`), and it is injected into the JS as `VERDICT_SET`, so the page
  and the decoder can't disagree on it. The same goes for `FORMAT` and `VERSION`.
- **Substitutions must match exactly once** and fail the build loudly, the same pattern panelpage and labelpage use.
- **O293** is a single decision record within budget (341 words). It holds no fold table.

Findings: 0 BLOCKER, 2 SHOULD-FIX, 5 NIT.
