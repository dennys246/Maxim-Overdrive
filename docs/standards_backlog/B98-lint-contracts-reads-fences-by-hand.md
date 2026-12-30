---
version: 1
id: B98
slug: lint-contracts-reads-fences-by-hand
title: lint_contracts reads code fences by hand
date: '2026-12-29'
rule: One owner per contract
lands_with: the next change to scripts/lint_contracts.py's block or marker scan
status: open
---
`scripts/lint_contracts.py::check_contracts` finds a fence by a line that starts with three backticks, twice (its
block scan and its marker scan), so it reads a `~~~` fence, a fence indented one to three spaces, a fence closed by a
longer run and a fence in a list item otherwise than CommonMark does, and design documents hold such fences. A
contract or table inside one can be read as shown, or one shown can be skipped. `lint_guards` and `lint_markers` read
Markdown through markdown-it (`lint_markers.MARKDOWN`); `lint_contracts` should too. Moving it changes how every design
document is read, so it lands with its own next change, not as a side effect of another branch (agents_md delta 3,
A2-4, all four readers). With that third reader, `MARKDOWN` moves from `lint_markers` to a module of its own, so a
change made for one check can't silently change what another reads (delta 4, Architecture).
