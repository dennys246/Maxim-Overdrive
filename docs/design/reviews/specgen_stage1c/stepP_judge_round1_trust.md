# Step P judge, round 1: Trust boundary

Scope: `spikes/specgen1c/judgepage.py` (the page, `read_verdicts`, `decode`, `main`), `spikes/specgen1c/chains.py`,
the panelpage strip change, `test_specgen1c_judge.py`, and the committed `runs/panel/` files, all read at 520f583d
in `<scratchpad>/tree`. Stage 1b is absent, so anything that depends on its behaviour is marked unverified.

## Findings

**1. NIT: `judgepage.py::read_verdicts`: the header check is Python equality, so `"version": true` and `"version": 1.0` pass.**
Defect: `_strict_json(lines[0]) != {"format": FORMAT, "version": VERSION, "sides": b.digest}` compares by `==`, and
`True == 1 == 1.0` in Python. Verified by probe (`python3 -I -c`, `json.loads` of each header against the dict:
`true` -> equal, `1.0` -> equal). Failure scenario: a judgements file written by another tool, or a later v2 writer
with a bug that emits `true`, is decoded as version 1 with no refusal. That goes against the strict-format reading the
rest of stage 1c applies (repeated keys refused, whole numbers checked). Low impact, because the `sides` digest still
has to match. Fix (unverified): check that `type(head["version"]) is int` as well as the value.

**2. NIT: `judgepage.py::blind_order`, `Blinding.digest`: the blinding digest covers labels and side *names*, not the runs' contents.**
Defect: the body is `[[label, a, b], ...]`. Pipeline digests only order the sides; nothing ties the objects judged to the
file. Failure scenario: the panel is re-run for the same two pipelines (same names, same digests, so every row's sides
come out the same) and gets new model outputs. The owner's saved file still decodes "against the same runs" with no
refusal. The tally is still assigned to the right pipelines, but the notes ("detached parts in B") now describe objects
that are no longer in the run files. The module docstring says "a saved file decodes only against the blinding that
made it", and that is true of the sides but not of the objects. What limits it today: the runs are committed next to
`judgements.jsonl`, and the commit message cites their sha256. Fix (unverified): put each run file's digest (or its
samples' digest) into the body.

**3. NIT: `judgepage.py::decode` / `main`: notes reach the terminal raw.**
Defect: `note` is printed as stored. `read_verdicts` only checks that it is a `str`. Failure scenario: a hand-edited or
third-party `judgements.jsonl` whose note holds ANSI or OSC escape sequences can rewrite the terminal's output, for
example to hide a line of the tally or forge one, when `--verdicts` runs. The page's own writer can't produce this
(textarea input, `JSON.stringify` escapes control characters), so only a file nobody should be decoding carries the
risk. Fix (unverified): `repr`, or refuse control characters in a note.

**4. NIT: `judgepage.py::blind_order`: the blind protects against the judge's eye, not a determined reader. This is not written down.**
Defect: side order is `sha256(row id, seed, pipeline digest)`, and the pipeline digests are in the committed run
headers. Anyone with the runs can compute every row's A and B. The page also carries `SIDES_DIGEST`, which is a
commitment over only 2^30 assignments of two known names (30 rows). From the page source alone, brute force recovers
the full key in minutes. For the honest single judge here, this is fine: the page names nothing (see "Sound" below).
Failure scenario: the page is handed to a second judge (a peer, a crowd rater) as "blind", and the key is recoverable
from the page source. Fix (unverified): one sentence in the docstring saying what the blind holds against. A salted
digest would be needed only if outside judges are ever planned.

**5. NIT: `chains.py::chain`, `_shrink_lines`, `height`: three paths end in a traceback, not a refusal.**
(a) `assert checked is not None` is control flow, and under `python -O` a `None` gives an `AttributeError` traceback
in `attempt`. (b) `_shrink_lines`: `statistics.median(h2 / h1 ... if h1 > 0)` raises `StatisticsError` when every
chain's first object has height 0. (c) `height` indexes `p["min_m"]` / `p["z_m"]` on the spec of *any* attempt,
faulted ones included. `outcomes.py:94` only uses `c.spec` when M1 passes, which suggests a spec can exist on a
failed attempt. Whether stage 1b's `Checked.spec`, when set, is always schema-complete I couldn't check (stage 1b is
absent). If it isn't, a malformed attempt is a `KeyError` traceback rather than `chains: refused`. Each is an offline
tool on committed, header-checked runs (`records.read_run` checks `scored` is in range and is a geometry call's,
keys are unique, the run is the header's), so the impact is a crash message, not a wrong number.

## Checked and sound

- **Nothing on the page names a pipeline.** `blind` overwrites every item's `id` (the panel's `"... · step name"`)
  with `"<label>, side A|B"`, and replaces each row's `cols` with `{"step": "side", "name": "A"|"B"}`. The strip's
  caption (`${c.step} ${c.name}`) therefore reads "side A". The other item fields (`prompt`, `prims`, `question`,
  `gone`, `row`) are the same for both sides, and `prims` comes from `page_prims`, which reads spec and key alone. The
  test asserts that neither pipeline name nor any pipeline digest appears in the page. Items run in side order (test
  asserts `seen == range(len(items))`), so position gives nothing away. A side with no object shows "no object (M1
  failed)". That is part of the content and names nothing.
- **Injection.** `_json` escapes `<`, and `json.dumps` defaults to `ensure_ascii`, so no prompt or label can close the
  script, and U+2028/2029 inside the script are escaped. The digest is inserted through `json.dumps` and is hex. The
  fill is a single `re.sub` pass, so no filled text is read as a hole, and every anchor is held to one copy. The JS
  writes labels, prompts and status through `textContent` only.
- **Saved file.** `jline` escapes U+2028, U+2029 and U+0085, the only line breaks that `splitlines` splits on and
  `JSON.stringify` leaves raw (probe: `\x1c` comes out `\u001c`). Storage is keyed by the blinding digest, and on
  restore only known labels and `VERDICT_SET` values are kept.
- **`read_verdicts` refusals.** Empty file, non-UTF-8, wrong header or digest, non-JSON line, repeated key, extra or
  missing keys, non-object line, unknown row, row twice, bad verdict, non-text note: each one is tested and refused
  loudly. NaN or Infinity can't match a verdict. No refusal message echoes file content beyond its name and line
  number. `main` turns `FileRefused` and `OSError` into exit code 2, and that is tested.
- **The committed decode reproduces independently.** From the two run headers' `pipeline.digest` and the rule in
  `blind_order`, I recomputed the blinding digest as `sha256:6448c77a…ffcf714`, which equals the header in
  `judgements.jsonl`. The sides split 15/15, and the decoded tally (p5-b3 better 12, p4-b3 better 9, same 5, both bad
  4) matches O293's figures. The committed judgements are this blinding's, and O293 reports them correctly.
- **panelpage strip change.** It only adjusts `scrollLeft` from the bounding rects. No untrusted data is involved.

Findings: 0 BLOCKER, 0 SHOULD-FIX, 5 NIT.
