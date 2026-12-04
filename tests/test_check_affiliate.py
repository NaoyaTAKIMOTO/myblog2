"""scripts/check_affiliate.py の検査ロジックのテスト。

実行: python3 -m unittest discover tests
"""

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_affiliate as ca  # noqa: E402

CONFIG = ca.load_config(ROOT / "data" / "affiliate.json")

AMAZON = "https://www.amazon.co.jp/dp/4344426398?tag=subculturesci-22"
MOSHIMO = "//af.moshimo.com/af/c/click?a_id=2220301&amp;p_id=56"
VC = "//ck.jp.ap.valuecommerce.com/servlet/referral?sid=3563352&amp;pid=887689174"

DISCLOSURE_JA = (
    '<aside class="affiliate-disclosure" data-affiliate-disclosure>'
    '<strong>広告</strong> この記事にはアフィリエイトリンク(広告)が含まれています。'
    "</aside>"
)
AMAZON_JA = "<p>Amazonのアソシエイトとして、サブカル科学研究会のブログは適格販売により収入を得ています。</p>"
DISCLOSURE_JA_AMAZON = DISCLOSURE_JA.replace("</aside>", AMAZON_JA + "</aside>")
DISCLOSURE_EN_AMAZON = (
    '<aside data-affiliate-disclosure><strong>Ad / PR</strong> This post contains affiliate links.'
    "<p>As an Amazon Associate, Subculture Science Research Group's Blog earns from qualifying purchases.</p>"
    "</aside>"
)
JS = '<script src="/js/affiliate-rel.js" defer></script>'


def page(body, lang="ja", head=""):
    return f'<!doctype html><html lang="{lang}"><head>{head}</head><body><article>{body}</article></body></html>'


def check(html):
    return ca.check_html(html, CONFIG)


class NoAffiliateTest(unittest.TestCase):
    def test_plain_page_passes(self):
        self.assertEqual(check(page('<a href="https://example.com/">x</a>')), [])

    def test_plain_rakuten_link_is_not_affiliate(self):
        html = page('<a href="https://network.mobile.rakuten.co.jp/guide/mnp/">楽天モバイル</a>')
        self.assertEqual(check(html), [])

    def test_amazon_without_tag_is_not_affiliate(self):
        self.assertEqual(check(page('<a href="https://www.amazon.co.jp/dp/B00TZ04778">x</a>')), [])


class DisclosureTest(unittest.TestCase):
    def test_missing_disclosure_fails(self):
        html = page(f'<a href="{MOSHIMO}" rel="nofollow sponsored">本</a>')
        self.assertTrue(any("disclosure" in e for e in check(html)))

    def test_disclosure_after_link_fails(self):
        html = page(f'<a href="{MOSHIMO}" rel="sponsored">本</a>{DISCLOSURE_JA}')
        self.assertTrue(any("より前" in e for e in check(html)))

    def test_disclosure_without_ad_word_fails(self):
        bad = '<aside data-affiliate-disclosure>この記事にはリンクがあります。</aside>'
        html = page(f'{bad}<a href="{MOSHIMO}" rel="sponsored">本</a>')
        self.assertTrue(any("の語がない" in e for e in check(html)))

    def test_disclosure_before_link_passes(self):
        html = page(f'{DISCLOSURE_JA}<a href="{MOSHIMO}" rel="nofollow sponsored">本</a>')
        self.assertEqual(check(html), [])

    def test_iframe_counts_as_affiliate(self):
        html = page('<iframe src="//rcm-fe.amazon-adsystem.com/e/cm?t=subculturesci-22"></iframe>', lang="en")
        self.assertTrue(any("disclosure" in e for e in check(html)))


class AmazonTest(unittest.TestCase):
    def test_amazon_without_associate_text_fails(self):
        html = page(f'{DISCLOSURE_JA}<a href="{AMAZON}" rel="sponsored">本</a>')
        self.assertTrue(any("Amazon" in e for e in check(html)))

    def test_amazon_with_associate_text_passes(self):
        html = page(f'{DISCLOSURE_JA_AMAZON}<a href="{AMAZON}" rel="sponsored noopener">本</a>')
        self.assertEqual(check(html), [])

    def test_amazon_en_passes(self):
        html = page(f'{DISCLOSURE_EN_AMAZON}<a href="{AMAZON}" rel="sponsored">book</a>', lang="en")
        self.assertEqual(check(html), [])

    def test_list_page_amazon_text_in_later_disclosure_passes(self):
        # 一覧ページでは記事のプレビューごとに表記が付く。Amazon の文は 2 つ目のプレビューにある
        html = page(
            f'{DISCLOSURE_JA}<a href="{MOSHIMO}" rel="sponsored">1</a>'
            f'{DISCLOSURE_JA_AMAZON}<a href="{AMAZON}" rel="sponsored">2</a>'
        )
        self.assertEqual(check(html), [])

    def test_amazon_text_outside_disclosure_fails(self):
        html = page(f'{DISCLOSURE_JA}<a href="{AMAZON}" rel="sponsored">本</a>{AMAZON_JA}')
        self.assertTrue(any("Amazon" in e for e in check(html)))


class RelSponsoredTest(unittest.TestCase):
    def test_missing_rel_fails(self):
        html = page(f'{DISCLOSURE_JA_AMAZON}<a href="{AMAZON}">本</a>')
        self.assertTrue(any("sponsored" in e for e in check(html)))

    def test_nofollow_only_fails(self):
        html = page(f'{DISCLOSURE_JA}<a href="{VC}" rel="nofollow">PC</a>')
        self.assertTrue(any("sponsored" in e for e in check(html)))

    def test_each_link_is_checked(self):
        html = page(
            f'{DISCLOSURE_JA}<a href="{MOSHIMO}" rel="sponsored">1</a><a href="{MOSHIMO}">2</a>'
        )
        self.assertEqual(len([e for e in check(html) if "sponsored" in e]), 1)


class JsRenderedTest(unittest.TestCase):
    MSM = '<script>msmaflink({"n":"x"});</script><div id="msmaflink-vg0Xm">リンク</div>'

    def test_js_rendered_without_script_fails(self):
        html = page(f"{DISCLOSURE_JA}{self.MSM}")
        self.assertTrue(any("affiliate-rel.js" in e for e in check(html)))

    def test_js_rendered_counts_as_affiliate(self):
        self.assertTrue(any("disclosure" in e for e in check(page(self.MSM))))

    def test_js_rendered_with_script_passes(self):
        html = page(f"{DISCLOSURE_JA}{self.MSM}", head=JS)
        self.assertEqual(check(html), [])

    def test_vc_jsbanner_needs_script(self):
        banner = '<script src="//ad.jp.ap.valuecommerce.com/servlet/jsbanner?sid=1&amp;pid=2"></script>'
        html = page(f"{DISCLOSURE_JA}{banner}")
        self.assertTrue(any("affiliate-rel.js" in e for e in check(html)))


class LinkSwitchTest(unittest.TestCase):
    def test_linkswitch_fails(self):
        html = page("", head='<script src="//aml.valuecommerce.com/vcdal.js" async></script>')
        self.assertTrue(any("vcdal.js" in e for e in check(html)))


class MentionsAffiliateTest(unittest.TestCase):
    """ページの HTML のどこかにアフィリエイトが出てくるか(check_dir の集計に使う)。"""

    def test_link_pattern_counts(self):
        self.assertTrue(CONFIG.mentions_affiliate(f'<a href="{MOSHIMO}">x</a>'))

    def test_js_rendered_counts(self):
        self.assertTrue(CONFIG.mentions_affiliate("<script>msmaflink({})</script>"))

    def test_plain_html_does_not_count(self):
        self.assertFalse(CONFIG.mentions_affiliate('<a href="https://www.amazon.co.jp/dp/B00TZ04778">x</a>'))


class CheckDirTest(unittest.TestCase):
    def test_reports_file_paths_and_counts(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "ok.html").write_text(page("<p>x</p>"), encoding="utf-8")
            sub = Path(d, "post", "a")
            sub.mkdir(parents=True)
            Path(sub, "index.html").write_text(page(f'<a href="{AMAZON}">x</a>'), encoding="utf-8")
            result = ca.check_dir(Path(d), CONFIG)
        self.assertEqual(result.pages, 2)
        self.assertEqual(result.affiliate_pages, 1)
        self.assertIn("post/a/index.html", result.errors)
        self.assertNotIn("ok.html", result.errors)


if __name__ == "__main__":
    unittest.main()
