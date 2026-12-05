---
version: 1
id: 61
slug: a-fix-that-arrives-as-a-deprecation-keeps-a-strict-gate-red
title: A fix that arrives as a deprecation turns a strict gate red, not XPASS, and the gate can't tell that from the defect
date: '2026-12-05'
section: Working with Maxim
amended: []
---
**When an upstream change answers a gated defect by deprecating the API instead of fixing it, a strict red gate under
warnings-as-errors keeps failing, and its failure looks the same as the defect still being there.** *Evidence:* on
pymaxim 1.3.5, O75's OD-I3 and OD-I6 gates went `XPASS(strict)` as lesson 41 proved they would. OD-I1's gate, which
held `CostTracker.get_totals(now=0.0)`, stayed red. That was not because the defect remained: 1.3.5 drops the caller
clock from `CostTracker` by design (D-WC5, Maxim #1769) and warns on the keyword, and `filterwarnings = ["error"]`
turns the `DeprecationWarning` into an exception that isn't the gate's `raises=AssertionError`, so the gate
fails rather than flipping. Its stand-in failed the same way. Only reading the five sites
in the installed release (`phase1/lock-135`) showed the bar had become moot; O141 closed the row on that reading.

*Consequence:* when a lock move leaves a gate red, read the failure's exception before reading it as "not fixed yet":
a `DeprecationWarning` means upstream changed the contract, which needs an owner ruling on the row, not a wait for
another release. The release notes Overdrive reads for each move should list deprecations of any API a gate calls.
