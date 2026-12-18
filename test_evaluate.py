"""Regression checks for the scoring pipeline and published audit."""

from pathlib import Path
import sys, csv, json, unittest
from collections import Counter
from itertools import combinations
from statistics import mean
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts"))
import evaluate as ev
import benchmark as bench


class Scoring(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (ROOT / "benchmark/cases.csv").open(encoding="utf8") as f:
            cls.rows = list(csv.DictReader(f))
        cls.data = ev.load(ROOT / "benchmark/summary.json")
        cls.review = ev.load(ROOT / "benchmark/reviews.json")[0]

    def test_published_coverage(self):
        self.assertEqual(len(self.rows), 400)
        self.assertEqual(len({(r["system"], r["task"]) for r in self.rows}), 400)
        self.assertEqual(sum(bool(r["mask"]) for r in self.rows), 12)
        self.assertEqual(sum(bool(r["expert_overall"]) for r in self.rows), 200)
        self.assertEqual(
            sum(bool(r["flags"]) for r in self.rows),
            self.data["systems"]["all"]["flagged"],
        )

    def test_independent_expert_totals(self):
        for s in bench.SYSTEMS:
            sub = [r for r in self.rows if r["system"] == s and r["expert_overall"]]
            self.assertEqual(len(sub), 50)
            self.assertAlmostEqual(
                mean(float(r["expert_overall"]) for r in sub),
                self.data["systems"][s]["experts"]["overall"],
                delta=0.0006,
            )
            self.assertAlmostEqual(
                mean(float(r["expert_overall"]) for r in sub if r["task"] != "43"),
                self.data["systems"][s]["excluding_duplicates"],
                delta=0.0006,
            )

    def test_paired_directions(self):
        for k in ev.DIMS:
            counts = Counter()
            for i in bench.PILOT:
                for a, b in combinations(
                    [r for r in self.rows if int(r["task"]) == i], 2
                ):
                    x, y = [float(r["skill_" + k]) for r in (a, b)]
                    u, v = [float(r["expert_" + k]) for r in (a, b)]
                    counts[
                        "both_tie"
                        if x == y and u == v
                        else "skill_tie"
                        if x == y
                        else "expert_tie"
                        if u == v
                        else "agree"
                        if (x - y) * (u - v) > 0
                        else "disagree"
                    ] += 1
            self.assertEqual(sum(counts.values()), 18)
            self.assertEqual(dict(counts), self.data["pilot"][k])

    def test_unscored_is_unknown(self):
        rows = ev.evaluate(
            [
                dict(id="a", task="t", system="A", article="x"),
                dict(id="b", task="t", system="B", article="y"),
            ]
        )
        self.assertIsNone(ev.summarize(rows)["A"]["scores"]["coverage"]["mean"])
        self.assertEqual(ev.pairwise(rows)[0]["depth"]["unscored"], 1)

    def test_bounds_and_review(self):
        with self.assertRaises(ValueError):
            ev.validate_review(self.review, "short")
        self.assertEqual(ev.validate_review(self.review, "Line\n" * 500), self.review)
        with self.assertRaises(ValueError):
            ev.validate_review(
                dict(self.review, scores=dict(self.review["scores"], depth=5)),
                "Line\n" * 500,
            )

    def test_no_stale_or_orphan_results(self):
        row = dict(id="t", article="updated")
        with self.assertRaises(ValueError):
            ev.evaluate([row], layout={"rows": [dict(id="t", sha256="old")]})
        with self.assertRaises(ValueError):
            ev.evaluate([row], [self.review])
        with self.assertRaises(ValueError):
            ev.evaluate([row, row])

    def test_escaped_html(self):
        body = ev.article_html(
            "<script>alert(1)</script>\n\n![x](https://example.org/x) [text](https://example.org)"
        )
        self.assertNotIn("<script>", body)
        self.assertNotIn("<img", body)
        self.assertNotIn("href=", body)

    def test_layout_measures(self):
        for key, expected in (
            ("mobile_px", 20),
            ("desktop_px", 12),
            ("mobile_contained_px", 0),
            ("desktop_contained_px", 0),
        ):
            self.assertEqual(sum(int(r[key]) > 0 for r in self.rows), expected)

    def test_outputs_exclusive(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "results.json"
            ev.write(p, {"a": 1})
            with self.assertRaises(FileExistsError):
                ev.write(p, [])
            self.assertEqual(json.loads(p.read_text()), {"a": 1})
