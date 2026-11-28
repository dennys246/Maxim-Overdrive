"""Decision records built from today's logs (records_layout §8), with the proof that statuses survive.

``build`` turns the logs into one record per decision and a ``_header.md`` per log: the migration's stage 1, and
``migrate-branch``'s reading of a late branch's old logs. Every derived status must mean what the original cell meant,
or the build fails: a converter bug, never a listed exception. The migration commit kept the cells the fields don't
render byte for byte in ``legacy`` for its round trip (RL11); the presentation commit removed them.
"""

from __future__ import annotations

# TEMPORARY(phase1/records-build): the migration's converter, kept only so late branches can run migrate-branch;
# deleted with it (RL17) once phase1/regions-design and phase1/slice2-design have migrated and merged.
from collections.abc import Mapping

from records import DECISION, Record, file_name, slugify
from records_decisions import (
    Meaning,
    MigrationError,
    Row,
    group_rows,
    is_restatement,
    lead_title,
    meaning,
    numbered_id,
    owner_sections,
    primary,
    relations,
    restated_ids,
    slug_id,
    split_log,
    who_and_date,
    wordings,
)
from records_fields import UNKNOWN
from records_hand import Hand
from records_index import Relations, status

ROOT = "docs/design/decisions/"


def row_keys(rows: list[Row]) -> dict[tuple[str, int], str]:
    """Each row's hand key, ``<log>:<id cell>``, with ``:<n>`` from the second row of one id cell in one log."""
    seen: dict[str, int] = {}
    out = {}
    for row in rows:
        key = f"{row.log}:{row.id_cell}"
        seen[key] = seen.get(key, 0) + 1
        out[(row.log, row.position)] = key if seen[key] == 1 else f"{key}:{seen[key]}"
    return out


def _title(row: Row, keys: Mapping[tuple[str, int], str], hand: Hand, listed: list[str]) -> str:
    lead = lead_title(row.ruling)
    if lead and lead != row.id_cell:  # D12's lead is "D12, provisional": its id cell, not a title (W13)
        return lead
    key = keys[(row.log, row.position)]
    if key not in hand.titles:
        raise MigrationError(f"decision row {key} has no bold lead (or one that only repeats its id) and no hand title")
    listed.append(f"hand title: decision {key}: {hand.titles[key]}")
    return hand.titles[key]


Held = Mapping[str, Mapping[str, set[str]]]
External = Mapping[tuple[str, int], list[dict[str, str]]]


def _raw(
    group: list[Row], held: Held, external: External, title: str, *, hand: Hand, known: set[str]
) -> dict[str, object]:
    """The record's front matter: every field from the primary row and the relations held by it; ``known`` are the
    numbered ids the logs hold, so a restating row's ids are kept only where they are records."""
    source = primary(group)
    parsed = numbered_id(source.id_cell)
    ident, qualifier = parsed if parsed else (slug_id(source.id_cell, title), None)
    who, date = who_and_date(source.who_date)
    restated = meaning(source.status, hand.aliases).base
    if restated.startswith("restates ") and restated.removeprefix("restates ") not in hand.aliases.values():
        raise MigrationError(f"decisions/{source.log}.md: {restated!r} names no path the hand aliases give")
    mine = held.get(str(ident), {})
    raw: dict[str, object] = {
        "version": 1, "id": ident, "slug": slugify_for(ident, title), "title": title, "date": date, "who": who,
        "owner_section": owner_sections(group, hand.documents), "wordings": wordings(group, source),
        **{rel: sorted(mine.get(rel, ())) for rel in ("supersedes", "amends", "confirms", "corrects")},
        "amended_by_external": _externals(group, external),
        "also_in": sorted({r.log for r in group} - {source.log}),
        "restates": [i for i in ([] if parsed else restated_ids(source.id_cell)) if i in known]
        + ([restated.removeprefix("restates ")] if restated.startswith("restates ") else []),
    }  # fmt: skip
    if qualifier:
        raw["qualifier"] = qualifier
    return raw


def slugify_for(ident: object, title: str) -> str:
    """A numbered record's slug is its title's; a slug id is its own slug."""
    return str(ident) if not numbered_id(str(ident)) else slugify(title)


def _externals(group: list[Row], external: Mapping[tuple[str, int], list[dict[str, str]]]) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    for row in sorted(group, key=lambda r: r.log):
        out += [e for e in external.get((row.log, row.position), []) if e not in out]
    return out


def _record(raw: Mapping[str, object], body: str, directory: str) -> Record:
    meta = DECISION.read(dict(raw), "a migrated decision")
    rel = f"{ROOT}{directory}/{file_name('decisions', meta['id'], str(meta['slug']))}"
    return Record("decisions", rel, meta, body)


def build(logs: Mapping[str, str], hand: Hand) -> tuple[dict[str, str], list[Record], list[str]]:
    """(each log's ``_header.md`` text by path, the decision records, the listing for the commit)."""
    heads, rows = {}, []
    for log in sorted(logs):
        head, found = split_log(log, logs[log])
        heads[f"{ROOT}{log}/_header.md"] = head
        rows += found
    keys = row_keys(rows)
    held, external = relations(rows)
    listed: list[str] = []
    groups = group_rows(rows)
    known = {str(p[0]) for r in rows if (p := numbered_id(r.id_cell))}
    bare = []
    for group in groups:
        source = primary(group)
        raw = _raw(group, held, external, _title(source, keys, hand, listed), hand=hand, known=known)
        bare.append(_record(raw, source.ruling + "\n", source.log))
    records = _checked(groups, bare, hand)
    listed += _unknowns(records)
    listed += [  # a restated id that is no record here (RT1 to RT4): listed, never dropped silently (DA5)
        f"restated id that is no record: decisions/{g[0].log}.md {g[0].id_cell}: {i}"
        for g in groups
        if numbered_id(g[0].id_cell) is None
        for i in restated_ids(g[0].id_cell)
        if i not in known
    ]
    listed += [f"hand alias: {name} restates {path}" for name, path in sorted(hand.aliases.items())]
    return heads, records, listed


def _checked(groups: list[list[Row]], records: list[Record], hand: Hand) -> list[Record]:
    """The records, once each row's derived status is shown to mean what its original cell meant."""
    rel = Relations.of(records)
    for group, record in zip(groups, records, strict=True):
        for row in group:
            restates_ok = is_restatement(row) and row is not primary(group)
            _same_meaning(row, status(record, row.log, rel), hand, restates_ok=restates_ok)
    return records


def _same_meaning(row: Row, derived: str, hand: Hand, *, restates_ok: bool) -> None:
    """A derived status means what its cell meant: the same relations, and the same base, where a restating row's
    derived base may name the decision ids its id cell restates beside the target its cell named (R3's W4)."""
    was, now = meaning(row.status, hand.aliases), meaning(derived, hand.aliases)
    if was == now or (restates_ok and was.parts == now.parts) or _restates_more(was, now):
        return
    raise MigrationError(
        f"decisions/{row.log}.md row {row.position} ({row.id_cell}): status {row.status!r} derives as {derived!r}"
    )


def _restates_more(was: Meaning, now: Meaning) -> bool:
    if was.parts != now.parts or not (was.base.startswith("restates ") and now.base.startswith("restates ")):
        return False
    return was.base.removeprefix("restates ") in now.base.removeprefix("restates ").split(", ")


def _unknowns(records: list[Record]) -> list[str]:
    return [f"unknown: {r.path}: {k}" for r in records for k, v in r.meta.items() if v == UNKNOWN]
