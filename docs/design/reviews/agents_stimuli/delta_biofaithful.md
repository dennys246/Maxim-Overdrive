# Delta review, Bio-faithful integration lens

- Lens: Bio-faithful integration. Round: delta 1. Head: `5f57d17a` (fold of round 1 on `126efab0`).
- **Read:** my round-1 report (`round1_biofaithful.md`), `round1_fold.md`, the fold diff (`<scratchpad>/fold.diff`) in
  full for `sem_stimuli.md`, `sim_core.md`, the two known gaps, lesson 95, `law.py`, `physics.py`, `receipts.py`,
  `schema.py`, `timing.py`; at the head: `tests/test_stimuli_rows.py::test_each_row_reads_its_one_physical_source`,
  `scripts/lint_need_names.py` (docstring and scope), `bodies.md` §8.2, O288, `checklists.md` "Warmth's evaporative
  cap", `code_review.md` items 3 to 6.
- **Ran** in `<scratchpad>/delta_bio_copy` (`simcore.__file__` confirmed inside it; copy deleted after):
  `tests/test_stimuli_rows.py`, 85 passed. Plants, each restored, `src/` diffed clean against EXPORT:
  1. `CORE_TEMPERATURE.reads` to `(SKIN,)`: 1 failed (`test_each_row_reads_its_one_physical_source`).
  2. `CORE_TEMPERATURE.reads` to `field_name(Warmth.name, SWEAT)`, an effector: 1 failed, same test.
  3. `TISSUE_TEMPERATURE.reads` to warmth's core: 1 failed, same test.
- Maxim was not run or read; nothing in this delta changes what crosses to Maxim's frozen types.

## Status table

| id | round-1 severity | status | evidence |
|---|---|---|---|
| BF-1 | SHOULD-FIX | **fixed** | `tests/test_stimuli_rows.py::test_each_row_reads_its_one_physical_source` pins both rows' `reads` to `(SKIN,)` and `(field_name(Warmth.name, CORE),)`. My plants 3 and 4 of round 1 (core reads skin; core reads the sweat effector) and a new one (skin row reads the core) each turn it red, 1 failed, run above. It names the fields through their owners' constants rather than literals, which is fine: a rename of the store moves the row with it, and any other substitution fails. |
| BF-2 | SHOULD-FIX | **fixed** (a residual raised as D-BF-1, NIT) | `docs/known_gaps/tissue-temperature-s-quantum-is-unchecked-against-perception.md`: `closes_at` now compares "in quanta with the change a threshold-sized surface step makes at the row's site as it then stands, per region", and the body names `tissue-temperature-reads-a-slow-skin-node`. The wrong comparison I described (dataset threshold against the bare quantum) is gone. Doc only, no test applies. |
| BF-3 | NIT | **deferred, accepted**, with a condition below | Trigger: the design note of warmth's evaporative cap (O288; `checklists.md` "Warmth's evaporative cap"), which re-derives both quanta and is reviewed by Bio-faithful. Reason: that is the first time the core quantum is re-derived, and the comparison costs one cited central-sensitivity value then. Condition: the deferral exists today only in `round1_fold.md`, a review note the cap's session has no reason to read. The checklist entry says nothing about perception. The deferral only fires if one clause goes into that entry ("and compares the re-derived `core_temperature` quantum with a cited central thermosensitivity value, recording a known gap if it is finer or coarser"). This is a NIT, so it's the author's call under `code_review.md` item 4, but without that clause nothing in the tree carries it. |
| BF-4 | NIT | **fixed** | `sem_stimuli.md` §7.4 now reads "outside the module declaring it, data, the generated vocabulary, the binding loader and `tests/`". "schema" as a blanket exemption is gone, so a need field's literal in `core/stimuli/schema.py` is now refused by both the text and `scripts/lint_need_names.py`. A residual mismatch remains and is harmless today: §7.4 still exempts "the binding loader", which lives in `schema.py` (`read_binding_table`) inside the lint's `src/` scan, and the lint does not exempt it. The loader reads row and receptor names, never a need's field, so no shipped or planned code hits it. I don't reopen it. |

Counts: 3 fixed, 1 deferred (accepted), 0 rejected, 0 open.

## Deferrals of other lenses' findings

None of TB-6, EX-5 or ARCH-6 is mine. I raise nothing on them from this lens. ARCH-6 (the models allowlist against
`CORE_TEMPERATURE`'s warmth import) touches my round-1 ruling on brief item 1. That ruling stands: the import names
the core node's one physical source, and moving it would be less faithful. It doesn't bear on whether to defer.

## New findings

### D-BF-1, NIT, `docs/known_gaps/tissue-temperature-s-quantum-is-unchecked-against-perception.md::closes_at`
**Defect.** The new criterion says "the change a threshold-sized surface step makes at the row's site", but it doesn't
say over what time. The slow-node gap's own numbers show the column-mean node lags the surface by about 20x in the
first seconds and converges to the full step at steady state. Detection thresholds are measured under a ramp at a
stated rate, with detection within seconds (Stevens and Choo's protocol, as the research note cites it: pattern only,
read at abstract).
**Failure scenario.** At part 8 a session takes "the change a step makes" as its settled value. At steady state the
node carries the whole step, so every region's threshold looks at or above 0.2 °C. The session closes the gap while the
node still under-reads by about 20x within the time a subject actually detects the change. This is round 1's BF-2
failure again, through the time axis instead of the site.
**Fix (unverified, a doc edit):** after "makes at the row's site as it then stands" add "within the dataset's stimulus
ramp and detection time".

### Checked, no finding
- **`physics.py::Physics.run_tick`'s `blind` inputs.** A law writing no body field reads no body row. From this lens
  that is the right provenance rule: every percept's lane key now covers every store a law reads (lesson 95). One
  physical consequence is already in the design: a future cell law that takes heat from bodies (a body warming room
  air) must be a store law or read through a field. `sim_core.md` §5 already said "only a law writing some has any"
  before this fold, so it isn't new here.
- **`receipts.py::_JOIN_ONLY`.** `no_spawn` and `bindings_invalid` get no receipt kind. Faithful: a refused join has no
  body, so there is nothing to perceive with. The host's `agent_failed(build)` line is the right channel, a
  supervisor fact and not a sensation.
- **`MAX_SITES` and `MAX_BINDINGS`.** One binding may span every skin point, and a table may bind each receptor class
  at every point alone. That doesn't cap receptor density below what the body's sites carry. The 768 count overstates
  v1's reachable maximum, because `thermo_core` binds only to the one-point `body` set (2 × 256 + 1 = 513 single-site
  bindings), but that is a bound and not a fidelity defect. It is Wire's and Architecture's to judge.
- **`sem_stimuli.md`'s cut bars paragraph.** It now points to "the standards' three kinds" instead of restating the
  future-bar rule. The rule's owner is CLAUDE.md, so the pointer loses nothing (I grepped the old text's "future bar":
  its only content was the CLAUDE.md rule).
- **Lesson 95.** Its Maxim consequence is accurate to `boundaries.md` §6.3's tier-2 rerun as the lesson cites it. Its
  "every law declares `store_reads`" holds: `store_reads` is a required member of the `Law` protocol (`law.py`).

## The commit message's claims in this lens

- "BF-1: a test pins each row's reads (tissue's skin row; warmth's core store)": **holds** (run above).
- "CORE_TEMPERATURE reading SKIN: 1 red": **holds**, 1 failed, run above.
- "The quantum gap's closes_at compares at the row's site as it then stands, naming the slow-node gap (BF-2)":
  **holds**. The slow-node gap is named in the gap's body, not inside `closes_at`, which is enough. See D-BF-1 for
  what the criterion still leaves open.
- "§7.4's lint exemption reads 'the module declaring it' (BF-4)": **holds**. The binding-loader residual is noted
  above.
- "Proposed deferred ... BF-3 (core quantum vs central sensitivity, O288)": **accepted**, on the condition stated in
  the table.
- "Lesson 95: a percept's provenance follows every store a law reads": **holds** as a lesson. I did not rerun its
  quoted `{'need/warmth'}` plant (Determinism's lens).

## Verdict

From the Bio-faithful lens the fold is acceptable for hand-off. All four round-1 findings are closed: three fixed and
verified in the tree, one deferred with a trigger. There is no new BLOCKER or SHOULD-FIX. One new NIT (D-BF-1) and one
conditional note on BF-3 are both doc clauses, the author's call. Nothing in this lens needs another round.
