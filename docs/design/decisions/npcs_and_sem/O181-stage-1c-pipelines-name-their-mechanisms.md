---
version: 1
id: O181
slug: stage-1c-pipelines-name-their-mechanisms
title: A stage 1c pipeline names its mechanisms, T2, T3 and the view, in a typed block its digest covers (owner, 2026-12-16).
date: '2026-12-16'
who: owner
owner_section: []
---
**A stage 1c pipeline names its mechanisms, T2, T3 and the view, in a typed block its digest covers (owner, 2026-12-16).** The step 4 review (`docs/design/reviews/specgen_stage1c/step4_round1_architecture_wire.md`, SF1) found that the pipeline digest (`records.pipeline`) covered the pack, texts, model, arm, decoding and engine, but not which mechanisms produced the calls. B3 with T2 and B3 with T2 and T3 therefore hashed alike, so step 5's two pipelines on the same prompts and seeds would share sample keys, and a label for one would read as the other's. The owner chose the typed field over a naming rule for the `arm` text. (1) **The pipeline holds `mechanisms`,** in the digest, as `stage1c_brief.md` §9 states it. (2) **It is derived, never written by hand:** `t2.mechanisms` reads it from the setting the calls run with, and the round shows the view its setting names (`Look.view`), never a constant. Stage 1b's loop alone (steps P and T1) gets its own derivation in step 5. (3) **The reader holds every sample to what it can see:** a list call exactly when the pipeline has T2, and a round only when it has T3. A T3 sample may rightly make no round, because its scored attempt failed M1. So whether a T3 run's rounds ran where they should, and with the named view, is the scorer's check (step 5), not the reader's. Every stage 1c run's header therefore changes shape before any run is written; none had been.
