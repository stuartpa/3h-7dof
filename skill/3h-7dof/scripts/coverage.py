#!/usr/bin/env python3
"""Validate 3H/7DOF registers and produce a coverage report section in Markdown.

Usage:
  python coverage.py --ideas "10 Idea Register.md" [--decisions "11 Decision Register.md"] [--json]

Standard library only. Exit code 0 when valid, 1 when validation errors were found.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter

HORIZONS = ["H1", "H2", "H3"]
DOFS = [f"DOF{i}" for i in range(1, 8)]
DOF_NAMES = {
    "DOF1": "Existing products, existing customers",
    "DOF2": "Existing products, new customers",
    "DOF3": "New products and services",
    "DOF4": "New delivery approaches",
    "DOF5": "New geographies",
    "DOF6": "New industry structure",
    "DOF7": "New competitive arenas",
}
DISPOSITIONS = {"proposed", "accepted", "rejected", "deferred", "superseded", "merged"}
COVERAGE = {"not-assessed", "represented", "partial", "missing", "n/a"}
DECISION_STATUS = {"accepted", "rejected", "deferred", "superseded"}
IDEA_COLS = ["ID", "Title", "Contributor", "Source", "Date", "Horizon", "DOF",
             "Disposition", "Coverage", "Doc section", "Related", "Notes"]
DECISION_COLS = ["ID", "Date", "Decision", "Ideas", "Decided by", "Status", "Rationale"]


def parse_table(text: str, required: list[str]) -> list[dict[str, str]]:
    """Return rows of the first Markdown table whose header contains all required columns."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if not line.strip().startswith("|"):
            continue
        header = [c.strip() for c in line.strip().strip("|").split("|")]
        if not all(col in header for col in required):
            continue
        rows = []
        for row_line in lines[i + 2:]:
            s = row_line.strip()
            if not s.startswith("|"):
                break
            cells = [c.strip() for c in s.strip("|").split("|")]
            cells += [""] * (len(header) - len(cells))
            rows.append(dict(zip(header, cells)))
        return rows
    raise ValueError(f"No table with columns {required} found")


def split(value: str) -> list[str]:
    return [v.strip() for v in re.split(r"[;,]", value or "") if v.strip()]


def analyse(ideas: list[dict], decisions: list[dict] | None = None) -> dict:
    decisions = decisions or []
    errors: list[str] = []

    ids = [r["ID"] for r in ideas]
    for dup, n in Counter(ids).items():
        if n > 1:
            errors.append(f"Duplicate idea ID {dup} ({n} rows)")
    idea_ids = set(ids)

    decided: dict[str, set[str]] = {}
    for d in decisions:
        if not re.fullmatch(r"D-\d{4,}", d["ID"]):
            errors.append(f"Malformed decision ID '{d['ID']}'")
        status = d.get("Status", "").lower()
        if status not in DECISION_STATUS:
            errors.append(f"{d['ID']}: invalid Status '{d.get('Status')}'")
        if not d.get("Decided by"):
            errors.append(f"{d['ID']}: Decided by is empty")
        for ref in split(d.get("Ideas", "")):
            if ref not in idea_ids:
                errors.append(f"{d['ID']}: references unknown idea {ref}")
            decided.setdefault(ref, set()).add(status)

    cells = {(dof, h): {"ideas": 0, "accepted": 0, "represented": 0, "partial": 0} for dof in DOFS for h in HORIZONS}
    attention: list[dict] = []
    disp_counts: Counter = Counter()
    cov_counts: Counter = Counter()
    unclassified = []

    for r in ideas:
        iid = r["ID"]
        if not re.fullmatch(r"I-\d{4,}", iid):
            errors.append(f"Malformed idea ID '{iid}'")
        disp = r.get("Disposition", "").lower()
        cov = r.get("Coverage", "").lower()
        if disp not in DISPOSITIONS:
            errors.append(f"{iid}: invalid Disposition '{r.get('Disposition')}'")
        if cov not in COVERAGE:
            errors.append(f"{iid}: invalid Coverage '{r.get('Coverage')}'")
        disp_counts[disp] += 1
        cov_counts[cov] += 1

        hs, ds = split(r.get("Horizon", "")), split(r.get("DOF", ""))
        for v in hs:
            if v not in HORIZONS and v != "?":
                errors.append(f"{iid}: invalid Horizon '{v}'")
        for v in ds:
            if v not in DOFS and v != "?":
                errors.append(f"{iid}: invalid DOF '{v}'")

        if disp in ("accepted", "rejected") and disp not in decided.get(iid, set()):
            errors.append(f"{iid}: disposition '{disp}' has no matching decision")
        if cov in ("represented", "partial") and not r.get("Doc section"):
            errors.append(f"{iid}: coverage '{cov}' but no Doc section")

        if hs and ds and hs[0] in HORIZONS and ds[0] in DOFS:
            c = cells[(ds[0], hs[0])]
            c["ideas"] += 1
            if disp == "accepted":
                c["accepted"] += 1
                if cov in ("represented", "partial"):
                    c[cov] += 1
        else:
            unclassified.append(iid)

        reason = None
        if disp == "accepted" and cov == "missing":
            reason = "Accepted but missing from the document"
        elif disp == "accepted" and cov == "partial":
            reason = "Accepted but only partly represented"
        elif disp == "accepted" and cov == "not-assessed":
            reason = "Accepted but not yet assessed against the document"
        elif disp == "rejected" and cov in ("represented", "partial"):
            reason = "Rejected but still appears in the document"
        elif disp == "proposed":
            reason = "Awaiting an author decision"
        if reason:
            attention.append({"id": iid, "title": r.get("Title", ""), "reason": reason})

    order = {"Rejected but still appears in the document": 0, "Accepted but missing from the document": 1,
             "Accepted but only partly represented": 2, "Accepted but not yet assessed against the document": 3,
             "Awaiting an author decision": 4}
    attention.sort(key=lambda a: (order[a["reason"]], a["id"]))
    empty = [f"{dof} x {h}" for (dof, h), c in cells.items() if c["ideas"] == 0]

    return {
        "total": len(ideas),
        "dispositions": dict(disp_counts),
        "coverage": dict(cov_counts),
        "cells": {f"{d}|{h}": v for (d, h), v in cells.items()},
        "attention": attention,
        "empty_cells": empty,
        "unclassified": unclassified,
        "errors": errors,
    }


def pct(c: dict) -> str:
    if c["accepted"] == 0:
        return "-"
    return f"{round(100 * (c['represented'] + 0.5 * c['partial']) / c['accepted'])}%"


def to_markdown(res: dict) -> str:
    out = ["## Summary", ""]
    out.append(f"Ideas: **{res['total']}** · " + " · ".join(f"{k}: {v}" for k, v in sorted(res["dispositions"].items())))
    out.append("")
    out.append("Coverage: " + " · ".join(f"{k}: {v}" for k, v in sorted(res["coverage"].items())))
    out += ["", "## Coverage matrix", "",
            "Each cell: ideas / accepted / % of accepted represented (partial counts as half).", "",
            "| Degree of freedom | H1 | H2 | H3 |", "|---|---|---|---|"]
    for dof in DOFS:
        row = [f"{dof} {DOF_NAMES[dof]}"]
        for h in HORIZONS:
            c = res["cells"][f"{dof}|{h}"]
            row.append(f"{c['ideas']} / {c['accepted']} / {pct(c)}")
        out.append("| " + " | ".join(row) + " |")
    out += ["", "## Needs author attention", ""]
    if res["attention"]:
        out += ["| Idea | Title | Reason |", "|---|---|---|"]
        out += [f"| {a['id']} | {a['title']} | {a['reason']} |" for a in res["attention"]]
    else:
        out.append("Nothing outstanding.")
    out += ["", "## Under-explored cells", "", ", ".join(res["empty_cells"]) or "None."]
    if res["unclassified"]:
        out += ["", "## Unclassified ideas", "", ", ".join(res["unclassified"])]
    out += ["", "## Validation", ""]
    out += [f"- {e}" for e in res["errors"]] or ["No errors."]
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--ideas", required=True)
    ap.add_argument("--decisions")
    ap.add_argument("--json", action="store_true", help="emit JSON instead of Markdown")
    args = ap.parse_args(argv)
    with open(args.ideas, encoding="utf-8") as f:
        ideas = parse_table(f.read(), ["ID", "Horizon", "DOF", "Disposition", "Coverage"])
    decisions = []
    if args.decisions:
        with open(args.decisions, encoding="utf-8") as f:
            decisions = parse_table(f.read(), ["ID", "Ideas", "Status"])
    res = analyse(ideas, decisions)
    print(json.dumps(res, indent=2) if args.json else to_markdown(res))
    return 1 if res["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
