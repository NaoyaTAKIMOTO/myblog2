#!/usr/bin/env python3
"""hugo でビルドした public/ のアフィリエイト表記を検査する。

検査すること:
  1. アフィリエイトリンクを含むページに、広告表記(data-affiliate-disclosure を持つ要素)があり、
     「広告」/「PR」/「Ad」を含み、最初のアフィリエイトリンクより前にある。
  2. Amazon アソシエイトのリンクを含むページの広告表記に、アソシエイトの開示文がある。
  3. アフィリエイトの <a href> すべての rel に sponsored が含まれる。
  4. JS で描画されるアフィリエイト(もしもかんたんリンク、VC の jsbanner)があるページで、
     /js/affiliate-rel.js が読み込まれている。
  5. VC LinkSwitch(vcdal.js)がどのページにも残っていない。

アフィリエイトリンクの定義は data/affiliate.json にある(Hugo のテンプレートと共通)。

使い方: python3 scripts/check_affiliate.py public
"""

from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = ROOT / "data" / "affiliate.json"

AD_WORDS = re.compile(r"広告|PR|Ad\b")
AMAZON_TEXT = re.compile(r"Amazonのアソシエイトとして|As an Amazon Associate")
REL_SCRIPT = "/js/affiliate-rel.js"
LINKSWITCH = "vcdal.js"  # VC LinkSwitch。使わない(リンクを書き換えて rel を外せない)
MAX_ERRORS_SHOWN = 5  # 1 ページあたりに表示する違反の数
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


@dataclass
class Config:
    patterns: dict[str, re.Pattern]
    js_rendered: re.Pattern

    def asp_of(self, url: str) -> str | None:
        for asp, pat in self.patterns.items():
            if pat.search(url):
                return asp
        return None

    def mentions_affiliate(self, html: str) -> bool:
        """HTML のどこかにアフィリエイトのリンクか、JS で描画するアフィリエイトが出てくるか。"""
        return self.asp_of(html) is not None or bool(self.js_rendered.search(html))


def load_config(path: Path = DEFAULT_CONFIG) -> Config:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return Config(
        patterns={asp: re.compile("|".join(pats)) for asp, pats in data["patterns"].items()},
        js_rendered=re.compile("|".join(data["js_rendered"])),
    )


class _Scanner(HTMLParser):
    def __init__(self, config: Config):
        super().__init__(convert_charrefs=True)
        self.config = config
        self.lang = ""
        self.pos = 0  # 要素の出現順
        self.first_affiliate_pos: int | None = None
        self.asps: set[str] = set()
        self.missing_rel: list[str] = []
        self.js_rendered = False
        self.has_rel_script = False
        self.has_linkswitch = False
        self.disclosure_pos: int | None = None
        self.disclosure_text: list[str] = []
        self._disclosure_depth = 0  # >0 のあいだは広告表記の中
        self._in_script = False

    def _mark_affiliate(self, asp: str) -> None:
        self.asps.add(asp)
        if self.first_affiliate_pos is None:
            self.first_affiliate_pos = self.pos

    def _scan_script(self, text: str) -> None:
        """<script> の src か中身を見る。"""
        if LINKSWITCH in text:
            self.has_linkswitch = True
        if self.config.js_rendered.search(text):
            self.js_rendered = True
            self._mark_affiliate("js")

    def handle_starttag(self, tag, attrs):
        self.pos += 1
        a = {k: (v or "") for k, v in attrs}
        if tag == "html":
            self.lang = a.get("lang", "")
        if self._disclosure_depth and tag not in VOID:
            self._disclosure_depth += 1
        elif "data-affiliate-disclosure" in a:
            # 一覧ページでは記事のプレビューごとに表記が付く。位置は最初のもの、文はすべてを見る
            if self.disclosure_pos is None:
                self.disclosure_pos = self.pos
            self._disclosure_depth = 1
        if tag == "a" and "href" in a:
            asp = self.config.asp_of(a["href"])
            if asp:
                self._mark_affiliate(asp)
                if "sponsored" not in a.get("rel", "").split():
                    self.missing_rel.append(a["href"])
        elif tag == "iframe" and "src" in a:
            asp = self.config.asp_of(a["src"])
            if asp:
                self._mark_affiliate(asp)
        elif tag == "script":
            self._in_script = True
            src = a.get("src", "")
            if src.endswith(REL_SCRIPT):
                self.has_rel_script = True
            self._scan_script(src)

    def handle_startendtag(self, tag, attrs):
        # <br/> など。中身を持たないので深さは変えない
        depth = self._disclosure_depth
        self.handle_starttag(tag, attrs)
        if tag not in VOID and depth:
            self._disclosure_depth -= 1

    def handle_endtag(self, tag):
        if tag == "script":
            self._in_script = False
        if self._disclosure_depth and tag not in VOID:
            self._disclosure_depth -= 1

    def handle_data(self, data):
        if self._disclosure_depth:
            self.disclosure_text.append(data)
        if self._in_script:
            self._scan_script(data)


def check_html(html: str, config: Config) -> list[str]:
    s = _Scanner(config)
    s.feed(html)
    s.close()
    errors: list[str] = []
    if s.has_linkswitch:
        errors.append(f"{LINKSWITCH} (VC LinkSwitch) が残っている")
    if s.first_affiliate_pos is None:
        return errors

    text = "".join(s.disclosure_text)
    if s.disclosure_pos is None:
        errors.append(f"広告表記 (data-affiliate-disclosure) がない [ASP: {', '.join(sorted(s.asps))}]")
    else:
        if s.disclosure_pos > s.first_affiliate_pos:
            errors.append("広告表記が最初のアフィリエイトリンクより前にない")
        if not AD_WORDS.search(text):
            errors.append("広告表記に「広告」「PR」「Ad」の語がない")
    if "amazon" in s.asps and not AMAZON_TEXT.search(text):
        errors.append("Amazon アソシエイトの開示文が広告表記の中にない")
    for href in s.missing_rel:
        errors.append(f'rel="sponsored" がない: {href}')
    if s.js_rendered and not s.has_rel_script:
        errors.append(f"JS で描画するアフィリエイトがあるのに {REL_SCRIPT} を読み込んでいない")
    return errors


@dataclass
class Result:
    pages: int = 0
    affiliate_pages: int = 0
    errors: dict[str, list[str]] = field(default_factory=dict)


def check_dir(public: Path, config: Config) -> Result:
    result = Result()
    for path in sorted(Path(public).rglob("*.html")):
        html = path.read_text(encoding="utf-8", errors="replace")
        result.pages += 1
        if config.mentions_affiliate(html):
            result.affiliate_pages += 1
        errs = check_html(html, config)
        if errs:
            result.errors[path.relative_to(public).as_posix()] = errs
    return result


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.strip().splitlines()[-1], file=sys.stderr)
        return 2
    public = Path(argv[1])
    if not public.is_dir():
        print(f"{public} がない。先に hugo でビルドする", file=sys.stderr)
        return 2
    result = check_dir(public, load_config())
    for path, errs in result.errors.items():
        print(path)
        for e in errs[:MAX_ERRORS_SHOWN]:
            print(f"  - {e}")
        if len(errs) > MAX_ERRORS_SHOWN:
            print(f"  - ほか {len(errs) - MAX_ERRORS_SHOWN} 件")
    n_err = sum(len(e) for e in result.errors.values())
    print(
        f"\n検査したページ: {result.pages} / アフィリエイトを含むページ: {result.affiliate_pages}"
        f" / 違反のあるページ: {len(result.errors)} / 違反: {n_err}"
    )
    return 1 if result.errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
