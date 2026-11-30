---
version: 1
id: O100
slug: stage-1b-retires-the-svg-renderer-the-3d-page-is-the-only
title: Stage 1b retires the sheet's SVG renderer; the 3D page is the only labelling instrument (owner, 2026-11-29).
date: '2026-11-29'
who: owner
owner_section: []
---
**Stage 1b retires the sheet's SVG renderer; the 3D page is the only labelling instrument (owner, 2026-11-29).** `spikes/specgen/labelling.py::svg` paints the isometric view's parts in centroid order, so 135 of 218 stage 1 items showed pixels of the wrong part (O98). The renderer is retired, not repaired: stage 1b's labelling sets write no SVG renders, and its labels are given only on the 3D page (`stage1b_plan.md` §5). Stage 1's frozen code stays as its record, since stage 1's sheet was drawn by it; the retirement is stage 1b's code, built by stage 1b's session (`docs/plans/checklists.md`, "Spec generator stage 1b"). The rejected alternative was to fix the painter's order in the SVGs and keep two instruments.
