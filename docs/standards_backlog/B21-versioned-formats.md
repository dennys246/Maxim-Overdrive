---
version: 1
id: B21
slug: versioned-formats
title: Versioned formats
date: unknown
rule: Versioned formats
lands_with: '**done** (the owner''s decision, 2026-11-17)'
status: done
done_in: the owner's decision, 2026-11-17
---
Rig, material and scene files carry a `version`, and their readers refuse one they don't know, as `data/world/actions.yaml` already did. One check runs before the keys (`checks.format_version`, since step 3b part b `schema.read_version` inside each format's one reader, `schema.Format.read`), so a newer file is refused for its version rather than for the fields it added; `true`, `0.0` and a missing version are refused. Tested in `tests/test_formats.py` (every format, every bad version, generated) and `tests/test_validation.py` (every shipped file at its format's current version). Wire and save formats stay with B3 and B4.
