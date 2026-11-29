# Spec generator spike, stage 1b: structure and support (brief, 2026-11-29; draft for design review)

Stage 1 (`plan.md`, `results.md`) ended in §6's rule 3: neither model comes near P = 0.8 (R-A3 0.167 [0.083, 0.267],
S-A3 0.058 [0.008, 0.125]), and the owner decides the next step. The owner chose structure and support first, run as
iterated prompt engineering (owner, 2026-11-29). This brief holds stage 1b's contract: its question, the reply's new
fields, the checks and their codes, the iteration protocol and the final test. Laws behind the checks stay simple and
swappable; their tests go to the build checklist. It changes no `src/`, and like stage 1 it is throwaway spike code.

## 1. What stage 1 showed

- **R's misses are semantic.** Of R-A3's 100 paired samples that aren't good, 4 fail M1, 10 are degenerate and 86 are
  accepted by the world but labelled partly or no (`results.md`, "§6, decided"). More acceptance won't move R.
- **The owner's notes, tallied post hoc.** 156 of the 218 labels carry a note. One reader tagged each note with one or
  more themes after the labels were in. No scheme was pre-registered, so these counts steer this brief and decide
  nothing (`scores/posthoc_note_tags.json`, keyed by labelling item id):

  | Theme | Notes | Expressible in spec v0? |
  |---|---|---|
  | wrong structure or orientation (upside-down carts and chairs, a back on the legs) | 48 | yes |
  | needs a hollow or an opening (bins, wells, drawers, knee space) | 34 | panels yes, but walls vanish at 0.1 m |
  | proportions (tables too small, a "5 m" pole at 0.5 m) | 28 | yes |
  | a named part missing (hooks, top, a leg) | 27 | mostly |
  | a part floating or detached | 20 | yes |
  | a part buried in another | 18 | yes |
  | the wrong shape for a part (square column, flat handle) | 15 | yes |
  | needs rotation or a curve | 8 | no |

  Six of the eight themes are failures the current primitives can express correctly. Hollows need D34's sub-cell
  solids, not this stage; rotation and curves need a new spec version, not this stage.
- **The instruction alone doesn't hold support.** `arms.yaml` already says "Every part must touch another part or the
  floor", and M2(c) still flags 0.04 to 0.09 of M1 passes as floating. The owner noted 20 floating parts; M2(c) flagged
  5 of them, because it counts contact along an edge or a corner as connected (r050's seat meets its legs on one 20 cm
  line).
- **S's `out_of_range` is the box encoding.** All 487 of S-A3's final `out_of_range` replies on dev hold a box of zero
  extent or with `max_cm` below `min_cm` (`results.md`, Post-hoc 1).
- **The labels judged the exact shape**, as the labelling page told the owner to. Thin walls that the 0.1 m grid loses
  were judged present, so the labels are generous to the generator where D34 bites.

## 2. Question

Does a reply that names its parts and how each one rests, checked against its own geometry and against support, with
the findings fed back, raise the good-spec rate over stage 1's A3?

Three separable hypotheses, each with its own arm (§6):
- **H1, plan first.** Naming parts and their supports before writing geometry improves structure.
- **H2, structure feedback.** Feeding back the structure check's findings, as A3 feeds back refusals, fixes what H1
  doesn't.
- **H3, encoding.** A corner-plus-size box encoding, with sizes bounded below by the grammar, removes S's
  `out_of_range` faults by construction.

## 3. The reply, schema v1

v1 adds two fields and changes the box encoding. Every addition is dropped before `place`, as `intent` is in v0, so
`place` and spec v0 are unchanged.

```
{ "intent": str (≤ 300),
  "name": snake_case (as v0),
  "parts": [ { "name": snake_case (≤ 24 chars, unique), "role": enum, "material": enum (v0's five),
               "rests_on": [ part name | "floor" ] (1 to 4) } ] (1 to 16),
  "primitives": [ { "part": part name, ...v0 cylinder fields }
                | { "part": part name, "kind": "box", "at_cm": [x,y,z] 0..300, "size_cm": [dx,dy,dz] 1..300,
                    "material": enum } ] (1 to 32) }
```

- **`role`** is a closed list fixed at freeze from the prompt families (seat, back, leg, top, shelf, panel, door,
  handle, rail, post, base, frame, rung, drawer, hook, other, measured at the build step against the dev families).
  It gives the checks a type without parsing names.
- **`at_cm` plus `size_cm`** converts to v0's `min_cm`, `max_cm` exactly (`max = at + size`) before the cm-to-m step
  that stage 1's protocol fixes. The grammar enforces `size ≥ 1`. A box's far corner beyond 300 cm is caught by the
  bounds check, as a cylinder's radius already is.
- **Arms without H3** keep v0's `min_cm`, `max_cm` box beside the new fields, so H1 and H3 can be read apart.
- Every reference in the reply is checked before geometry: an unknown part name, a primitive with no part or a part
  with no primitive is refused with its own code (§4).

## 4. The structure check

A spike-local check, `structure.py`, judged from authored geometry in metres, never from cells, so its verdict can't
depend on the grid (the resolution rule). It runs after `place` accepts a spec. It is **provisional**: D33 makes
support `place`'s job once Phase 2's support lands, and D32's bodies settle what "loose" means. When that rule exists
this check is replaced by it, and stage 1b's results say which rule judged them. Nothing in `src/` imports it.

**Contact** is a shared face region of positive area: two primitives' boundaries overlap in a two-dimensional patch.
Contact along an edge or at a point is not contact. Overlapping volume counts as contact. The floor is the plane z = 0.
This is the only law the codes below depend on, and it is the one that differs from M2(c).

Codes, in check order. Each finding names the part (by the reply's own part name) and, where it applies, the other
part:

| Code | Holds when | Fed back (H2 arms) |
|---|---|---|
| `part_ref` | a primitive names no listed part, a part has no primitive, or `rests_on` names an unknown part | yes |
| `loose` | a part has no contact chain to the floor | yes |
| `rest_mismatch` | a part's `rests_on` entry has no contact with that part (or the floor) | yes |
| `buried` | a primitive lies wholly inside a later one, so the world keeps none of it (`imagination.py`: the later part's material wins) | yes |
| `unstable` | the object's centre of mass, from authored volume and density, lies outside the convex hull of its floor contact | yes |
| `upside_down` | a part whose role is `leg` or `base` doesn't touch the floor, or one whose role is `seat` or `top` does while a `leg` doesn't | yes |

- The codes and their order are contract; the hull test, the role rules and the tolerances are mechanisms with tests
  at the build step. `upside_down` is a heuristic over roles and reports only in arms whose feedback the owner rules
  on (§9, item 4).
- **What's fed back** follows stage 1's rule for refusals: the code and a fixed sentence per code, plus the part names
  from the reply. Naming the model's own parts is an echo stage 1 didn't allow; it is the point of H2 (§9, item 4).
  `too_small` is still never fed back (D34).
- **Retries:** at most 3, as A3, so cost compares. A refusal from `place` and a structure finding share the budget.

## 5. Metrics

Stage 1's metrics carry over unchanged. Three are added, all automatic and all reported per arm:
- **S1, structure pass:** the fraction of M1 passes with no structure finding.
- **S2, finding mix:** the counts per code, at the last attempt.
- **M2(c′):** M2(c) recomputed with §4's area contact. M2(c) itself stays in the composite, so the composite reads as
  stage 1's did.

The primary outcome is stage 1's: a good spec passes M1, isn't degenerate, and is labelled yes. S1 is reported, never
counted as good: a spec can stand and still not be the object.

## 6. Arms

All arms keep stage 1's A3 decoding, examples and retry budget. Its examples are rewritten to v1, still four, and
still outside the test families (§7).

| Arm | Plan first (H1) | Structure feedback (H2) | Corner-plus-size (H3) |
|---|---|---|---|
| B0 | no | no | no (stage 1's A3, rerun on the same prompts, as the baseline) |
| B1 | yes | no | no |
| B2 | yes | yes | no |
| B3 | yes | yes | yes |

B0 is rerun rather than read from stage 1, so model, engine and prompts match. Its stage 1 samples give a second
baseline, for drift.

## 7. Prompts and the iteration protocol

The owner treats this as prompt engineering, and iteration is how it's done. What keeps iteration honest is a test set
nobody tunes on.
- **Tuning pool:** stage 1's 150 dev prompts. Their stage 1 labels and notes are known, so they make no fair test.
- **Test set:** new prompts, written and dealt **by family** before the first iteration (stage 1's follow-up 4: doors,
  ladders and booths cross today's split). Their texts are committed with a hash in this stage's pre-registration and
  never run until the final test. The count is set there from §8's power calculation, not chosen.
- **An iteration** is a versioned prompt pack: instructions, examples, schema, role list and feedback sentences, each
  hashed. Each run records the pack's hash, as stage 1's runs record `arms.yaml`'s. Packs are never edited in place;
  the next iteration is a new pack.
- **Each iteration runs** a tuning slice of the pool (its size set by §8's cost: at R's 66 s a sample, the whole pool
  at 4 seeds takes 11 h on the mini), and reports every automatic metric.
- **Labels per iteration:** a small blind set drawn from the slice, mixed with B0 samples, so a gain is read against
  the baseline on the same day. Its size is the owner's call (§9, item 3).
- **The stop rule:** iterations end when the owner calls it or after a pack count fixed at pre-registration. The last
  pack is frozen, and the test set runs once.

## 8. The final test and its decision rule

- **Run:** the test set, B0 to B3, with the frozen pack, on R and S.
- **Labels:** one blind set mixing every arm and both models, with stage 1's rubric, labelled on the 3D page (exact
  shape, as before; D34's losses stay a separate measurement). Stage 1's B0 samples on matching prompts aren't
  available, since the test prompts are new; drift is read from the per-iteration sets instead.
- **The rule, checked in order:** (1) the best arm's lower bound reaches P: it becomes the Phase 6 caller candidate;
  (2) the best arm's paired Δ over B0 excludes zero: adopt its mechanisms, and the owner decides whether stage 2
  (fine-tuning) or spec v1 comes next; (3) otherwise, the structure line isn't the bottleneck, and the report says
  what the notes point to.
- **Power:** the test set's size is set so that Δ's interval half-width is at most a figure derived from stage 1's
  measured within-prompt correlation on the paired set, computed and written at pre-registration, before any test
  sample exists.

## 9. Owner decisions this brief needs

Ruled (owner, 2026-11-29, taking the recommendations): item 1, new prompts dealt by family; item 2, the frontier
ceiling arm, as a diagnostic only. Items 3 to 5 are open.

1. **The test set:** new prompts dealt by family (recommended), or stage 1's held-out 50, whose specs nobody has
   labelled but whose texts are in the tree.
2. **A hosted frontier model as a ceiling arm**, B2's pack run on it as a diagnostic. It separates "the instructions are
   insufficient" from "the model is too small", which is the prompt-engineering question. It costs money, and it sends
   the prompts (in-house texts, no personal data) to an outside service; O47's gateway and the game's local-model
   target are unchanged by a diagnostic. Recommended, as a diagnostic only.
3. **The per-iteration label budget:** how many renders the owner labels per pack.
4. **Feedback that names parts** (H2's echo of the model's own words), and whether `upside_down` is fed back or
   only reported.
5. **Failure checkboxes on the labelling page:** stage 1's notes, tallied post hoc, become a fixed list the owner
   ticks beside the label, so stage 1b's failure classes are counted, not inferred. The list is §1's themes, fixed at
   pre-registration.

## 10. Out of scope

Rotation, wedges, curves and subtraction (a spec v1 of the world's types, a `src/` change with its own design);
hollows and thin walls (D34's sub-cell solids); fine-tuning (stage 2); the world's support rule itself (D32, D33).

**The named next step: decomposition with assembly (owner, 2026-11-29).** Stage 1b's plan-first reply is one call in
one frame. The next level splits it: a first call writes the parts and their relations (B1's `parts` list, kept as
its format), one call per part writes that part's primitives in its own local frame, and a deterministic spike-side
assembler places each part from its stated relations. It needs no world type, only the assembler, and costs several
calls per object. It gets its own arm and brief once stage 1b has a result: if plan first helps, its parts list is
that design's first call; if it doesn't, the larger pipeline is reconsidered before it is built.

## 11. Next

A design review of this brief: Executor, Architecture, Wire integrity, and Bio-faithful integration (O57 places the
generator on the world's side; the lens checks that stays true). Then the owner's rulings on §9, then a pre-registered
plan with its frozen files, as stage 1's was.
