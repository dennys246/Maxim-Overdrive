# O25 status check, 5b PR (3b) fold 2: Bio-faithful integration (delta findings N1 to N8)

Read at the fold's tree: `bodies.md` §8.2 (effectors and exchanges bullets) and §11 (Validation); `sem_stimuli.md`
§2.2, :109 and :497; O277 (C1 to C7, amendment 6), O278 (amendment 2), O279; both Known gaps
(`warmth-s-unsourced-body-values`, `sweat-evaporates-whatever-the-air-holds`); lesson 99; `checklists.md` "Warmth's
plant" (:160 to :200), "The core and thermoregulation" (:1033 to :1044) and "Warmth's stand-in reads through the rows"
(:1008 to :1011); tile §2.1 (`tile_and_client.md` :106 to :107); roadmap OD-C12. The author's statuses are fold.md's
last table. No tests run, no git, no network.

## Statuses (reviewer-set)

| Finding | My status | Author's | Evidence read |
|---|---|---|---|
| N1 (SHOULD-FIX) stand-in reads "through the rows' pooling, units and rounding", none of which exists at 3b | **fixed in part; the pooled read deferred; one residual open** | fixed in part (Q-B) | Rounding: fixed. Checklist :177 to :182: "3b freezes `tissue_temperature`'s valid range and rounding … derived from the skin solve's error at the step, written before measuring", and "3b freezes `core_temperature`'s valid range and rounding likewise" (O278 amendment 2, owner 2026-12-24). Timing: fixed, O277 C7 "reading rows one tick late as an agent does (amendment 6, Q-B)", with a plant (":174 a same-tick read goes red"). Pooled read: deferred, named, with reason and trigger. Checklist :175 to :177: "its read through the rows' pooling, units and rounding is a strict red gate … `raises=` narrower than a missing module, flipped by 'The SEM stimulus laws' row below". Row :1008 to :1011: "when `core/stimuli/reduce.py` pools `thermo_skin` and `core_temperature` has its rounding, the stand-in reads both through the rows' pooling … and 3b's strict red gate on that read flips and is removed; until then `bodies.md` §8.2's M20 promise ('moves into Maxim unchanged') is pending, not met." Residual, open and small: nothing says an agent's binding table must carry a whole-body `thermo_skin` area-mean binding at M20. Without it, Maxim gets regional rows (sem_stimuli §3.3) and can't rebuild the stand-in's input. The row presupposes that binding but doesn't require it. |
| N2 (SHOULD-FIX) radiation gap has no number | **fixed** | fixed | Gap :19 to :23: "6.16 at 25 °C air, 1.30× to 1.37× de Dear's, about 52 W too much loss at 15 °C". Checklist :193 to :195: "tolerance derived from de Dear's scatter before measuring … a Known gap if it misses (predicted 1.30–1.37×)". The tolerance mechanism is deferred to the build, as I asked. |
| N3 (SHOULD-FIX) sweat gap: no checklist line, two claims unmarked | **fixed** | fixed | Checklist :195 to :196: "The sweat gap's number: the commanded latent loss against E_max at 100% relative humidity at the stand-in's set points (delta Bio-faithful N3)". Gap: "caps evaporation at E_max (**M**, from memory, unread at the source)" and "would learn, as a prediction with no NPC run behind it yet". |
| N4 (NIT) tick-rate sampling vs D14 not named ANALOG | **deferred** (accepted) | deferred to the build | Checklist :198 to :199: "the stand-in sampling every tick where Maxim under D14 acts at the cognition rate, named an ANALOG beside the read rule (Bio-faithful N4)". Trigger: 3b's build of the stand-in, in that item. §8.2 doesn't carry it yet. That is acceptable for a NIT, and the row's "pending, not met" already keeps the "unchanged" claim from standing alone. |
| N5 (NIT) checklist :985 restates the old form | **fixed** | fixed | Checklist :1039: "set points, two-node effector commands (O277 C7) within those ranges". |
| N6 (NIT) tile's undefined **S** | **fixed** | fixed | Tile :107: "Steketee 1973 (secondhand)". |
| N7 (NIT) per-point convection validates a copied input | **fixed** | fixed | §11 :400 to :402: "on outcomes, never on an input copied from its source … per-point convection against de Dear's per-segment values". It now names a regional comparison, which is an outcome check. See the build line on read depth. |
| N8 (NIT) lesson 99's 353 W uses unsourced full-area radiation | **fixed** | fixed | Lesson 99 :14: "1.6× (566 W against 353 W, derived, both with full-area radiation, itself unsourced, O279)". |

Counts: 6 fixed, 1 deferred (N4), 1 fixed in part with its remainder deferred and one small residual open (N1). None
rejected.

## Is the M20 promise kept visibly pending (N1)?

Yes, with one caveat.
- The promise is in three places a builder and a test run will meet:
  - the 3b strict red gate, whose reason names the step that flips it;
  - the stimulus-laws row, which carries the trigger (`reduce.py` pools `thermo_skin`, `core_temperature` rounded) and says outright "pending, not met";
  - the rounding freezes, which ship in 3b, so the units and quantum the row will carry exist before the stand-in is wired to them.
- This is the right category. The missing piece is our own `reduce.py`, not a Maxim capability, so it is a known-broken
  red gate under our own step, not a Phase 3 future bar. Treating it as a future bar would have let it wait on Maxim.
- The caveat: `bodies.md` §8.2 and O277 C7 still state the read rule and "moving into Maxim at M20" without
  qualification. A reader of the design alone doesn't see that the rule is unmet. That isn't a drop, because the
  gate and the row are the tracking instruments CLAUDE.md asks for. A pointer from §8.2 would close it, but §8.2
  can't grow, so it stays a build line.

## BLOCKERs

None.
- The stand-in reads only `tissue.skin` and `warmth.core`. Both are perceivable by their own modules' declarations
  (O278), and exchanges and effectors are never perceivable.
- No flag sits on a field its module doesn't own.
- I found no uncited value presented as cited in contract. Ε is marked secondhand, de Dear's depth is recorded in
  O279, and the unsourced values are in the gap.

## For the build checklist

- The red gate's reason cites "sem_stimuli §499". That isn't a section, and the table row is at sem_stimuli :497.
  Cite it by section or row name, because a line number goes stale.
- The gate's precondition: while `reduce.py` doesn't exist, a gate that imports it raises `ModuleNotFoundError`,
  which the "narrower than a missing module" `raises=` won't catch. The gate then errors instead of xfailing.
  Structure it so it reaches the bar (input equality) without the module, and prove it flips (CLAUDE.md B34).
- N1 residual: in the stimulus-laws row, or at the first body's binding table, require a whole-body `thermo_skin`
  area-mean binding in any agent table whose body runs the stand-in's successor. Trigger: that row.
- §11's per-segment convection names de Dear 1997, which O279 records as read at the abstract. Confirm that the
  per-segment values come from a read of the source at the depth the test needs, before the tolerance is derived.
- N4: when the stand-in is coded, put the D14 sampling ANALOG in §8.2's effectors bullet, as the checklist line says,
  or in O277 C7 if the budget refuses.
