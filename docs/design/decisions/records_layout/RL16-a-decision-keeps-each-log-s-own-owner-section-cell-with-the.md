---
version: 1
id: RL16
slug: a-decision-keeps-each-log-s-own-owner-section-cell-with-the
title: A decision keeps each log's own owner-section cell, with the document it was written against
date: '2026-11-28'
legacy:
  rows:
  - log: records_layout
    position: 16
who: owner
owner_section:
- log: records_layout
  path: docs/design/records_layout.md
  cell: '`records_layout.md` §4'
---
**A decision keeps each log's own owner-section cell, with the document it was written against** (step 4 round 1, W3). `owner_section` is a list of `{log, path, cell}`, so a cross-listed decision's cells survive the presentation commit and no log's table shows another log's bare section.
