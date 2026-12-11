# 作業ログ

## 2026-12-04 アフィリエイト表記の修正(feat/affiliate-disclosure)

- 計画: `docs/plans/2026-12-04-affiliate-disclosure.md`
- 調査で分かったこと:
  - 引き継ぎ書では「『PR』や『広告』の表記がある記事は 5 本」とされていた。実際には、本文中の別の意味の「広告」や「PRETRAINED」を拾ったもので、表記はどの記事にもなかった。
  - 楽天アフィリエイトの直接のリンク(`afl.rakuten.co.jp`)は 0 件だった。楽天のリンクは、もしも経由か通常のリンクだけ。そのため「`rakuten` を含む」だけでは、アフィリエイトとして数えられない。
  - VC LinkSwitch(`vcdal.js`)を全ページに読み込んでいた。ユーザーは使っていないとのことなので外す。
  - `enableGitInfo` は無効で、front matter にも `lastmod` はない。テンプレートだけを直すので `lastmod` は動かない。
- 判断:
  - やり方は A(テンプレートだけで直す)にした。本文の一括書き換え(B)は、`lastmod` のリスクと並行作業との衝突を避けるため採らなかった(ユーザーが選択)。
  - 消費者庁の運用基準の PDF は、WebFetch では本文が読めなかった。`pdftotext` で文字を取り出して、原文を確かめた。
- 実装中の判断(詳細は計画書の進捗欄):
  - 一覧ページ(トップのページ送り、タグ一覧)でも、要約や全文にアフィリエイトリンクが出ていた。そこでテーマの `post_preview.html` を上書きし、記事と同じ表記と rel を付けた。
  - Markdown のレンダーフックはやめた。`.Content` の置き換えで、Markdown 由来のリンクも生の HTML のリンクもまとめて扱える。また、この多言語サイトでは Hugo の組み込みのリンクフックが効いている可能性があり、自前のフックで上書きすると既存のリンクの出力が変わるおそれがある。
  - 検出は `.RawContent` ではなく、レンダリング後の HTML で行うことにした。検査スクリプトと条件を揃えるため。
  - 見出しの中のアフィリエイトリンクは目次にも複製される。そのため、目次にも rel を足した。
- 失敗と試行錯誤:
  - 検査スクリプトが一覧ページで最初の表記の文しか見ておらず、誤って違反と判定した。テストを先に足して直した。
  - `master` との出力の比較で、最初は全ページが差分になった。Go の html/template が HTML コメントを取り除くため、比較用の正規表現が当たっていなかった。
  - 見出し ID の中の Hugo の内部の番号(`HAHAHUGOSHORTCODE…`)は、ビルドのたびに揺れる。もともとの非決定性で、今回とは関係ない。
- 残した課題(範囲外):
  - 英語版の 3 記事の Amazon ウィジェット(iframe)は、`src` に空白が入っていて(`amazon-adsystem. com`)表示されていない。
  - RSS(`index.xml`)の中の生の HTML のリンクには rel が付かない。
  - スマホ幅(390px)で記事の右側が切れる。`master` でも同じ。
  - GitHub Actions、`dev` ブランチ、ブランチ保護が未整備。別の計画として提案する。
- 2026-12-04: PR #14 をマージした(`21a1a53`)。本番で、表記・開示文・rel が出ていることと、LinkSwitch が外れたことを確かめた。

## 2026-12-04 全体像の整理と、CI 整備の計画(NaoyaTAKIMOTO/全体像の整理)

- 目的: リポジトリの全体像を `docs/status.html` にまとめ、CI・`dev`・ブランチ保護を整える計画を立てる。計画の実装はこのセッションではしない。
- 計画: `docs/plans/2026-12-04-ci-branch-protection.md`(合意待ち)
- 経緯:
  - 2026-11-22 に、全体像の `docs/status.html` を手元で作った(未コミット)。
  - 12-04 に見直すと、並行していたアフィリエイト表記のセッション(#14)も `docs/status.html` と `docs/log.md` を新しく作っていた。どちらが後に入っても add/add の競合になる。
  - 共通ルールの「dev 未反映の feat の変更が要るときはその feat から作る」に従い、このブランチを #14 の上に載せた。作業中に #14 がマージされたので、最新の master(`21a1a53`)に追いついた。
  - `status.html` は 1 枚にまとめた。#14 の進捗図は「アフィリエイト表記」の流れとして全体像の中に残した。
- 失敗と試行錯誤:
  - このワークツリーでは、テーマの submodule(`themes/beautifulhugo`)が空だった。それでも `hugo` は exit 0 で成功し、出たのは 7 ページだけだった。`check_affiliate.py` も「違反 0」を返すので、気づきにくい。`git submodule update --init --recursive` のあと 1312 ページになった。CI では、ページ数の下限で止める設計にした。
- 調査結果の確かめ(サブエージェントの報告を、そのまま使わずにこのリポジトリで確かめた):
  - ruleset の API は使える(`gh api repos/NaoyaTAKIMOTO/myblog2/rulesets` → `[]`)。
  - Deploy Preview の commit status は `netlify/ssc-blog/deploy-preview` で、`target_url` に preview の URL が入る。そのため、URL を推測して curl で待つ案はやめ、status を待つ案にした。
  - Deploy Preview には `x-robots-tag: noindex` が付く。canonical は本番を指す(baseURL が固定のため)。そのため e2e は相対パスで検証する。
  - Deploy Preview でも、Edge Function の A/B(302 と `lp_variant` の cookie)が動く。
- テスト(コミット前に実行。すべて通った):
  - `python3 -m unittest discover tests` → 22 件 OK
  - `mise x hugo@0.142.0 -- hugo --destination <scratchpad>/public --quiet` → exit 0
  - `python3 scripts/check_affiliate.py <scratchpad>/public` → 検査したページ 1312 / 違反 0
- そのほか:
  - 未追跡の `AGENTS.md`(11-23 作成、CLAUDE.md を Codex 向けに写したもの)は、このセッションで作ったものではない。触らず、コミットにも含めない。
  - 最近の PR は、squash(#7・#8・#11〜#13)とマージコミット(#9・#10・#14)が混ざっている。共通ルールはマージコミットだけなので、計画に含めた。
- 2026-12-04 追記: 計画にユーザーが合意した(「進めて」。決めてほしいこと 4 つはすべて案のとおり)。
  - 取り込み済みのリモートブランチ 12 本を削除した(`feat/lp-rich-vs-browse` は既に消えていた)。開いた PR がないこと、マージ済みの PR があることを `gh pr list` で確かめてから消した。復元が要るときは、PR の画面の「Restore branch」か、次の SHA から作り直す:
    `add-inkfit-prereg-lp bd5d6c1`、`chore/remove-private-booth-links 90678cb`、`claude/cad-checker-lp-rn6ium 9b266e7`、`content/image2cad-lab-consultation b2471d4`、`content/refav-misskey-guide 3cc8299`、`feat/affiliate-disclosure 1aac5c9`、`feat/refav-browse-lp 69688d4`、`feat/refav-rediscover-lp f17ae2e`、`fix/coconala-profile-link 452a269`、`fix/refav-lp-extension-links d70bb47`、`inkfit-amazon-affiliate 747dfb3`、`seo/blog-discovery c8ab953`
  - 残したのは、開いた PR がある `feat/refav-rich-visual-cta`(#3)と `feat/affiliate-disclosure-done`(#15)。
  - PR #15(アフィリエイトの完了記録)も `docs/log.md` と `docs/status.html` を変えていた。このブランチを #15 の上に載せ、競合をこちらで解いた。
  - 実装は、共通ルールのセッションの分け方に従い、最新の master から Orca のワークツリー `feat/ci-branch-protection` を作って別セッションに引き継ぐ。

## 2026-12-04 CI・dev・ブランチ保護の整備(feat/ci-branch-protection)

- 計画: `docs/plans/2026-12-04-ci-branch-protection.md`(合意済み)。進捗はそちらのチェックリストに書く。
- 判断:
  - **e2e は `e2e/` の独立した pnpm パッケージにした**(計画はルートの `package.json` に足す案)。ルートは netlify-cli を抱えていて、pnpm 11 ではビルドスクリプトの許可(`allowBuilds`)を決めないと install が止まる。CI で netlify-cli ごと入れるのは遅く、壊れやすい。`e2e/pnpm-workspace.yaml` でルートから切り離し、Playwright だけを入れる。外れたときの代償: 依存の置き場所が 2 つになる。
  - **Hugo は公式の .deb を直接取る**(`peaceiris/actions-hugo` は使わない)。Hugo の公式ドキュメントの GitHub Actions の例と同じ形で、依存の Action を 1 つ減らせる。
  - **lychee の既知の壊れた内部リンクは 5 件**(222 ページから張られた英語版メニューの `/en/portfolio` と `/en/page/about`、古い記事の 3 件)。`lychee.toml` の `exclude` に入れ、新しく壊れたものだけを落とす。
    - プロトコル相対の外部 URL(`//af.moshimo.com/…` や共有ボタン)は、オフライン検査では `file://<ホスト>/…` と解釈されて約 2300 件の誤検出になる。`^file://[^/]` で除外した。
    - 英語版の 2 記事(`20200618blog-post_54`・`20210203sbert`)は、本文の Amazon ウィジェットの URL に空白があり(`amazon-adsystem. com`)、lychee が URL として解釈できずに落ちる。`exclude` では消せないので、`exclude_path` でページごと外した。記事を直したら外す。
  - **ruleset は 1 つで `master` と `dev` の両方に掛ける**(`docs/rulesets/protect-dev-master.json`)。→ 後でレビューの指摘を受けて 2 つに分けた(下の「最終レビュー」)。マージ方式は ruleset の `allowed_merge_methods` でも `merge` だけにする。
- 確かめたこと:
  - `mise.toml` に `hugo-extended = "0.142.0"` を足す前は、`hugo version` が「No version is set for shim: hugo」で動かなかった。足した後は `hugo v0.142.0-…+extended darwin/arm64`。
  - テーマが空のビルド(`--themesDir` に空の `beautifulhugo/` を置く)は、hugo が成功して 7 ページだけを出し、`check_page_count.py` が exit 1 で落ちた。
  - lychee に壊れたリンク(相対パスと本番の絶対 URL の 2 本)を足すと exit 2 で落ちた。足さなければ exit 0。
- 失敗と試行錯誤:
  - `.gitignore` の `.*` が `.github/` も無視していた。`!.github/` を足した。
  - 最初の push が「refusing to allow an OAuth App to create or update workflow … without `workflow` scope」で拒否された。gh のトークンのスコープが `gist`・`read:org`・`repo` だけのため。ユーザーにスコープの追加を頼んだ。
  - 手元(mq)の e2e は、マシン全体を使う別のジョブの後ろで待ったままになった。e2e の本筋は GitHub Actions なので、待たずに先へ進めた。
- `dev` を master(`8a3d4a3`)から作った。
- ユーザーが `gh auth refresh -s workflow` と Netlify の `dev` の branch deploy を済ませた。push し、PR #17 を `dev` 向けに出した(Deploy Preview は dev 向けの PR でも作られた)。
- 失敗と試行錯誤(続き):
  - e2e の「Playwright を入れる」が 10 分を超えて止まった。原因の候補は (1) pnpm install がビルドスクリプトの許可待ちで止まる、(2) `--with-deps` の apt-get が遅い、(3) ブラウザのダウンロードが遅い、の 3 つ。手元で `CI=true pnpm install --frozen-lockfile` を再現すると 0.3 秒で終わり (1) は外れた。実行を取り消してログを見ると、Azure の apt ミラーから 35MB のフォントなどを取るのに 10 分以上かかっていた((2))。ヘッドレスの Chromium に要るライブラリはランナーに入っているので、`--with-deps` をやめて `--only-shell` にした。以後、e2e のジョブは 40〜50 秒。
  - sitemap の e2e が落ちた。多言語サイトなので `/sitemap.xml` は `/ja/` と `/en/` のサイトマップへのインデックスで、記事はそれぞれの言語のサイトマップにある。テストの誤りだったので、インデックスと各言語を分けて確かめる形に直した(新しく書いたテストで、既存のテストを緩めたのではない)。
- e2e が落ちることの確認: `netlify.toml` から `/lp/x-fav-simple/` の 301 を消したコミット(`dedfbdc`)で、そのテストだけが `Expected: 301 / Received: 200` で落ちた(16 passed / 1 failed)。revert して緑に戻った。
- ruleset「dev と master の保護」(id 28722436)を作った。e2e が落ちた状態(ドラフトを外した後)で PR #17 は `BLOCKED`、緑に戻すと `CLEAN` になった。実際にマージを試すことはしなかった(効いていなかったときに、承認なしで dev に入ってしまうため)。
- 緊急時の手順(ruleset を一時的に外す):
  1. 共通ルールの hotfix の手順(main ではなく master から `hotfix/<テーマ>`、テストと e2e は省かない)で済むなら、ruleset は外さない。
  2. どうしても外すときは、`gh api -X PUT repos/NaoyaTAKIMOTO/myblog2/rulesets/<id> -f enforcement=disabled` で無効にする(dev は 28722436、master は 28722801。`enforcement` だけを送ってもルールは消えないことを確かめた)(GitHub の Settings → Rules → Rulesets からでもよい)。
  3. 作業が済んだら `-f enforcement=active` で戻し、外した理由と期間をこのファイルに書く。消してしまったら `gh api -X POST repos/NaoyaTAKIMOTO/myblog2/rulesets --input docs/rulesets/protect-dev.json`(master は `protect-master.json`)で作り直せる。
- 最終レビュー(新しいコンテキストのサブエージェントにブランチ全体を見てもらった)。指摘を「出荷したら使う人が何を被るか」で格付けし直した:
  - **直した: master の strict**。master へのマージは毎回マージコミットを作り、それが dev に入らない。そのため 2 回目以降の dev → master の PR は「古い」と判定される。dev には直接 push できないので、リリースのたびに master → dev の PR が 1 本余計に要る。共通ルールが「最新を取り込むまでマージ不可」を求めているのは dev だけなので、ruleset を「dev の保護」(28722436、strict あり)と「master の保護」(28722801、strict なし)に分けた。計画の完了条件 4 は両方に掛ける書き方だったが、上位の共通ルールに合わせた。外れたときの代償: master への PR が、最新の master を取り込まないままでもマージできる(dev → master と hotfix しか通らないので、実害は小さい)。
  - **直した: A/B が片方のアームに固定されても e2e が通る**(レビューでは Minor。広告の A/B が黙って無効になるので Important に上げた)。cookie なしで最大 20 回振り分け、両方のアームが出ることを確かめるテストを足した。振り分けを常に rich にしたコミット(`7a39b72`、run 47271664461)で、そのテストだけが落ちた(`- "/lp/x-fav-browse/"`、17 passed / 1 failed)。revert して緑に戻した。
  - **後回し(Minor)**:
    - e2e は `deploy-preview-N` の別名 URL を見るので、古い実行を再実行したときや、Netlify のビルドが前後したときに、別のコミットの内容を確かめてしまうことがある。
    - Deploy Preview を待つ間に `gh api` が一度でも失敗すると、e2e のジョブが落ちる(再実行で直る)。
    - リダイレクトのテストはパスしか見ておらず、`Location` のホストは確かめていない。
    - 失敗したときに trace やスクリーンショットを残していない。
    - head のコミットメッセージに `[skip ci]` があると、必須チェックが報告されず、PR が止まる。もう一度 push すれば動く。
    - Hugo の .deb のチェックサムを確かめていない。Action をコミットの SHA で固定していない(デプロイ時点のセキュリティチェックで見る)。
  - 範囲外: ルートの未追跡の `pnpm-workspace.yaml`(pnpm 11 が `allowBuilds` の未決定時に作ったもの)。このセッションで作ったものではないので触らない。
  - 確かめていないこと: dev → master の PR にも Deploy Preview が作られるか(master は本番ブランチなので作られるはず)。最初の dev → master の PR で確かめる。
- 2026-12-04: PR #3(`feat/refav-rich-visual-cta`)は、別のセッションが今の状況に合わないため閉じた(理由は PR のコメント)。ブランチは残した。

## 2026-12-04 デプロイ時点のリファクタリング(feat/refactor-2026-12)

- **リファクタリングの実施日: 2026-12-04**(次回の「1 か月以上たったか」はこの日から数える)
- 計画: `docs/plans/2026-12-04-refactor.md`(範囲 A〜G はユーザーと合意済み)。確かめたことの詳細は計画書の進捗欄。
- 行ったこと:
  - アフィリエイトの正規表現の組み立てを `layouts/partials/affiliate-pattern.html` に 1 本化した(`affiliate-rel.html` と `assets/js/affiliate-rel.js` が同じ組み立てをしていた)。Python 側は `Config.mentions_affiliate` にまとめた。
  - `check_affiliate.py`: `vcdal.js` と表示件数を定数に、`<script>` の src と中身の判定を `_scan_script` 1 つに。
  - `single.html`: 関連記事の `where` を 2 回計算し `Scratch` で受け渡していたのを、変数 1 つに。目次の `33` に名前と理由を付けた。
  - `x-fav-ab.ts`: アームごとの arm と ct の 2 つの表を 1 つに。e2e のアームの取り出しを `helpers.ts` の `variantOf` に。
  - `head_custom.html` のテーマのひな形のコメントを消した。Hugo のバージョンが 3 か所で揃っていることの単体テストを足した。
- 判断:
  - 挙動を変えないことは、変更前の dev のビルド出力と比べて確かめた(ゴールデンマスター)。空白だけの違いは許した(`<pre>` の中には及ばない場所だけ)。
  - `config.toml` の古い `pygments*` 設定や `[Author]` のダミー値は、出力が変わりうるので範囲外にした。
- 失敗と試行錯誤:
  - 最初の比較で 1 ページが内容まで違った。同じソースを 4 回ビルドすると、見出しの id に入るショートコードの仮 ID が毎回変わることがわかった(2 ページ)。リファクタリングとは無関係なので、比較ではこの ID を伏せた。
  - 目次の `33` のコメントに最初「33 文字以下」と書いたが、実測すると空の目次は 32 文字だったので直した。
  - スクラッチの Hugo サイトで `hugo` を呼ぶと、mise の shim がリポジトリの外ではバージョンを決められずに失敗した。`mise which hugo` の実体を使った。

## 2026-12-04 CI 整備の続き: dev へのマージと master へ(feat/ci-branch-protection-docs)

- 2026-12-04: ユーザーの承認を得て PR #17 を dev にマージした(`04c0c1b`)。dev の branch deploy(`dev--ssc-blog.netlify.app`)が表示されることを確かめた。ただし、Deploy Preview と違って `x-robots-tag: noindex` が付かない。
- 2026-12-04: dev → master の前に、デプロイ時点のリファクタリングが要る(このファイルにリファクタリングの記録がない)。ユーザーと相談し、別セッション(`feat/refactor-2026-12`)に分けた。CI 整備のセッションは、それが dev に入るのを待って、セキュリティチェックと master へのマージに進む。
- 2026-12-04: PR #18(リファクタリング)が dev に入った(`2c48084`)ので、このブランチを最新の dev へリベースした。`docs/log.md` の末尾が両方で追記されて競合したので、両方の節を残した。
- 2026-12-04: デプロイ時点のセキュリティチェック(master..dev の差分、29 ファイル)。
  - 依存の脆弱性: `e2e/` は `pnpm audit` で 0 件。ルートは本番の依存(`--prod`)が 0 件。開発の依存は 123 件(critical 3・high 78)あるが、すべて netlify-cli(手元の `netlify dev` 用)の配下で、CI でも本番でも使っていない。今回の差分で増えたものでもないので、課題として残す。
  - 秘密情報: `gitleaks git --log-opts=origin/master..origin/dev` で 19 コミットを調べ、検出なし。
  - 認証・入力検証: ワークフローは `pull_request`(`pull_request_target` ではない)で、権限は `contents: read`(e2e は `statuses: read` も)だけ。`run:` に信頼できない入力を埋め込んでいない(head の SHA も env 経由)。Edge Function は cookie の値を `VARIANTS` で照合し、リダイレクト先は同じオリジンの固定パスなので、オープンリダイレクトにならない。
  - 直したもの: Hugo の .deb を、公式のリリースの `hugo_<版>_checksums.txt` と `sha256sum -c` で照らしてから入れる。手元で、正しい .deb は `OK`(exit 0)、1 バイト書き換えたものは `FAILED`(exit 1)になることを確かめた。Action はタグではなくコミットの SHA で固定した(タグの付け替えで中身が変わらないように)。

## 2026-12-12 ブログから研究所への導線(feat/blog-to-lab-funnel、mka-fnl#1)

- 引き継ぎ: marketing-agents `docs/handoff/2026-12-12-blog-to-lab-funnel.md`。計画: `docs/plans/2026-12-12-blog-to-lab-funnel.md`(2026-12-12 にユーザーが合意。決めてほしいこと 5 つはすべて案のとおり)
- 確かめたこと:
  - 研究所の GA4(562463792)は 2026-11-05〜12-11 に 263 セッション。ブログからの流入は 0(手元の DB `ga4_source_daily`)
  - ブログ(258416739)と研究所は別の GA4 プロパティ。研究所から見るとブログは外部なので、リンクに UTM を付けても内部リンクの問題にならない
  - GA4 の Referral チャネルは medium が `referral`・`app`・`link` のどれか(公式ヘルプで確認)。SNS 投稿の `medium=ad` と x-fav の LP の `medium=lp` は既定の規則に当たらず Unassigned になる。この PR では直さず、課題として残す
- 判断(案): ひな形は partial でなくショートコードにする。記事の末尾にはココナラのリンクと「関連書籍」が本文として入っていて、partial だとその下に出てしまうため
- 実装(2026-12-12): ショートコード `lab-cta`、`data/lab_cta.json`、`scripts/check_lab_links.py`(CI に追加)、e2e 1 件。7 記事に案内を置き、image2cad の 2 記事の UTM を書き換えた。テストの失敗と成功の出力は計画書の進捗欄
- 失敗と試行錯誤:
  - 最初の結合の検査で、記事のページが 1 つもなかった。worktree にテーマの submodule が取り込まれておらず、hugo が 7 ページだけを出していた(`check_page_count.py` が捕まえる状況と同じ)。`git submodule update --init --recursive` で直した
  - OCR の記事には「## 関連記事」がなく、一括で置くスクリプトが 1 本目の後で止まった。2 本目以降は未変更のままだったので、OCR だけ置き場所を「β版 先行登録」の前に変えて続けた
  - スクリーンショット用のスクリプトは `playwright` ではなく `@playwright/test` から読む必要があった(e2e パッケージの依存はそちらだけ)
- 課題(この PR の範囲外):
  - SNS 投稿の `utm_medium=ad`、x-fav の LP の `utm_medium=lp` は GA4 で Unassigned になる。x-fav 向けの Misskey 記事は `utm_source=subcul_science`(下線)。それぞれの持ち場で直す
  - marketing-agents の `ga4_source_daily` は utm_content を取っていないので、記事ごとの送客は今の DB では見られない。必要なら marketing-agents 側で項目を足す
- 2026-12-12: PR #22 を出した。CI の build と e2e(Deploy Preview で 19 件、研究所の案内を含む)が通った
- 2026-12-12: 確認ページ(見た目・文面・マージ)の回答は 3 項目とも OK。確認ページの回答だけでは、マージが権限の自動判定で止められた。チャットでユーザーの承認(「マージして良い」)を得て、マージコミットで dev にマージした(`7810ec5`)。dev の branch deploy で、OCR の記事に案内が 1 つあり、image2cad-tech のリンクが新しい UTM になっていることを確かめた
- 残り: dev → master はデプロイ時点の手順(リファクタリングは 12-04 に実施済みで今回は不要、セキュリティチェック、dev での e2e、ユーザーの承認)。本番に出たら研究所の GA4 で `subcul-science / referral / lab-inbound` の流入を確かめる
- 2026-12-12: デプロイ時点の手順。リファクタリングは 12-04 に実施済みで不要。セキュリティチェック(master..dev、20 ファイル): 依存ファイルの変更なし、`e2e/` とルートの本番依存の `pnpm audit` は 0 件、gitleaks は検出なし、ショートコードは `safe*` を使わない。PR #23(dev → master)で build と e2e が通った。dev → master の PR にも Deploy Preview が作られることを確かめた(12-04 の「確かめていないこと」の答え)
- 2026-12-12: ユーザーの承認(「マージして良い」)を得て、PR #23 を master にマージした(`1c5d048`)。本番の 9 記事すべてで、案内と UTM(utm_content は記事のスラッグ)を curl で確かめた
- **自分のクリック(集計から除く)**: 2026-12-12 08:48:09 JST、本番の `/post/ocr/` の案内のリンクを Chrome で 1 回押した。着地 URL は `https://takimoto-lab.com/?utm_source=subcul-science&utm_medium=referral&utm_campaign=lab-inbound&utm_content=ocr#services`
- GA4 での確認は未完:
  - リアルタイムには、研究所トップの表示 1 回と `session_start` 1 回が出た。ただしリアルタイムで選べるのは「ユーザーの**最初の**参照元・メディア・キャンペーン」だけで、このブラウザの最初の参照元は以前の `tagassistant.google.com` のため、`subcul-science` は出なかった。リアルタイムでは、初めて来たブラウザでないと UTM を確かめられない
  - Data API(marketing-agents の `run_report`、読み取りのみ)で 12-12 の `sessionSource`・`sessionMedium`・`sessionCampaignName`・`sessionManualAdContent` を問い合わせたが、08:5x の時点では 0 行(集計待ち)
  - 確かめ方: 12-13 以降に、marketing-agents の DB で `select * from ga4_source_daily where property_id='562463792' and date='2026-12-12' and source='subcul-science'` を見る。`medium=referral, campaign=lab-inbound` の 1 セッションがあれば完了(この 1 回は集計から除く)。記事の区別は DB にないので、必要なら Data API で `sessionManualAdContent` を見る
