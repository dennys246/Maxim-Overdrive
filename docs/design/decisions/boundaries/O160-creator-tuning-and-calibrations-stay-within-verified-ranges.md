---
version: 1
id: O160
slug: creator-tuning-and-calibrations-stay-within-verified-ranges
title: "A creator's tuning and a creator world's content calibrations stay within engine-verified ranges (owner, 2026-12-11)."
date: '2026-12-11'
who: owner
owner_section: []
---
**A creator's tuning and a creator world's content calibrations stay within engine-verified ranges (owner,
2026-12-11).** Source: `docs/plans/creator_content_note.md` Q3, CC2 and CC6. The cross-tier gate runs only in this
repository's CI, so a value a creator sets could sit in a band where grids disagree on an outcome class. Each
mechanism and each calibration ships with the ranges its cross-tier tests cover with outcome margin, and the host's
loader refuses a value outside them. This answers the creator-content review's open BLOCKER A1
(`reviews/creator_content/README.md`). The range format and the loader's gate are the mechanism catalogue's design and
the material table's next version (`boundaries.md` §8.2's owner).
