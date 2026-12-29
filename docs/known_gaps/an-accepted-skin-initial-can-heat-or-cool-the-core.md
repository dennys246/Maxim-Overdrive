---
version: 1
id: an-accepted-skin-initial-can-heat-or-cool-the-core
slug: an-accepted-skin-initial-can-heat-or-cool-the-core
title: An accepted warmth file's skin exchange initial can start the skin hot or cold and move the core.
date: '2026-12-28'
kind: trust boundary
gate: tests/test_warmth.py::test_a_core_under_an_accepted_skin_initial_moves_under_a_quantum
closes_at: 'the viability law''s design step (`docs/plans/checklists.md`, O291), which refuses at registration a skin exchange initial whose join skin at the reference air (293.15 K) no living body has, against a cited range'
---
**An accepted warmth file's skin exchange initial can start the skin hot or cold and move the core.** The warmth file
authors `exchanges.skin.initial`, the heat per m² each landing carries at the join, and the join starts each skin node
at its steady temperature for it. The world's build refuses only an initial that no skin between 0 and 10,000 K balances
(`Tissue.check_joins`), so it accepts one whose join skin no living body has, and that skin's heat or cold moves the
core. Found by delta 10 Trust; measured by the author on the shipped files, 1,000 ticks from the join at the reference
air, the shipped 293.15 K:

- **Ten times the shipped (61.58 J/m²):** a join skin of 87.47 °C; the core rises 643.52 quanta (0.01 K each).
- **1e4 J/m²:** 970.59 °C; up 15,827.29 quanta.
- **-50 J/m²:** -62.46 °C; down 36.44 quanta. A cold start is the same defect as a hot one.
- **The shipped file** (6.15839667 J/m², itself unsourced): 28.04 °C; 3.2e-10 K.

Physiological starts move the core too, and that is correct physics, not this gap: 12.3 J/m² (35.71 °C) up 2.92
quanta, 3 J/m² (23.96 °C) down 0.51, 0 (20.00 °C) down 1.00.

The join skin depends on the room too (delta 11 Physics P11-1, Bio-faithful SF11-1): the shipped initial at -20 °C air
starts a -10.05 °C skin (-6.67 quanta), at 40 °C a 47.20 °C one (+17.78), and the ten-times case at -100 °C a 12.46 °C
one (-1.95). So "a join skin no living body has" is judged at the reference air; the room dependence is a validation
miss of its own, `the-join-starts-the-skin-from-a-flux-solved-for-one-room`.

**The gate** fails while any case moves the core a quantum or more either way, or passes when registration or the
world's build refuses its file on `exchanges`, the field both the build's refusal and warmth's exchange check name.
Refusing one side alone leaves it red.

**Fix:** the viability law's design step refuses at registration an initial whose join skin no living body has,
against a cited range for the skin a living body can have at the join (owner, 2026-12-28, O291), never a narrower one:
bounds stay physical impossibility only (`docs/design/bodies.md` §8.1). The gate's cases (87 °C, 971 °C, -62 °C) sit
outside any living skin; the closer's margin file checks that they stay outside the cited range.
