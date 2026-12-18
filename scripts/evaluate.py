"""Compare Markdown, layout and evidence-anchored reviewer scores on a JSONL batch."""

import argparse
import hashlib
import json
from pathlib import Path
from statistics import mean

from markdown_it import MarkdownIt
from analyze import check, lint, load, report, table

DIMS = ("coverage", "depth", "instruction", "readability")


def write(path, value):
    with Path(path).open("x", encoding="utf-8") as f:
        f.write(
            value
            if isinstance(value, str)
            else json.dumps(value, ensure_ascii=False, indent=2) + "\n"
        )


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def article_html(text):
    parser = MarkdownIt("commonmark", {"html": False}).enable("table")
    tokens = parser.parse(text)
    for tok in tokens:
        for child in tok.children or []:
            if child.type == "image":
                child.type = "text"
                child.content = "[image]"
                child.attrs = {}
            elif child.type == "link_open":
                child.attrs = {}
    return parser.renderer.render(tokens, parser.options, {})


def documents(path):
    seen = set()
    with Path(path).open(encoding="utf-8-sig") as f:
        for line in f:
            row = json.loads(line)
            key = row["id"]
            check(
                isinstance(key, str) and key.strip() and key not in seen,
                "Duplicate or invalid document ID",
            )
            check(isinstance(row["article"], str), "Missing article")
            seen.add(key)
            yield row
    check(seen, "Empty input")


def prepare(rows, path):
    write(
        path,
        [
            dict(
                id=r["id"], sha256=digest(r["article"]), html=article_html(r["article"])
            )
            for r in rows
        ],
    )


def validate_review(review, text):
    check(
        set(review["scores"]) == set(DIMS) == set(review["evidence"]),
        "Check score and evidence keys",
    )
    check(
        review["verification"] in ("supported", "contradicted", "unverified", "mixed"),
        "Invalid verification",
    )
    check(
        isinstance(review["priority_fix"], str) and review["priority_fix"].strip(),
        "Missing fix",
    )
    for k, v in review["scores"].items():
        check(
            v is None or (type(v) == int and 0 <= v <= 4),
            "Expected ordinal score or null",
        )
        ev = review["evidence"][k]
        if v is None and ev is None:
            continue
        pos = ev["line"]
        check(
            type(pos) == int and 1 <= pos <= len(text.splitlines()),
            "Bad line reference",
        )
        check(
            isinstance(ev["note"], str) and ev["note"].strip(), "Missing justification"
        )
    return review


def indexed(items):
    result = {r["id"]: r for r in items}
    check(len(result) == len(items), "Repeated result ID")
    return result


def evaluate(rows, reviews=(), layout=None):
    grades = indexed(reviews)
    boxes = indexed(layout["rows"]) if layout else {}
    out = []
    pairs = set()
    keys = set()
    for r in rows:
        key = r["id"]
        check(key not in keys, "Duplicate ID")
        keys.add(key)
        text = r["article"]
        task = r.get("task", key)
        system = r.get("system", "candidate")
        check(
            isinstance(task, (int, str))
            and str(task).strip()
            and isinstance(system, str)
            and system.strip(),
            "Missing task or system",
        )
        check((task, system) not in pairs, "Duplicate task and system")
        pairs.add((task, system))
        row = dict(
            id=key,
            task=task,
            system=system,
            sha256=digest(text),
            issues=lint(text, [], []),
        )
        if key in grades:
            row["review"] = validate_review(grades[key], text)
        if layout is not None:
            check(
                key in boxes and boxes[key]["sha256"] == row["sha256"],
                "Missing or stale layout",
            )
            row["layout"] = boxes[key]["sizes"]
            for width in ("390", "1200"):
                check(
                    all(
                        type(row["layout"][width][k]) == int
                        and row["layout"][width][k] >= 0
                        for k in ("page_px", "wide_tables", "wide_code", "contained_px")
                    ),
                    "Invalid geometry",
                )
        out.append(row)
    check(
        keys and not ((set(grades) | set(boxes)) - keys), "Empty batch or unknown IDs"
    )
    return out


def summarize(rows):
    summary = {}
    for s in sorted({r["system"] for r in rows}):
        sub = [r for r in rows if r["system"] == s]
        scores = {}
        for k in DIMS:
            vals = [
                r["review"]["scores"][k]
                for r in sub
                if r.get("review", {}).get("scores", {}).get(k) is not None
            ]
            scores[k] = dict(n=len(vals), mean=round(mean(vals), 3) if vals else None)
        summary[s] = dict(
            n=len(sub), flagged=sum(bool(r["issues"]) for r in sub), scores=scores
        )
    return summary


def pairwise(rows):
    systems = sorted({r["system"] for r in rows})
    pairs = []
    for i, s in enumerate(systems):
        for t in systems[i + 1 :]:
            a, b = [{r["task"]: r for r in rows if r["system"] == u} for u in (s, t)]
            common = a.keys() & b.keys()
            item = dict(
                left=s,
                right=t,
                matched=len(common),
                left_only=sorted(a.keys() - b.keys(), key=str),
                right_only=sorted(b.keys() - a.keys(), key=str),
            )
            for dim in DIMS:
                counts = dict(left=0, right=0, tie=0, unscored=0)
                for key in common:
                    x, y = [
                        r[key].get("review", {}).get("scores", {}).get(dim)
                        for r in (a, b)
                    ]
                    counts[
                        "unscored"
                        if None in (x, y)
                        else "left"
                        if x > y
                        else "right"
                        if y > x
                        else "tie"
                    ] += 1
                item[dim] = counts
            pairs.append(item)
    return pairs


def render(rows):
    body = table(
        "Document checks",
        ["ID", "System", "Issues", "Overflow px (390 / 1200)", "Source verification"],
        [
            [
                r["id"],
                r["system"],
                ", ".join(f"{e['rule']} @ {e['line']}" for e in r["issues"]) or "None",
                " / ".join(str(r["layout"][w]["page_px"]) for w in ("390", "1200"))
                if "layout" in r
                else "Unmeasured",
                r.get("review", {}).get("verification", "Unreviewed"),
            ]
            for r in rows
        ],
    )
    body += table(
        "Review evidence",
        ["ID", "Dimension", "Score / 4", "Line", "Reviewer note"],
        [
            [
                r["id"],
                k,
                v if v is not None else "—",
                ev.get("line", "—"),
                ev.get("note", "—"),
            ]
            for r in rows
            if "review" in r
            for k, v in r["review"]["scores"].items()
            for ev in [r["review"]["evidence"][k] or {}]
        ],
    )
    body += table(
        "Priority repairs",
        ["ID", "Fix"],
        [[r["id"], r["review"]["priority_fix"]] for r in rows if "review" in r],
    )
    return report(
        "Agent report evaluation",
        False,
        {
            "Reports": len(rows),
            "Reviewed": sum("review" in r for r in rows),
            "Markdown flags": sum(bool(r["issues"]) for r in rows),
        },
        "Scores come from supplied reviews. Unmeasured dimensions are left open.",
        body,
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("batch")
    for option in ("prepare", "layout", "reviews", "json", "html"):
        p.add_argument("--" + option)
    a = p.parse_args()
    rows = list(documents(a.batch))
    if a.prepare:
        prepare(rows, a.prepare)
    if a.json or a.html:
        result = evaluate(
            rows,
            load(a.reviews) if a.reviews else [],
            load(a.layout) if a.layout else None,
        )
        if a.json:
            write(
                a.json,
                dict(
                    systems=summarize(result), pairs=pairwise(result), documents=result
                ),
            )
        if a.html:
            write(a.html, render(result))
    elif not a.prepare:
        p.error("Choose --prepare, --json or --html")


if __name__ == "__main__":
    main()
