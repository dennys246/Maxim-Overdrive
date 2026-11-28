"""The converter on today's files (``docs/design/records_layout.md`` §8 stage 1; the cases §9 R2 names)."""

from __future__ import annotations

import pytest

from tests._records import ROOT, build, decisions, hands, index, migrate, records

TODAY = ROOT / "tests/fixtures/records/today"
HAND = ROOT / "scripts/records_hand.yaml"  # the committed hand file; the fixtures are its tree, a5cf4bd


@pytest.fixture(scope="module")
def result():
    files = {p.relative_to(TODAY).as_posix(): p.read_text(encoding="utf-8") for p in sorted(TODAY.rglob("*.md"))}
    return migrate.migrate(files, hands.load_hand(HAND))


def _one(result, family: str, ident: str, log: str | None = None):
    found = [r for r in result.records if r.family == family and r.id == ident and (log is None or r.log == log)]
    assert len(found) == 1, (family, ident, [r.path for r in found])
    return found[0]


def _status(result, ident: str, log: str) -> str:
    decisions_ = [r for r in result.records if r.family == "decisions"]
    derived: str = index.status(_one(result, "decisions", ident), log, index.Relations.of(decisions_))
    return derived


@pytest.mark.parametrize(
    ("ident", "log", "cell"),
    [
        ("O2", "boundaries", "superseded by O6"),
        ("O65", "boundaries", "live; amended by O70"),
        ("O67", "boundaries", "live; confirmed by O69"),
        ("O71", "boundaries", "live; corrected by O73"),
        ("O24", "boundaries", "live; amended by docs-contracts ruling 49"),
        ("D26", "world_model", "amended by D29; amended by docs-contracts ruling 59"),
    ],
)
def test_every_non_live_status_cell_derives_back_to_its_meaning(result, ident, log, cell):
    aliases = hands.load_hand(HAND).aliases
    assert decisions.meaning(_status(result, ident, log), aliases) == decisions.meaning(cell, aliases)


def test_the_relations_are_held_by_the_later_ruling(result):
    assert _one(result, "decisions", "O6").strings("supersedes") == ("O2",)
    assert _one(result, "decisions", "O69").strings("confirms") == ("O67", "O68")
    assert _one(result, "decisions", "O74").strings("confirms") == ("O73",)
    assert _one(result, "decisions", "O73").strings("corrects") == ("O71",)
    external = [dict(e) for e in _one(result, "decisions", "O24").maps("amended_by_external")]
    assert external == [{"path": "docs/design/reviews/docs_contracts/rulings.md", "ruling": "49"}]


def test_a_section_restating_row_restates_a_path(result):
    record = _one(result, "decisions", "d26-to-d28")  # R3's W4: the ids its cell names, then the section it cites
    assert record.strings("restates") == (
        "D26",
        "D27",
        "D28",
        "docs/design/world_model.md §0",
    )
    assert _one(result, "decisions", "rt1-to-4").strings("restates") == (
        "docs/design/realtime_lanes_coop.md §Decisions",
    )  # RT1 to RT4 are the realtime design's decisions, no records here
    assert [dict(e)["ruling"] for e in record.maps("amended_by_external")] == ["59"]


def test_a_cross_listed_decision_is_one_record_with_each_logs_cells(result):
    record = _one(result, "decisions", "T1")
    assert record.log == "client_rendering"
    assert record.strings("also_in") == ("tile_and_client",)
    d20 = _one(result, "decisions", "D20")
    assert d20.log == "world_model"  # the log that made the ruling, not the first by name (owner, A1, 2026-11-28)
    assert d20.path == "docs/design/decisions/world_model/D20-one-simulation-truth.md"
    assert d20.strings("also_in") == ("client_rendering",)
    assert d20.strings("restates") == ()


def test_each_logs_owner_section_is_kept_with_its_document(result):
    """Owner's ruling on W3 (2026-11-28): a cross-listed decision keeps each log's own cell, with the document it
    was written against, so no log's table renders another log's bare section."""
    o5 = [dict(e) for e in _one(result, "decisions", "O5").maps("owner_section")]
    assert o5 == [
        {"log": "boundaries", "path": "docs/design/boundaries.md", "cell": "cites §9.3"},
        {"log": "npcs_and_sem", "path": "docs/design/npcs_and_sem.md", "cell": "§8"},
    ]
    assert [dict(e)["log"] for e in _one(result, "decisions", "D20").maps("owner_section")] == ["world_model"]
    upstream = [r for r in result.records if r.family == "decisions" and r.log == "upstream_sync"]
    paths = {str(e["path"]) for r in upstream for e in r.maps("owner_section")}
    assert "docs/roadmap.md" in paths
    assert not any(p.startswith("docs/design/upstream_sync") for p in paths)
    torch = {str(e["path"]) for r in result.records if r.log == "torch_pilot" for e in r.maps("owner_section")}
    assert "docs/design/fire_solid.md" in torch


def test_id_less_and_restating_rows_each_come_out_as_one_record(result):
    slugs = {r.id for r in result.records if r.family == "decisions" and records.id_key(r.id)[0] == 1}
    assert {"ruled-1", "the-split", "rt1-to-4", "d20-d25", "o23-o24-o31", "claude-md", "the-rounds-stop"} <= slugs
    assert (
        len([r for r in result.records if r.family == "decisions" and r.log == "npcs_and_sem" and r.id in slugs]) == 2
    )


def test_a_date_that_isnt_iso_is_unknown(result):
    """The migration commit kept the cell ("owner, 2026-11-17/18") in legacy for its round trip; the presentation
    commit removed it, so the record says unknown rather than inventing a day (§8)."""
    odd = [r for r in result.records if r.family == "decisions" and r.meta["date"] == "unknown"]
    assert {r.id for r in odd} >= {"claude-md", "o23-o24-o31"}
    standing = _one(result, "decisions", "claude-md")
    assert (standing.meta["who"], standing.meta["date"]) == ("standing", "unknown")


def test_the_backlogs_status_comes_only_from_its_prose(result):
    assert _one(result, "backlog", "B11").meta["status"] == "done"
    assert _one(result, "backlog", "B11").meta["done_in"] == "first green run at cf4020e, all four jobs"
    assert _one(result, "backlog", "B37").meta["status"] == "done in part"
    assert _one(result, "backlog", "B1").meta["status"] == "open"
    b6 = _one(result, "backlog", "B6")  # "done locally; pending": the prose states nothing, so the hand file gives it
    assert records.stated_status(b6.body.rstrip("\n"), str(b6.meta["lands_with"]))[0] == "unknown"
    assert b6.meta["status"] == hands.load_hand(HAND).statuses["B6"]
    b23 = _one(result, "backlog", "B23")
    assert b23.meta["lands_with"] == "unknown"  # a three-cell row: no Lands-with cell
    assert "unknown: docs/standards_backlog/B23-a-reviewer-sets-fold-status.md: lands_with" in result.listed


def test_gaps_without_a_bold_lead_gate_or_step_are_listed_never_invented(result):
    gaps = [r for r in result.records if r.family == "gaps"]
    assert len(gaps) == 18
    assert len([line for line in result.listed if line.startswith("hand title: gap")]) == 5
    hand = hands.load_hand(HAND)  # kinds and steps come only from the hand file, each listed (§4, §8)
    assert all(r.meta["kind"] == hand.kinds[r.slug] and r.meta["closes_at"] == hand.closes_at[r.slug] for r in gaps)
    assert all(f"hand kind: gap {r.slug}: {hand.kinds[r.slug]}" in result.listed for r in gaps)
    assert all(f"hand closes_at: gap {r.slug}: {hand.closes_at[r.slug]}" in result.listed for r in gaps)
    gated = {r.slug: r.meta["gate"] for r in gaps if str(r.meta["gate"]).startswith("tests/")}
    assert all(r.meta["gate"] == hand.gates[r.slug] for r in gaps if r.slug not in gated)  # the rest: none, by hand
    assert gated["fires-don-t-consume-fuel-once-nothing-solid-is-left-under-a"] == (
        "tests/test_cross_tier.py::test_a_fire_that_has_burned_its_fuel_stops_heating"
    )
    assert (
        len(gated) == 7
    )  # every bullet that names a red gate, "Red gate" or "red gate", counted apart from the converter
    assert gated["region-breached-picks-its-axis-from-cell-extents-so-the-axis"].startswith("tests/test_damage.py::")


def test_a_row_or_gap_with_no_bold_lead_and_no_hand_title_is_refused(result):
    files = {p.relative_to(TODAY).as_posix(): p.read_text(encoding="utf-8") for p in sorted(TODAY.rglob("*.md"))}
    empty = hands.Hand({}, hands.load_hand(HAND).aliases, {}, {})
    with pytest.raises(decisions.MigrationError, match="no bold lead and no hand title"):
        migrate.migrate(files, empty)


def test_a_status_the_fields_cant_derive_fails_the_build():
    log = (
        "# Decisions\n\n| Id | Ruling | Who, date | Owner section | Status |\n|---|---|---|---|---|\n"
        "| O1 | **One.** | owner, 2026-11-16 | — | amended by O9 |\n"
    )
    with pytest.raises(decisions.MigrationError, match=r"status 'amended by O9' derives as 'live'"):
        build.build({"alpha": log}, hands.Hand({}, {}, {}, {}))


@pytest.mark.parametrize("cell", ["live; retired by O2", "restated", "amended by O2 and O3"])
def test_a_status_the_converter_cant_read_is_refused(cell):
    with pytest.raises(decisions.MigrationError, match="can't read"):
        decisions.meaning(cell, {})


def test_a_restated_name_without_an_alias_is_refused():
    log = (
        "# D\n\n| Id | Ruling | Who, date | Owner section | Status |\n|---|---|---|---|---|\n"
        "| D1, D2 | **Both.** | owner, 2026-11-16 | — | restates nowhere §9 |\n"
    )
    with pytest.raises(decisions.MigrationError, match="names no path the hand aliases give"):
        build.build({"alpha": log}, hands.Hand({}, {}, {}, {}))


@pytest.mark.parametrize(
    ("text", "match"),
    [
        ("# D\n\nno table\n", "no table"),
        ("# D\n\n| Id | Ruling | Who, date | Owner section | Status |\n|--|\n", "separator"),
        (
            "# D\n\n| Id | Ruling | Who, date | Owner section | Status |\n|---|---|---|---|---|\n| O1 | a | b |\n",
            "five cells",
        ),
    ],
)
def test_a_log_that_isnt_todays_form_is_refused(text, match):
    with pytest.raises(decisions.MigrationError, match=match):
        decisions.split_log("alpha", text)


def test_two_rows_of_one_id_in_one_log_are_refused():
    rows = [decisions.Row("alpha", n, "O1", "**x**", "owner, 2026-11-16", "—", "live") for n in (1, 2)]
    with pytest.raises(decisions.MigrationError, match="two rows in one log"):
        decisions.group_rows(rows)


def test_a_hand_file_naming_a_key_twice_is_refused():
    with pytest.raises(decisions.MigrationError, match="names 'a' twice"):
        hands.read_hand({"version": 1, "titles": [{"key": "a", "value": "x"}, {"key": "a", "value": "y"}]})


def test_a_lesson_heading_without_its_date_is_refused():
    with pytest.raises(decisions.MigrationError, match="without its date"):
        migrate.lessons("# L\n\n## Time\n\n### 1. One\n\nText.\n")


def test_a_backlog_row_that_isnt_three_or_four_cells_is_refused():
    head = "# B\n\n| ID | Rule it enforces | The check | Lands with |\n|---|---|---|---|\n"
    with pytest.raises(decisions.MigrationError, match="three or four cells"):
        migrate.backlog(head + "| B1 | a |\n", hands.Hand({}, {}, {}, {}))
    with pytest.raises(decisions.MigrationError, match="no table"):
        migrate.backlog("# B\n", hands.Hand({}, {}, {}, {}))


def test_a_gaps_list_line_that_is_neither_a_bullet_nor_a_group_is_refused():
    with pytest.raises(decisions.MigrationError, match="not a bullet or a group"):
        migrate.gaps("# G\n\n**Gaps:**\n- **A.** x\nstray\n", hands.Hand({}, {}, {}, {}))


def test_a_slug_id_row_that_names_a_relation_is_refused():
    log = (
        "# D\n\n| Id | Ruling | Who, date | Owner section | Status |\n|---|---|---|---|---|\n"
        "| ruled 1 | **One.** | owner, 2026-11-16 | — | superseded by O2 |\n"
    )
    with pytest.raises(decisions.MigrationError, match="a slug-id row is 'superseded by O2'"):
        build.build({"alpha": log}, hands.Hand({}, {}, {}, {}))


def test_a_decision_row_with_no_bold_lead_needs_a_hand_title():
    log = (
        "# D\n\n| Id | Ruling | Who, date | Owner section | Status |\n|---|---|---|---|---|\n"
        "| O1 | No lead here. | owner, 2026-11-16 | — | live |\n"
    )
    with pytest.raises(decisions.MigrationError, match=r"decision row alpha:O1 has no bold lead \(or one"):
        build.build({"alpha": log}, hands.Hand({}, {}, {}, {}))
    _, recs, listed = build.build({"alpha": log}, hands.Hand({"alpha:O1": "One"}, {}, {}, {}))
    assert recs[0].title == "One"
    assert listed == ["hand title: decision alpha:O1: One"]


def test_a_bold_lead_that_only_repeats_the_id_cell_is_no_title():
    """W13: ``**D12, provisional** (§8)`` would make "D12, provisional" a decision's title and slug for good."""
    log = (
        "# D\n\n| Id | Ruling | Who, date | Owner section | Status |\n|---|---|---|---|---|\n"
        "| D1 | **D1** the port's frame | owner, 2026-11-16 | — | live |\n"
    )
    with pytest.raises(decisions.MigrationError, match="decision row alpha:D1 has no bold lead"):
        build.build({"alpha": log}, hands.Hand({}, {}, {}, {}))
    _, recs, _ = build.build({"alpha": log}, hands.Hand({"alpha:D1": "The port's frame"}, {}, {}, {}))
    assert (recs[0].title, recs[0].slug) == ("The port's frame", "the-port-s-frame")


def test_a_hand_status_fills_only_a_row_whose_prose_states_none(result):
    """Owner, 2026-11-28: the 26 rows whose prose states no status get one only where the tree proves it, from the
    hand file, each listed; a hand status can't override what a row's prose states."""
    hand = hands.load_hand(HAND)
    assert _one(result, "backlog", "B19").meta["status"] == "done in part"
    assert _one(result, "backlog", "B19").meta["done_in"] == "step 3a"
    assert _one(result, "backlog", "B2").meta["status"] == "open"
    assert _one(result, "backlog", "B41").meta["status"] == "unknown"  # nothing proves it
    assert len(hand.statuses) == 25
    assert "hand status: backlog B43: done in part, done in PR #44" in result.listed
    head = "# B\n\n" + migrate.BACKLOG_HEAD
    row = "| B1 | A rule | The check. | open |\n"
    with pytest.raises(decisions.MigrationError, match="gives B1 a status, but its prose states open"):
        migrate.backlog(head + row, hands.Hand({}, {}, {}, {}, statuses={"B1": "done"}))


def test_an_owner_section_cites_the_document_its_cell_names():
    """R3's A1: past "cites", a code-span document or a leading name the hand file maps, else the log's design."""
    docs = {"IG": "docs/design/inference_gateway.md"}
    assert decisions.cell_document("boundaries", "cites `npcs_and_sem.md` §6, §7.1", docs) == (
        "docs/design/npcs_and_sem.md"
    )
    assert decisions.cell_document("inference_placement", "IG §6", docs) == "docs/design/inference_gateway.md"
    assert decisions.cell_document("upstream_sync", "`docs/roadmap.md` OD-I11", docs) == "docs/roadmap.md"
    assert decisions.cell_document("boundaries", "cites §9.3", docs) == "docs/design/boundaries.md"
    assert decisions.cell_document("boundaries", "XY §2", docs) == "docs/design/boundaries.md"
    o47 = [dict(e) for e in _one(result_of(), "decisions", "O47").maps("owner_section")]
    assert o47 == [{"log": "inference_placement", "path": "docs/design/inference_gateway.md", "cell": "IG §2"}]


def result_of():
    files = {p.relative_to(TODAY).as_posix(): p.read_text(encoding="utf-8") for p in sorted(TODAY.rglob("*.md"))}
    return migrate.migrate(files, hands.load_hand(HAND))


def test_each_logs_differing_wording_is_kept(result):
    """R3's A3, W1: D20's client_rendering row says "every tier receives the same 0.1 m channels", which world_model's
    body lacks; O4's npcs_and_sem row is kept too, though a restatement, since nothing judges content by hand."""
    d20 = [dict(w) for w in _one(result, "decisions", "D20").maps("wordings")]
    assert [w["log"] for w in d20] == ["client_rendering"]
    assert "every tier receives the same 0.1 m channels" in d20[0]["ruling"]
    assert sum(1 for r in result.records if r.family == "decisions" and r.maps("wordings")) == 9


def test_a_heading_tail_is_an_amended_entry_or_refused(result):
    """R3's A4, W3, E7: lesson 11's ", reworded 2026-11-20" is a dated amendment (RL10)."""
    assert [dict(a) for a in _one(result, "lessons", "11").maps("amended")] == [
        {"date": "2026-11-20", "why": "reworded"}
    ]
    with pytest.raises(decisions.MigrationError, match="a heading tail the converter can't read"):
        migrate.lessons("# L\n\n## World and physics\n\n### 1. One (2026-11-16, moved)\n\nText.\n")


def test_a_hand_done_in_without_a_status_is_refused():
    """R3's A10, E9."""
    with pytest.raises(decisions.MigrationError, match="gives B3 a done_in but no status"):
        hands.read_hand({"version": 1, "done_in": [{"key": "B3", "value": "PR #1"}]})


def test_a_gaps_file_with_no_group_line_is_refused_not_a_crash():
    """R3's E3: a generated gaps file reaching the converter."""
    with pytest.raises(decisions.MigrationError, match="no group line"):
        migrate.gaps("<!-- Generated -->\n# Known gaps\n\n## Physics\n", hands.Hand({}, {}, {}, {}))


def test_a_restated_id_that_is_no_record_is_listed(result):
    """Delta DA5: RT1 to RT4 are the realtime design's, so they stay out of restates, and each is listed."""
    rt = [line for line in result.listed if line.startswith("restated id that is no record")]
    assert [line.rsplit(": ", 1)[1] for line in rt] == ["RT1", "RT2", "RT3", "RT4"]
