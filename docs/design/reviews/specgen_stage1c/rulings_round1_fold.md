# Stage 1c rulings O181–O183: round 1 fold

**A correction first.** The commit under review, d8ee2ca, stated something false in O181 (2) and in the
`t2.mechanisms` docstring: that the mechanisms are derived "so a runner can't name mechanisms its calls didn't use".
The reader checks only T2 exactly, and T3 in one direction. A header can still claim T3 over a run with no rounds,
or name the wrong view (Arch S1, found by a probe). The fold rewords both and moves the remaining checks to the
step 5 scorer.

The reports are `rulings_round1_executor.md`, `rulings_round1_architecture_wire.md` and
`rulings_round1_trust_determinism.md`. Round 1 found 0 blockers, 6 should-fixes and 14 nits. In the table below,
"Author" is the author's proposed status. "Reviewer" is set by the delta reader, read from the tree.

The fold is proved by mutation: 18 mutants, all red. They are the author's 13 from d8ee2ca; the Executor's three
survivors, M1 (`t3` accepts an int), M2 (a falsy view counts as none) and M3 (only the first sample is checked);
the writer's check removed; and `Setting`'s view check removed. The spike suite has 540 tests and passes. Coverage
misses one line, `replay.py`'s `__main__` guard, which is unchanged from main.

| Lens | Id | Finding | Fold | Author | Reviewer |
|---|---|---|---|---|---|
| Arch | S1 | O181 (2) and `t2.mechanisms` overclaim: T3 and the view aren't fully checked by the reader | Both reworded (O181 (2) and (3), docstrings in `t2.py` and `records.py`); plan step 5's scorer refuses a T3 sample whose scored attempt passed M1 with no round, and rebuilds rounds with the header's view | fixed | fixed (delta 1) |
| Arch | S2 | Steps P and T1 (stage 1b's loop alone) have no derivation of their mechanisms | Plan step 5: every pipeline's mechanisms derived, stage 1b's loop alone by one function; O181 (2) says so | deferred (step 5; trigger: its runner) | deferred (delta 1): trigger step 5's runner, `runset.py` |
| Arch | S3 | Brief §9 named the mechanisms but not their shape or the call rule | §9 states the block and the call rule; O181 (1) links to §9. Brief 2,496 words (main 2,498): cut a stage 1b statistic and a parenthetical in §1, and §9's sentence on stage 1b's open items, which plan step 2 lists among its duties (built) | fixed | fixed (delta 1) |
| Arch | N1 | `records.py` docstring said "no list call without T2", weaker than the code | Reworded: "a list call exactly under T2" | fixed | fixed (delta 1) |
| Arch | N2 | `Setting.view` unchecked until the first round | `Setting.__post_init__` refuses an unknown view (with Trust SF) | fixed | fixed (delta 1) |
| Arch | N3 | `records.py` imports the renderer's module for `VERSIONS` | Not folded: one constant import; a module for it would hold one line | rejected (author's reason) | rejected, accepted (delta 1): the renderer owns the view list |
| Arch | N4 | `mechanisms` is a dict, not a frozen dataclass | Not folded: the pipeline's other parts are dicts too | rejected (author's reason) | rejected, accepted (delta 1): `pipeline()` checks the block |
| Arch | N5 | `step4_dry_run.md` doesn't say its round text predates O183 | One sentence added, pointing to O183's hash | fixed | fixed (delta 1) |
| Arch | N6 | The plan cut step 1's "Reuses from 1b" list, not named in the change | Named here and in the hand-off: a word-budget cut of build history | fixed | fixed (delta 1) |
| Exec | S1 | The reader's cross-check is tested on one-sample files only (M3 survived) | `test_every_sample_is_held_to_the_mechanisms_not_only_the_first` | fixed | fixed (delta 1) |
| Exec | S2 | P and T1 would write their block by hand | As Arch S2 | deferred (step 5) | deferred (delta 1): trigger step 5's runner |
| Exec | N1 | `t3=1` untested (M1 survived) | Case added | fixed | fixed (delta 1) |
| Exec | N2 | A falsy view without T3 untested (M2 survived) | `""` and `false` cases added | fixed | fixed (delta 1) |
| Exec | N3 | Nothing shipped calls `pipeline()` or `t2.mechanisms`; step 5 didn't say its pipelines come from them | Plan step 5 names `t2.mechanisms` | fixed | fixed (delta 1) |
| Exec | N4 | An unknown view makes two calls before failing | As Arch N2 | fixed | fixed (delta 1) |
| Exec | N5 | The plan's cut not described | As Arch N6 | fixed | fixed (delta 1) |
| Exec | N6 | A T3 sample with M1 passed and no round is accepted by the reader | As Arch S1: the step 5 scorer refuses it | deferred (step 5) | deferred (delta 1): trigger step 5's scorer |
| Trust | SF | No writer-side check of the view | `Setting.__post_init__`, and `pipeline()` runs `check_mechanisms` on its block; both tested | fixed | fixed (delta 1) |
| Trust | N1 | `check_mechanisms_ran` docstring claimed it orders the calls | Reworded: the schedule check puts a list call first | fixed | fixed (delta 1) |
| Trust | N2 | The two-hash-seed round test ran `view-1` only | Parametrized over `view-1` and `view-1a` | fixed | fixed (delta 1) |

## Delta 1

The reader set every status above (`rulings_delta1.md`): 15 fixed, 3 deferred to step 5 and 2 rejections accepted.
It found no new blocker or should-fix, and it spot-checked four mutants, all red. Its three nits:

| Id | Finding | Fold | Author |
|---|---|---|---|
| D-N1 | The writer test's third case was refused for a missing key, not the flag | `"view": None` added, each case matched to its reason, a missing-key case added | fixed |
| D-N2 | `pipeline()` raises the reader's `FileRefused`, `Setting` raises `ValueError` | Not folded: the writer reuses the reader's one check, so its refusal is the reader's | rejected (author's reason) |
| D-N3 | `Setting` refuses an unknown view even with T3 off | Not folded: a setting names one view whatever it runs; harmless, as the reader says | rejected (author's reason) |

The delta fold is test-only, so the rounds stop here (charter: a delta round follows a code fold).
