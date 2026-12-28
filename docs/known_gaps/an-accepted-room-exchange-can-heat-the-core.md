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
**An accepted tissue or archetype file can cut the skin off from the room and heat the core.** The skin loses heat to
the room as h_c·(T − T_air) + ε·σ·(T⁴ − T_air⁴), with ε the archetype's `skin_emissivity` times its
`radiating_fraction` (`tissue.py`). The tissue format accepts any `h_c_w_m2_k` above 0 (`reservoir.py`) and the
archetype format any `skin_emissivity` and `radiating_fraction` above 0 (`spec.py`), values no body in any room has.
The join starts each skin node at its steady temperature for the authored heat flux, so a cut room starts the skin hot,
and that heat flows into the core: injected at the join, not kept metabolism. Measured by the author on the shipped
files, 1,000 ticks from the join at the shipped air, 293.15 K (3b delta 9 Physics P9-2, and the author's rerun):

- **h_c and the skin's emissivity both 1e-3:** a join skin of 829.00 °C, 56.43 MJ above the shipped join's in the
  skin's 70,456 J/K; the core rises 146.71 K, the skin falls to 449.1 °C.
- **Both 1e-6:** a join skin of 5,937.30 °C; the core rises 1,108.51 K.
- **The skin's emissivity alone, or the radiating fraction alone, 1e-300:** a join skin of 38.11 °C; the core rises
  6.2 quanta of `core_temperature` (0.01 K each).
- **The shipped files:** a join skin of 28.04 °C; the core rises 0.0 quanta.

A tiny h_c alone is the convection gap's (`an-accepted-convection-coefficient-crashes-the-join`): at or below about
6e-9 the join crashes, and at 1e-6 the core rises 0.75 quanta, under this gap's bar. The skin-area case stays in the
cut-off gap (`an-accepted-warmth-file-can-cut-the-core-off-from-the-skin`).

**The gate** fails while any case's core rises a quantum or more, or passes when registration or the world's build
refuses its file on one of the room's three fields. A refusal in the tissue or archetype format names no field and
reads red, as for the area. No case can demand the h_c floor by its symptom: refusing the emissivity and the radiating
fraction alone flips the gate. The floor is held by the closer's margin file (`docs/plans/checklists.md`, the viability
law).

**Fix:** the viability law's design step refuses at registration each room-side factor below a cited value: h_c from
heat-transfer sources, the emissivity and radiating fraction from skin optics (owner, 2026-12-28, O291, which extends
O289's refusal list). Bounds stay physical impossibility only (`docs/design/bodies.md` §8.1).
