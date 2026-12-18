"""Build an evidence-led Markdown assessment. Reading and judgment belong to the reviewer."""

import argparse
import base64
import csv
import hashlib
import io
import json
import re
import statistics
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIMS = {
    "D1": "任务理解与目标对齐",
    "D2": "内容准确性与依据忠实度",
    "D3": "结构逻辑与可执行性",
    "D4": "Markdown 解析与渲染完整性",
}
STATUS = {
    "full": "已完成",
    "partial": "部分验证",
    "unknown": "无法验证",
    "skip": "未评审",
}
WEIGHTS = {"轻微": 0.5, "一般": 1, "严重": 3, "致命": 4}


def require(cond, message):
    if not cond:
        raise ValueError(message)


def rounded(x):
    return float(Decimal(str(x)).quantize(Decimal(".01"), rounding=ROUND_HALF_UP))


def text(s):
    return isinstance(s, str) and bool(s.strip())


def fingerprint(s):
    return hashlib.sha256(s.encode()).hexdigest()


def new(path, data):
    with path.open("x", encoding="utf8", newline="") as f:
        f.write(
            data
            if isinstance(data, str)
            else json.dumps(data, ensure_ascii=False, indent=2) + "\n"
        )


def prepare(root, prompts=None):
    files = [root] if root.is_file() else sorted(root.rglob("*"))
    items = []
    for f in files:
        rel = f.name if root.is_file() else f.relative_to(root).as_posix()
        if (
            not f.is_file()
            or f.is_symlink()
            or any(s.startswith(".") for s in Path(rel).parts)
            or f.suffix.lower() not in (".markdown", ".md")
        ):
            continue
        body = f.read_text(encoding="utf-8-sig")
        if not body.strip():
            continue
        side = prompts / Path(rel).with_suffix(".txt") if prompts else None
        prompt = (
            side.read_text(encoding="utf-8-sig")
            if side and side.is_file() and not side.is_symlink()
            else ""
        )
        items.append(
            dict(
                id=f"{len(items) + 1:03d}",
                title=f.stem,
                role="",
                file=rel,
                prompt=prompt,
                body=body,
                sha256=fingerprint(body),
                scope="",
                evidence={k: {"status": "skip", "note": ""} for k in DIMS},
                issues=[],
                gaps=[],
            )
        )
    require(items, "No complete Markdown inputs. Supply a .md file or a folder.")
    return dict(
        title="Markdown 产物评估报告", subtitle="", summary="", records=items, rules=[]
    )


def score(count):
    loss = (
        min(2, 0.5 * count["轻微"])
        + min(3, count["一般"])
        + 3 * count["严重"]
        + 4 * count["致命"]
    )
    return max(1, 5 - loss)


def assess(raw, include=False):
    ident = raw["id"]
    require(
        text(ident)
        and re.fullmatch(r"[\w.-]{1,80}", ident)
        and ident not in (".", ".."),
        "Use a short, safe ID",
    )
    for k in ("title", "role", "scope"):
        require(text(raw.get(k)), f"{ident} needs {k}")
    ev = raw["evidence"]
    require(set(ev) == set(DIMS), f"{ident} needs D1–D4")
    body = raw.get("body", "")
    if "sha256" in raw:
        require(
            fingerprint(body) == raw["sha256"], f"{ident} changed after preparation"
        )
    lines = body.splitlines()
    total = len(lines) or raw.get("lines", 0)
    require(type(total) == int and total >= 0, "Invalid source length")
    blocked = raw.get("withhold", {})
    require(
        isinstance(blocked, dict)
        and set(blocked) <= set(DIMS)
        and all(text(s) for s in blocked.values()),
        "Withholding needs a reason",
    )
    for k, v in ev.items():
        require(
            v["status"] in STATUS and text(v["note"]),
            f"{ident} needs a status and explanation for {k}",
        )
    if ev["D1"]["status"] in ("full", "partial"):
        require(
            text(raw.get("prompt")) or text(raw.get("brief_ref")),
            f"{ident} D1 needs the original brief or a reference",
        )
    if ev["D4"]["status"] in ("full", "partial"):
        require(
            text(raw.get("renderer")),
            f"{ident} specify the rendered evidence or withhold D4",
        )
    gaps = raw.get("gaps", [])
    require(
        isinstance(gaps, list) and all(text(g) for g in gaps),
        "Use a list of evidence gaps",
    )
    issues = []
    seen = set()
    for i in raw["issues"]:
        for k in ("root", "problem", "impact", "fix"):
            require(text(i.get(k)), f"{ident} issue needs {k}")
        k = i["dim"]
        require(k in DIMS and i["severity"] in WEIGHTS, "Invalid dimension or severity")
        require(
            ev[k]["status"] in ("full", "partial"),
            "Confirmed issues require observable evidence",
        )
        key = i["root"].strip().casefold()
        require(key not in seen, f"{ident}: merge repeated root {key}")
        seen.add(key)
        loc = i["lines"]
        require(
            isinstance(loc, list)
            and loc
            and all(type(l) == int and 1 <= l <= total for l in loc),
            f"{ident} check issue line anchors",
        )
        issue = {
            k: i[k]
            for k in ("root", "dim", "severity", "problem", "lines", "impact", "fix")
        }
        issue["weight"] = WEIGHTS[i["severity"]]
        if include and lines:
            issue["quote"] = "\n".join(f"{l}  {lines[l - 1]}" for l in loc)
        issues.append(issue)
    scores = {
        k: score(Counter(i["severity"] for i in issues if i["dim"] == k))
        if ev[k]["status"] in ("full", "partial") and k not in blocked
        else None
        for k in DIMS
    }
    avg = statistics.mean(scores.values()) if None not in scores.values() else None
    gate = raw.get("gate")
    if gate:
        require(
            gate in {i["root"] for i in issues} and text(raw.get("gate_reason")),
            "Cap needs a confirmed root and rationale",
        )
    row = {k: raw[k] for k in ("id", "title", "role", "scope", "evidence")}
    row.update(
        short=raw.get("short", ""),
        issues=issues,
        scores=scores,
        mean=avg,
        observed=rounded(avg) if avg is not None else None,
        final=rounded(min(avg, 2) if gate else avg) if avg is not None else None,
        gate=gate,
        gate_reason=raw.get("gate_reason", ""),
        gaps=gaps,
        withhold=blocked,
        lines=total,
        renderer=raw.get("renderer", ""),
        chars=len(body) or raw.get("chars", 0),
        highlight=raw.get("highlight", ""),
        restricted=bool(raw.get("restricted")),
    )
    if include and not row["restricted"]:
        row.update(
            body=body,
            prompt=raw.get("prompt", ""),
            promptNote=raw.get("promptNote", ""),
        )
    if row["restricted"]:
        for i in issues:
            i.pop("quote", None)
    return row


def aggregate(data, include=False):
    for key in ("title", "subtitle", "summary", "limits"):
        require(isinstance(data.get(key, ""), str), key + " must be plain text")
    rows = [assess(r, include) for r in data["records"]]
    require(
        rows and len(set(r["id"] for r in rows)) == len(rows),
        "Empty input or repeated IDs",
    )
    values = [r["mean"] for r in rows if r["mean"] is not None]
    issues = [i for r in rows for i in r["issues"]]
    stats = dict(
        n=len(rows),
        scored=len(values),
        mean=rounded(statistics.mean(values)) if values else None,
        median=rounded(statistics.median(values)) if values else None,
        issues=len(issues),
        affected=sum(bool(r["issues"]) for r in rows),
        gated=sum(bool(r["gate"]) for r in rows),
        by_dim=dict(Counter(i["dim"] for i in issues)),
        by_severity=dict(Counter(i["severity"] for i in issues)),
        status={
            d: dict(Counter(r["evidence"][d]["status"] for r in rows)) for d in DIMS
        },
    )
    rules = data.get("rules", [])
    for rule in rules:
        require(
            all(
                text(rule.get(k))
                for k in ("name", "decision", "finding", "action", "basis")
            ),
            "Incomplete rule finding",
        )
    return dict(
        version="D1–D4 / v0.1",
        title=data.get("title") or "Markdown 产物评估报告",
        subtitle=data.get("subtitle", ""),
        summary=data.get("summary", ""),
        limits=data.get("limits", ""),
        rules=rules,
        records=rows,
        stats=stats,
        dims=DIMS,
        status=STATUS,
        weights=WEIGHTS,
    )


def spreadsheet(rows):
    s = io.StringIO()
    w = csv.writer(s, lineterminator="\r\n")
    for row in rows:
        w.writerow(
            [
                ("'" + str(v))
                if isinstance(v, str) and re.match(r"^\s*[=+@-]", v)
                else v
                for v in row
            ]
        )
    return "\ufeff" + s.getvalue()


def build(data, folder, include=False, shots=None):
    result = aggregate(data, include)
    scores = [
        [
            "编号",
            "产物",
            "阶段",
            *DIMS,
            "观察均分",
            "封顶后",
            "底线依据",
            "确认问题",
            *[d + "状态" for d in DIMS],
            "核验范围",
            "待核事项",
        ]
    ]
    ledger = [
        [
            "编号",
            "产物",
            "维度",
            "严重度",
            "单条权重",
            "根因",
            "行号",
            "问题",
            "影响",
            "建议",
        ]
    ]
    images = {}
    for r in result["records"]:
        scores.append(
            [
                r["id"],
                r["title"],
                r["role"],
                *r["scores"].values(),
                r["observed"],
                r["final"],
                r["gate_reason"],
                len(r["issues"]),
                *[STATUS[r["evidence"][k]["status"]] for k in DIMS],
                r["scope"],
                " · ".join(r["gaps"]),
            ]
        )
        for i in r["issues"]:
            ledger.append(
                [
                    r["id"],
                    r["title"],
                    i["dim"],
                    i["severity"],
                    i["weight"],
                    i["root"],
                    ",".join(map(str, i["lines"])),
                    i["problem"],
                    i["impact"],
                    i["fix"],
                ]
            )
        if shots and not r["restricted"]:
            for ext, mime, sig in [
                ("jpg", "jpeg", b"\xff\xd8\xff"),
                ("png", "png", b"\x89PNG"),
            ]:
                p = shots / (r["id"] + "." + ext)
                if p.is_file() and not p.is_symlink():
                    b = p.read_bytes()
                    require(b.startswith(sig), "Expected a PNG or JPEG")
                    images[r["id"]] = (
                        "data:image/" + mime + ";base64," + base64.b64encode(b).decode()
                    )
                    break
    template = (ROOT / "assets/report.html").read_text(encoding="utf8")
    encoded = (
        json.dumps(
            dict(result, images=images), ensure_ascii=False, separators=(",", ":")
        )
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
    )
    files = {
        "report.html": template.replace("__REPORT_DATA__", encoded),
        "assessment.json": result,
        "scores.csv": spreadsheet(scores),
        "issues.csv": spreadsheet(ledger),
    }
    folder.mkdir(exist_ok=True, parents=True)
    require(
        not any((folder / f).exists() for f in files), "Use an unused output folder"
    )
    for f, body in files.items():
        new(folder / f, body)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    subs = p.add_subparsers(dest="action", required=True)
    starter = subs.add_parser("prepare")
    starter.add_argument("input", type=Path)
    starter.add_argument("--prompts", type=Path)
    starter.add_argument("--out", type=Path, required=True)
    layout = subs.add_parser(
        "layout-input", help="Prepare a private HTML batch for layout.cjs"
    )
    layout.add_argument("input", type=Path)
    layout.add_argument("--out", type=Path, required=True)
    render = subs.add_parser("build")
    render.add_argument("input", type=Path)
    render.add_argument("--include-source", action="store_true")
    render.add_argument("--shots", type=Path)
    render.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    if a.action == "prepare":
        a.out.parent.mkdir(exist_ok=True, parents=True)
        new(a.out, prepare(a.input, a.prompts))
    elif a.action == "layout-input":
        from evaluate import prepare as prepare_layout

        data = json.loads(a.input.read_text(encoding="utf-8-sig"))
        entries = []
        for r in data["records"]:
            if r.get("restricted") or not text(r.get("body")):
                continue
            require(fingerprint(r["body"]) == r["sha256"], "Source mismatch")
            entries.append(dict(id=r["id"], article=r["body"]))
        require(entries, "No local sources for rendering")
        require(
            len(set(r["id"] for r in entries)) == len(entries), "Duplicate layout ID"
        )
        a.out.parent.mkdir(exist_ok=True, parents=True)
        prepare_layout(entries, a.out)
    else:
        d = json.loads(a.input.read_text(encoding="utf-8-sig"))
        print(build(d, a.out, a.include_source, a.shots)["stats"])


if __name__ == "__main__":
    main()
