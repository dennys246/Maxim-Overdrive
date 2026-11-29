---
version: 1
id: guest-text-carries-a-bounded-hidden-channel
slug: guest-text-carries-a-bounded-hidden-channel
title: Guest text carries a bounded hidden channel
date: '2026-11-28'
kind: trust boundary
gate: 'none: a bound limits the channel, no test can close it; O73 measures it'
closes_at: 'unscheduled: O73 leaves the cap for the owner to confirm or revisit; `docs/plans/checklists.md` step 7 names the trigger, the first guest text an NPC reads (`phase1/agents`)'
---
**Guest text carries a bounded hidden channel.** The text `player_text` lets pass can carry readings beyond its
letters: joiners between visible characters (O61), runs of up to two characters that draw nothing (O70), and
stacked marks up to O71's cap. "hi!" has at most about 2^551 readings on Python 3.12, and each further visible
character adds about 138 bits. O73 holds the bound, counted exactly over every reading, visible marks included,
so it limits all that rides beyond the letters. Tighter needs the script property (a mark matching its base's
script) or fewer marks, which real text refuses (Tibetan Sanskrit, pointed Hebrew).
