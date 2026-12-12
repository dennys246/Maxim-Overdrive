# Spec generator spike, stage 1c: build plan (draft, 2026-12-11; not frozen)

The contract is `stage1c_brief.md`; J0's is `stage1c_j0.md`; the rulings are O154, O156, O157 and O158. This plan
orders the build and lists every choice the build made where the brief is silent (§3), as questions for the owner.
It restates none of the brief's contract. Code lives in `spikes/specgen1c/`, beside stage 1b, which it imports
read-only as stage 1b imports stage 1; its tests are `spikes/specgen1c/tests/`, which the gate runs (`testpaths`)
and lints. As for stage 1b, the gate doesn't type-check or measure coverage of spike code; each step holds it to
`mypy --strict` and 100% branch coverage by hand, and says so in its hand-off.

## 1. Build steps

Each step ends with its exit test green, the step's own review round (`docs/code_review.md`) and a hand-off note.
A step that needs a model runs on the mini; no step's tests call a model, a server or the network.

### Step 1: the pure core (this piece, built)

What needs no model call: the seed schedule, `parts-1`, the list check, `view-1` and `view-1a`, the round's two
rules, and `specgen1c-run` v1.

- **Files:** `seeds.py` (§7 "Seeds"), `formats.yaml` and `parts.py` (§4: schema, reader, `parts_read`, `parts_ref`,
  `parts_budget`, insertion of the list as r1's plan), `listcheck.py` (`parts_count`), `feedback.yaml` and
  `feedback.py` (stage 1c's sentences), `measure.py`, `grids.py` and `view.py` (§5's view), `rounds.py` (§5's
  replacement and scored-object rules), `records.py` (§9).
- **Reuses from 1b:** `strict` (the YAML gate, exact keys, versions, `read_jsonl`), `faults.Fault`,
  `reply.breaks_schema`, `reply.Converted`, `pack.R1_KEY_ORDER`, `check.check_attempt` (steps 1 to 5 unchanged on
  the inserted r1), `solids` (step 5's contact and overlap, the base), `loop.passes`, `instrument` (retries,
  functions, contact tolerance); stage 1's `protocol.retry_seed`, `protocol.parse_reply`, `geometry.shape`; the
  wire's `simcore.protocol.strict_json.decode` for a list's text.
- **Exit test:** `spikes/specgen1c/tests/` green: every allowed seed distinct and every other input refused; every
  refusal of `parts-1` and of the run reader; the review's two round scenarios (a summed fault count, an M2 trade);
  a 1 cm part marking a cell; the view identical under `PYTHONHASHSEED` 1 and 2; stage 1b's tests unchanged.

### Step 2: T1's harness (thinking, `engine-2`, the replay check)

- **Files:** `engine.yaml` (versioned engine configurations: `engine-1` is stage 1b's as it ran, `engine-2` onward
  context and flags), `request.py` (a request body from pack, arm, decoding, thinking on or off, cap and seed),
  `calls.py` (one call: reply and `reasoning_content` kept apart, tokens in and out, finish, overflow, wall time,
  the messages' digest; the record of `records.py`), a host module that owns the clock and the connection, and
  `replay.py`.
- **Stage 1b's open items (O157 (4)):** the host module takes the clock as a parameter and its tests pass a fake
  one, so only its entry point is exempt from B47's scan (the exemption names that function, not a module, unlike
  `serve.py`'s); the five unmarked default-tier tests of 9 to 34 s are found with `--durations` and marked `slow`
  in this step's first commit, each with its measured time.
- **Reuses from 1b:** `loop.request_body`'s decoding, `pack.Pack` (B3's pack 4 unchanged), `check_attempt`,
  `loop.run_sample` as the geometry loop, stage 1's `generate.Reply`.
- **Exit test:** the replay check, run on the mini: a stage 1b dev B3 run rerun at `engine-1` gives identical
  replies, prompt by prompt, or the build stops (§6). Then T1's first batch's check (§6): every thinking-on attempt
  has `reasoning_chars` > 0 and a reply that parses; if not, T1 stops and reports. The cap (the 99th percentile
  rounded up to 1,024) is recorded in `engine.yaml` before T1 is judged.

### Step 3: T2's call

- **Files:** pack 5 in `spikes/specgen1c/packs/` (pack 4's text, plus the list call's instructions and examples,
  and the `r1p` schema: r1_h3 without `parts`, its `format` "r1p"); `listcall.py` (the list call's loop: up to 3
  retries on stage 1b's loop rules, seeds from `seeds.call_seed`, feedback from `feedback.list_message`); the T2
  geometry loop (stage 1b's loop on `parts.insert`'s text, a pass also needing no `parts_count`, whose sentence is
  appended after stage 1b's in step order). `insert`'s `grammar` and step 1's are the call's one `constrained`
  value; `parts.PACK_4` becomes pack 5, and `read_formats` holds `parts-1`'s copies to pack 5's `r1_h3`.
- **Exit test:** with a scripted fake model, a list that never passes makes no geometry call and the sample names no
  scored object and fails M1; a list fault is fed back with its sentence; the inserted r1 runs steps 1 to 5
  unchanged; a `parts_count` fault keeps an attempt from passing and is fed back with the part's index and name;
  the four examples pass every check in pack 5's forms.

### Step 4: T3's loop

- **Files:** `round.py`: the round's message from state (the prompt, the list under T2, the current object
  re-serialized from its parsed spec in the arm's form without `name` or `intent`, its view, one history line per
  earlier round), its grammar (the arm's reply form or `done-1`), its digest, one call with no retry at the
  round's seed, then `rounds.outcome` on the checked revision, its `Standing` built from stage 1b's `Outcome`.
  M2's flags come from stage 1's `score.Sample`, as stage 1b's `outcomes._degenerate` reads them.
- **The view first measured:** `view-1` (proposed; question 12).
- **Exit test:** with a fake model, the loop runs only on a sample whose scored attempt passed M1, ends at `done`,
  an unread reply or round 3, keeps only a revision `rounds.replaces` allows, and records each round's message
  digest; the loop never lowers M1 or a C1 candidate (a property test over scripted replies).

### Step 5: the R&D runner, scorer and label page

- **Files:** `runset.py` (one step's batches: about 20 dev prompts each, `1000 + k` from k = 5, the panel's
  prompts left out, both pipelines on the same prompts), `scorer.py` (re-derives every outcome from raw replies, as
  stage 1b's does, and prints one digest under two `PYTHONHASHSEED`s), `labels.py` (`specgen1c-labels` v1),
  `panel.py` (`specgen1c-panel` v1: the 10 prompts, seeds 0 to 2, the owner's three and the seeded rest), and the
  label page, blind to arm, reusing stage 1b's `labelpage.py` scene.
- **Exit test:** a fixture run set scores to one digest under two hash seeds; labels round-trip; a label set shows
  no arm; the panel's draw is fixed by its seed; a step's arms enter the panel only after its labels close.

### Step 6: the final test

- **Files:** the frozen instrument for the final pipeline and its provenance header; the hosted lane on stage 1b's
  hosted path (O109, O110), a schema break counted as a call; the sizing script (80% power on the local lane at a
  true precision of 0.90, from the last R&D step's C1-candidate rate); rule 1 per lane (O106).
- **Exit test:** before the set is unsealed: the instrument frozen, the set's hash in it, the sizing recorded and
  the hosted model and spend cap set by the owner (§10). T4, if its trigger fires, has its own document first.

## 2. What this piece added outside `spikes/specgen1c/`

`pyproject.toml`: the tests directory in `testpaths`, and its tests' per-file ruff ignores (no `SLF001`).
`scripts/prepush.sh`: the package in the ruff steps.
`tests/test_isolation.py`: the view's two-process hash-seed test in `ALLOWED_SPAWNS`.

## 3. Choices where the brief is silent (questions for the owner)

1. **The `parts-1` schema caps parts at 16, not 12.** §4 makes more than 12 parts `parts_budget`, a refusal with its
   own sentence. A grammar bound at 12 would make that refusal unreachable locally and a hosted schema break
   instead, so the schema bounds parts at r1's own 16 (the most plan parts r1 holds). Should it be 12, with
   `parts_budget`'s first cause dropped?
2. **`on` may repeat a name** (`["seat", "seat"]`); the brief doesn't refuse it and r1's `rests_on` allows it.
3. **"floor" beside part names** (`["floor", "seat"]`) is `on_unknown` at the floor's entry: §4 allows 1 to 4 names
   or `["floor"]`, and no part may be named floor.
4. **The refusals run in the brief's order:** read, then references, then the budget; within `parts_ref`, the
   causes in the brief's order, each over every part before the next.
5. **"No chain to the floor"** means no chain at all: a part is grounded if any `on` entry leads down to the floor.
6. **`parts_read` has two causes,** `truncated` and `form`; a schema break, a repeated key, NaN or an integer past
   2**53 are all `form`.
7. **`r1p`'s `format` is "r1p".** `insert` parses a geometry reply as step 1 does (A3 under a grammar, else A0). A
   reply whose `format` isn't "r1p", or that writes `parts`, loses them and fails step 2 as `plan_form`: a model's
   own plan never enters. Any other `r1p` reply gets the list and keeps its other keys as written, so r1's checks
   judge a missing or extra key. One that repeats a key under a grammar, and one that doesn't parse, are left
   unchanged for step 1 to refuse.
8. **A list fault is step 0 and `parts_count` step 6** in stage 1b's `Fault`, so feedback sorts them around stage
   1b's steps 1 to 5. `parts_count` lists every short part, in order, with its listed and built counts.
9. **Feedback sentences** live in `spikes/specgen1c/feedback.yaml`; the budget sentences take their limits from the
   code (12, and `Budget.max_primitives`), never a copy.
10. **The view's contacts:** a pair of parts may both touch and overlap (different primitives), and both are
    printed; a gap is printed only for a pair that neither touches nor overlaps, as the smallest gap between their
    primitives, up to 5 cm inclusive; overlaps between primitives of one part are printed too (step 5 reports
    them, and a round's message carries no step 5 fault). Distances are to one decimal of a centimetre; an
    overlap's depth is the smaller of the z overlap and the footprints' penetration (a lower bound for one
    primitive inside another).
11. **The chain to the floor is geometric:** the shortest path of joined parts (step 5's contact or overlap) to the
    spec's base (§8.4, the lowest point within the tolerance), ties to the lowest index. It is not the list's `on`.
    "Present" in coverage means at least one primitive; under T2 the line also shows the listed count.
12. **T3 measures `view-1` first,** and `view-1a` only if the owner asks or `view-1`'s tokens break the context
    (§5 leaves it to this plan). Is that the owner's preference?
13. **Sizes:** width is x, depth y, height z, from the axis-aligned bounds.
14. **The grids:** cells start at the object's own lowest corner, not the world's 10 cm lattice; the side view is
    from +x (y right, z up), the front from -y (x right, z up), the top from above (x right, y up); nearness is the
    covering primitive's face towards the viewer, not its depth inside the cell; a part shows as its index (0-9,
    a-f), an empty cell as "."; an object needing more than 30 cells on an axis is refused, which no M1 pass can be
    (the 300 cm limit).
15. **Rounds are numbered 1 to 3,** and a round call is attempt 0. The third history sentence, for a revision that
    passed M1 but wasn't kept, is this build's words: "round k's revision passed M1 but was not kept, since it was
    no better".
16. **The run record:** steps are `T1` to `T4` and `final` (the replay check and the panel have their own records);
    the prompt set and the pack are their file's SHA-256 in hex (the frozen instrument's and `Pack.sha256`'s
    scheme), the engine configuration the `sha256/c14n-1:` digest of its mapping; calls run list, geometry, then
    rounds, attempts from 0 and rounds from 1 with none skipped or repeated, a round only after a geometry call;
    the scored object is a call's index, `null` only when the list never passed (list calls, no geometry call);
    every call carries its messages' digest and its thinking text (`reasoning`); a call may carry extra keys (the
    loop's verdicts, re-derived by the scorer), as stage 1b's attempts do; the header's `provenance` is a mapping
    whose keys step 5 fixes.
17. **A list's text is parsed by the wire's strict JSON** (`strict_json.decode`, public), which refuses what stage
    1b's hooks refuse and more: nesting past 32, a lone surrogate and U+0000, which `parts-1`'s schema refuses
    anyway, and a text past 1 MiB, which the list call's token cap truncates long before; names and `on` entries
    are then held to the whole name pattern (`re.fullmatch`).

## 4. What the brief leaves unresolved

- **§3 says the list check decides no M1 or C1 verdict,** but it does decide which object is scored: an attempt with
  a list fault doesn't pass, so the retry loop's scored attempt and §5's replacement both read list faults. Neither
  lowers M1, as §5 says, but C1's candidates can differ from a pipeline without the check. That is by design; the
  results should say it.
- **§5's "each part's chain to the floor"** doesn't say whether the chain is the plan's or the geometry's; question
  11 chose the geometry's.
