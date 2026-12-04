#!/usr/bin/env python3
"""hugo の出力の HTML ページ数が下限を下回っていたら落とす。

テーマ(git submodule)を取り忘れると、hugo は exit 0 で 7 ページだけを出す。
ビルドが「成功」したまま空のサイトを配らないための検査。

使い方: python3 scripts/check_page_count.py public [--min 1000]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# 2026-12-04 の時点で 1312 ページ。記事を消しても割らない程度に余裕を持たせる。
DEFAULT_MIN = 1000


def count_html(root: Path) -> int:
    return sum(1 for _ in root.rglob("*.html"))


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("public", type=Path)
    p.add_argument("--min", type=int, default=DEFAULT_MIN)
    args = p.parse_args(argv)

    if not args.public.is_dir():
        print(f"出力ディレクトリがない: {args.public}", file=sys.stderr)
        return 1
    n = count_html(args.public)
    if n < args.min:
        print(
            f"HTML が {n} ページしかない(下限 {args.min})。"
            "テーマの submodule を取得したか確かめる: git submodule update --init --recursive",
            file=sys.stderr,
        )
        return 1
    print(f"HTML ページ数: {n}(下限 {args.min})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
