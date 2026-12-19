# Status pass, Architecture lens (O205)

Lens: Architecture. Base e48e5176. pymaxim 1.3.5 (`constraints/py3.12.txt`, installed in `<worktree>/.venv`). Read: IP
(`inference_placement.md`) §0–§2.7, IG (`inference_gateway.md`) whole, `boundaries.md` §5.3, §5.4 and §8.1,
`docs/plans/checklists.md` (the lane's model), `decisions/inference_placement.md` and its records, O42,
`roadmap.md` OD-A14, `maxim_upstream/embeddable_agent_DRAFT.md`, `scripts/gate_rows.py`, `scripts/lint_gates.py`,
`scripts/lint_contracts.py`, `contracts.md`. Ran: `lint_contracts.check_contracts` over every tracked `docs/` file;
two import probes against pymaxim 1.3.5 (below).

## Statuses

| Finding | Severity | Status | Evidence |
|---|---|---|---|
| D12 (delta architecture; registry half, per `check_wire_integrity.md`) | NIT | fixed | `boundaries.md` §5.3 now has its own row: "\| **The inference gates** \| `inference_gateway.md` §9 \| — \| — \| listed there \| `phase1/agents` \|". The failure scenario was "a reader of the registry still won't find the gateway channel". A reader of §5.3 now finds a row named for the inference gates and is sent to IG §9, whose first bullet is "the gateway channel, in both directions". Residual wording, not a defect in the contract: IG §9 still says "Each of these is a row in `boundaries.md` §5.3's registry", while §5.3 holds one row that points back. The list has one owner (IG §9). The code registry is a separate matter, below. |
| N-c (`failed(empty)` split cited to IG §5) | NIT | fixed | IP §2.6's `failed(empty)` row now reads "placement: **load** on `openai_compatible` and `anthropic`, **fault** on `maxim_peer` (§2.7)", citing IP's own §2.7, not IG §5. IG §5 maps "empty content and an `absent` stop reason" to `failed(empty)` with no transport split, and ends "IP §2.7 says what the lane does with that." The split is now stated only in IP, so no citation dangles. A small leftover inside IP: §2.7 repeats the load half ("`empty` on the cloud and OpenAI-compatible transports") but not the `maxim_peer` fault half. It is one document and the two do not disagree. |
| N-d (`endpoints.yaml` owned twice; replace-whole rule stated twice) | NIT | fixed | IP "What it owns": "`functions.yaml` and `placements.yaml` (`endpoints.yaml` is IG's)". IP §2.2's table row: "`endpoints.yaml` \| gateway only \| owned by IG §8 \| never read". IG "What it owns": "`endpoints.yaml` and the credential store". The replace-whole rule for endpoints now appears only in IG §8: "The player's `endpoints.yaml` replaces the shipped one whole. Its ids must match the placements' ids exactly". IP §2.2's "the player's replaces it whole" applies to `placements.yaml` alone. A grep of `docs/` outside `reviews/` finds no other statement of the rule. The only other mention is `generation_harness.md:57`, which defers to IG §8. |
| N-e (boundaries §8.1 "never `LLMRouter`" vs IG's wording) | NIT | fixed | `boundaries.md` §8.1 now reads "backends and types of `maxim.models.language`, never calling `LLMRouter` (`inference_gateway.md` §1)". IG §1 reads "backends and types, never `LLMRouter`'s methods". Both now forbid calling, not importing, and §8.1 points to IG §1. That claim can hold. Run at pymaxim 1.3.5: `maxim/models/language/__init__.py` line 19 is `from maxim.models.language.router import LLMRouter`. A probe (`-I`, `env -i`) that imported only `maxim.models.language.openai_backend` printed `router loaded after importing only openai_backend: True`. So the old module-level "never" could never have held, and IG §2's transitive allowlist must include `router`. The new wording allows that. |
| N-j (process: decision table in a design; checklist growth; OD-A14 `thinking`) | NIT | fixed, one leg rejected | **Decision table: fixed.** IP §0 is now one sentence, "This document's decisions (11 rulings) are kept as records ... in `decisions/inference_placement.md`". The index header says the table was "Moved verbatim from `inference_placement.md` §0 at 5c054f6 by phase1/docs-contracts". The fold-check claim that this was still "a question for the owner" is stale; the tree settled it. `lint_contracts.structural` refuses a decision table in a design ("a decision table belongs in docs/design/decisions/"). My run over every tracked `docs/*.md` gave `check_contracts problems: 0`, with none on IP or IG. **Checklist growth: rejected.** O42 (owner, 2026-11-19): "`docs/plans/checklists.md` is exempt from O22's word budget". **`thinking`: fixed.** Roadmap OD-A14 (`roadmap.md:318`) lists "(`total_budget`, `response_reserve`, a pure `token_counter`, `thinking`)". `embeddable_agent_DRAFT.md:88` has the same list, which matches IP §2.1's envelope ("`thinking`, a token budget or none"). |

## New findings

None in contract text the folds changed.

One note on mechanism, which is not a finding: the code gate registry (`scripts/gate_rows.py`) has no inference row,
and it cannot have one yet. `lint_gates._row_problems` refuses a row that "names no public callable", and the gateway
modules do not exist. That is correct for a design not yet built. When the code lands, though, nothing adds those rows
automatically. `check_gates` demands rows only for modules listed by hand in `GATE_MODULES` (or for SEM protocol
classes), and `lint_inputs.INPUT_GATES` names only `loaders.py` and `server.py`. The gateway channel codec, the
three files' loaders, the credential store and the saved consent state will each need adding to `GATE_MODULES` by
hand at `phase1/agents`. The checklist's test line ("every rejection of the three files ...") does not say so. This
is for the build step's own review, not this pass.

## Cross-check for the Executor reader (§0's "11 rulings")

The count fits only the 2026-11-21 set: O46–O55 (10) plus the record with no id
(`an-owner-lan-endpoint-must-have-a-private-link-local-or`, `owner_section: unknown`). The log now holds 15 records
(O58, O158, O205 and O206 are the extra four).

On who owns what, the log and the designs disagree. IP's log holds rulings whose owner section is in IG: O47 and O53
(IG §2), O49, O51, O54, O55 and O58 (IG §6), and O50 in part (IG §3). It also holds O206, which is IG's own acceptance
ruling. IG has no decision log of its own, and the record with no id says its owner is "unknown", although its text
names IG §7, IP §2.7 and IP §4.2.

## O205 named open items in this lens

None of O205's named open items is assigned to this lens. The §0 cross-check above feeds the Executor reader's item.
