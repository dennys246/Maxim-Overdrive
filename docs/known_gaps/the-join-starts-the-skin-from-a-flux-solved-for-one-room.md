---
version: 1
id: the-join-starts-the-skin-from-a-flux-solved-for-one-room
slug: the-join-starts-the-skin-from-a-flux-solved-for-one-room
title: A joining body's skin starts from an authored heat flux solved for one room, so its start depends on the room.
date: '2026-12-28'
kind: physics
gate: 'none: a validation miss (the join against how a living body enters a room); no red gate for it (owner, 2026-12-28, O291)'
closes_at: 'the join''s skin start (`docs/plans/checklists.md`), a design step after 5b PR (3b) with its own design review, which starts the join from an authored skin temperature or from the body''s own state in its room'
---
**A joining body's skin starts from an authored heat flux solved for one room, so its start depends on the room.** A
validation miss, tissue's: the join (`Tissue._step_body`, through `tissue.steady`) starts each skin node at the steady
temperature that balances warmth's authored `exchanges.skin.initial`, a heat flux per landing. The shipped value,
6.15839667 J/m², is the idle steady state's at one room, 20 °C air, the shipped standing posture and the shipped
convection. In another room the same flux balances another skin. From 15 to 25 °C air that skin is one a living body
can have (23.26 to 32.82 °C) and the core moves under a quantum (−0.61 to +0.44); by 28 °C it moves 3.01 quanta, and at
30 °C the join skin, 37.61 °C, is hotter than the 36.60 °C core (+5.55). A body walking in brings the skin it had.
Measured by the author on the shipped files, 1,000 ticks from the join (3b delta 11 Physics P11-1, Bio-faithful
SF11-1; delta 12 SF12-1, P12-2):

- **Air, the format's range 173.15 to 373.15 K:** at -20 °C, a -10.05 °C join skin and the core down 6.67 quanta of
  `core_temperature` (0.01 K each); at 40 °C, 47.20 °C and up 17.78; at 20 °C, the shipped, 28.04 °C and 3.2e-10 K.
  At -100 °C even ten times the shipped flux starts a 12.46 °C skin (down 1.95).
- **Posture, the radiating fraction at 20 °C air** (all secondhand: 0.70 Fanger 1970; 0.613 and 0.792 AIJ
  Transactions 388, a search summary): 0.613 (sideways sitting), 28.81 °C and up 0.095 quanta; 0.70 (seated), 28.22 °C
  and up 0.023; 0.792 (supine), 27.69 °C and down 0.045. Small, but present.

It is no trust-boundary gap: a body may enter each of those rooms. The fault is the quantity authored. The skin-initial
gap (`an-accepted-skin-initial-can-heat-or-cool-the-core`) judges its join skin at the reference air, 293.15 K, for
this reason.

**No red gate** for a validation miss (owner, 2026-12-28, O291). A cited bar on a living skin at the join, if one
exists, would gate it later; none is added here.

**Fix:** a separate design step with its own design review, not done in 3b: start the join from an authored skin
temperature, or from the body's own state in its room (its idle steady state solved there). It changes the warmth
format or the join's contract, so it is a design change (owner, 2026-12-28, O291).
