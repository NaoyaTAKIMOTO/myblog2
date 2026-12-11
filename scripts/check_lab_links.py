#!/usr/bin/env python3
"""ビルド出力の、滝本数理研究所へのリンクが UTM の決まりに合っているかを確かめる。

決まり(docs/plans/2026-12-12-blog-to-lab-funnel.md):
  https://takimoto-lab.com/<ページ>?utm_source=subcul-science&utm_medium=referral
    &utm_campaign=lab-inbound&utm_content=<記事のスラッグ>
- source・medium・campaign は data/lab_cta.json の固定値
- content は小文字の英数字とハイフン。記事のページでは、その記事のスラッグと一致する
- ほかのクエリは付けない
あわせて、data/lab_cta.json の placed に挙げたページに、案内(data-lab-cta)が 1 つずつあることを確かめる。

使い方: python3 scripts/check_lab_links.py public [--config data/lab_cta.json]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = ROOT / "data" / "lab_cta.json"

SLUG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
# 記事のページ: post/<スラッグ>/index.html(英語版は en/ が前に付く)
ARTICLE_RE = re.compile(r"^(?:en/)?post/([^/]+)/index\.html$")
# post/page/2/ などの一覧のページは記事ではない
NON_ARTICLE_SLUGS = {"page"}
# 一覧に表示しすぎないための上限
MAX_REPORT = 50


def load_config(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


class _Collector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.hrefs: list[str] = []
        self.cta_count = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a" and a.get("href"):
            self.hrefs.append(a["href"])
        if "data-lab-cta" in a:
            self.cta_count += 1


def _collect(html: str) -> _Collector:
    c = _Collector()
    c.feed(html)
    c.close()
    return c


def slug_of(rel: str) -> str | None:
    """ビルド出力の相対パスから記事のスラッグを返す。記事でなければ None。"""
    m = ARTICLE_RE.match(rel.replace("\\", "/"))
    if not m or m.group(1) in NON_ARTICLE_SLUGS:
        return None
    return m.group(1)


def _is_lab(host: str, config: dict) -> bool:
    lab = config["host"]
    return host == lab or host.endswith("." + lab)


def check_link(href: str, slug: str | None, config: dict) -> list[str]:
    url = urlsplit(href if not href.startswith("//") else "https:" + href)
    if not _is_lab((url.hostname or "").lower(), config):
        return []
    errors = []
    if url.scheme != "https":
        errors.append(f"https でない: {href}")
    params = parse_qsl(url.query, keep_blank_values=True)
    keys = [k for k, _ in params]
    query = dict(params)
    for k, want in config["utm"].items():
        got = query.get(f"utm_{k}")
        if got != want:
            errors.append(f"utm_{k} が {want!r} でない({got!r}): {href}")
    content = query.get("utm_content")
    if content is None or not SLUG_RE.match(content):
        errors.append(f"utm_content が小文字の英数字とハイフンでない({content!r}): {href}")
    elif slug is not None and content != slug:
        errors.append(f"utm_content が記事のスラッグ {slug!r} と違う({content!r}): {href}")
    allowed = {f"utm_{k}" for k in config["utm"]} | {"utm_content"}
    for k in keys:
        if k not in allowed:
            errors.append(f"決まりにないクエリ {k}: {href}")
    if len(keys) != len(set(keys)):
        errors.append(f"同じクエリが重なっている: {href}")
    return errors


def check_html(html: str, slug: str | None, config: dict) -> list[str]:
    errors = []
    for href in _collect(html).hrefs:
        errors.extend(check_link(href, slug, config))
    return errors


def check_tree(root: Path, config: dict) -> list[str]:
    root = Path(root)
    errors = []
    for path in sorted(root.rglob("*.html")):
        rel = path.relative_to(root).as_posix()
        html = path.read_text(encoding="utf-8", errors="replace")
        if config["host"] not in html:
            continue
        errors.extend(f"{rel}: {e}" for e in check_html(html, slug_of(rel), config))
    for rel in config.get("placed", []):
        path = root / rel
        if not path.is_file():
            errors.append(f"{rel}: 案内を置いたはずのページがない")
            continue
        n = _collect(path.read_text(encoding="utf-8", errors="replace")).cta_count
        if n != 1:
            errors.append(f"{rel}: 案内(data-lab-cta)が 1 つでなく {n} 個ある")
    return errors


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("public", type=Path)
    p.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    args = p.parse_args(argv)

    if not args.public.is_dir():
        print(f"出力ディレクトリがない: {args.public}", file=sys.stderr)
        return 1
    errors = check_tree(args.public, load_config(args.config))
    if errors:
        for e in errors[:MAX_REPORT]:
            print(e, file=sys.stderr)
        if len(errors) > MAX_REPORT:
            print(f"…ほか {len(errors) - MAX_REPORT} 件", file=sys.stderr)
        print(f"研究所へのリンクの検査: {len(errors)} 件の外れ", file=sys.stderr)
        return 1
    print("研究所へのリンクの検査: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
