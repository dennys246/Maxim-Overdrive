---
version: 1
id: 48
slug: a-parked-branch-rots-gate-it-whenever-it-changes
title: "A parked branch rots: gate it whenever it changes, not only before hand-off"
date: '2026-11-28'
section: Game and general engineering
amended: []
---
**A branch waiting on another step stayed red for two days, and nothing saw it.** *Evidence:* on
`phase1/slice2-design`, `1107a36` (2026-11-25) added OD-C13 to OD-C16 to `docs/roadmap.md` without listing them in the
foundations plan, so `check_plan` failed from that commit on. The branch was parked behind step 4, and its next gate,
two days and about 30 commits later (2026-11-27), failed on it. `33b1755` fixed it, with a cut to keep the plan under
its 2,500-word budget. *Consequence:* after every commit a session makes to a parked branch, at least the fast lints
run (`lint_standards`, `check_plan`, which would have caught this one), and the full gate whenever it is next free. A
red found late is paid for by every commit stacked on it. That matters most on branches that wait for a merge order
(O79), since they are the ones nobody hands off for days.
