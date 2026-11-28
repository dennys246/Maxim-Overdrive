---
version: 1
id: B41
slug: client-standards-an-upgrade-is-its-own-branch-visuals-the
title: Client standards (an upgrade is its own branch; visuals the same apart from detail)
date: unknown
rule: Client standards (an upgrade is its own branch; visuals the same apart from detail)
lands_with: before step 8 closes, ahead of the scenario goldens
status: unknown
---
Godot 4.7.2's Compatibility renderer drew one background colour, `Color(0.03, 0.035, 0.05)`, as (7, 9, 12) with glow off, (28, 34, 50) with glow on and (1, 2, 7) at render scale 0.5 (measured on the M2; the same pattern under llvmpipe), so the night is black (B40). Owner priority (2026-11-21): settle whether it is an engine bug before anything is filed. Search Godot's issue tracker; build a minimal reproduction outside the repo; confirm it on the Mac and in the golden image, on 4.7.2 and the newest 4.x; then file (text and reproduction shown to the owner first, nothing posted without the owner's go), record it as expected behaviour, or note a version fix in B26.
