---
version: 1
id: O140
slug: the-vendor-s-lines-are-redacted-too
title: The vendor's lines are redacted with the player's speech, and the committed logs are checked to hold only the placeholder (owner, 2026-12-05).
date: '2026-12-05'
who: owner
owner_section: []
---
**The vendor's lines are redacted with the player's speech, and the committed logs are checked to hold only the placeholder (owner, 2026-12-05).** O139 as merged (#105) redacted each `say` intent's text but not the vendor's lines, which the slice server logs too (`spikes/slice/slice_server/server.py`) and which can quote the player, since the vendor's prompts carry the player's words. Each vendor line's text (`{"line": {"text": …}}`) is now replaced the same way, with `x` repeated to the same length, and slice 2's exit test (`docs/plans/next_steps/slice2.md`) reads every committed log and fails on any `say` or line text that is not placeholder only, rather than trusting the `SHA256SUMS` alone, which would pass an unredacted copy. The owner ruled it first through session maxim-overdrive-28, which relayed it, then confirmed it directly in the session that carries the fix; O116 gives O119 to step 6a, so the owner chose O140, the next free id.
