"""Does the frozen llama.cpp build hold r1's grammar? (build checklist, round 1 W14: "a test that the grammar emits
r1's keys in the brief's §3 order on the frozen llama.cpp build, and that it honours every integer range r1 relies
on"; ``uniqueItems`` isn't used, so the plan's duplicates fall to ``plan_ref``.)

Empirically: B1's and B3's requests, with pack 1's messages and schema, on dev prompts and seeds, and every reply held
to the schema by ``violations`` (the subset of JSON Schema the packs use) and to the brief's key order, keys read in
the order the model wrote them. Run by hand on the mini, against its frozen server, from ``spikes/``:

    python -m specgen1b.probe_grammar --endpoint <url> --model S --pack specgen1b/packs/pack_01.yaml \\
        --prompts 10 --seeds 0 1 2 --out <report.json>
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import protocol  # stage 1's, read-only

from specgen1b import loop, prompts, serve
from specgen1b.arms import ARMS
from specgen1b.instrument import load_instrument
from specgen1b.pack import read_pack


def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out = dict(pairs)
    out["__order__"] = [k for k, _ in pairs]
    return out


def _type_ok(v: Any, t: str) -> bool:
    if t == "integer":
        return type(v) is int
    return {"object": dict, "array": list, "string": str}[t] is type(v)


def _scalar(v: Any, s: Mapping[str, Any], at: str) -> list[str]:
    bad = []
    if "const" in s and v != s["const"]:
        bad.append(f"{at}: {v!r} isn't {s['const']!r}")
    if "enum" in s and v not in s["enum"]:
        bad.append(f"{at}: {v!r} isn't one of the enum")
    if "pattern" in s and not (isinstance(v, str) and re.fullmatch(s["pattern"], v)):
        bad.append(f"{at}: {v!r} doesn't match {s['pattern']}")
    if "maxLength" in s and isinstance(v, str) and len(v) > s["maxLength"]:
        bad.append(f"{at}: longer than {s['maxLength']}")
    if "minimum" in s and type(v) is int and v < s["minimum"]:
        bad.append(f"{at}: {v} under {s['minimum']}")
    if "maximum" in s and type(v) is int and v > s["maximum"]:
        bad.append(f"{at}: {v} over {s['maximum']}")
    return bad


def violations(v: Any, s: Mapping[str, Any], at: str = "$") -> list[str]:
    """Where ``v`` breaks ``s``; objects must carry ``__order__`` (``_pairs``) so key order is checked too."""
    if "anyOf" in s:
        tries = [violations(v, alt, at) for alt in s["anyOf"]]
        return [] if any(not t for t in tries) else [f"{at}: matches no alternative ({min(tries, key=len)[0]})"]
    if "type" in s and not _type_ok(v, s["type"]):
        return [f"{at}: not {s['type']}"]
    bad = _scalar(v, s, at)
    if isinstance(v, list):
        if not s.get("minItems", 0) <= len(v) <= s.get("maxItems", len(v)):
            bad.append(f"{at}: {len(v)} items, outside {s.get('minItems')}..{s.get('maxItems')}")
        bad += [x for i, item in enumerate(v) for x in violations(item, s.get("items", {}), f"{at}[{i}]")]
    if isinstance(v, dict) and "properties" in s:
        bad += _object(v, s, at)
    return bad


def _object(v: Mapping[str, Any], s: Mapping[str, Any], at: str) -> list[str]:
    order = [k for k in v.get("__order__", []) if k != "__order__"]
    keys = list(s["properties"])
    bad = [f"{at}: missing {k}" for k in s.get("required", []) if k not in v]
    bad += [f"{at}: unknown key {k}" for k in order if k not in keys]
    if [k for k in keys if k in order] != [k for k in order if k in keys]:
        bad.append(f"{at}: keys in the order {order}, not the schema's {keys}")
    bad += [x for k in order if k in keys for x in violations(v[k], s["properties"][k], f"{at}.{k}")]
    return bad


def check_reply(content: str, schema: Mapping[str, Any]) -> list[str]:
    try:
        obj = json.loads(content, object_pairs_hook=_pairs)
    except ValueError as exc:  # JSONDecodeError, or an integer past Python's digit limit: a range the grammar broke
        return [f"not JSON the grammar allows: {str(exc)[:80]}"]
    except RecursionError:
        return ["nested deeper than any r1 reply can be"]
    return violations(obj, schema)


def probe(chat: loop.Chat, pack_path: Path, n_prompts: int, seeds: Sequence[int]) -> dict[str, Any]:
    inst, arms_yaml = load_instrument(), protocol.load_arms()
    pack = read_pack(pack_path, inst)
    chosen = [p for p in prompts.tuning_pool() if p["stratum"] in prompts.POSSIBLE][:n_prompts]
    arms = ("B1", "B3")
    report: dict[str, Any] = {
        "pack": pack.sha256,
        "arms": list(arms),
        "prompts": [p["id"] for p in chosen],
        "seeds": list(seeds),
        "replies": 0,
        "truncated": 0,
        "checked": 0,
        "violations": [],
    }  # what ran, so the report shows its own arguments (build delta 1, W14)
    for name in arms:
        schema = pack.schema(ARMS[name])
        for p in chosen:
            for seed in seeds:
                body = loop.request_body(arms_yaml, pack.messages(ARMS[name], p["text"]), seed, schema)
                reply, _ = chat(body)
                report["replies"] += 1
                if reply.finish == "length" or reply.context_overflow:
                    report["truncated"] += 1  # a truncated reply can't be held to the grammar's end: counted apart
                    continue
                report["checked"] += 1
                bad = check_reply(reply.content, schema)
                if bad:
                    report["violations"].append({"arm": name, "prompt": p["id"], "seed": seed, "where": bad[:5]})
    return report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--endpoint", required=True, help="never written to any file")
    ap.add_argument("--model", required=True, choices=("S", "R"))
    ap.add_argument("--pack", required=True)
    ap.add_argument("--prompts", type=int, default=10)
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    chat, runtime = serve.local(args.endpoint, protocol.load_arms(), args.model)
    report = {"runtime": runtime, "model": args.model, **probe(chat, Path(args.pack), args.prompts, args.seeds)}
    Path(args.out).write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    print(
        f"probe_grammar: {report['replies']} replies, {report['truncated']} truncated, {report['checked']} checked,"
        f" {len(report['violations'])} with violations"
    )
    return 0 if not report["violations"] else 1


if __name__ == "__main__":
    sys.exit(main())
