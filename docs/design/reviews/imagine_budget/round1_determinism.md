# Round 1, Determinism and replay lens

**Verdict: no BLOCKER and no SHOULD-FIX. Both golden breaks are named, minimal and correct; three NITs.**

Reviewed `git diff origin/main...phase1/imagine-budget` at 748baf9 (merge base cc227aa = origin/main).

## What was checked, and how

- **Golden breaks are named in the commits.** 8fd3045 names `tests/fixtures/formats/v0/intent_log_header.json`
  (regenerated) and announces the replay golden; 748baf9 names `tests/fixtures/replay/v0/alley.log`, the entry that
  moved (action limits v0 to v1, digest `940cdfed…` to `099745cb…`) and the recording method (sim_core.md §12).
- **Only the action limits entry differs, in both goldens.** Parsed both header lines at origin/main and at the head
  and diffed every leaf: the only differences are `content[3].version` 0 to 1 and `content[3].digest`. The `budget`
  member (`82d02eee…`), `registry`, `scene`, `config`, `laws`, `dx_um`, `sem` and the whole `environment` block are
  unchanged. Both headers are still c14n (sorted, compact). Both files keep their trailing newline.
- **Tick lines are byte-identical.** Lines 2–22 of `alley.log` equal origin/main's exactly (21 record and tick lines;
  14 `tick_digest`s). This is also what analysis predicts: the session holds one `imagine`, whose stage 2 now reads
  `world.limits.imagine` instead of `DEFAULT_BUDGET`, with equal values, and no tick digest member reads the budget.
- **The `budget` member keeps its form and value.** `Simulation.identity` still writes `digest(asdict(Budget))`,
  now of the world's; the data's values equal the old constant (`Budget.__post_init__` normalises through `BUDGET`,
  so `500` vs `500.0` can't move the digest), and the digest is unchanged in both goldens.
- **The new header is the world today's documents build.** Replaying the head's golden on this Mac (replay
  compares the header's world part before any bit-gated check) accepts the world; origin/main's golden and
  chemistry-v1's golden are both refused, `the replay's world is not the log's: content`. So the `099745cb…` digest
  is verified on a machine-independent path, and a stale header fails on every machine, not only on CI.
- **Restore and replay can't run under a budget other than the log's.** Replay refuses any world-part difference,
  `budget` and the action limits entry included. `restore(documents=)` refuses through `Identity.differences`
  (the action limits digest now covers the budget) and again through `inputs.limits != checkpoint.limits`
  (`ActionLimits` and `Budget` are frozen dataclasses with value equality). `restore` without documents takes both the
  limits and the identity from the same checkpoint. `test_a_checkpoint_refuses_documents_whose_budget_differs` holds
  the first path (its refusal comes from the identity diff, not the limits compare; both would fire).
- **The intent log's version should not move.** `INTENT_LOG` is still v0 and its header schema is unchanged; a
  content document's version is data inside an `ENTRY`, which the v0 reader already carries. A log naming action
  limits v0 still *reads*, so a bug report stays inspectable, and is refused only at replay, by `content_mismatch`,
  which is the designed behaviour (boundaries §6.3, O152 (1)). Bumping the log for a content change would force a
  migration of a held-by-others format for no change in form. The action limits format did bump (v0 refused by
  version), which is what "a format change that breaks one needs a migration or a version bump" asks.
- **The Docker recording claim is plausible.** The header's environment is byte-identical to origin/main's, which
  O153 (2) recorded in ubuntu:26.04: `machine` x86_64, `os` Linux-glibc-2.43, Python 3.12.16, numpy 2.5.5 and scipy
  1.18.1 (both equal `constraints/py3.12.txt`), `scipy-openblas 0.3.34.237.2`, and the same `cpu_features` digest
  (`93167bad…`, the emulated X86_V3 host). A Mac or a 24.04 recording could not produce this block. I did not rerun
  the container (no ubuntu:26.04 image here); CI's Linux job is the arbiter of the digests, and since the ticks are
  unchanged and analytically must be, a wrong recording could only show up there as an image mismatch.
- **No new nondeterminism.** `spikes/specgen/protocol.py::budget` is `@cache`d, but it caches a frozen `Budget` read
  from a data file the process doesn't change, and it is spike code outside the simulation. No module-level data read
  was added under `src/`; `tests/test_imagination.py::BUDGET` reads at import, in a test. The budget digest goes
  through c14n, which sorts keys, so dict order can't reach it. `limits.py` builds `ActionLimits` from the read
  document by fixed section order. Ran with `-p no:randomly`: `tests/test_replay.py`, `test_intent_log.py`,
  `test_formats.py`, `test_determinism.py` (2024 passed), plus the imagination, validation, act-validation, corpus
  and spike modules (`spikes/specgen/test_spike.py`, `tests/test_imagination_corpus.py`,
  `tests/test_lint_inputs_corpus.py`, `tests/test_imagination.py`, `tests/test_validation.py`,
  `tests/test_act_validation.py`: 830 passed, 2 skipped, 5 xfailed).
- **The merge hazard is handled.** chemistry-v1 (2f251dd) changes line 1 of both goldens, as this branch does, so
  whichever merges second gets a textual conflict on that line (the detector), and a wrong resolution is refused by
  the replay golden test on every machine (verified above with chemistry-v1's header). 748baf9 says the second to
  merge re-records both. `phase1/sem-5a` touches neither golden today (`git diff origin/main...phase1/sem-5a`), so
  the brief's premise that it regenerates them is not true of its tree yet; if its SEM slots or vocabulary later
  enter the header, the same conflict-plus-refusal holds.

## Findings

### D1 NIT: `tests/fixtures/replay/v0/alley.log` (commit 8fd3045): an intermediate commit is red

8fd3045 changes `data/world/actions.yaml` but leaves the replay golden's header at action limits v0, so
`tests/test_replay.py::test_the_committed_golden_replays_digest_for_digest_where_its_bits_match` is refused at that
commit on every machine. Failure scenario: a `git bisect` over a later regression lands on 8fd3045, sees an unrelated
red, and is misdirected. The gate runs only the head, so nothing catches this. Fix (unverified): none needed now; the
next time a content change and its golden re-record are split, squash them or say in the first commit that it is
red until the next. chemistry-v1 has the same shape (commits 1–4 red). Trigger: the author's call.

### D2 NIT: `src/simcore/core/simulation.py::Simulation.identity`: the budget is now digested twice in the header

The `budget` member digests `world.limits.imagine`; the `action limits` content entry digests the document it was
built from, which now contains the same values. Today they can't disagree for a world built by `from_documents`,
and replay compares both. But a `Checkpoint` carries `limits` and `named` separately and `Checkpoint.check` doesn't
hold one to the other. Failure scenario: step 9's save reads a checkpoint whose `limits.imagine` was edited but whose
`named` wasn't; `restore` without documents accepts it, and the next segment's header names a budget digest that
disagrees with its own action limits entry, so the log describes a world no documents build. This extended an
existing gap (the ignite and strike ceilings had it already) to the budget; it does not create one, and checkpoints
have no file format yet (O113). Fix (unverified): when step 9 gives checkpoints a format, cross-check `limits` against
`named`'s action limits entry on load, and at the intent log's next version bump consider dropping the redundant
`budget` member. Trigger: step 9 (save v0).

### D3 NIT: `data/world/actions.yaml`: the committed stage 1 spec-generator runs no longer score at the head

`spikes/specgen/runs/*.jsonl` record `data_sha256` of origin/main's `actions.yaml` (`b81c706f…`), and
`spikes/specgen/score.py::read_run` refuses a run "on other data than this tree's"; the file's sha is now
`a8767c34…`. Failure scenario: someone reruns stage 1's scoring at the head to reproduce a published number and is
refused. This is the spike's designed provenance rule (results are scored from their recorded commit, roadmap row
"Off the path"), and the corpus test holds every verdict equal, so nothing is lost; it is worth one line in the PR
description so the refusal isn't mistaken for a regression. Trigger: the author's call.

## Not findings

- `DEFAULT_BUDGET` surviving as a test-only copy does not touch replay: no `src/` reader remains, and
  `test_the_test_only_budget_is_the_game_datas` holds it equal to the data.
- `docs/roadmap.md` notes 5b will take action limits v2: another named break of both goldens, handled the same way.
