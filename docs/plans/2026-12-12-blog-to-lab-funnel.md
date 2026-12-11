# 計画: ブログから研究所への導線を広げ、送客を測れるようにする

- 作成: 2026-12-12(mka-fnl#1。引き継ぎ: marketing-agents `docs/handoff/2026-12-12-blog-to-lab-funnel.md`)
- 元の設計: marketing-agents `docs/plans/2026-12-03-revenue-agents-design.md` の §3、§7.3、§8-2、§9、§14
- ブランチ: `feat/blog-to-lab-funnel`(最新の `dev` から作った)
- 状態: **合意済み(2026-12-12。決めてほしいこと 1〜5 はすべて案のとおり)**

## 目的

| 段階 | 内容 |
|---|---|
| 大目的 | LLM 代(月約2万円)を、自分の収益でまかなえるかを確かめる |
| 中目的 | 滝本数理研究所(takimoto-lab.com)への直接の相談を増やす |
| 小目的 | 研究所のテーマに近いブログ記事から研究所へ案内し、その送客を GA4 で数えられるようにする |

判断が分かれたら上の段を優先する。たとえば「計測のきれいさ」と「相談のしやすさ」がぶつかったら、相談のしやすさを取る。

## 完了条件

1. この計画にユーザーが合意している
2. 案内のひな形と対象記事への設置を、テストファーストで実装している。単体・結合テストと e2e が通った状態で、PR で `dev` に入っている(マージはユーザーの承認後)
3. 本番に出す(dev → master)のは、デプロイ時点の手順に従い、ユーザーが承認したとき。出たあとに、研究所の GA4(property 562463792)で、決めた UTM の流入が数えられることを確かめている

範囲の外: 研究所サイトの変更、記事のタイトル・説明文の手直し(計画2b)、新しい記事を書くこと、ブログ自身の SNS 投稿や x-fav の UTM を直すこと(下の「UTM の決まり」で扱いだけ決める)。

## 今わかっていること

- 研究所の GA4 は、2026-11-05〜12-11 に 263 セッション。ブログ(subcul-science)からの流入は 0。相談のクリック(`contact_click`)は 4 回(手元の DB `ga4_source_daily`・`ga4_event_daily` で確認、2026-12-12)
- 研究所へのリンクは、image2cad の 2 記事にしかない(`content/post/20261115image2cad-solution/index.md:122`、`content/post/20261115image2cad-tech/index.md:152`)。2 記事の検索のクリックは合わせて 2 回
- 今の UTM はばらばら
  - 研究所向け(image2cad の 2 記事): `utm_source=subcul_science&utm_medium=referral&utm_campaign=image2cad_consultation_202612&utm_content=solution|tech`
  - x-fav 向け(Refav の Misskey 記事): `utm_source=subcul_science&utm_medium=referral`
  - x-fav の LP: `utm_source=subcul-science&utm_medium=lp`
  - ブログ自身の SNS 投稿: `utm_source=subcul-science&utm_medium=ad`(ブログの GA4 で Unassigned)
  - 設計書 §7.3 の例: `utm_source=subcul-science&utm_medium=referral&utm_campaign=lab-inbound`
- ほとんどの技術記事の末尾には、ココナラへの相談リンクがある(設計 §14 で「今回は変更しない」と決めている)
- ブログで検索の表示が多い記事(Search Console のページ別、2026-09-11〜12-09、手元の DB `gsc_page_daily`)のうち、研究所のテーマに近いもの

  | 記事 | クリック | 表示 | 平均順位 |
  |---|---:|---:|---:|
  | /post/20210522ffmpegnorm/ ffmpeg で音量の正規化 | 11 | 258 | 8.1 |
  | /post/ocr/ EasyOCR で日本語画像をテキスト化 | 11 | 221 | 9.5 |
  | /post/20250705audio-volume-normalization-solution/ 音量バラツキを ffmpeg 正規化で解決 | 0 | 194 | 37.8 |
  | /post/20250620japanese-nlp-challenges/ 日本語 NLP の課題と解決策 | 1 | 159 | 27.3 |
  | /en/post/20261115tts-solution/ Voice-clone TTS(英語版) | 0 | 120 | 7.1 |
  | /post/jam-slicer/ 配信録画を自動で分割する Web アプリ | 5 | 92 | 6.5 |
  | /post/discord-bot/ ローカル LLM の Discord Bot | 4 | 79 | 11.7 |
  | /post/ft-llm/ MLX + LoRA で LLM をファインチューニング | 5 | 61 | 10.7 |

- 研究所サイトに書いてあること(案内の文面はこの範囲で書く。2026-12-12 にトップページを読んだ)
  - 対応範囲: 数理最適化 / AI・機械学習・統計解析(「データから情報を取り出したい、分類したい」)/ アプリ・ボット・業務ツール(「情報収集や日々の操作を、自動化したい」)/ コード調査・実装修正
  - 職務経験: 自然言語処理・音声認識(テキストの重要箇所抽出、機械翻訳向けデータ整備、Whisper の認識精度改善)
  - 自主開発: Discord Bot「ロブスター」、LLM の LINE ボットなど
  - 「仕様が固まっていない段階でも、ご相談ください」「対応範囲・進め方・費用は個別にご相談します」
  - 節のアンカー: `#services`(対応範囲)、`#contact`(相談)。専用ページは `services/drawing-to-3d-cad/` だけ

## 先行事例と出典

調査はサブエージェントに任せ、★の付いた項目は出典を自分で開いて確かめた(2026-12-12)。

**UTM**

- ★ GA4 の UTM の値は大文字小文字を区別する(`utm_source=google` と `Google` は別)。全項目で厳密な命名規則を守り、小文字に揃えるよう勧めている。区切り文字の指定はなく、例には `summer-sale` も `spring_sale` も出てくる。source・medium・campaign は常に付ける — [Google アナリティクス ヘルプ「URL builders: Collect campaign data with custom URLs」](https://support.google.com/analytics/answer/10917952)
- ★ デフォルトチャネルグループの判定は大文字小文字を区別しない。**Referral は medium が `referral`・`app`・`link` のどれか**。定義は「他サイトの広告でないリンク(例: ブログ)からの流入」。どの規則にも当たらなければ Unassigned。`ad`・`lp`・`blog` はどの規則にも当たらない。判定の規則は編集できない — [同「Default channel group」](https://support.google.com/analytics/answer/9756891)
- 「内部リンクに UTM を付けない」は、同じサイト・同じ計測の中の話(付けると参照元が上書きされる) — [GOV.UK Data Community「UTM usage」](https://docs.data-community.publishing.service.gov.uk/processes/utm-usage)、[Analytics Mania「UTM parameters in Google Analytics 4」](https://www.analyticsmania.com/post/utm-parameters-in-google-analytics-4/)
  - ブログ(GA4 258416739)と研究所(562463792)は別のプロパティで、クロスドメイン計測もしていない。研究所から見るとブログは外部なので、UTM を付けてよい
- ブラウザの既定のリファラーポリシー(`strict-origin-when-cross-origin`)では、別のオリジンへはオリジンしか送られない。UTM がないと、研究所側ではどの記事から来たかわからない — [MDN「Referrer-Policy」](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Referrer-Policy)
- 命名は小文字に揃え、区切り文字を 1 つに決め、命名表を 1 か所に残す。utm_content は同じキャンペーンの中で配置や投稿を見分けるのに使う — GOV.UK・Analytics Mania(上と同じ)
- チャネルの判定は綴りが完全に一致しないと効かない(例: `social-media` は Organic Social に入るが `social_media` は入らない) — [Terminus「GA4 specifics」](https://www.terminusapp.com/marketing-taxonomy-guide/ga4-specifics/)

**記事の CTA**

- HubSpot の自社ブログの分析(2016 年ごろ): 記事からのリードの 47〜93% は本文中のテキストの CTA から来ていて、記事末のバナーの CTA は平均 6% だった。また、CTA が記事の内容と合っていることが効くとしている — [HubSpot のスライド 43 枚目](https://www.slideshare.net/HubSpot/generate-traffic-and-conversions-on-your-blog-without-creating-another-post)(古い自社データ。数字はスライドでしか確かめられておらず、関連するブログ記事は書き換えられて数字が消えている)
- 広告に見える要素は、中身が本物でも読み飛ばされる(バナーブラインドネス)。広告と同じ見た目や場所を避ける — [NN/g「Banner Blindness Revisited」](https://www.nngroup.com/articles/banner-blindness-old-and-new-findings/)
- リンクの文言は曖昧にせず、押すと何が起きるかを具体的に書く — [NN/g「Get Started」](https://www.nngroup.com/articles/get-started/)

**Hugo**

- ショートコードは Markdown の本文の好きな位置から呼べる。partial はテンプレートから呼ぶ — [Hugo「Shortcodes」](https://gohugo.io/content-management/shortcodes/)、[Hugo「Partial templates」](https://gohugo.io/templates/types/)
- 今の公式ドキュメントは v0.146.0 からの新しい置き場所(`layouts/_shortcodes/`)で書かれている。このサイトは 0.142.0 なので、従来の `layouts/shortcodes/` に置く — [Hugo「New template system overview」](https://gohugo.io/templates/new-templatesystem-overview/)

**この計画への反映**

- medium は `referral`、値は小文字とハイフンに揃え、決まりはひな形と検査で守る(GA4 ヘルプ、Terminus)
- 案内は記事のテーマに合わせた文面にする。見た目はバナーにせず、本文になじむ枠と文中のテキストリンクにする(HubSpot、NN/g)
- リンクの文言は「〇〇を研究所に相談する」と、押した先で何をするかを書く(NN/g)

## 決めること(案)

### 1. UTM の決まり

研究所へのリンクは、すべて次の形にする。

```
https://takimoto-lab.com/<ページ>?utm_source=subcul-science&utm_medium=referral&utm_campaign=lab-inbound&utm_content=<記事のスラッグ>#<アンカー>
```

| パラメータ | 値 | 理由 |
|---|---|---|
| utm_source | `subcul-science` | 流入元のサイト。設計書の例、x-fav の LP、SNS 投稿と同じハイフンに揃える。GA4 は大文字小文字と区切りが違うと別の値として数えるため、1 つに決める |
| utm_medium | `referral` | GA4 のデフォルトチャネルで Referral に入る。`ad` や `lp` は既定の定義に当たらず Unassigned になる |
| utm_campaign | `lab-inbound` | ブログから研究所への案内をまとめる、期限のない 1 本。記事やテーマごとに分けると、合計を見るのに足し算が要る |
| utm_content | 記事のスラッグ(例: `ocr`、`20210522ffmpegnorm`) | どの記事から来たかを見分ける。1 記事に案内は 1 つなので、位置は入れない |
| utm_term | 使わない | 検索キーワード用 |

- 書き方: 小文字の ASCII と数字、区切りはハイフン。スラッグは Hugo が出す URL の最後の部分(小文字)
- image2cad の 2 記事のリンクも、この形に書き換える(流入は 0 なので、過去の数字と分かれる損はない)
- 範囲の外のもの(x-fav 向けの `subcul_science`、LP の `medium=lp`、SNS の `medium=ad`)は、この PR では直さない。docs/log.md に課題として書き、それぞれの持ち場で直す
- 決まりは、ひな形(下の 3)が URL を組み立てることで守る。手で書いたリンクも含めて、ビルド出力の検査で外れを落とす

### 2. 案内を置く記事の選び方と、最初の一覧

選び方:

1. 研究所の対応範囲(上の 4 つ)に入るテーマの技術記事。音声・画像・テキストの処理、機械学習、ボット・業務ツール
2. 直近 90 日に検索の表示がある(Search Console のページ別)。表示の多い順に選ぶ
3. 置かない: LP(アプリの案内が目的)、ココナラ・ビザスクに関するページ(設計 §7.3)、アプリの紹介記事
4. 最初は日本語の記事だけにする(英語版は文面と研究所の英語ページへの向け先が要るので、反応を見てから)

最初に置く記事(7 本)と、書き換える 2 本:

| 記事 | テーマ | 向け先 |
|---|---|---|
| /post/20210522ffmpegnorm/ | 音声 | トップ `#services` |
| /post/ocr/ | 画像・AI | トップ `#services` |
| /post/20250705audio-volume-normalization-solution/ | 音声 | トップ `#services` |
| /post/20250620japanese-nlp-challenges/ | テキスト・AI | トップ `#services` |
| /post/jam-slicer/ | 音声・動画、Web アプリ | トップ `#services` |
| /post/discord-bot/ | ボット | トップ `#services` |
| /post/ft-llm/ | LLM | トップ `#services` |
| /post/20261115image2cad-solution/(書き換え) | 図面 | 今のまま(トップ `#contact`)、UTM だけ揃える |
| /post/20261115image2cad-tech/(書き換え) | 図面 | 同上 |

### 3. 案内のひな形と文面

**ひな形はショートコード `lab-cta`** にする。

```markdown
{{< lab-cta theme="audio" >}}
```

- partial(テンプレートから記事末に自動で出す)にしない理由: 記事の末尾にはココナラの相談リンクとアフィリエイトの「関連書籍」が本文として入っている。partial だとその下に出て、読者の目に入る位置が悪い。ショートコードなら、本文の締め(まとめ)の直後、ココナラの段より前に置ける
- 文面はテーマごとに `data/lab_cta.json` にまとめる。ショートコードはテーマの文面を引き、UTM 付きの URL を組み立てる(`utm_content` は記事のスラッグから自動で入れる)。文面を直すときは 1 か所で済む
- 出力の形: `<aside class="lab-cta" data-lab-cta="<テーマ>">` に見出し、本文、テキストのリンク 1 つ。見た目は左に細い線を引く程度にして、バナーや画像にしない(バナーブラインドネスを避ける)。リンクは同じタブで開く(今の記事中のリンクに合わせる)

文面の案(研究所サイトに書いてある範囲。実績・数字・価格は書かない):

- **audio(音声)**
  - 見出し: 音声データの処理を、業務の仕組みにしたいとき
  - 本文: この記事のような音声処理を、手元のデータや作業の流れに合わせて自動化したい場合は、滝本数理研究所にご相談ください。自然言語処理・音声認識の研究開発の経験をもとに、データの確認から手法の検討、試作と評価まで進めます。仕様が固まっていない段階でも相談できます。
  - リンク: 音声処理の自動化を研究所に相談する
- **ai(画像・テキスト・機械学習)**
  - 見出し: データから情報を取り出したい、分類したいとき
  - 本文: この記事の手法を、自社のデータや業務に合わせて使いたい場合は、滝本数理研究所にご相談ください。データを確認して手法を検討し、モデルの試作・評価・改善まで支援します。仕様やデータが揃っていない段階でも相談できます。
  - リンク: データ活用・機械学習を研究所に相談する
- **automation(ボット・業務ツール)**
  - 見出し: 情報収集や日々の操作を自動化したいとき
  - 本文: この記事のようなボットやツールを、自分の業務に合わせて作りたい場合は、滝本数理研究所にご相談ください。Web アプリや対話ボット、データ処理ツールとして、アイデアを具体化します。仕様が固まっていない段階でも相談できます。
  - リンク: 業務の自動化を研究所に相談する
- **drawing(図面)**: image2cad の 2 記事は、今の見出しと本文が記事に合わせて書いてあるので、ショートコードの `heading`・`body`・`label`・`path` を記事側で上書きして使う

テーマの割り当て: ffmpegnorm・audio-volume-normalization-solution・jam-slicer → audio、ocr・japanese-nlp-challenges・ft-llm → ai、discord-bot → automation。

## 守ること

- 設計 §3-4・§14: ココナラ・ビザスクで出会った相手を研究所へ誘導しない。ココナラ・ビザスクに関するページには置かない。記事の末尾のココナラのリンクは変えない
- 設計 §7.3: 実績・数字・価格を作らない。文面は研究所サイトに書いてある範囲
- 記事の `lastmod` は変えない(中身の本筋を変えていないため)
- PR は小さく保ち、出す前に最新の `dev` に追いつく

## テストの方針(テストファースト)

- 単体(Python、`tests/`): `scripts/check_lab_links.py` を作る。ビルド出力の HTML から takimoto-lab.com へのリンクを拾い、UTM が決まりどおりか(source・medium・campaign が固定値、content が記事のスラッグと一致、余計なパラメータがない)を確かめる。外れの例(下線の source、medium の誤り、content の取り違え、UTM なし)で落ちることを先にテストで示す
- 結合(CI のビルド出力): `check_lab_links.py public` を CI に足す。対象の 9 記事に `data-lab-cta` が 1 つずつあることも確かめる(一覧はスクリプトの定数か `data/lab_cta.json` に置く)
- e2e(Playwright、Deploy Preview): 1 記事(`/post/ocr/`)で、案内が見えること、ココナラの段より前にあること、リンクの URL が決まりどおりであることを確かめる
- それぞれ、実装の前に実行して落ちることを確かめ、その出力をこの計画書の進捗欄に貼る

## 本番に出たあとの確かめ方

- 自分で 1 回クリックして、研究所の GA4 のリアルタイムで `subcul-science / referral`、キャンペーン `lab-inbound` が出ることを見る。クリックした日時と記事を docs/log.md に書き、集計から除く
- 2〜4 週後、marketing-agents の DB(`ga4_source_daily`)で `source=subcul-science, campaign=lab-inbound` のセッションを数える。記事ごとの内訳(`utm_content`)は今の取得項目にないので、必要なら marketing-agents 側で項目を足す(このセッションの範囲外。引き継ぎに書く)

## ユーザーに決めてほしいこと

1. UTM の source をハイフン(`subcul-science`)に揃え、image2cad の 2 記事も書き換えてよいか
2. 最初の 7 本の選び方と一覧はこれでよいか(英語版は後回し)
3. 置き場所を「本文の締めの直後、ココナラの段より前」にしてよいか(ショートコード)。1 記事に相談の案内が研究所とココナラの 2 つ並ぶことになる
4. 文面の案はこれでよいか
5. PR は 1 本(ひな形・検査・9 記事)でよいか

## 進め方

- [x] 計画にユーザーが合意する(2026-12-12)
- [x] 単体テスト(`check_lab_links.py`)を書き、落ちることを確かめる
- [x] `check_lab_links.py` を実装し、単体テストを通す
- [x] ショートコードと `data/lab_cta.json` を作る(Python の標準ライブラリで読めるよう、YAML でなく JSON にした。`data/affiliate.json` と同じ)
- [x] 9 記事に置き、CI に検査を足す。ビルド出力で検査が通る
- [x] e2e を書き、落ちる→通ることを確かめる(手元の hugo server で。Deploy Preview では PR の CI で確かめる)
- [x] docs/log.md と docs/status.html を更新する
- [x] 最新の `dev` に追いつき、PR を `dev` へ出す(マージはユーザーの承認後) — PR #22。2026-12-12 にユーザーの承認を得て dev にマージ(`7810ec5`)
- [x] デプロイ時点の手順(セキュリティチェック、PR #23 の e2e、ユーザーの承認)のあと、master にマージ(`1c5d048`、2026-12-12)。本番の 9 記事で案内と UTM を確かめた
- [ ] 本番で GA4 に数えられることを確かめる(12-12 08:48 JST の自分のクリック 1 回が、`subcul-science / referral / lab-inbound / ocr` で入っているか。GA4 の集計待ち)

## 進捗

### 2026-12-12 単体テスト(`tests/test_check_lab_links.py`、22 件)

モジュールがない状態では `ModuleNotFoundError: No module named 'check_lab_links'` で落ちた。外れを捕まえるかを見るため、何もしない仮の実装(常に「外れなし」)に差し替えて実行した結果:

```
FAIL: test_content_must_match_article_slug (tests.test_check_lab_links.LinkRuleTest.test_content_must_match_article_slug)
FAIL: test_extra_parameter_fails (tests.test_check_lab_links.LinkRuleTest.test_extra_parameter_fails)
FAIL: test_http_scheme_fails (tests.test_check_lab_links.LinkRuleTest.test_http_scheme_fails)
FAIL: test_missing_content_fails (tests.test_check_lab_links.LinkRuleTest.test_missing_content_fails)
FAIL: test_missing_utm_fails (tests.test_check_lab_links.LinkRuleTest.test_missing_utm_fails)
FAIL: test_underscore_source_fails (tests.test_check_lab_links.LinkRuleTest.test_underscore_source_fails)
FAIL: test_uppercase_value_fails (tests.test_check_lab_links.LinkRuleTest.test_uppercase_value_fails)
FAIL: test_wrong_campaign_fails (tests.test_check_lab_links.LinkRuleTest.test_wrong_campaign_fails)
FAIL: test_wrong_medium_fails (tests.test_check_lab_links.LinkRuleTest.test_wrong_medium_fails)
FAIL: test_www_host_is_checked (tests.test_check_lab_links.LinkRuleTest.test_www_host_is_checked)
FAIL: test_article_paths (tests.test_check_lab_links.SlugTest.test_article_paths)
FAIL: test_bad_link_anywhere_fails_with_its_path (tests.test_check_lab_links.TreeTest.test_bad_link_anywhere_fails_with_its_path)
FAIL: test_main_returns_nonzero_on_error (tests.test_check_lab_links.TreeTest.test_main_returns_nonzero_on_error)
FAIL: test_missing_placed_page_fails (tests.test_check_lab_links.TreeTest.test_missing_placed_page_fails)
FAIL: test_placed_page_with_two_ctas_fails (tests.test_check_lab_links.TreeTest.test_placed_page_with_two_ctas_fails)
FAIL: test_placed_page_without_cta_fails (tests.test_check_lab_links.TreeTest.test_placed_page_without_cta_fails)
Ran 22 tests in 0.004s
FAILED (failures=16)
```

実装後: `python3 -m unittest discover tests` → `Ran 53 tests ... OK`(既存の 31 件を含む)。

### 2026-12-12 結合(ビルド出力に `check_lab_links.py`)

設置する前のビルド出力(1312 ページ)での結果:

```
post/20261115image2cad-solution/index.html: utm_source が 'subcul-science' でない('subcul_science'): https://takimoto-lab.com/?utm_source=subcul_science&utm_medium=referral&utm_campaign=image2cad_consultation_202612&utm_content=solution#contact
post/20261115image2cad-solution/index.html: utm_campaign が 'lab-inbound' でない('image2cad_consultation_202612'): https://takimoto-lab.com/?utm_source=subcul_science&utm_medium=referral&utm_campaign=image2cad_consultation_202612&utm_content=solution#contact
post/20261115image2cad-solution/index.html: utm_content が記事のスラッグ '20261115image2cad-solution' と違う('solution'): https://takimoto-lab.com/?utm_source=subcul_science&utm_medium=referral&utm_campaign=image2cad_consultation_202612&utm_content=solution#contact
post/20261115image2cad-solution/index.html: utm_source が 'subcul-science' でない(None): https://takimoto-lab.com/demo/print-quote/
post/20261115image2cad-solution/index.html: utm_medium が 'referral' でない(None): https://takimoto-lab.com/demo/print-quote/
post/20261115image2cad-solution/index.html: utm_campaign が 'lab-inbound' でない(None): https://takimoto-lab.com/demo/print-quote/
post/20261115image2cad-solution/index.html: utm_content が小文字の英数字とハイフンでない(None): https://takimoto-lab.com/demo/print-quote/
post/20261115image2cad-tech/index.html: utm_source が 'subcul-science' でない('subcul_science'): https://takimoto-lab.com/?utm_source=subcul_science&utm_medium=referral&utm_campaign=image2cad_consultation_202612&utm_content=tech#contact
post/20261115image2cad-tech/index.html: utm_campaign が 'lab-inbound' でない('image2cad_consultation_202612'): https://takimoto-lab.com/?utm_source=subcul_science&utm_medium=referral&utm_campaign=image2cad_consultation_202612&utm_content=tech#contact
post/20261115image2cad-tech/index.html: utm_content が記事のスラッグ '20261115image2cad-tech' と違う('tech'): https://takimoto-lab.com/?utm_source=subcul_science&utm_medium=referral&utm_campaign=image2cad_consultation_202612&utm_content=tech#contact
post/20210522ffmpegnorm/index.html: 案内(data-lab-cta)が 1 つでなく 0 個ある
post/ocr/index.html: 案内(data-lab-cta)が 1 つでなく 0 個ある
post/20250705audio-volume-normalization-solution/index.html: 案内(data-lab-cta)が 1 つでなく 0 個ある
post/20250620japanese-nlp-challenges/index.html: 案内(data-lab-cta)が 1 つでなく 0 個ある
post/jam-slicer/index.html: 案内(data-lab-cta)が 1 つでなく 0 個ある
post/discord-bot/index.html: 案内(data-lab-cta)が 1 つでなく 0 個ある
post/ft-llm/index.html: 案内(data-lab-cta)が 1 つでなく 0 個ある
研究所へのリンクの検査: 17 件の外れ
```

設置後: `研究所へのリンクの検査: OK`。あわせて、ページ数・アフィリエイト表記・lychee(CI と同じ設定、外れ 0)も通った。

### 2026-12-12 e2e(`e2e/tests/pages.spec.ts`「研究所への案内」)

手元の `hugo server`(mq で確保したポート)に向けて、mq で実行した。設置する前:

```
✘  1 [chromium] › tests/pages.spec.ts:83:3 › 研究所への案内 › 記事に案内が 1 つ見え、ココナラの段より前にあり、リンクが UTM の決まりどおり (5.3s)
    Error: expect(locator).toHaveCount(expected) failed
    Locator:  locator('[data-lab-cta]')
    Expected: 1
    Received: 0
```

設置後: `✓ 1 [chromium] › ... (336ms)  1 passed`。

### 計画から変えたこと

- image2cad の 2 記事は、ショートコードで上書きせず、Markdown のリンクの UTM だけを手で書き換えた。今の案内は目次に入る見出し(`## 手元の図面を3D CADにできるか相談する`)とデモへのリンクを含み、ショートコードにすると記事の組み立てが変わるため。決まりの順守は検査で担保される
- image2cad-solution のデモへのリンク(`/demo/print-quote/`)には UTM がなかった。「研究所へのリンクはすべて決まりどおり」に合わせて付けた
- OCR の記事には「関連記事」の節がないので、まとめの直後の「β版 先行登録」の前に置いた。ほかの 6 本は「関連記事」の前(まとめの直後)
