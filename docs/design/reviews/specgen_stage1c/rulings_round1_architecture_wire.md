# Stage 1c rulings (O181–O183), round 1: Architecture and Wire integrity

Reviewed: `git archive` of d8ee2ca (`<scratchpad>/rvR_arch`) and its diff against main (`<scratchpad>/rulings.diff`).
Ran: the spike suite from the export (result below); a probe against `records.read_run` (`<scratchpad>/rvR_probe/probe.py`);
`patch -R` of the diff's `texts_05.yaml` hunk onto the export's file, then `shasum -a 256`; `wc -w` on brief and plan.

## What checks out

- **SF1's key half is closed.** Two pipelines that differ only in `mechanisms` get different digests, and so
  different sample keys. The probe confirms it: same calls, `t3` true vs false, different digests.
- **The reader matches O181 (3) word for word:** a list call exactly when `t2` (both directions), and a round only
  under `t3`. "Under T2 a list call first" (the `check_mechanisms_ran` docstring) holds through `_check_schedule`'s
  order.
- **`t2.mechanisms` says T2 always, and that is true of `run_sample`:** it calls `listcall.run_list` unconditionally
  before anything else.
- **The round renders `Look.view`.** `VIEW_1` is no longer imported by `round.py`, and
  `test_a_round_shows_the_view_its_setting_names` shows that the legend follows the setting.
- **O183's hash is right.** Main's `texts_05.yaml`, rebuilt by reversing the hunk, hashes to `2d75ae76…147d`, and the
  branch's file hashes to `fee707c8…217a`. I could not check that the file was unchanged between cce0176, the
  dry run's code, and main: that needs git, which I was told not to touch. `step4_dry_run.md` doesn't record the hash
  itself.
- **Budgets hold:** the brief is 2,498 words, equal to main's; the plan is 2,462 of 2,500.
- **Nothing else that changes calls is outside the digest in a new way.** `thinking` is inside `decoding`
  (`request.decoding` always sets it). The instrument (retries, tolerance) and `arms.yaml` sit in provenance or are
  already deferred (F1). `rounds.ROUNDS` and the renderers are code. The view's legend is deferred as S-3 N4. All of
  these predate this branch.

## BLOCKER

None.

## SHOULD-FIX

**S1. `t2.mechanisms::mechanisms` and O181 (2) overclaim: "a runner can't name mechanisms its calls didn't use" is
false for `t3` and `view`.**
`records.pipeline` takes any mapping, and the reader can refuse only a round under `t3: false`. It cannot refuse a
claimed `t3: true` or a claimed view. The probe shows this. A header of `{"t2": true, "t3": true, "view": "view-1"}`
over samples with list and geometry calls only (a `rounds=False` run) is accepted. A header naming `view-1a` over
rounds that rendered `view-1` is accepted too.
*Failure scenario:* step 5's runner builds the T3 arm's header from the wrong `Setting`, or by hand. Its samples key
as a T3 pipeline, and the owner's labels for a no-T3 run read as T3's. That is SF1's own scenario, moved from
"which mechanism" to "did it run".
The reader can't close this by itself: an honest T3 run can also make no round, when M1 fails. Only a re-derivation
can close it. S-1, deferred to step 5, rebuilds each round's messages, which would catch a wrong view, provided it
renders with the header's view. Nothing re-derives "this T3 sample passed M1, so it must have a round".
*Fix (unverified):* say what the reader holds, and no more, in O181 (2) and the docstring. Then extend step 5's S-1
deferral: rebuild with the header's `view`, and refuse a `t3` sample whose scored geometry passed M1 but has no
round.

**S2. The derivation covers only `t2.Setting` runs. Steps P and T1 (B3 alone, with no T2 and no T3) have no derived
mechanisms, so their headers would be written by hand, against O181 (2).**
`t2.mechanisms` hard-codes `"t2": True`. The only other path that makes calls is stage 1b's loop (`replay.py`, and
step 5's step P and T1 arms). It has no counterpart that yields `{"t2": false, "t3": false, "view": null}`. O182
covers only the T3-without-T2 caller.
*Failure scenario:* `runset.py` for step P, the first runs written, writes that block literally. A wrong `t3: true`
is accepted, as S1 shows. The step P pipeline's digest is then not the one the next step "starts from" (brief §2),
and the cross-step comparisons of the same prompts and seeds key against a different pipeline.
Plan step 5 doesn't say the runner derives the block, or from what.
*Fix (unverified):* in plan step 5, name the derivation for every arm kind: `t2.mechanisms` for T2 settings, and one
for the B3 loop's samples.

**S3. The `mechanisms` block's contract is stated only in a decision record. The brief, which owns
`specgen1c-run` v1 (§9), only links to it.**
Brief §9 says "…and mechanisms (O181)". The block's keys and types, the view vocabulary, and the reader's rule that
calls agree with mechanisms appear only in O181 and in the `records.py` docstring. Under "One owner per contract",
the owner is a design section and decisions link to it, not the reverse.
*Failure scenario:* step 5 or T4 adds a mechanism, for example T4's assembler, which changes calls. §9 has nothing to
edit, so the change must supersede a dated owner ruling. Otherwise the code and O181 drift apart, and no
contract-owner edit would show it.
*Fix (unverified):* state the block in §9 ("`mechanisms`: `t2`, `t3` flags; `view` a §5 view under T3, else null; a
sample's list and round calls agree with them") and make O181 the ruling that links to it. To stay at 2,498 words,
cut elsewhere in the brief.

## NIT

**N1. `records.py` (module docstring): "(no list call without T2, no round without T3)" is weaker than the code and
O181.** The code holds a list call *exactly* when T2. The docstring's wording reads as one-directional.

**N2. `t2.Setting.view` is never checked when the setting is built.** `Setting(rounds=True, view="view-9")` fails
only at the first round's `render`, after the list and geometry calls have spent their seeds. `t2.mechanisms` would
also hand the reader a name it refuses. A check in `run_sample`, or in `__post_init__`, would stop it before any call
(unverified).

**N3. `records.py` imports `specgen1c.view` (the renderer, which pulls in stage 1 geometry and stage 1b solids) only
to get `VERSIONS`.** The format reader now depends on the renderer. Moving the version names to a leaf module would
keep the reader's dependencies at formats only (unverified).

**N4. `mechanisms` is a plain dict on both sides** (`t2.mechanisms` returns `dict[str, Any]`, and `records.pipeline`
takes a `Mapping`). A frozen `Mechanisms(t2, t3, view)`, validated when constructed and serialized by `asdict`, would
put O181's typing in the type rather than only in the reader. The pipeline's other parts are dicts too, so this is
consistency, not a defect.

**N5. `step4_dry_run.md` doesn't point to O183 or the texts hash.** Anyone reading the dry-run note has no sign that
the round text R saw is not the shipped one.

**N6. The plan drops step 1's "Reuses from 1b" list to make room for the O181–O183 references.** This is allowed
under the budget rule, but it is unrelated to the rulings and the round summary should say so.

## Tests

`specgen1c/tests` from the export: 531 passed in 252 s. That run has no mutation of `check_mechanisms_ran`, so this
round doesn't show that its tests can fail.
