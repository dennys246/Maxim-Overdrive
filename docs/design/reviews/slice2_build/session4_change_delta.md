# Slice 2, session 4's change: delta review

Lenses: Executor, Client and rendering, Wire integrity, Records. One reviewer read the diff `6856621..55b3d8e` (the
two new redacted logs excluded as data) on an export of `55b3d8e` without the sealed set, 2026-12-18. The reviewer's
report, condensed; its numbers are as the reviewer gave them.

**Verdict: no BLOCKER, no SHOULD-FIX, two NITs.**

What the reviewer ran:
- Godot 4.7.2, headless, on a fresh scratch copy under the spike's `project.godot` (incompatible ternary, unsafe and
  untyped warnings are errors): `main.gd` checks clean; a planted `shown = 5 if ...` is caught. A probe of the label's
  expression: `"fan_on"` gives "AI heard you: turn the fan on"; null, a missing key, `"crate"` and `3` give "AI heard
  you (no action asked)". An unknown act string would show as no action asked, held off by the test that holds
  `HEARD_AS`'s keys to `ai.REQUESTS`, and the server sends a member of that set or None.
- The old label put back: both new tests red; restored, green.
- Wire: `server.py::_tell_heard` sends `act` as `heard.ask.act` or None; the client writes only the label and its
  event list. Client only, as claimed.
- Records: `SHA256SUMS` checks for all three logs. Every say text, spoken line and reason in them is placeholder only
  (counted, never printed); the free text left is the authored `meta.data`; no home path. Session 3's acts agree with
  `session3.md`. The split lost nothing: three removed lines don't reappear verbatim, each an intended edit. No
  `playtests.md` citation is left in the spike's code. `session4.md` and tuning row 4 don't overclaim.

| # | Finding | Status |
|---|---|---|
| 1 | the label's tests read `main.gd`'s source, so a later line overwriting `shown` ships a wrong label green (planted: both passed) | left (author's status): the known gap B62, which `session4.md` cites; the reviewer proposed no fix for the spike |
| 2 | `session4.md`'s "two planted type errors" can't be checked from the tree | fixed (author's status): it names both plants |

The fix to 2 was not read by a reviewer.
