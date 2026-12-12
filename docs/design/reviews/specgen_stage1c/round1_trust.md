# Stage 1c brief design review: Trust boundary

Scope: `docs/design/research/specgen_spike/stage1c_brief.md` (the only file in `git diff origin/main...HEAD`), read against stage 1b's frozen code (`spikes/specgen1b/reply.py`, `loop.py`, `feedback.py`, `strict.py`, `hosted.py`, `serve.py`, `packs/pack_04.yaml`), stage 1's `spikes/specgen/generate.py` and `arms.yaml`, and results branch: `docs/design/decisions/npcs_and_sem/O154-*.md`.

No new path reaches cells without passing through imagination's gate. Revisions go through steps 1 to 5, and step 4 is `place`. The manifest and the view never write anything. The defects are elsewhere. Several new paths have no rejection outcome, so the C1 denominators and the scored object are left undefined. One stated token bound cannot hold. And model text is fed back into prompts, which stage 1b forbade, without the brief saying so or bounding it.

## Findings

**TB-1. BLOCKER.** `stage1c_brief.md::§4 The manifest`
- **Defect:** the manifest call has no rejection paths and no outcome when it fails.
- **Cases the brief never names:**
  - truncation or a parse failure;
  - more than 12 parts;
  - counts summing past 32. A grammar can't bound a sum; stage 1b's W5 hit the same limit for reach (`reply.py` docstring).
  - a duplicate name;
  - an `on` naming no part, naming its own part, or forming a cycle with no path to the floor;
  - a `function` outside the instrument's list;
  - an empty list.
- **Also unstated:**
  - whether the manifest is decoded under a grammar;
  - whether a failed manifest is retried, ends the sample, or lets the geometry call go ahead without one;
  - what happens when the geometry call's r1 `parts` disagree with the manifest in length, names or order ("by index, in order" has no fault code).
- **Failure scenario:** the build drops samples whose manifest failed, or runs them without a manifest. In the first case T2's C1 is computed over a filtered denominator and inflates against T1's baseline, which has no such filter. In the second case T2 is not the arm it claims to be. Either way, the build can't test what the brief doesn't name.
- **Fix (unverified):** list each manifest refusal with its code. Say that a failed manifest counts as a failed sample (M1 fail) in every denominator, and name the manifest-to-r1 mismatch as a plan fault.

**TB-2. BLOCKER.** `stage1c_brief.md::§5 The round`
- **Defect:** the brief has no rule for which object is scored after the loop, and no rule for which object becomes "current" when a revision passes M1 but is worse. Only an M1 failure is said to be discarded. A revision that passes M1 but adds a step 5 fault, or fails the manifest check, apparently replaces the current object. Stage 1b made this contract (§4: "the scored attempt… so feedback never lowers M1", W2).
- **Failure scenario:** a C1 candidate in round 1 is "revised" into an object with a `parts_overlap`, then the model says `done`. Without a rule, the build either scores the last object (T3 can lower C1, which confounds the test) or picks the best by some unstated rule, which the build author chooses after seeing data.
- **Fix (unverified):** state the scored-object rule and the current-object rule (for example, a revision replaces the current object only if it keeps M1, the manifest check and, under H2, step 5 clean). Pre-register both.

**TB-3. SHOULD-FIX.** `stage1c_brief.md::§5` (round input) and `§4` (geometry call)
- **Defect:** model text is now fed into later prompts, and the brief doesn't acknowledge it or bound it. Stage 1b's rule is that feedback never echoes model text (`stage1b_brief.md` §3–4; `feedback.py` builds only fixed sentences and indices).
- **Where model text now enters a later prompt:**
  - the manifest's names, in the geometry call and every round;
  - "the current object", in a user turn. Under r1 this includes the free-text `intent` (`maxLength: 300` in `pack_04.yaml`) and `name`.
  - "at most five lines saying what earlier rounds changed and why". "Why" implies text the model wrote, and no field in r1 carries a reason.
- **What the brief leaves unsaid:**
  - whether the object is re-serialized from the parsed and converted spec or pasted from the raw reply;
  - who writes the five lines (code from fault codes, or the model);
  - the length of each line;
  - whether the manifest's names are held to r1's part-name pattern (`^[a-z0-9]{1,8}(_[a-z0-9]{1,7}){0,2}$`).
- **Failure scenario:** the build pastes raw replies and model-written reasons into the round. The prompt then grows with whatever the model wrote, and the "bounded" claim of §5 no longer holds. The model's own `intent` text also steers its revision, which the text view (code-built) was meant to do.
- **Fix (unverified):** state that the round carries the canonical re-serialized spec, without `intent`. Say the change lines are code-built from fixed sentences per fault or diff. Bound the names by the r1 pattern.

**TB-4. SHOULD-FIX.** `stage1c_brief.md::§5` (view input) and `§5` items 2 and 5
- **Defect:** the brief doesn't say the loop enters only with an object that passed M1. Round 1's "current object" is the retry loop's scored attempt, and under stage 1b's rule that can be "else the last", an M1 failure (parse failure, `out_of_range` domain, a `place` refusal).
- **Failure scenario:** the view is built from a spec that failed step 2's domain check. Then the bounding sizes and the 10 cm character grids are computed over coordinates up to `coordinate_limit_um`, not 3 m. The grids reach millions of characters and overflow the context, or the code crashes on a non-spec. A parse failure leaves no object to view at all.
- **Fix (unverified):** state that the loop runs only on a sample whose scored attempt passed M1 and the manifest check, and that every other sample skips it and is scored as it stands. State the view's maximum size (three grids of at most 30 × 30 at 10 cm within 3 m, 32 primitives, 12 parts) as contract.

**TB-5. SHOULD-FIX.** `stage1c_brief.md::§6 Tokens and context`
- **Defect:** the stated bounds contradict each other and stage 1b's measured prompts.
  - With a 16,384-token context, a 12,288-token output cap only fits prompts of at most 4,096 tokens.
  - Stage 1b's R prompts measured as follows (my count over `spikes/specgen1b/runs/**`):
    - first attempt: median 1,989, maximum 4,398;
    - retry 1: median 2,331, maximum 10,082;
    - retry 3: median 3,089, maximum 9,482.
  - So on every retry, and on some first attempts, the thinking arm has less room than the cap the brief says it has.
  - `generate.py` reads a context overflow as `truncated`, and stage 1b's loop ends a sample at `truncated`.
  - T3 and the evolution panel's rounds add the manifest, the object and three grids, and the brief gives no token bound for a round prompt.
- **Failure scenario:** T1's thinking-on arm loses retries to overflows that the thinking-off baseline never has. T1 then measures "thinking minus lost retries", and the 5% truncation check, if run only on first attempts on the dev slice, doesn't see it. "The context rises" also changes the frozen engine: `generate.check_server` refuses any `n_ctx` other than 16,384.
- **Fix (unverified):** state the prompt budget per call kind (first attempt, retry, round) against `context − cap`. Measure truncation per attempt index. Name the context change as an instrument version.

**TB-6. SHOULD-FIX.** `stage1c_brief.md::§3 The engine` and `§6`
- **Defect:** thinking text gets no contract. The brief doesn't say:
  - that reasoning is kept apart from `content` (llama-server's `reasoning_content`, counted today only as `reasoning_chars`);
  - that it is never parsed, never fed back as part of the assistant turn, never shown on the label page or to the judge;
  - how a schema grammar and thinking coexist. If the grammar applies from the first token, thinking can't happen. If it doesn't, a `<think>` block left in `content` is a parse failure.
- **Failure scenario:** on the pinned build, thinking leaks into `content`, or the grammar suppresses it. T1 then reports a fall in C1 (parse failures), or no change (no thinking), and attributes it to thinking.
- **Fix (unverified):** add a dev-slice precondition: `reasoning_chars > 0`, the content parses under the grammar, and thinking is never fed back. Record the thinking length per call.

**TB-7. SHOULD-FIX.** `stage1c_brief.md::§8` (J0 and the judge)
- **Defect:** the hosted judge's boundary isn't stated.
  - **What goes outward:** the prompt text, the renders, the rubric. It must not include the arm, the model's `intent` or `name`, the owner's labels, or anything that identifies the item's set.
  - **How its reply is read:** a schema, refused if malformed. A safety decline, an empty or malformed reply, and a reply from another model each need an outcome.
  - **What caps spend:** the brief says only "the owner sets its cap". It should say whether stage 1b's `hosted.Spend` reserve-and-settle ledger is reused.
  - **Fresh sealed prompts:** after J0, the judge receives each test's fresh sealed prompts. C2 already sends test prompts outward, so this is consistent, but it should be stated, not implied.
- **Failure scenario:** declines or unparseable judge replies are dropped. J0's agreement is then computed on the easy items, passes on an inflated figure, and the judge labels a test's bulk. Or the renders carry the model's `intent` caption, and the judge rewards an object that claims to be the prompt's object.
- **Fix (unverified):** name the judge's input fields and its reply schema. Count every unreadable or declined judge reply as a disagreement in J0 and as an owner-labelled item in a test. Reuse C2's ledger.

**TB-8. NIT.** `stage1c_brief.md::§4 Its sources`
- **Defect:** "Nothing else may enter the list" is stated as a rule, but `source` is the model's own claim, and no check reads it.
- **Failure scenario:** a reader takes the manifest as limited to the prompt. In fact an `implied` part the prompt doesn't need passes, and the manifest check rewards building it.
- **Fix (unverified):** say `source` is recorded, not enforced.

## What I checked

- **Imagination gate:** revisions pass steps 1 to 5, and step 4 is the scorer's bounds check, then `place` (`stage1b_brief.md` §4; `reply.convert` hands `protocol.convert`'s spec onward). Neither the manifest nor the view writes anything. **Held.**
- **Stage 1b's feedback rule:** `feedback.py` builds messages only from `feedback.yaml`'s fixed sentences, whole-number indices and engine-written `agent_text`, so no model text enters. **Held in 1b; changed by 1c without saying so** (TB-3).
- **Name bounds under r1's grammar:** `pack_04.yaml` gives part names the pattern `^[a-z0-9]{1,8}(_[a-z0-9]{1,7}){0,2}$` and `intent` a `maxLength` of 300. The manifest's format doesn't say it inherits these (TB-3).
- **The reply reader's guards:** `reply.py` has domain checks before conversion (TB1 of 1b's build round), strict integers and repeated keys refused. These cover r1, not the manifest's format (TB-1).
- **Scored-attempt rule:** stage 1b §4 W2 and `loop.scored`. 1c has no equivalent (TB-2).
- **Context handling:** `generate.py` maps `exceed_context_size_error` to `truncated`, freezes `n_ctx` at 16,384 and refuses any other value. Stage 1b's loop ends at `truncated`. Prompt-token distribution counted over `spikes/specgen1b/runs/**` (TB-5).
- **Thinking:** `arms.yaml` turns it off through `chat_template_kwargs`, and `generate.py` records only `reasoning_chars`. The brief adds no contract for thinking (TB-6).
- **Hosted path:** `hosted.py` (pinned model, schema re-checked on this side, decline class, reserve-and-settle ledger) and `serve.py` (key from the environment). J0 doesn't cite any of it (TB-7).
- **Label page:** `labelpage.py` and stage 1's `build3d.py` don't show the model's `intent` or `name`. **Held for the owner.** The judge's input is unstated (TB-7).
- **J0's decision record:** O154 (results branch) says a judge labels only after validation, and the brief matches that.
- **Bounds the brief does state:** 12 parts, a manifest count sum of at most 32, at most 3 rounds, five lines, a fresh conversation built from state, 3 m / 500 kg / 32 primitives. **Present.** A round prompt's token bound and the view's size are missing (TB-4, TB-5).
- **Word count:** 1,933 words, under the 2,500 plan budget.
- **Sealed test set:** I didn't open the sealed directory. Nothing in the brief reads it.
