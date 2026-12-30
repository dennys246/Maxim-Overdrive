---
version: 1
id: O293
slug: step-p-drops-pack-5
title: Step P drops pack 5; p4-b3 stays the arm (owner, 2026-12-29).
date: '2026-12-29'
who: owner
owner_section: []
---
**Step P drops pack 5; `p4-b3` stays the arm (owner, 2026-12-29).** The owner's words: "drop pack 5, it lost the
drawers and cabinets". The brief's keep rule (§7) keeps a pack only if its yes rate isn't lower and its objects look
better; pack 5 failed the first, 14/40 against pack 4's 18/40 over P-b01 and P-b02.

**The blind panel.** The owner judged the panel's 30 rows (10 prompts at 3 seeds) on `judgepage.py`'s page, with
neither pipeline named, and saved `spikes/specgen1c/runs/panel/judgements.jsonl` (blinding
`sha256:6448c77a…ffcf714`). Decoded: pack 5 better 12, pack 4 better 9, same 5, both bad 4. On the 23 rows where both
made an object it is 7 to 7, with 5 same and 4 both bad; every other row went to the pack that made one, and pack 4
failed to make one five times to pack 5's twice (25 objects against 28). Pack 5's lead is its failure count. One
note (m23 at seed 1) names the sides the other way round from the decode; its verdict matches the decode.

**The chains.** `chains.py` read every attempt of both panel runs again as the scorer checks one:
- f44, the filing cabinet: pack 5's objects have a median 6 primitives against pack 4's 10 at the same 1.20 m, and
  name one or two drawers where pack 4 names three. The author first told the owner pack 5 kept its drawers and only
  drew them badly; the counts say it planned fewer, so the owner's reason holds.
- Overlapping parts is both packs' main fault (in 31 of 88 attempts and 41 of 94), and the feedback rarely clears
  it: 2 of 15 and 8 of 26 next attempts that reached the overlap check. The round-1 review found the first count
  (11/24, 17/35, "about half") also took a retry stopped by a plan fault, before the check, as cleared.
- Retries don't shrink objects in general: the median last-to-first ratio is 1.00 in primitives and height for both.

**What it changes.** The next pack starts from pack 4. Its first target is the overlap feedback, which mostly fails, not
the pack's wording. Pack 5's "add only what the object needs" is not carried forward.
