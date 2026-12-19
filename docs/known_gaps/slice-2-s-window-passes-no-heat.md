---
version: 1
id: slice-2-s-window-passes-no-heat
slug: slice-2-s-window-passes-no-heat
title: Slice 2's window passes no heat, by radiation or by conduction.
date: '2026-12-17'
kind: physics
gate: 'none: a spike gap; tests/test_slice2_window.py holds the window opaque to the ray as designed'
closes_at: 'R5 (plan slice2.md S2-8): transmittance read per material; and step 10, which deletes the spike'
---
**Slice 2's window passes no heat, by radiation or by conduction.** The data center's wall holds 1.92 m² of glass (1.6 m
by 1.2 m) in the 0.4 m wooden wall. Radiation's line of sight treats glass as opaque (`los.PASSING`), so a fire in the
alley puts no radiant flux into the room through the window. Real float glass passes most of the visible flame band and
little of the infrared beyond about 3 µm. The room's air node (`room.py`) also takes no heat through the wall: the cells'
heat field ends at the wall's back face. A pane conducts far faster than 0.4 m of wood. With single glazing's U-value of
about 5.8 W/m²K and a 180 K difference (a 200 °C alley face, a 20 °C room), the pane passes about 2.0 kW. The rack heats
the room at 3 kW, and the fan's draw at the plume's 207 °C peak is about 94 kW (0.5 kg/s × 1005 J/kgK × 187 K). So with
the fan off, the room in slice 2 warms more slowly than one
behind a real window would, and fan-off is cheaper than it should be (week 3's tuning names it). Found by week 2's
review, round 1, Physics WP9. Closes when R5 reads transmittance per material and the room node takes a wall term, or
with the spike at step 10.
