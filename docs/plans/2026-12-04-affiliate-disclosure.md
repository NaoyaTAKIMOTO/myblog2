# アフィリエイト表記の修正 計画書

- 作成: 2026-12-04
- ブランチ: `feat/affiliate-disclosure`(`master` 00aa220 から)
- 引き継ぎ元: marketing-agents「全体像の相談から始める」セッション(2026-12-03)

## 目的

- **大目的**: ブログを、読者と ASP・検索エンジンから信頼される状態で運営し続ける。
- **中目的**: アフィリエイトリンクの表示を、ステマ規制・各 ASP の規約・Google のリンク属性の方針に合わせる。
- **小目的**:
  1. アフィリエイトリンクを含む記事の冒頭に、目立つ「広告」表記を出す。
  2. Amazon のリンクを含む記事に、Amazon アソシエイトの開示文を出す。
  3. アフィリエイトリンクすべてに `rel="sponsored"` を付ける。
  4. 1〜3 を、ビルド後の `public/` を検査するテストで守る。

## 完了条件

1. アフィリエイトリンクを含む記事すべてで、本文より前に「広告」(英語版は「Ad / PR」)の表記が出る。
2. Amazon アソシエイトのリンクを含む記事に、運営規約 第5条の開示文が出る。
3. 静的 HTML にあるアフィリエイトリンクすべてに `rel="sponsored"` が付く。JS が実行時に作るリンクには、描画後に付けるスクリプトが読み込まれる。
4. 1〜3 を確かめるテストがある。落ちる状態の出力を、この計画書の進捗欄に記録してから直す。
5. `hugo` のビルドとテストが通った状態で `master` 宛ての PR を出し、ユーザーの承認(マージ)を待つ。

## やらないこと

- 記事本文(`content/`)の書き換え。`lastmod` を動かさないためと、並行して作業しているセッションとの衝突を避けるため。
- `content/lp/` と `static/lp/` の変更。LP にはアフィリエイトリンクがない(`layouts/lp/tsuzukan.html` の「楽天カート」は装飾だけ)。
- 研究所への導線の追加や記事の改善(marketing-agents 側の仕事)。
- GitHub Actions やブランチ保護の整備(共通ルール上、別の計画で合意を取る。末尾の「別途の提案」を参照)。

## 現状(2026-12-03〜04 の調査)

| 項目 | 結果 |
|---|---|
| アフィリエイトのドメインを含む記事 | 206 本(英語版 `index.en.md` が 6 本) |
| Amazon アソシエイトのリンク(`tag=subculturesci-22`) | 194 本・211 か所。Markdown のリンクが中心 |
| `amzn.to` の短縮リンク | 2 か所 |
| Amazon のウィジェット(`rcm-fe.amazon-adsystem.com` の iframe) | 3 本(すべて英語版) |
| もしもアフィリエイト(`af.moshimo.com/af/c/click`) | 32 本・193 か所。生の HTML(booklink-box)。楽天とヤフーのリンクもここを経由する |
| もしもかんたんリンク(`msmaflink`、JS で描画) | 2 本 |
| バリューコマース(`ck.jp.ap.valuecommerce.com`) | 35 か所。`<noscript><a rel="nofollow">` の形と、`jsbanner` の `<script>`(27 本) |
| 楽天アフィリエイトへの直接のリンク(`afl.rakuten.co.jp`) | 0 件。楽天のリンクは、もしも経由か通常のリンクだけ |
| VC LinkSwitch(`vcdal.js`) | `layouts/partials/head_custom.html` で全ページに読み込んでいる。**ユーザーによると使っていない** |
| 「広告」「PR」の表記 | 実際には 0 本(引き継ぎ書の 5 本は、本文中の別の意味の語を拾ったもの) |
| `rel="sponsored"` | 0 件 |
| `lastmod` | `enableGitInfo` は無効で、front matter にも `lastmod` はない。そのため `lastmod` は `date` と同じ値になる |

## 調べた先行事例と出典

- 消費者庁「『一般消費者が事業者の表示であることを判別することが困難である表示』の運用基準」(令和5年3月28日、2023年10月1日施行)
  https://www.caa.go.jp/policies/policy/representation/fair_labeling/guideline/assets/representation_cms216_230328_03.pdf
  - 8ページ 第三の1(1)イ: アフィリエイトサイトに事業者の表示であることを記載していない場合は、「記載されていないもの」にあたる。
  - 8ページ 第三の1(2)オ・カ・キ: 次のような表示は不明瞭とされる。視認しにくい末尾にだけ置く。周囲の文字より小さくする。長文にする。薄い色にする。
  - 8ページ 第三の2(1)ア: 「広告」「宣伝」「プロモーション」「PR」といった文言は、明瞭な表示の例にあたる。
  - 概要ページ: https://www.caa.go.jp/policies/policy/representation/fair_labeling/stealth_marketing/
- Amazon アソシエイト・プログラム運営規約 第5条「乙がアソシエイトであることの表示」(改定日 2026/4/20)
  https://affiliate.amazon.co.jp/help/operating/agreement
  - 原文: 「Amazonのアソシエイトとして、［乙の名称を挿入］は適格販売により収入を得ています。」
  - 表示の仕方: 「乙のサイト上…のどこかに…目立つように明示しなければなりません」。「実質的に同じ文言」も認められる。
- Google 検索セントラル「外部リンクの関係を Google に伝える」: アフィリエイトなどの有料リンクには `rel="sponsored"` を使う。`nofollow` と併記してもよい。
  https://developers.google.com/search/docs/crawling-indexing/qualify-outbound-links
- Google 検索セントラル「公開日と更新日」: 実質的な変更がないのに日付だけを更新しない。
  https://developers.google.com/search/docs/appearance/publication-dates

## やり方の比較(ユーザーが A を選んだ。2026-12-04)

| 案 | 内容 | 長所 | 短所 |
|---|---|---|---|
| **A. テンプレートだけで直す(採用)** | `layouts/` の partial、レンダーフック、`.Content` の置き換えで直す | 記事を 1 本も触らない。新しい記事にも自動で効く | HTML を正規表現で置き換えるので崩れやすい。テストで守る |
| B. 生の HTML は本文を書き換える | 約 200 本の記事を一括で置き換える | 素直 | 引き継ぎ書の「本文の書き換えは最小限に」に反する。並行作業と衝突しやすい |

## 設計

### 1. アフィリエイトリンクの定義を 1 か所にまとめる

`data/affiliate.json` に、ASP ごとの URL パターン(RE2 と Python の `re` の両方で使える正規表現)をまとめる。Hugo のテンプレートとテストの両方がこのファイルを読む。

- `amazon`(Amazon アソシエイトの開示文の対象)
  - `amazon\.co\.jp/[^"'\s)]*[?&]tag=`
  - `amzn\.(to|asia)/`
  - `amazon-adsystem\.com`
- `moshimo`: `moshimo\.com/af/`、`msmaflink`
- `valuecommerce`: `valuecommerce\.com/servlet/`
- `rakuten`: `afl\.rakuten\.co\.jp`(今は 0 件。今後の直接リンクに備える)

`network.mobile.rakuten.co.jp` のような通常のリンクは、アフィリエイトとして扱わない。

### 2. 広告表記(`layouts/partials/affiliate-disclosure.html`)

- `.RawContent` を上のパターンで調べ、当てはまった記事にだけ表示する。
- `single.html` の `lang-switch` の直後、目次と本文より前に置く。
- 表記は、本文と同じかそれ以上の文字の大きさ、太字の「広告」ラベル、背景と十分に差のある色の囲み枠にする。長文にしない。
  - 日本語: **広告** この記事にはアフィリエイトリンク(広告)が含まれています。リンク先で購入されると、当ブログに収益が入ることがあります。
  - Amazon を含む記事には次の 1 文を足す: 「Amazonのアソシエイトとして、サブカル科学研究会のブログは適格販売により収入を得ています。」
  - 英語: **Ad / PR** This post contains affiliate links. We may earn a commission if you buy through them. Amazon の文は「As an Amazon Associate, Subculture Science Research Group's Blog earns from qualifying purchases.」とする(規約が認める「実質的に同じ文言」として。こちらで決めた)。
- 文言は i18n ではなく partial の中に、言語ごとに分けて書く(テーマの i18n を上書きしないため。こちらで決めた)。

### 3. `rel="sponsored"`

- ~~**Markdown のリンク**: `layouts/_default/_markup/render-link.html` を足す。~~ → 作らないことにした(進捗欄「設計の見直し」を参照)。Markdown のリンクも、下の `.Content` の置き換えで扱う。
- **生の HTML のリンク**: `layouts/partials/affiliate-rel.html` が `.Content` の中の `<a ...>` タグを 1 つずつ調べる。href が合えば、`rel` があればそこに `sponsored` を足し(`rel="nofollow"` → `rel="nofollow sponsored"`)、なければ `rel="sponsored"` を加える。`single.html` では `.Content` の代わりにこの partial の結果を出力する。
- **JS が実行時に作るリンク**(`msmaflink`、VC の `jsbanner`): `static/js/affiliate-rel.js` が `MutationObserver` で追加された `<a>` を調べ、合えば `rel` に `sponsored` を足す。アフィリエイトがある記事にだけ読み込む。Amazon の iframe の中は別のドメインなので触れない(iframe の中のリンクは Amazon 側が管理している)。

### 4. VC LinkSwitch を外す

`head_custom.html` から `vc_pid` と `vcdal.js` の 2 行を消す(ユーザーの指示。2026-12-04)。

### 5. テスト(Python 標準ライブラリだけ)

- `scripts/check_affiliate.py <public_dir>`: `html.parser` で `public/` の HTML をすべて調べる。
  1. アフィリエイトの `<a href>`、`<iframe src>`、`msmaflink` を含むページに、広告表記の要素(`data-affiliate-disclosure`)がある。さらにその要素が、本文の最初のアフィリエイトリンクより前にある。
  2. Amazon のパターンに合うページに、開示文がある。
  3. アフィリエイトの `<a href>` すべての `rel` に `sponsored` が含まれる。
  4. JS で描画するリンクがあるページで、`affiliate-rel.js` が読み込まれている。
  5. `vcdal.js` がどのページにも残っていない。
- `tests/test_check_affiliate.py`(`unittest`): 小さな HTML の素材で、検査スクリプトが違反を正しく見つけるかを確かめる(誤検知と見逃しの両方)。
- `lastmod` は、`master` のビルドとこのブランチのビルドで `public/sitemap.xml` の `<lastmod>` を比べ、一致することを一度だけ確かめて `docs/log.md` に記録する。あわせて、`git diff origin/master --name-only -- content/` が空であることを確かめる。
- 実行方法: `mise x hugo@0.142.0 -- hugo --destination public && python3 -m unittest discover tests && python3 scripts/check_affiliate.py public`

## 進め方(チェックリスト)

- [x] 0. 調査と方針の合意(A と、LinkSwitch の削除)
- [x] 1. 環境: テーマのサブモジュールを取得し、`mise x hugo@0.142.0 -- hugo` でビルドが通ることを確かめる
- [x] 2. テストを書く: `data/affiliate.json`、`tests/test_check_affiliate.py`、`scripts/check_affiliate.py`
- [x] 3. テストが落ちることを確かめ、出力を下の「進捗」に貼る
- [x] 4. 実装: affiliate-rel partial(本文・目次・一覧) → disclosure partial(記事・一覧) → JS → LinkSwitch の削除(レンダーフックは作らないことにした。進捗欄を参照)
- [x] 5. 全テストが通ることを確かめる。代表の記事(Markdown の Amazon、もしもの HTML、VC、英語版)を `hugo serve` で目で見てスクリーンショットを撮る
- [x] 6. `lastmod` が変わらないことを確かめる(sitemap の比較)
- [x] 7. `docs/log.md` と `docs/status.html` を更新し、最新の `master` に追いついてから PR を出す(#14。ユーザーの承認を得て 2026-12-04 にマージした)

## リスクと対策

| リスク | 対策 |
|---|---|
| `.Content` の置き換えで HTML が壊れる | `<a ...>` の開始タグの中だけを置き換える。テストで全ページの rel を検査し、代表の記事を目で確かめる |
| `.RawContent` の検出漏れで表記が出ない記事がある | 出力された HTML 側から検査する(テスト 1)ので、漏れればテストが落ちる |
| ほかのセッションの変更と衝突する | 触るのは `layouts/`、`data/`、`static/js/`、`scripts/`、`tests/`、`docs/` だけにする。PR の直前に `master` へ追いつく |
| ローカルの Hugo のバージョンが Netlify と違う | `mise x hugo@0.142.0` で Netlify と同じ版を使う |

## 別途の提案(今回はやらない)

共通ルールが求める次のものが、まだ整っていない。今回の PR には含めず、別の計画として一度提案する。

- `dev` ブランチ
- GitHub Actions(ビルド、`check_affiliate.py`、e2e)
- ブランチ保護

## 進捗

### 2026-12-04 テストが落ちることの確認

1. 検査スクリプトを書く前に unittest を実行した(期待どおり落ちた):

```
ModuleNotFoundError: No module named 'check_affiliate'. Did you mean: 'test_check_affiliate'?
----------------------------------------------------------------------
Ran 1 test in 0.000s

FAILED (errors=1)
```

2. 検査スクリプトを書いた後、unittest は 21 件すべて通った。続けて、`master`(00aa220)のビルド結果を検査した(期待どおり落ちた。exit=1):

```
post/20210519guitar/index.html
  - vcdal.js (VC LinkSwitch) が残っている
  - 広告表記 (data-affiliate-disclosure) がない [ASP: amazon, js]
  - Amazon アソシエイトの開示文が広告表記の中にない
  - rel="sponsored" がない: https://www.amazon.co.jp/dp/4845626098?tag=subculturesci-22
  - JS で描画するアフィリエイトがあるのに /js/affiliate-rel.js を読み込んでいない
page/14/index.html
  - vcdal.js (VC LinkSwitch) が残っている
  - 広告表記 (data-affiliate-disclosure) がない [ASP: amazon]
  - Amazon アソシエイトの開示文が広告表記の中にない
  - rel="sponsored" がない: https://www.amazon.co.jp/dp/486667251X?tag=subculturesci-22
...
検査したページ: 1312 / アフィリエイトを含むページ: 261 / 違反のあるページ: 848 / 違反: 2058
```

違反の内訳(vcdal.js を除く): `rel="sponsored"` がない 672 件、広告表記がない 260 ページ、Amazon の開示文がない 231 ページ、JS 用のスクリプトがない 47 ページ。

### 2026-12-04 設計の見直し(実装中に分かったこと)

- **一覧ページ**: トップのページ送り(11 ページ)とタグ一覧(36 ページ)でも、テーマの `post_preview.html` が要約や全文を出していた。その中にアフィリエイトリンクがあった。そこで `post_preview.html` を `layouts/partials/` に上書きし、記事と同じ表記と rel を付ける。
- **検出の対象**: `.RawContent` ではなく、レンダリング後の HTML で判定する。ショートコードの出力も拾えて、検査スクリプトと条件が揃う。
- **Markdown のレンダーフック**: 作らない。`.Content` の置き換えで、Markdown 由来のリンクも生の HTML のリンクもまとめて扱える。この多言語サイトでは Hugo の組み込みのリンクフックが効いている可能性があり、自前のフックで上書きすると既存のリンクの出力が変わるおそれもある。
- **JS**: `affiliate-rel.js` は `footer_custom.html` から全ページで読み込む(小さいため)。パターンは `data/affiliate.json` から `resources.ExecuteAsTemplate` で埋め込む。
- **RSS(`index.xml`)**: 生の HTML のリンクには rel が付かない。HTML のページではないので、今回の範囲外とする。
- **英語版の Amazon ウィジェット 3 本**: `src` に空白が入っていて(`amazon-adsystem. com`)、実際には表示されていない。本文の修正は範囲外なので、記録だけ残す。

### 2026-12-04 実装後のテスト結果(すべて通った)

```
$ python3 -m unittest discover tests
Ran 22 tests in 0.003s
OK

$ mise x hugo@0.142.0 -- hugo --destination <scratchpad>/public-feat --quiet
$ python3 scripts/check_affiliate.py <scratchpad>/public-feat
検査したページ: 1312 / アフィリエイトを含むページ: 261 / 違反のあるページ: 0 / 違反: 0
```

実装中に、さらに 2 つ直した。

- **目次**: 見出しの中にある VC のリンクが目次(`.TableOfContents`)にも複製され、そこに rel が付いていなかった(6 ページ)。目次にも `affiliate-rel.html` をかけた。
- **検査スクリプト**: 一覧ページで最初の表記の文しか見ていなかった。そのため、2 つ目以降のプレビューにある Amazon の文を見落とし、誤って違反と判定していた(3 ページ)。先にテスト(`test_list_page_amazon_text_in_later_disclosure_passes`)を足して落ちることを確かめ、そのあと直した。落ちたときの出力:

```
- ['Amazon アソシエイトの開示文が広告表記の中にない']
+ []
Ran 22 tests in 0.003s
FAILED (failures=1)
```

### 2026-12-04 出力の比較と lastmod

- `master` と、このブランチのビルド結果を全ページ(HTML 1312 ページ)で比べた。意図した変更を取り除くと、差分が残ったのは 6 ページだった。
  - 意図した変更: 表記の `<aside>`、`rel` の追加、CSS と JS の読み込み、LinkSwitch の削除。
  - 6 ページの差分は、見出し ID の中の Hugo の内部の番号(`HAHAHUGOSHORTCODE104s0HBHB` など)だけだった。`master` を 2 回ビルドしても 104 と 105 に揺れるので、もともとの非決定性で、今回の変更とは関係ない。
- `sitemap.xml`、`ja/sitemap.xml`(518 件)、`en/sitemap.xml`(200 件)の `<loc>` と `<lastmod>` の組は、`master` と完全に一致した。
- `git diff origin/master --name-only -- content/` は 0 件だった。
- JS で描画されるもしもかんたんリンク(`post/blog-post_29/`)をヘッドレス Chrome で描画した。アフィリエイトのリンク 9 件すべてに `rel="sponsored"` が付いていた。
- 目視: 日本語(Amazon と VC、もしもの HTML、もしもかんたんリンク)、英語版、一覧ページ(`page/14/`)、スマホ幅でスクリーンショットを撮った。スマホ幅で右側が切れるのは `master` でも同じで、今回の変更とは関係ない。

### 2026-12-04 マージと本番での確認

- PR #14 を、ユーザーの承認を得てマージコミット `21a1a53` でマージした。Netlify の本番デプロイは約 45 秒で反映された。
- 本番の `https://www.subcul-science.com` で、次のことを確かめた。
  - `/post/20220301setsuyaku-rakutenmomobile/` に、Amazon の開示文と `rel="nofollow sponsored"`(2 か所)が出ている。
  - `/en/post/20210607subcul/` に「Ad / PR」と「As an Amazon Associate」が出ている。
  - `/css/affiliate.css` と `/js/affiliate-rel.js` は、どちらも 200 を返す。
  - トップページに `vcdal.js` は残っていない。
- 完了条件 1〜5 をすべて満たしたので、このセッションを終える。
