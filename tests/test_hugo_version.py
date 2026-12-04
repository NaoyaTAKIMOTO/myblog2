"""Hugo のバージョンが、Netlify・CI・手元(mise)で揃っていることのテスト。

バージョンは netlify.toml・.github/workflows/ci.yml・mise.toml の 3 か所に書いてある。
1 か所だけ上げると、CI では通るのに本番のビルドで壊れる(またはその逆)ことになる。

実行: python3 -m unittest discover tests
"""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# (ファイル, バージョンを取り出す正規表現)
SOURCES = [
    ("netlify.toml", r'^\s*HUGO_VERSION\s*=\s*"([^"]+)"'),
    (".github/workflows/ci.yml", r"^\s*HUGO_VERSION:\s*([0-9.]+)\s*$"),
    ("mise.toml", r'^\s*hugo-extended\s*=\s*"([^"]+)"'),
]


def read_version(path: Path, pattern: str) -> str:
    m = re.search(pattern, path.read_text(encoding="utf-8"), re.MULTILINE)
    if not m:
        raise AssertionError(f"{path} に Hugo のバージョンが見つからない")
    return m.group(1)


class HugoVersionTest(unittest.TestCase):
    def test_versions_match(self):
        versions = {name: read_version(ROOT / name, pat) for name, pat in SOURCES}
        self.assertEqual(len(set(versions.values())), 1, f"Hugo のバージョンが揃っていない: {versions}")
