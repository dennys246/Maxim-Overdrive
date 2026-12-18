# PR (1)'s fold: what changed for each finding

Round 1 read `9ae4edc`. Six lenses: Executor, Architecture, Wire integrity, Trust boundary, Physics and resolution,
Bio-faithful integration. The fold is the commit after it. The owner ruled four findings, recorded as O214. Every status below
is **the author's proposal**: the delta round's reviewers set each one from the tree (O25).

## Blockers

| Finding | Change | Proposed |
|---|---|---|
| Exec B1, Arch A1, Wire B1: `fields.md` stale | regenerated, after the unit vocabulary closed (below) | fixed |
| Physics B1, Arch A6: reach from round numbers | O214 R1. The arm is ANSUR II D34 (acromion to grip centre, 662.7 mm). The standing lean is Duncan et al. (1990), 425 mm, through a secondary source. The crouch's lean and drop stay `[engineering]`. The Known gap `the-human-archetypes-lean-and-crouch-are-not-from-cited-data` names each with its numbers. The checklist item stays open. | fixed (the claim); the data's gap is open by ruling |

## Should-fix

| Finding | Change | Proposed |
|---|---|---|
| Arch A2, Wire S1, S2: the vocabulary isn't closed | O214 R3. `fields.UNITS` holds every unit any format, the wire catalogue and the frame quantities name. `degC` and `C` become `celsius`, and `flag` gives way to the bridge's `bool`. `test_formats.py` holds every format's annotations and both lists to it. A `Unit` converter replaces `Choice(tuple(UNITS))`, so a new unit changes no format's schema line. | fixed |
| Arch A3, Wire S5: `items` on the core surface | O214 R4. The module is `item_types` (formats only), and §7.3's line names it. The live item table goes to a module the gates may not import (PR 2). | fixed |
| Arch A4: `body-protected` before `store.py` | kept: O201 R4, an owner ruling, puts it in PR (1). PR 2 adds `inputs` to its importers if the core reads archetypes there. | rejected (O201 R4) |
| Arch A5, Trust S2: u16 against §7.1's u8 | `MAX_ITEM_TYPES` is 255. The index refuses a 256th line; tested. | fixed |
| Arch A7, Physics SF2, Trust N4: points outside the cylinder | the loader refuses a point outside the radius or the height, or below the floor (`_inside_the_cylinder`). Each arm segment's axis now sits its radius inside the acromion. The Known gap names the bideltoid's 509 mm. | fixed |
| Arch A8: join posture only in a docstring | `bodies.md` §3.2 says a body joins in the first posture (word count unchanged) | fixed |
| Arch A9: no per-store rate | each store has its own `params` | fixed |
| Arch A10: §3.2 step, §8.2 cadence | §3.2 says speed loaded as a step; §8.2 says seconds | fixed |
| Wire S3: posture order not digested | postures are a list with names. A posture named twice is refused. | fixed |
| Wire S4: two version sources for the instance | deferred to PR 2, before join lines get golden fixtures (checklist "Step 5b"). The test docstring no longer claims it. | deferred |
| Wire S6: content/ loads in no test | `test_every_shipped_body_and_item_file_loads_at_its_formats_current_version` | fixed |
| Trust S1: builders marked "meets" | `BodyInstance.read` reads its own document. The other builders' rows say "no input", as `RigProfile.from_document`'s does. | fixed |
| Trust S3: wire scale overflow | `_scale` refuses bounds or a range that leaves the i32 at its scale | fixed |
| Trust S4: `Refused.field` carried input | `types` for the index; none for the directory, with the name kept in the message | fixed |
| Trust S5: repeat refused `out_of_range` | `duplicate_key`, split from the bounds check | fixed |
| Trust S6: instance stores not held to the registry | deferred to PR 3's registry (checklist) | deferred |
| Exec S1–S4: plants that stayed green | edge, band top, initial below, rescale: each tested, each plant red (commit message) | fixed |
| Physics SF1: arm length | D34, grip centre (R1 above) | fixed |
| Physics SF3: unmarked offsets | each is a named `[engineering]` constant | fixed |
| Physics SF4: 84.6 kg area, 70 kg store | deferred to PR 3 (checklist) | deferred |
| Bio SF-1: effectors in the hand-off | O214 R2: each effector has a per-archetype `initial` | fixed |
| Bio SF-2: stand-in and plant in one map | a separate `stand_in` map, ANALOG. The test that no plant law reads it is PR 3's (checklist). | fixed (shape); test deferred |
| Bio SF-3: bands are cues only | said at `NEED_FILE` and `Band`. The test is PR 3's (checklist). | fixed (statement); test deferred |

## Nits

| Finding | Change | Proposed |
|---|---|---|
| Arch N1: `spec.py` size | split into `body/archetype.py` and `body/need_files.py`, with `body.spec` the one surface module re-exporting both | fixed |
| Arch N2: law name and version twice | the registering module checks them (PR 3) | deferred |
| Arch N3, Trust N2: `_stem` | one rule, `_DATA_FILE`, for single files and directories | fixed |
| Arch N4: raw effectors and bands | typed `Effector`, `Band` | fixed |
| Arch N5: `"-"` admitted as a consumable's unit | open: the registering module's (PR 3) | deferred |
| Exec N1: `per_act == capacity` | tested, kept | fixed |
| Exec N2: sorting untested | tested; plant red | fixed |
| Exec N3: rounding untested | tested (1.4995 m/s gives 150 mm) | fixed |
| Exec N4, Wire N3: index read first; `MAX_RECIPES` | listed and counted first, at 255 types and the index | fixed |
| Trust N1: refusals without a field | each names its field | fixed |
| Trust N3: the radius message | "rounds to under 1 mm" | fixed |
| Trust N5: cadence not whole ticks | PR 3's registration (checklist) | deferred |
| Trust N6: `tick_us` unchecked | a `ValueError` for a caller's bad tick | fixed |
| Wire N1: the fuzz omits the new loaders | added, and to the section test | fixed |
| Wire N2: "a item type" | the article follows the noun | fixed |
| Physics N1, N4, N6 | named in the generator | fixed |
| Physics N2, N3, N5 | head top at stature, ears at the tragion; buttock depth; the lower thigh's girth | fixed |
| Physics N7, N8 | the depths and the walk stay "to verify" for PR 3's validation | deferred |
| Physics N9 | as A10 | fixed |
| Physics notes 1, 2 | in the checklist, with their triggers | deferred |
| Bio N-1 | the effector schema says whole-body is ANALOG | fixed |
| Bio N-2 | PR 3 (checklist) | deferred |
| Bio N-3 | the reserved reason text says what regulation waits on | fixed |

## The delta round, and its fold

The delta round read `aa3f405` (the fold merged with `main`): `delta_<lens>.md`, verbatim. It set round 1's statuses
from the tree. Every round-1 row above is **fixed** or **deferred** as proposed except these, which the delta set
**open**: Exec N2 (half: `BodyInstance.read`'s sort), Arch N2 and N5 (no tracked trigger), Physics SF3 (five bare
literals), Wire N1 (`load_item_types` in no fuzz), Bio N-1 (whole-body effectors unlabelled at the contract) and Bio
N-3 (a), the fixed-envelope gap. Arch N1's facade was a defect (below). The owner ruled five delta findings (O214
R5–R9). The fold is the commit after `aa3f405`; no round follows it (O201 R4), so each status below is **the author's**.

| Finding | Change | Author's status |
|---|---|---|
| Arch D1: the registry digest moved | O214 R5: `degC` stays until PR (2), under a `TEMPORARY(phase1/bodies)` marker the roadmap's 5b row lists | fixed |
| the ownership scan: `body.spec` a facade | O214 R6: `body/spec.py` holds the archetype and the instance, `body/need_files.py` the need files; both on the surface; §7.1, §7.3 name both, `need_files` above `spec` in `body-layers` (Arch S1) | fixed |
| Wire W1: chemistry test red | selects `celsius` | fixed |
| Wire W2: `flag` dropped unruled | O214 R7: `flag` kept; the frames' `breached` is `flag` | fixed |
| lint_gates: uncoded `ValueError` | a bad tick is a `TypeError`, a caller's error | fixed |
| Physics S1: one sphere overhead | O214 R8: the Known gap gives the numbers (2.527 m against about 2.14 m; behind the shoulder); PR 2 rules the shape | deferred |
| Physics S2: arm inside the trunk, gap 10× low | O214 R9: each segment's outer face on the cylinder; overlap 8 and 11 mm, in the gap | fixed |
| Physics SF3 (the rest), N1, N2, N3 | five constants named; the thigh's girth named `[engineering]`; the lean a mean from another population; N7, N8 on the checklist | fixed |
| Bio SF-A | `bodies.md` §8.2 lists the effector's initial; O214's owner section adds it; D-BF4 cites R2 and keeps the residual | fixed |
| Bio SF-B, Exec X2 | `initial: []` refused; every joining archetype covered: checklist, PR 3's registry | fixed (empty); deferred (coverage) |
| Bio N-1, NIT-1, NIT-2, NIT-3 | §3.1 says per body is ANALOG; the gap names the fixed envelope; a name in both maps refused; the reserved reason names M20 | fixed |
| Exec X1, X3, X4, X6 | 255 types load; the instance sort, 64-character names and two exact ties tested; each plant red | fixed |
| Exec X5, Arch N-d | `test_item_types.py` and `item_types.py` named; the UNITS comment names `test_formats.py` | fixed |
| Wire N1 (round 1) | the item directory joins both fuzzes, through a type file and its index | fixed |
| Wire N2 | the snapshot comment: annotations need no bump, and `UNITS` only grows | fixed |
| Trust nits 1, 2 | the docstring says what holds; the message uses `what` | fixed |
| Arch N2, N5, N-b; Trust N3 | checklist rows with triggers (PR 2, PR 3) | deferred |
| Arch N-a, N-c | §7.3's cell says PR (1); §8.2 says "in seconds, a whole number of ticks" | fixed |
