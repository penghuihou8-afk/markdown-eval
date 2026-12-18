import csv
import json
import sys
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "scripts"))
import report as api


class Report(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.packet = json.loads(
            (ROOT / "examples/film-review.json").read_text(encoding="utf-8")
        )
        self.item = self.packet["records"][1]

    def test_reference(self):
        result = api.aggregate(self.packet)
        self.assertEqual(result["stats"]["mean"], 3.31)
        self.assertEqual(result["stats"]["by_dim"], {"D1": 5, "D2": 6, "D3": 5})
        self.assertEqual([r["observed"] for r in result["records"]], [3.5, 2.75, 4, 3])
        self.assertEqual(result["records"][1]["scores"]["D4"], 5)
        self.assertEqual(result["records"][1]["evidence"]["D4"]["status"], "partial")

    def test_caps_and_floor(self):
        for issues, expected in [
            ({"轻微": 7}, 3),
            ({"一般": 10}, 2),
            ({"严重": 2}, 1),
            ({"致命": 1}, 1),
            ({"轻微": 1}, 4.5),
            ({"一般": 1, "轻微": 1}, 3.5),
        ]:
            self.assertEqual(api.score(Counter(issues)), expected)
        self.item.update(
            gate=self.item["issues"][0]["root"],
            gate_reason="Documented task-specific exclusion",
        )
        result = api.assess(self.item)
        self.assertEqual((result["mean"], result["final"]), (2.75, 2))
        self.item["gate"] = "absent"
        with self.assertRaises(ValueError):
            api.assess(self.item)

    def test_keep_findings_without_observation(self):
        self.item["withhold"] = {"D1": "Special review pending"}
        r = api.assess(self.item)
        self.assertIsNone(r["observed"])
        self.assertEqual(len(r["issues"]), 3)
        self.assertIsNone(r["scores"]["D1"])

    def test_no_implicit_render_score(self):
        self.item.pop("renderer")
        with self.assertRaises(ValueError):
            api.assess(self.item)
        self.item["evidence"]["D4"]["status"] = "unknown"
        result = api.aggregate(dict(records=[self.item]))
        self.assertIsNone(result["stats"]["mean"])
        self.assertIsNone(result["records"][0]["scores"]["D4"])

    def test_no_duplicate_root_or_anchor_out_of_bounds(self):
        a = self.item["issues"]
        a.append(dict(a[0], dim="D2"))
        with self.assertRaises(ValueError):
            api.assess(self.item)
        a.pop()
        a[0]["lines"] = [self.item["lines"] + 1]
        with self.assertRaises(ValueError):
            api.assess(self.item)

    def test_prompt_matching_and_hash(self):
        (self.root / "a.md").write_text("example")
        briefs = self.root / "briefs"
        briefs.mkdir()
        (briefs / "a.txt").write_text("original request")
        r = api.prepare(self.root, briefs)["records"][0]
        self.assertEqual(r["prompt"], "original request")
        r.update(role="draft", scope="test", body="changed")
        with self.assertRaisesRegex(ValueError, "changed after preparation"):
            api.assess(r)

    def test_restricted_data_and_escaping(self):
        self.item.update(
            body="hidden info\n" * 120,
            prompt="hidden brief",
            restricted=True,
            title="</script><script>alert(1)</script>",
        )
        result = api.build(self.packet, self.root, True)
        html = (self.root / "report.html").read_text(encoding="utf-8")
        self.assertNotIn("hidden info", html)
        self.assertNotIn("hidden brief", html)
        self.assertNotIn(self.item["title"], html)
        self.assertEqual(result["records"][1]["title"], self.item["title"])
        with self.assertRaises(ValueError):
            api.build(self.packet, self.root)
        with (self.root / "issues.csv").open(encoding="utf-8-sig") as f:
            self.assertEqual(len(list(csv.reader(f))), 17)

    def test_csv_guard(self):
        self.assertIn("'=SUM", api.spreadsheet([["=SUM(A1)"]]))

    def test_example_rebuild(self):
        api.build(self.packet, self.root)
        self.assertEqual(
            (self.root / "report.html").read_bytes(),
            (ROOT / "examples/report.html").read_bytes(),
        )
