# Wire integrity review: refusal ratchet (d41ae1c3)

Lens: Wire integrity (`docs/code_review.md`). Commit d41ae1c3 on `phase1/refusal-ratchet`, parent 9f6fc107. Read from
the read-only export; experiments ran on copies of it, single test files only.

## Channels traced

| Channel | What crosses it | Held by the ratchet? |
|---|---|---|
| Tick digest, member 5 (`tick_digest.py::REFUSAL_NUMBER`, `outcome_row`) | a code's **position** in `RefusalCode`, from 1 | Yes. This is the channel the ratchet exists for |
| Intent log records (`host/intent_log.py`) | no refusal code; stage-2 refusals are derived at replay, not stored | n/a. Its `tick_digest` lines carry member 5's numbers indirectly |
| Log header world part (`host/log_header.py::WORLD_KEYS`) | nothing that depends on the refusal enum (see Wi2) | n/a |
| Wire replies (`protocol/replies.py::error`, `intent_result`) | `code.value`, the string | Yes for renames and removals: the ratchet keys on values, so a renamed value is "gone" |
| Godot decoders (`client/addons/engine/net/*.gd`) | string literals (`"bad_shape"`, `"bad_version"`, ...), never numbers | Yes for renames (value gone). No number crosses to the client |
| Wire fixtures (`client/tests/fixtures/wire/manifest.json`) | `"code"` strings | as above |
| `docs/generated/refusals.md` (contract `refusal.codes`, enum order) | the order, as text | Indirectly: regenerated from the enum, compared byte for byte by `tests/test_refusals.py`, which a resolver regenerates too; the ratchet holds the enum it is made from |
| `docs/generated/protocol.md`, `protocol/registry.py` | no refusal codes | n/a |
| Replay goldens (`tests/fixtures/replay/v2/alley.log`) | per-tick digests, so member 5's numbers for the codes its session produces | Partly, and only on CI Linux with matching bits (below) |
| Member 5's lifecycle reason number (`lines.py::AgentFailed.reason_number`) | `FAILURE_REASONS` **position** | **No** (Wi1) |
| `CLASSES` (stage, reply type, logged) | reply message type and whether a refused input is logged | Not by this commit, and not claimed. A class edit is a behaviour change, not a renumber; held by `tests/test_refusals.py` / the stimuli-row tests. No finding |
| Member name vs value (`AGENT_DOWN` vs `"agent_down"`) | nothing; only the value crosses | `test_every_code_is_a_lower_snake_case_word_and_its_own_name` holds name == value |

Release tags: v0.1.0 and any later tag are cut from `main`, so a tag's codes are a prefix of some main commit's codes;
an append-only main holds them. No tag-only code channel exists. No finding.

## Does the claim match what is checked?

The commit and the guards row claim "a published refusal code keeps its number in the tick digest". Checked, with
"published" meaning "in `RefusalCode` at the merge base of HEAD (and, mid-merge, of `MERGE_HEAD`) with `--base`".
The number in member 5 is `enumerate(RefusalCode, start=1)` over the enum's members, and
`check_refusal_ratchet` compares exactly that sequence of values by position. The parse is held to the real enum by
`test_it_reads_the_real_enum_in_order_without_importing_it`, so `auto()`, annotated members or aliases that would make
the AST list differ from the runtime list turn that test red. The claim holds for the refusal-code channel.

**The As1 scenario is closed, and the ratchet is the only thing that closes it.** I moved `AGENT_DOWN` after
`BINDINGS_INVALID`, edited `SHIPPED` and `CLASSES` to match, and regenerated `docs/generated/refusals.md`, as a merge
resolver would. Then I ran `tests/test_refusals.py tests/test_tick_digest.py tests/test_intent_log.py
tests/test_replay.py tests/test_lint_refusals.py`: **265 passed**. `check_refusal_ratchet(mutated, base)` returned two
findings (`'agent_down' is number 64 on the base and number 65 here`, and the same for `bindings_invalid`).

The existing backstops are partial:
- `tests/test_refusals.py::test_the_codes_are_append_only` pins against its own `SHIPPED`, which the resolver edits.
- `tests/test_tick_digest.py` asserts only that the numbers are 1..N, which any order satisfies.
- Bar 4 (`test_bar_4_replay_from_construction_equals_every_tick`) records and replays on one build, so a renumber
  cancels out.
- The committed golden compares digests only where every bit entry matches the recording's, which means CI Linux
  only, and not even there on a runner with different CPU features (`test_the_committed_golden_replays_...`
  docstring). I spied on `outcome_row` during the scripted session: it produces exactly `no_body` (19),
  `act_not_offered` (59) and `agent_down` (64). So on CI the golden catches a move of those three codes or of
  anything before them. It does not catch the actual As1 code (`bindings_invalid`, 65), and it catches nothing
  locally.

Guard proofs I ran on the lint's wiring (copies of the export):
- `heads = ["HEAD"]` (no `MERGE_HEAD`): `test_main_refuses_an_uncommitted_merge_that_puts_its_own_code_before_mains`
  goes red.
- Comparing with `{base}` tip instead of the merge base: `test_main_holds_a_branch_to_the_codes_it_has_merged_not_to_mains_tip`
  and the merge test go red.

Both behaviours are guarded.

CI path: `test.yml` runs the gate on `pull_request` with `BASE: origin/main` and `fetch-depth: 0`. HEAD there is
GitHub's synthetic merge commit, whose merge base with `origin/main` is main's tip, so a PR whose merge with main
would move a code is refused even if the branch itself never merged main. Two PRs that both append conflict
textually at the same insertion point, so GitHub cannot merge the second one unresolved, and a web-editor resolution
re-triggers PR CI. On `push` to main the ratchet compares main with itself and is vacuous. That only matters for a
merge that skipped PR checks. No finding, noted for completeness.

## Findings

### Wi1: SHOULD-FIX: `src/simcore/core/lines.py::FAILURE_REASONS` (`AgentFailed.reason_number`)

**Defect.** Digest member 5 carries a second position-numbered vocabulary. `outcome_row` appends a lifecycle line's
`(actor_id, reason_number)`, and `reason_number` is `FAILURE_REASONS.index(reason) + 1` (O221 R3). Its only pin is
`tests/test_intent_log.py:340`, `assert FAILURE_REASONS == ("hung", "crashed", "protocol", "build")`. That is a
self-pin a resolver edits along with the tuple, the same weakness As1 found in `SHIPPED`. The ratchet does not cover
it, and nothing else compares it with the base. The defect predates this commit. It belongs to this lens because it
is the same encoding in the same digest member, and the guards row now reads as if member 5's numbers were held.

**Failure scenario.** Two branches each add a failure reason (say a lane timeout and a budget stop). A resolver
orders the tuple, or an edit reorders it, and updates line 340. Every log recorded before the change replays with a
digest difference at the first `agent_failed` tick. The replay reports that as a world divergence, not a vocabulary
change.

**Evidence.** I swapped `"hung"` and `"crashed"` in `lines.py` and in the test's pin, then ran
`tests/test_intent_log.py tests/test_replay.py tests/test_tick_digest.py`: **219 passed**. On CI Linux the golden
would catch this one, because its session fails an agent with `"hung"`, but only where the bits match.

**Proposed fix.** None verified. Either the ratchet's base comparison extends to this tuple, or a backlog row or
known gap records it. That choice is the author's or the owner's.

**Status:** open.

### Wi2: NIT: `src/simcore/host/log_header.py::WORLD_KEYS`, `src/simcore/core/tick_digest.py::REFUSAL_NUMBER`

**Defect.** Nothing in a log's header or in the tick-digest scheme name identifies the refusal numbering. The world
part holds `registry` (the field registry), `vocabulary` (record kinds), `protocol` and `tick_digest` (the scheme,
`sha256/raw-2`), and none of them changes when `RefusalCode`'s order changes. Contrast item type numbers, which also
enter the digest by number (`digest_rows.py`, `type_number`) but come from a data file whose digest is in `content`:
renumbering those makes a replay refused loudly (`content_mismatch`). The ratchet keeps refusal numbering from
changing on a gated path, but if a renumber ever lands, replay cannot name it. That could happen by a deliberate
ruling with no scheme bump, by a merge that skipped PR checks, or to a log recorded on a branch build (Wi3).

**Failure scenario.** A bug-report log recorded before a renumber replays on the new build. `ReplayResult` reports
the first differing tick as an ordinary first difference, and the reader starts debugging physics.

**Evidence.** I read `WORLD_KEYS` and `HEADER` (`log_header.py:100-125`). No field derives from `refusals.py`.

**Proposed fix.** None. It is defence in depth beyond this commit's scope, and recording it would be enough.

**Status:** open.

### Wi3: NIT: `scripts/lint_standards.py::refusal_problems`, `docs/standards_guards.md` (Replays row), `src/simcore/core/refusals.py` docstring

**Defect.** "Published" means "on main's merge base". That is the right line for main's numbering, but the docs
don't say what it leaves out. Codes that exist only on unmerged branches, including both sides of a stacked pair
merged into each other before either lands, are free to move, and the As1 fold itself moved them. Any log or golden
recorded on such a branch build digests numbers that change at merge. That covers playtest logs recorded on branch
builds, and a branch golden re-recorded before main's codes were merged. The guards row says "a published refusal
code keeps its number" without saying that branch-recorded logs are outside the promise. Combined with Wi2, such a
log fails replay without saying why.

**Failure scenario.** A branch records a playtest log whose refusals include its new code at number 66. Main lands
another code first, and the branch's merge puts its code at 67, correctly by the ratchet. The kept playtest log no
longer replays digest for digest, and nothing says why.

**Evidence.** `refusal_problems` reads `{merge_base(base, head)}:{REFUSALS}` for HEAD (and `MERGE_HEAD`). In
`test_main_refuses_an_uncommitted_merge_...` the branch's own `fuel` moves from 3 to 4 and passes, as designed.

**Proposed fix.** None. A sentence where the definition lives would do.

**Status:** open.

### Wi4: NIT: `scripts/lint_refusals.py::check_refusal_ratchet` / `scripts/lint_standards.py::ratchet_notes`

**Defect.** When the merge base has no readable `RefusalCode`, the refusal ratchet passes silently. That happens
when the file is absent at that commit, or was moved or renamed there. `ratchet_notes`' own contract is that "what
the ratchets could not compare" is "said aloud ... rather than pass silently", and the coverage and size ratchets
follow it. The tree side is loud: a tree that loses the enum is a finding. A base-side move is quiet only for one
merge base, so the practical risk is low.

**Failure scenario.** A later refactor moves `RefusalCode` to another module. The branch that does it is refused
("this tree has none it can read"), so the ratchet's `REFUSALS` path is updated in the same branch. Branches cut
before that commit then compare against a base path that doesn't exist there, and pass with no note until they
merge main.

**Evidence.** `check_refusal_ratchet(..., None) == []` and
`check_refusal_ratchet(_enum("a"), "class Other: ...") == []`
(`test_a_tree_that_lost_the_enum_is_refused_and_a_base_without_one_has_nothing_to_hold`). No `note:` line is
emitted.

**Proposed fix.** None verified.

**Status:** open.

## Tally

0 BLOCKER, 1 SHOULD-FIX (Wi1), 3 NIT (Wi2, Wi3, Wi4); all open.
