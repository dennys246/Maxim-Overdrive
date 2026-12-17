---
version: 1
id: B71
slug: the-corpus-test-is-one-test-no-worker-count-shortens
title: The corpus test is one test, which no number of workers shortens (velocity cuts, 2026-12-17)
date: '2026-12-17'
rule: Tests are deterministic and fast
lands_with: 'the corpus test is the longest in the --durations output of CI''s ubuntu 3.14 job by more than half again, or the corpus grows'
status: open
---
`tests/test_imagination_corpus.py::test_the_validator_gives_every_corpus_spec_the_verdict_place_gave` judges all
26,041 corpus calls as one test, and pytest-xdist can't finish a suite before its longest test. The owner deferred
the split (O188). Without coverage it takes 26–34 s: 14 s collecting the calls (mostly simcore's primitive reader) and
19 s judging them. On CI's 3.14 jobs it took 61 s (ubuntu), next to `test_lint_standards` at 65 s and `test_cross_tier`
at 52 s, so splitting it alone shortened no job. Splitting by each call's key makes every worker that runs a shard
collect all the calls again (+14 s of CPU per extra worker). Splitting by run file splits the collection too, but the
58 files overlap, so the shards judge 39,690 calls instead of 26,041. Either needs a version 2 fixture with a digest per
shard, derived in a run that first reproduces version 1's whole-corpus digest.
