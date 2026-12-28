---
version: 1
id: tissue-temperature-reads-a-slow-skin-node
slug: tissue-temperature-reads-a-slow-skin-node
title: tissue_temperature reads one node per skin column, about 20 times slower than the skin's surface under a flame.
date: '2026-12-24'
kind: physics
gate: 'none: a resolution choice of the one-node column (O277 C1), validated by no test yet'
closes_at: 'the three-layer column (sem_stimuli.md §3.1), whose surface node is the row''s site; before irradiance (6.1b) ships a flame''s flux to a body'
---
**tissue_temperature reads one node per skin column, about 20 times slower than the skin's surface under a
flame.** Tissue steps one node per `skin` point over the column's whole depth, and the row reads it at the column's
mean, 6.05 mm deep on the human (`sem_stimuli.md` §2.2), while nociceptors sit 20–570 µm deep (Tillman 1995, as
§1 cites). Derived from shipped values: the node's capacity per area is ρc × depth = 2.90 MJ/(m³·K) × 12.1 mm =
35,090 J/(m²·K), so under 10 kW/m² it rises 0.285 K/s, 0.85 K in 3 s. A semi-infinite skin surface under the same
flux rises 2q√(t/(π·kρc)): 18.9 K in 3 s, and 12 K (33 to 45 °C) in 1.2 s, with k = 0.37 W/(m·K) from memory,
unverified. So the row under-reads the surface by about 20× in the first seconds. No body absorbs a source's
flux until irradiance lands (O274, its strict red gate), so nothing reads the miss today; once it lands, a body
facing a flame would read a comfortable `tissue_temperature` for tens of seconds while real skin passes the pain
threshold in about a second, and an agent would learn that fire is slow to hurt. Found by 5b PR (3b)'s code round
(Bio-faithful BF3c-1), promised by round 1's BF-12.
