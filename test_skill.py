"""Offline regression tests. Run python3 -B -m unittest -v from the skill root."""

import importlib.util
import json
import sys
import unittest
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parent


def module(skill):
    spec = importlib.util.spec_from_file_location(
        skill, root / "scripts" / "analyze.py"
    )
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


md = module("analyzer")


def cli(mod, *args):
    return run(
        [sys.executable, "-B", mod.__file__, *map(str, args)],
        capture_output=True,
        text=True,
    )


class Skills(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)

    def write(self, relative, value):
        path = self.base / relative
        path.parent.mkdir(exist_ok=True)
        path.write_text(
            value if isinstance(value, str) else json.dumps(value), encoding="utf8"
        )
        return path

    def invoke(self, mod, *args):
        res = cli(mod, *args)
        self.assertEqual(res.returncode, 0, res.stderr)
        return json.loads(res.stdout)

    def test_demos(self):
        for mod in [md]:
            page = self.base / (mod.__name__ + ".html")
            self.invoke(mod, "--demo", "--html", page)
            self.assertIn("SYNTHETIC EXAMPLE", page.read_text())
            self.assertIn("Content-Security-Policy", page.read_text())

    def test_no_overwrite(self):
        f = self.write("file", "safe")
        self.assertEqual(cli(md, "--demo", "--html", f).returncode, 2)
        self.assertEqual(f.read_text(), "safe")

    def test_markdown(self):
        r = self.invoke(md, "--demo")
        self.assertEqual(r["delta_pp"], 20)
        self.assertEqual(r["counts"]["regressed"], 2)
        self.assertEqual(r["counts"]["fixed"], 4)

    def test_fences(self):
        self.assertEqual(md.lint("# H\n\n~~~\n### h\n[x]()\n~~~", [], []), [])
        self.assertEqual(md.lint("~~~\nexample", [], [])[0]["rule"], "open-fence")

    def test_table_escaped(self):
        self.assertEqual(md.lint("A|B\n---|---\nx\\|y|z", [], []), [])
        self.assertEqual(md.lint("A|B\n---|---\nx|y|z", [], [])[0]["line"], 3)

    def test_pairs(self):
        old = self.write("a/a.md", "# A").parent
        new = self.write("b/b.md", "# A").parent
        r = self.invoke(md, new, "--before", old)
        self.assertIsNone(r["delta_pp"])
        self.assertEqual(r["counts"], dict(new=1, missing=1))

    def test_rules(self):
        self.assertEqual(
            md.lint("### x", ["Intro"], ["heading-jump"])[0]["section"], "Intro"
        )

    def test_advisory(self):
        f = self.write("f.md", "### Heading")
        profile = self.write("rules.json", {"blocking": ["empty"]})
        r = self.invoke(md, f, "--profile", profile)
        self.assertEqual(r["states"]["document"], "passed")
        self.assertTrue(r["findings"]["document"])

    def test_paired(self):
        r = self.invoke(
            md,
            root / "examples/new",
            "--before",
            root / "examples/old",
            "--profile",
            root / "examples/profile.json",
        )
        self.assertEqual(r["counts"], {"regressed": 1, "fixed": 1})
        self.assertEqual(r["new_rule_hits"]["memo.md"]["empty-link"], 1)

    def test_invalid_profile(self):
        f = self.write("p.json", {"blocking": ["imaginary"]})
        self.assertEqual(cli(md, "--demo", "--profile", f).returncode, 2)

    def test_unicode(self):
        self.assertFalse(md.lint("# 结论", ["结论"], []))


if __name__ == "__main__":
    unittest.main()
