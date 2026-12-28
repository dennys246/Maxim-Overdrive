---
version: 1
id: an-accepted-room-exchange-can-heat-the-core
slug: an-accepted-room-exchange-can-heat-the-core
title: An accepted tissue or archetype file can cut the skin off from the room and heat the core.
date: '2026-12-28'
kind: trust boundary
gate: tests/test_warmth.py::test_a_core_under_an_accepted_room_exchange_rises_under_a_quantum
closes_at: 'the viability law''s design step (`docs/plans/checklists.md`, O291), which refuses at registration each room-side factor of the skin''s exchange below a cited value: the convection coefficient against heat-transfer sources, the skin''s emissivity and radiating fraction against skin optics'
---
**An accepted tissue or archetype file can cut the skin off from the room and heat the core.** The tissue format accepts
any `h_c_w_m2_k` above 0 (`reservoir.py`), the archetype format any `skin_emissivity` and `radiating_fraction` above 0
(`spec.py`): values no body has. The join starts the skin at its steady temperature for the authored heat flux, so a cut
room starts it hot, and that heat flows into the core: injected at the join, not kept metabolism. Measured by the author
on the shipped files, 1,000 ticks from the join at the shipped air, 293.15 K (3b delta 9 Physics P9-2; delta 10 Physics
P10-1, Bio-faithful SF10-1, Trust SF1):

- **h_c and the skin's emissivity both 1e-3:** join skin 829.00 °C, 56.43 MJ above the shipped join's in the
  skin's 70,456 J/K; the core rises 146.71 K.
- **Both 1e-6:** join skin 5,937.30 °C; the core rises 1,108.51 K.
- **The emissivity alone, or the radiating fraction alone, 1e-300:** 6.2 quanta.
- **h_c 1e-6 at a living posture's radiating fraction:** seated, 0.70 (Fanger 1970, secondhand), 1.51 quanta; the lowest
  found, 0.613, sideways sitting (AIJ Transactions 388, secondhand), 4.08. At the shipped, cited h_c (3.4, de Dear's
  still air) they rise 0.023 and 0.095: a physiological room that moves the core is correct physics, not this gap.
- **The shipped files:** a join skin of 28.04 °C; 0.0 quanta.

At the shipped optics a tiny h_c is the convection gap's (`an-accepted-convection-coefficient-crashes-the-join`). The
skin-area case stays in the cut-off gap.

**The gate** passes when every case rises under a quantum (0.01 K), or when registration or the world's build refuses
its file on a room field; a format reader's refusal names none and reads red. Both postures are cases, so an optics
floor cited at 0.70 leaves one only an h_c refusal meets; the case values must stay at or above the optics floors the
closer cites. The bar sees only the heat the join injects: a join starting the skin no warmer than the shipped one flips
it with the room still cut (delta 10 Executor SF1), so the viability step's margin file holds the room factors whatever
the join does.

**Fix:** the viability law's design step refuses at registration each room-side factor below a cited value: h_c from
heat-transfer sources, the emissivity and radiating fraction from skin optics (O291, extending O289's list). Bounds stay
physical impossibility only (`docs/design/bodies.md` §8.1).
