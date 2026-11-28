---
version: 1
id: B34
slug: testing-strict-red-gates
title: 'Testing: strict red gates'
date: unknown
rule: 'Testing: strict red gates'
lands_with: open
status: open
---
Every `xfail` in `tests/` passes `raises=` with an exception type narrower than `Exception`, and none passes `strict=False` (a marker's `strict=False` overrides the ini's `xfail_strict`, which is all the cited test checks). A check extends `tests/test_tooling_config.py::test_red_gates_are_strict_and_warnings_are_errors` to read each marker's keywords from the AST (the SEM design's final round, Executor S-F5: a strict xfail without `raises=` reports a missing module as xfailed; owner, 2026-11-21)
