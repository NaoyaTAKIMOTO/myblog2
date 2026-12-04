"""scripts/check_page_count.py のテスト。

テーマの submodule を取り忘れると、hugo は exit 0 で 7 ページだけを出す(2026-12-04 に発生)。
それを CI で落とすための検査。

実行: python3 -m unittest discover tests
"""

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_page_count as cpc  # noqa: E402


def make_site(root: Path, n_html: int, n_other: int = 0) -> None:
    for i in range(n_html):
        d = root / "post" / f"p{i}"
        d.mkdir(parents=True)
        (d / "index.html").write_text("<html></html>")
    for i in range(n_other):
        (root / f"f{i}.xml").write_text("<xml/>")


class CountTest(unittest.TestCase):
    def test_counts_only_html_recursively(self):
        with tempfile.TemporaryDirectory() as d:
            make_site(Path(d), 5, n_other=3)
            self.assertEqual(cpc.count_html(Path(d)), 5)


class MainTest(unittest.TestCase):
    def test_fails_below_minimum(self):
        with tempfile.TemporaryDirectory() as d:
            make_site(Path(d), 7)
            self.assertEqual(cpc.main([d, "--min", "1000"]), 1)

    def test_passes_at_minimum(self):
        with tempfile.TemporaryDirectory() as d:
            make_site(Path(d), 10)
            self.assertEqual(cpc.main([d, "--min", "10"]), 0)

    def test_fails_when_dir_missing(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(cpc.main([str(Path(d) / "nope"), "--min", "1"]), 1)

    def test_default_minimum_is_1000(self):
        self.assertEqual(cpc.DEFAULT_MIN, 1000)


if __name__ == "__main__":
    unittest.main()
