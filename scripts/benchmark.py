"""Reproduce the public report audit. Fetching data is an explicit separate command."""

import argparse
import csv
import io
import json
import random
import statistics
import urllib.request
import hashlib
import re
from itertools import combinations
from collections import Counter, defaultdict
from pathlib import Path
import markdown_it
from evaluate import DIMS, evaluate, prepare, write, digest, indexed
from analyze import check, load

BASE = Path(__file__).resolve().parents[1] / "benchmark"
SOURCES = load(BASE / "sources.json")
SYSTEMS = [Path(s).stem for s in SOURCES if "search.jsonl" in s]
LABELS = dict(
    zip(DIMS, ("Comprehensiveness", "depth", "instruction following", "readability"))
)
PILOT = (19, 39, 41)


def validate(buf, meta):
    check(
        hashlib.sha256(buf).hexdigest() == meta["sha256"], "Source fingerprint mismatch"
    )
    return buf


def fetch(folder):
    folder.mkdir(parents=True, exist_ok=True)
    for name, meta in SOURCES.items():
        p = folder / name
        if p.exists():
            validate(p.read_bytes(), meta)
            continue
        check(
            meta["url"].startswith(
                (
                    "https://huggingface.co/datasets/muset-ai/",
                    "https://spec.commonmark.org/",
                )
            ),
            "Unexpected data host",
        )
        with urllib.request.urlopen(meta["url"], timeout=90) as res:
            buf = validate(res.read(40_000_000), meta)
        with p.open("xb") as out:
            out.write(buf)


def dataset(root):
    inputs = {
        n: validate((root / n).read_bytes(), m).decode() for n, m in SOURCES.items()
    }
    examples = json.loads(inputs.pop("spec.json"))
    annotations = [
        json.loads(line)
        for line in inputs.pop("human_RACE_annotation.jsonl").splitlines()
    ]
    tasks = {}
    batch = []
    for file, lines in inputs.items():
        sys = Path(file).stem
        data = indexed([json.loads(x) for x in lines.splitlines()])
        check(set(data) == set(range(1, 101)), "Unexpected task IDs")
        for i, r in sorted(data.items()):
            check(
                tasks.setdefault(i, r["prompt"]) == r["prompt"]
                and r["article"].strip(),
                "Missing or mismatched data",
            )
            batch.append(
                dict(id=f"{i}/{sys}", task=i, system=sys, article=r["article"])
            )
    check(len(batch) == 400 and len(examples) == 652, "Unexpected data size")
    return batch, tasks, annotations, examples


def masked(row):
    return digest(row["id"])[:8], re.sub(
        '^<img [^>]*class="logo".*?>', "", row["article"]
    )


def export_pilot(batch, tasks, folder):
    for i in PILOT:
        sub = folder / f"blind{i}"
        sub.mkdir(exist_ok=False, parents=True)
        write(sub / "task.txt", tasks[i])
        for r in batch:
            if r["task"] == i:
                alias, body = masked(r)
                write(sub / (alias + ".md"), body)


def human(records):
    grouped = defaultdict(list)
    collisions = Counter()
    for r in records:
        i = r["id"]
        collisions[i, r["annotation_id"]] += 1
        check(
            set(SYSTEMS) == set(r["overall_scores"]) == set(r["dimension_scores"]),
            "Missing system score",
        )
        for sys in SYSTEMS:
            d = {k: r["dimension_scores"][sys][v] for k, v in LABELS.items()}
            d["overall"] = r["overall_scores"][sys]
            check(
                all(type(v) in (int, float) and 0 <= v <= 100 for v in d.values()),
                "Invalid human score",
            )
            grouped[i, sys].append(d)
    check(
        set(grouped) == {(i, s) for i in range(1, 51) for s in SYSTEMS}
        and all(len(v) == 3 for v in grouped.values()),
        "Unexpected annotation coverage",
    )
    return {
        k: {dim: statistics.mean(x[dim] for x in scores) for dim in (*DIMS, "overall")}
        for k, scores in grouped.items()
    }, sorted({i for (i, _), n in collisions.items() if n > 1})


def bootstrap(diffs):
    rng = random.Random(19041)
    averages = sorted(
        sum(rng.choices(diffs, k=len(diffs))) / len(diffs) for _ in range(10000)
    )
    return [
        round(x, 2) for x in (statistics.mean(diffs), averages[249], averages[9749])
    ]


def preference(left, right, ref_left, ref_right):
    if left == right and ref_left == ref_right:
        return "both_tie"
    if left == right:
        return "skill_tie"
    if ref_left == ref_right:
        return "expert_tie"
    return "agree" if (left > right) == (ref_left > ref_right) else "disagree"


def compare(pilot, ref):
    out = {}
    for k in DIMS:
        counts = Counter()
        for i in PILOT:
            for a, b in combinations(SYSTEMS, 2):
                x, y = [pilot[i, s]["scores"][k] for s in (a, b)]
                check(None not in (x, y), "Pilot score missing")
                counts[preference(x, y, ref[i, a][k], ref[i, b][k])] += 1
        out[k] = dict(counts)
    return out


def run(batch, annotations, spec, layout):
    ref, duplicates = human(annotations)
    reviews = indexed(load(BASE / "reviews.json"))
    pilot = {}
    supplied = []
    for r in batch:
        if r["task"] in PILOT:
            alias, body = masked(r)
            check(
                len(body.splitlines()) == len(r["article"].splitlines()),
                "Line mapping changed",
            )
            review = reviews[alias]
            pilot[r["task"], r["system"]] = review
            supplied.append(dict(review, id=r["id"]))
    check(len(reviews) == len(pilot) == 12, "Invalid pilot size")
    rows = evaluate(batch, supplied, layout)
    parser = markdown_it.MarkdownIt("commonmark")
    failed = [s["example"] for s in spec if parser.render(s["markdown"]) != s["html"]]
    result = dict(
        engine={k: v for k, v in layout.items() if k != "rows"},
        parser=markdown_it.__version__,
        commonmark=dict(total=len(spec), different=failed),
        annotations=len(annotations),
        duplicate_tasks=duplicates,
        pilot=compare(pilot, ref),
        systems={},
        paired={},
        pilot_map={},
    )
    buf = io.StringIO()
    csvout = csv.writer(buf, lineterminator="\n")
    csvout.writerow(
        [
            "task",
            "system",
            "mask",
            "flags",
            "mobile_px",
            "desktop_px",
            "mobile_contained_px",
            "desktop_contained_px",
            "mobile_wide_code",
            "desktop_wide_code",
            *[f"expert_{k}" for k in (*DIMS, "overall")],
            *[f"skill_{k}" for k in DIMS],
        ]
    )
    for r in rows:
        i, s = r["task"], r["system"]
        alias = r["id"]
        mask = digest(alias)[:8] if i in PILOT else ""
        if mask:
            result["pilot_map"][mask] = [i, s]
        flags = "|".join(f"{x['rule']}@{x['line'] or 0}" for x in r["issues"])
        sizes = r["layout"]
        csvout.writerow(
            [
                i,
                s,
                mask,
                flags,
                *[
                    sizes[w][key]
                    for key in ("page_px", "contained_px", "wide_code")
                    for w in ("390", "1200")
                ],
                *[
                    round(ref[i, s][k], 4) if (i, s) in ref else ""
                    for k in (*DIMS, "overall")
                ],
                *[r["review"]["scores"][k] if mask else "" for k in DIMS],
            ]
        )
    for s in SYSTEMS + ["all"]:
        selected = [r for r in rows if s == "all" or r["system"] == s]
        scores = [(i, v) for (i, a), v in ref.items() if s == "all" or a == s]
        result["systems"][s] = dict(
            n=len(selected),
            flagged=sum(bool(r["issues"]) for r in selected),
            rules=dict(
                Counter(
                    k
                    for r in selected
                    for k in sorted({x["rule"] for x in r["issues"]})
                )
            ),
            layout={
                w: {
                    m: sum(r["layout"][w][m] > 0 for r in selected)
                    for m in ("page_px", "wide_tables", "wide_code", "contained_px")
                }
                for w in ("390", "1200")
            },
            experts={
                k: round(statistics.mean(v[k] for _, v in scores), 3)
                for k in (*DIMS, "overall")
            },
            excluding_duplicates=round(
                statistics.mean(v["overall"] for i, v in scores if i not in duplicates),
                3,
            ),
        )
    for a, b in combinations(SYSTEMS, 2):
        diff = [ref[i, a]["overall"] - ref[i, b]["overall"] for i in range(1, 51)]
        result["paired"][a + " vs " + b] = bootstrap(diff)
    return result, buf.getvalue()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["fetch", "mask", "prepare", "score"])
    p.add_argument("data", type=Path)
    p.add_argument("--out", type=Path)
    p.add_argument("--layout", type=Path)
    a = p.parse_args()
    if a.action == "fetch":
        return fetch(a.data)
    if not a.out:
        p.error("--out is required")
    batch, tasks, labels, spec = dataset(a.data)
    if a.action == "mask":
        return export_pilot(batch, tasks, a.out)
    if a.action == "prepare":
        return prepare(batch, a.out)
    if not a.layout:
        p.error("--layout is required")
    result, cases = run(batch, labels, spec, load(a.layout))
    a.out.mkdir(parents=True, exist_ok=True)
    write(a.out / "summary.json", result)
    write(a.out / "cases.csv", cases)


if __name__ == "__main__":
    main()
