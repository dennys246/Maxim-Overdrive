# Stage 1c step 4: O165b's dry run of R's rounds, read by hand

O165b approved a dry run of R's rounds on three dev prompts, run locally with no hosted spend and read by hand. If a
round "corrects" an orientation, it reopens the prompt review's N-3; if it misreads a grid column, it reopens D11
(`prompts_delta3_fold.md`). This file records the run and the reading. It is evidence only: no record was written,
and nothing here is a step 5 result. The round text R saw predates O183, which later showed each part's `source` and
rewrote round 1's goal; O183 records the file's hash as read.

## The run

- **Code:** cce0176 (step 4, PR #136, gate PASS), from the gate's own clone on the Mac mini.
- **Engine:** engine-1: llama.cpp build 10621 (c1d0e7a00), `-c 16384 --parallel 1`, bound to 127.0.0.1. The server
  was started fresh for this run.
- **Model and arm:** R (Qwen3.5-27B Q8_0); the weights' SHA-256 was measured at `6b0a101b…c450`, which matches
  k04 R-B3's header. Arm B3, thinking off.
- **Settings:** pack 5 and `texts_05.yaml`, T2 with T3 (`Setting.rounds`).
- **Prompts:** the first three of stage 1b's k04 R-B3 dev run, in its order: f16 "a heavy wooden workbench", f28 "a
  wooden folding screen with three panels", f30 "a wooden doghouse", each at k04's seed 0. These were chosen before
  the run, and they use up none of step 5's fresh dev prompts.
- **Driver:** a throwaway script, not committed, that builds `t2.Setting` and calls `t2.run_sample` with each
  prompt's tuning-pool row. It logged every request body so the round views could be read next to the replies.
- **Size:** 16 calls in 12 minutes. Every call finished `stop`, with no overflow and no unread reply. The largest
  round prompt was 3,308 tokens of 16,384.

| Prompt | T2 (list, geometry attempts) | Scored attempt | Rounds |
|---|---|---|---|
| f16 | 1 list, 3 geometry (10, then 5, then 0 overlaps) | M1, accepted, 0 faults | 1: done |
| f28 | 1 list, 2 geometry (2, then 0 overlaps) | M1, refused `too_small` | 1: kept (a tie); 2: done |
| f30 | 2 lists (the first was refused `parts_ref`), 1 geometry | M1, accepted, 0 faults | 1: not kept; 2: kept (a tie); 3: not kept |

## The questions O165b asked

- **N-3 (an orientation "corrected"):** not seen. No revision swapped an axis or turned a part. f16 and f28 kept
  their axes, and every f30 revision kept the walls, base and roof in the same frame.
- **D11 (a grid column misread):** not seen. Every placement a revision made agrees with the views: f30's doors sit at
  x 40–60 and 30–70 cm on the front wall at y 0, the face the front view shows.
- **How strong that is:** weak. Three prompts and seven rounds, and no reply cites the grid, so the absence says
  little about how often R misreads it. Neither N-3 nor D11 reopens; step 5's batches are where either would show at
  rate.

## What else the reading shows

1. **"Kept" includes ties, by contract.** Brief §5 keeps a revision with "no more" faults and no new M2 flag, so an
   equal standing replaces the current object; `rounds.replaces` uses `<=`, as the brief says. Both kept rounds in
   this run were ties:
   - **f28's tie** fixed the list: the panels went from "on the panel before" to "on the floor", which is true. The
     geometry was byte-identical.
   - **f30's tie** changed the object without improving it: R dropped the door it had just tried and thinned the base
     from 20 to 10 cm.

   The next round's history line then read "round 2's revision replaced the object", which R may take as approval.
   Consequence for step 5: a kept round must not be counted as an improvement. Only the labels say whether the loop
   helps.
2. **Boxes can't cut an opening, so the loop can't fix a doghouse's missing door.** f30 started as a closed box. R
   saw the gap in rounds 1 and 3 and added a door as a box over the front wall. The door overlapped the wall, so the
   revision was refused, which is correct. A doorway needs the wall split into pieces around it, and R never tried
   that. The history line gives no cause ("something in it was worse"; by design it names no code), so R couldn't
   learn that the overlap was the problem. This is the semantic-miss family that stage 1b's diagnosis measured (35 of
   48 weak R items).
3. **A world refusal is invisible to the round.** f28's panels are 2 cm thick, and step 4 refused the object as
   `too_small`. Stage 1's M1 counts that as a pass (`check.Checked.m1_pass`, plan §5), so the loop ran. The round's
   view shows extents but not the verdict, and R answered `done`. Brief §5 feeds no faults back, so this follows the
   contract. Whether a `too_small` object can earn a yes is for the labels.
4. **The view doesn't flag implausible proportions.** f16's workbench is 200 × 200 cm (a real one is 60–90 cm
   deep). The view showed that plainly, and R answered `done`. The loop judges against the request only through R's
   own reading.

## For the owner

Nothing here changes step 4's code or reopens a finding. Items 1 and 2 bear on how step 5 reports T3. Item 1 is a
counting rule for the report. Item 2 is a known limit of a box-only vocabulary, which decomposition (O154) is meant to
address, not the loop.
