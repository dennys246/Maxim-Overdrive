---
version: 1
id: O102
slug: stage-1b-reads-the-contact-path-as-joined-parts
title: Stage 1b reads the base's contact path through overlap and side contacts (owner, 2026-11-30).
date: '2026-11-30'
who: owner
owner_section: []
---
**Stage 1b reads the base's contact path through overlap and side contacts (owner, 2026-11-30).** Stage 1b's step 5 previews `subcell_solids.md` §8.4's `parts_disconnected`, "a part with no contact path to the base", at fdbe02a. The build's review (round 1, Architecture A3) found two points §8.4 leaves open, each deciding step 5 verdicts and so C1 and H2's feedback; the owner ruled both. (1) Two parts that overlap count as joined on the path: one bad joint is one fault, `parts_overlap`, not also `parts_disconnected`. (2) Side contacts count: §8.4 reads §4.1's contact, which includes side faces; §8.1's bearing-only islands are statics, a later stage. The build's reading of §4.1 for a cylinder's curved side (the stretch of a face within the tolerance of the cylinder) is a mechanism §4.1's text forces, recorded beside these in `spikes/specgen1b/instrument.yaml`. All three are questions for S1's design when the S steps land, where `src/`'s `place` is cross-checked against stage 1b's verdicts (brief §8).
