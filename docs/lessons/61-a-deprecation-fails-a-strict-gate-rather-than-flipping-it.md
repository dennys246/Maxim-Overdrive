---
version: 1
id: 61
slug: a-deprecation-fails-a-strict-gate-rather-than-flipping-it
title: An upstream deprecation fails a strict gate rather than flipping it, and only the failure's reason tells moot from fixed
date: '2026-12-05'
section: Working with Maxim
amended: []
---
**When upstream answers a gated defect by deprecating the API rather than fixing it, a strict red gate with a narrow
`raises=` fails plainly: neither XFAIL, as it did while the defect stood, nor `XPASS(strict)`, as a fix makes it. Both
flips turn the suite red, so the reason is the only thing that says which happened.** *Evidence:* on pymaxim 1.3.5
(`phase1/lock-135`), O75's OD-I3 and OD-I6 gates went `XPASS(strict)` as lesson 41 proved they would. OD-I1's gate,
whose bar was `CostTracker.get_totals(now=0.0)`, also went red, but with a `DeprecationWarning` traceback: its setup's
`record(timestamp=1.0)` warns in 1.3.5 because `CostTracker` no longer takes a caller clock (D-WC5, Maxim #1769), and
`filterwarnings = ["error"]` makes the warning an exception that isn't the gate's `raises=AssertionError`. On 1.3.4 the
same gate was XFAIL and the suite green. So the narrow `raises=` (CLAUDE.md, B34) did its job: a wide one would have
counted the warning as the defect and kept the gate quietly XFAIL. Reading the five sites in the installed release
showed the bar had become moot, and O141 closed the row on that reading. Three reviewers in the step's round caught a
first draft of this lesson that said the gate couldn't tell the two apart.

*Consequence:* when a lock move turns a gate red, read the reason before acting. `XPASS(strict)` should mean fixed, once the bar
is read again in the release. Any other exception means the gate no longer reaches its bar: find out why. Here it was
upstream changing the contract the gate calls, which needed an owner ruling, not a wider `raises=` and not a wait for
another release; a gate's own precondition breaking is the other common cause.
