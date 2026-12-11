"""scripts/check_lab_links.py の検査ロジックのテスト。

実行: python3 -m unittest discover tests
"""

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_lab_links as cl  # noqa: E402

CONFIG = cl.load_config(ROOT / "data" / "lab_cta.json")

GOOD = (
    "https://takimoto-lab.com/?utm_source=subcul-science&amp;utm_medium=referral"
    "&amp;utm_campaign=lab-inbound&amp;utm_content=ocr#services"
)


def page(body):
    return f'<!doctype html><html lang="ja"><head></head><body><article>{body}</article></body></html>'


def link(href):
    return page(f'<p><a href="{href}">相談する</a></p>')


def check(html, slug="ocr"):
    return cl.check_html(html, slug, CONFIG)


class LinkRuleTest(unittest.TestCase):
    def test_good_link_passes(self):
        self.assertEqual(check(link(GOOD)), [])

    def test_unescaped_ampersand_passes(self):
        self.assertEqual(check(link(GOOD.replace("&amp;", "&"))), [])

    def test_other_sites_are_ignored(self):
        html = link("https://coconala.com/users/1117897") + link("https://example.com/?utm_source=x")
        self.assertEqual(check(html), [])

    def test_missing_utm_fails(self):
        errors = check(link("https://takimoto-lab.com/demo/print-quote/"))
        self.assertTrue(any("utm_source" in e for e in errors), errors)

    def test_underscore_source_fails(self):
        errors = check(link(GOOD.replace("subcul-science", "subcul_science")))
        self.assertTrue(any("utm_source" in e for e in errors), errors)

    def test_wrong_medium_fails(self):
        errors = check(link(GOOD.replace("utm_medium=referral", "utm_medium=ad")))
        self.assertTrue(any("utm_medium" in e for e in errors), errors)

    def test_wrong_campaign_fails(self):
        errors = check(link(GOOD.replace("lab-inbound", "image2cad_consultation_202612")))
        self.assertTrue(any("utm_campaign" in e for e in errors), errors)

    def test_content_must_match_article_slug(self):
        errors = check(link(GOOD), slug="discord-bot")
        self.assertTrue(any("utm_content" in e for e in errors), errors)

    def test_missing_content_fails(self):
        errors = check(link(GOOD.replace("&amp;utm_content=ocr", "")))
        self.assertTrue(any("utm_content" in e for e in errors), errors)

    def test_extra_parameter_fails(self):
        errors = check(link(GOOD.replace("#services", "&amp;utm_term=x#services")))
        self.assertTrue(any("utm_term" in e for e in errors), errors)

    def test_uppercase_value_fails(self):
        errors = check(link(GOOD.replace("utm_content=ocr", "utm_content=OCR")), slug=None)
        self.assertTrue(any("utm_content" in e for e in errors), errors)

    def test_list_page_accepts_any_wellformed_slug(self):
        self.assertEqual(check(link(GOOD), slug=None), [])

    def test_www_host_is_checked(self):
        errors = check(link("https://www.takimoto-lab.com/"))
        self.assertTrue(errors)

    def test_http_scheme_fails(self):
        errors = check(link(GOOD.replace("https://", "http://")))
        self.assertTrue(any("https" in e for e in errors), errors)


class SlugTest(unittest.TestCase):
    def test_article_paths(self):
        self.assertEqual(cl.slug_of("post/ocr/index.html"), "ocr")
        self.assertEqual(cl.slug_of("en/post/20261115tts-solution/index.html"), "20261115tts-solution")

    def test_non_article_paths(self):
        for p in ["index.html", "tags/ffmpeg/index.html", "post/index.html", "post/page/2/index.html", "lp/ocr/index.html"]:
            self.assertIsNone(cl.slug_of(p), p)


CTA = '<aside class="lab-cta" data-lab-cta="ai"><a href="{}">相談する</a></aside>'.format(GOOD)


class TreeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.config = dict(CONFIG, placed=["post/ocr/index.html"])

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, html):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(html, encoding="utf-8")

    def test_placed_page_with_one_cta_passes(self):
        self.write("post/ocr/index.html", page(CTA))
        self.assertEqual(cl.check_tree(self.root, self.config), [])

    def test_placed_page_without_cta_fails(self):
        self.write("post/ocr/index.html", page("<p>本文</p>"))
        errors = cl.check_tree(self.root, self.config)
        self.assertTrue(any("post/ocr/index.html" in e for e in errors), errors)

    def test_placed_page_with_two_ctas_fails(self):
        self.write("post/ocr/index.html", page(CTA + CTA))
        self.assertTrue(cl.check_tree(self.root, self.config))

    def test_missing_placed_page_fails(self):
        errors = cl.check_tree(self.root, self.config)
        self.assertTrue(any("post/ocr/index.html" in e for e in errors), errors)

    def test_bad_link_anywhere_fails_with_its_path(self):
        self.write("post/ocr/index.html", page(CTA))
        self.write("post/other/index.html", link(GOOD))  # utm_content=ocr だが記事は other
        errors = cl.check_tree(self.root, self.config)
        self.assertTrue(any("post/other/index.html" in e for e in errors), errors)

    def test_main_returns_nonzero_on_error(self):
        self.write("post/ocr/index.html", page("<p>本文</p>"))
        cfg = self.root / "cfg.json"
        import json

        cfg.write_text(json.dumps(self.config), encoding="utf-8")
        self.assertEqual(cl.main([str(self.root), "--config", str(cfg)]), 1)


if __name__ == "__main__":
    unittest.main()
