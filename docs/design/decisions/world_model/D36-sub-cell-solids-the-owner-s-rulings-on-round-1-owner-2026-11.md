---
version: 1
id: D36
slug: sub-cell-solids-the-owner-s-rulings-on-round-1-owner-2026-11
title: 'Sub-cell solids: the owner''s rulings on round 1 (owner, 2026-11-22).'
date: '2026-11-22'
legacy:
  rows:
  - log: world_model
    position: 17
who: owner
owner_section:
- log: world_model
  path: docs/design/world_model.md
  cell: refines D33–D35
---
**Sub-cell solids: the owner's rulings on round 1 (owner, 2026-11-22).** D31–D35 arrive with PR #42. On `subcell_solids.md` round 1 (`reviews/subcell_solids/`), the owner accepted the author's seven recommendations: (1) a part is attached if it touches the supported set on any face; only bearing contacts carry load; side contacts carrying no load is a Known gap; "loose" means nothing more before D32. (2) NPC quantities stay on cells; object readings get new names on a lab-only surface. (3) Refusal codes never reveal the representation: existing codes are reused, each code is classed a spec fault or a world outcome, world outcomes are never fed back to a generator, and `ignite` gets no row (`kindle` covers objects). (4) One tagged spec v1 and one set of codes with fuel, which revises `fire_solid.md` §1.3, §2, §5.2 and §5.3 before 6.0a. (5) Load is statics: a vertical translation and two tilts per part, compression-only contacts by a deterministic active set, cell regions as loads and supports, a direct solver per anchored island in a fixed order, and non-finite results a defined outcome. (6) Each law's outcome is stated on both sides of the threshold; every difference is a strict red gate and a Known gap with numbers, closed in a named step. (7) Loose parts hold in place until D32 behind a red gate that no NPC perception or learning bar depends on; structural wood burns from step 6.2; spec v1 refuses overlapping parts, with a v0 migration.
