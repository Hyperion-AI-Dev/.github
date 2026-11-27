"""Checks for the generated profile art.

Run: python3 -m unittest tools/profile-art/test_build.py
"""

import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

import build

SVG_NS = "{http://www.w3.org/2000/svg}"


class BuildTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        cls.org = root / "org"
        cls.personal = root / "personal"
        build.build(cls.org, cls.personal)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def all_svgs(self):
        return sorted(self.org.glob("*.svg")) + sorted(self.personal.glob("*.svg"))

    def test_writes_expected_files(self):
        org = {p.name for p in self.org.glob("*.svg")}
        personal = {p.name for p in self.personal.glob("*.svg")}
        self.assertTrue(
            {"hero.svg", "process.svg", "stack.svg", "certs.svg", "founder.svg", "cta.svg"} <= org, org
        )
        self.assertTrue(any(n.startswith("service-") for n in org))
        self.assertTrue(any(n.startswith("repo-") for n in org))
        self.assertTrue(
            {"hero.svg", "stats.svg", "certs.svg", "build.svg", "work.svg", "quotes.svg", "toolbox.svg"} <= personal,
            personal,
        )

    def test_every_svg_is_well_formed_with_size(self):
        for path in self.all_svgs():
            with self.subTest(path=path.name):
                root = ET.parse(path).getroot()
                self.assertEqual(root.tag, SVG_NS + "svg")
                self.assertTrue(root.get("width") and root.get("height") and root.get("viewBox"))

    def test_no_external_resources(self):
        # GitHub serves README images through a proxy that blocks anything an <img> SVG fetches.
        for path in self.all_svgs():
            text = path.read_text()
            refs = re.findall(r'(?:href|src)="(?!data:|#)([^"]+)"', text)
            refs += re.findall(r"url\((?!#|data:)[^)]+\)", text)
            refs += re.findall(r"@import", text)
            with self.subTest(path=path.name):
                self.assertEqual(refs, [])

    def test_ids_unique_within_each_svg(self):
        for path in self.all_svgs():
            ids = re.findall(r'\sid="([^"]+)"', path.read_text())
            with self.subTest(path=path.name):
                self.assertEqual(len(ids), len(set(ids)), sorted(i for i in ids if ids.count(i) > 1))

    def test_icon_ids_prefixed_per_use(self):
        a = build.icon("copilotkit", 0, 0)
        b = build.icon("copilotkit", 0, 0)
        ids = re.findall(r'\sid="([^"]+)"', a + b)
        self.assertEqual(len(ids), len(set(ids)))

    def test_no_unverified_claims(self):
        banned = ["Adboard", "Top-rated", "same day", "lorem"]
        for path in self.all_svgs():
            text = path.read_text()
            for word in banned:
                with self.subTest(path=path.name, word=word):
                    self.assertNotIn(word, text)

    def test_wrap_respects_width(self):
        lines = build.wrap("one two three four five six seven", 9)
        self.assertEqual(lines, ["one two", "three", "four five", "six seven"])
        self.assertTrue(all(len(l) <= 9 for l in lines))

    def test_escape(self):
        self.assertEqual(build.esc('a & <b> "c"'), "a &amp; &lt;b&gt; &quot;c&quot;")


if __name__ == "__main__":
    unittest.main()
