# Prompt review, lens C: Q2 to Q6

Moved verbatim from `prompts_round1_C_evidence.md` by the author so that report keeps the 3,000-word budget (B24;
the prompt delta's N10). The lens's text is unchanged.

## Q2 to Q6, briefly

- **Q2, copying:** see C5, C6 and C8.
- **Q3, recurring failures:** see C2, C3 and C4.
  - The only clean pack comparison is pack 2 against pack 4 on k04's slice for S, and their box text is identical.
    Flat boxes: 63 against 70 attempts. Inverted: 37 against 36. Over-budget attempts: 32 against 41, with median
    first-attempt mass 168 against 260 kg (`c_packs.py`). The rise in mass under pack 4 fits "include every part",
    but n = 80 can't separate it from noise.
  - Disconnection is too rare to trace (R fed it 6 times).
- **Q4, granularity:** R's plans are coarse (`c_rest.py`, `c_gran.py`).
  - Of R's 166 M1-passing r1 attempts, 137 have 2–4 parts, and 334 of R's 512 parts are one primitive.
  - Where R has legs, it groups them: one "legs" part with 4 primitives in 34 of 55 plans that have legs, copying the
    footstool.
  - S splits more: 117 plans with 2 or more leg parts, 38 of them pairing a "legs" group with its members.
  - No plan reached 1c's caps (8 primitives in a part, 12 parts). `count` per part fits R's habit.
  - `plan_rest` faults: in 45 of R's 73 the target is below the part, in 20 beside it, in 8 above it.
- **Q5, echoes** (`c_echo.py`, `c_shrink.py`):
  - First attempts rarely echo instruction text: "scaled" or "smaller" in R 8/310, S 1/550.
  - Retries do, driven by the scale-down clause. Retry intents carry "smaller" or "scaled" in R 124/296 and S
    353/1210, mostly after `over_budget` (C3) or A3's bare `out_of_range` (C4).
  - After plan, overlap or disconnection faults R shrinks by over 30% in only 9/133 retries: no misplaced obedience.
- **Q6, labels** (`c_labels.py`): 72 labels; 32 not-yes.

  | Note or tag | Items |
  |---|---|
  | Missing part (an opening twice, an entrance, wheels, legs twice, a truss's cross bars) | 7 |
  | Shape or proportion (door too thick, sign is a box, square manhole, seat small, cage is a box, sawhorse like a table) | about 8 |
  | Placement (`floating` three times, handle orientation) | about 4 |
  | Beyond the prompt (doghouse legs, well top) | 2 |
  | No note | 11 |

  - Under pack 4's B arms in k04, missing-part notes still appear 3 times (sauna bench legs twice, truss bars), so the
    "include every part" clause shows no visible effect.
  - The labels point at what the model knows about objects, not at a sentence, which fits C2 reaching 0.89 on the same
    text. They are too few to attribute to any prompt wording.
