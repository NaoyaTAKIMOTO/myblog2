# CI・dev ブランチ・ブランチ保護の整備 計画書

- 作成: 2026-12-04
- 状態: **完了**(2026-12-04 に合意、同日に master へ反映。「決めてほしいこと」はすべて案のとおり)
- 作成したブランチ: `NaoyaTAKIMOTO/全体像の整理`(master `21a1a53` から)
- 実装するブランチ: 合意後に、最新の master から `feat/ci-branch-protection` を作る

## 目的

- **大目的**: ブログと LP を、壊さずに更新し続けられる状態にする(広告の着地や収益のリンクが、知らないうちに壊れない)。
- **中目的**: 共通作業ルールの「ブランチと e2e」の運用(feat → dev → master、e2e が通らないとマージできない)を、このリポジトリで回せるようにする。
- **小目的**:
  1. PR のたびに、ビルド・既存のテスト・内部リンクの検査が GitHub Actions で自動で走る。
  2. PR の Deploy Preview に対して、e2e(主要ページ、リダイレクト、A/B の振り分け)が自動で走る。
  3. `dev` ブランチを作り、`dev` と `master` は 2 のチェックが通らないとマージできないようにする。
  4. PR はマージコミットでだけマージできるようにする。

## 完了条件

1. `.github/workflows/` に CI(build・unittest・`check_affiliate.py`・内部リンク検査)と e2e のワークフローがあり、PR で両方が緑になる。
2. e2e が、壊れたときに落ちることを確かめている。意図的に壊したコミット(リダイレクトを 1 行消す など)で落ちた出力を、この計画書の進捗欄に貼る。
3. `dev` ブランチがある。Netlify で `dev` の branch deploy(`dev--ssc-blog.netlify.app`)が有効になっている。
4. `master` と `dev` に ruleset があり、必須チェック(`build`・`e2e`)と「最新を取り込むまでマージ不可」が効いている。Require linear history は使わない。
5. リポジトリの設定で、マージ方式がマージコミットだけになっている。
6. `mise.toml` で Hugo 0.142.0(extended)が固定され、`hugo` がそのまま動く。
7. `docs/log.md` と `docs/status.html` を更新し、この整備自体を feat → dev → master の流れで入れる(dev / master へのマージはユーザーの承認後)。

## やらないこと

- 記事本文(`content/`)と LP の中身の変更。
- 外部リンクの死活監視を PR の必須チェックにすること(外部サイトの都合で落ちるため)。入れるとしても週 1 回の定期実行で、失敗しても PR を止めない。
- HTML の文法検証(W3C validator など)。古い記事が大量に落ちる見込みで、今回の目的に対して割に合わない。
- 見た目の回帰テスト(スクリーンショット比較)。

## 現状(2026-12-04 に確かめたこと)

| 項目 | 結果 | 確かめ方 |
|---|---|---|
| リポジトリ | 公開(`NaoyaTAKIMOTO/myblog2`)、既定ブランチ `master` | `gh repo view` |
| ブランチ保護・ruleset | どちらもなし。ruleset の API は使える(空の一覧が返る) | `gh api .../branches/master/protection` → 404、`gh api .../rulesets` → `[]` |
| GitHub Actions | `.github/` がない | `ls` |
| 既存のテスト | `tests/`(unittest 22 件)と `scripts/check_affiliate.py`。どちらも手元でしか走っていない | #14 |
| Deploy Preview | PR ごとに作られる。commit status の context は `netlify/ssc-blog/deploy-preview`、`target_url` が preview の URL | `gh api .../commits/<sha>/statuses` |
| Deploy Preview の noindex | `x-robots-tag: noindex` が付く | `curl -I https://deploy-preview-14--ssc-blog.netlify.app/` |
| Deploy Preview の canonical | 本番(`https://www.subcul-science.com/`)を指す。`config.toml` の baseURL が固定のため | 同上の HTML |
| Deploy Preview の A/B | `/x-fav-ab/` が 302 で `/lp/x-fav-browse/?arm=lp-browse&ct=xfg-lpbrowse` へ。`Set-Cookie: lp_variant=...; Max-Age=2592000; Path=/` | `curl -I` |
| マージ方式の設定 | merge・squash・rebase のすべてが有効。最近の PR は squash(#7・#8・#11〜#13)と merge(#9・#10・#14)が混在 | `gh api repos/...`、`gh pr list` |
| ローカルの Hugo | `mise.toml` は `go` だけ。`hugo` の shim はバージョン未設定で動かない。`mise x hugo@0.142.0 -- hugo` なら動く | 実行 |
| テーマ | git submodule。取得しないとビルドは**成功するが 7 ページしか出ない**(12-04 にワークツリーで発生) | 実行 |

## 調べた先行事例と出典

調査はサブエージェントに任せ、上の「現状」で、このリポジトリで確かめられるものは確かめた。

- Hugo のビルドのオプション(`--printPathWarnings`、`--panicOnWarning` など)
  https://gohugo.io/commands/hugo/
- lychee(Rust 製のリンク検査)と GitHub Action。`--offline` で内部リンクだけを検査できる。htmltest は更新が止まりがちなので新しくは採らない
  https://github.com/lycheeverse/lychee-action
  https://lychee.cli.rs/
- Playwright の CI での実行
  https://playwright.dev/docs/ci
- Netlify の Deploy Preview・branch deploy と、deploy context ごとの設定
  https://docs.netlify.com/site-deploys/overview/
  https://docs.netlify.com/configure-builds/file-based-configuration/
- Netlify の Edge Functions と、リダイレクトの処理順
  https://docs.netlify.com/build/edge-functions/overview/
  https://docs.netlify.com/manage/routing/redirects/redirect-options/
- GitHub の ruleset(1 ブランチに複数重ねられる、無効化できる、従来のブランチ保護より新しい)と、使えるルール
  https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets
  https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets
  https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches

調査の結果のうち、採らなかったもの:

- **Deploy Preview の URL を PR 番号から組み立てて curl で待つ**: 動くが、ビルドが失敗したときも 10 分待ち続ける。代わりに、上で確かめた commit status(`netlify/ssc-blog/deploy-preview`)が `success` になるのを待ち、`target_url` を使う。`failure` なら即座に落とせる。
- **`wait-for-netlify-action` など既製の Action**: フォークが乱立していて、Node の版が古いものがある。`gh api` の数行で足りる。
- **Deploy Preview で `-b $DEPLOY_PRIME_URL` を付けて baseURL を差し替える**: canonical などの出力が本番と変わり、本番と同じものを確かめるという e2e の意味が薄れる。e2e は相対パスで検証し、baseURL は変えない。

## 設計

### 1. CI ワークフロー(`.github/workflows/ci.yml`、ジョブ名 `build`)

- トリガー: `pull_request`(base が `dev` または `master`)と、`dev`・`master` への `push`。
- 手順:
  1. `actions/checkout`(`submodules: recursive`。テーマの取り忘れを防ぐ)
  2. Hugo 0.142.0 extended を入れる(`peaceiris/actions-hugo` か、公式のリリースを直接取得。導入時に保守状況を見て決める)
  3. `hugo --destination public --printPathWarnings`
  4. **ページ数の下限チェック**: `public/` の HTML が 1000 ページ未満なら落とす(テーマが空のまま 7 ページで「成功」する事故を防ぐ。12-04 に実際に起きた)
  5. `python3 -m unittest discover tests`
  6. `python3 scripts/check_affiliate.py public`
  7. lychee で内部リンクを検査する(`--offline`)。HTML の中の絶対 URL は本番(`https://www.subcul-science.com/`)を指すので、`--remap` で `public/` に向け直す。古い記事に壊れたリンクが多ければ、最初は既知の分を除外リストに入れ、新しく壊れたものだけを落とす(件数は導入時に測って決める)

### 2. e2e ワークフロー(`.github/workflows/e2e.yml`、ジョブ名 `e2e`)

- トリガー: `pull_request`(base が `dev` または `master`)。
- Deploy Preview を待つ: PR の head の commit status `netlify/ssc-blog/deploy-preview` を `gh api` で 15 秒ごとに見る。`success` で `target_url` を取得、`failure`/`error` なら落とす。上限は 15 分。
- テストは Playwright(`@playwright/test`、Chromium だけ)。`package.json` に devDependency として足す。
- 検証する内容(すべて相対パス):

| 種類 | 内容 |
|---|---|
| 主要ページ | `/`・`/en/`・記事 1 本(ja/en)・`/sitemap.xml` が 200。記事のタイトルが出る |
| アフィリエイト | アフィリエイトを含む記事 1 本で、本文より前に「広告」の表記が見える(#14 の動作を画面で確かめる) |
| LP | `/lp/x-fav-rich/`・`/lp/x-fav-browse/`・`/lp/x-fav-rediscover/`・`/lp/inkfit/` が 200 |
| 301 | `/x-fav/`・`/lp/x-fav-lp/`・`/lp/x-fav-simple/` → `/lp/x-fav-rich/`(リダイレクトを追わずに `Location` を確かめる) |
| A/B | `/x-fav-ab/?utm_content=test` が 302 で rich か browse に飛び、UTM が残り、`lp_variant` の cookie が付く。cookie を付けて再訪すると同じアームに飛ぶ |

- 手元(ユーザーの Mac)で走らせるときは、`BASE_URL` を Deploy Preview か `netlify dev` に向けて `mq submit` で投げる。

### 3. `dev` ブランチと Netlify

- `master` から `dev` を作る。
- Netlify の「Branches and deploy contexts」で、branch deploy を **`dev` だけ**有効にする(All にすると feat ごとにビルド分数を使う)。本番ブランチは `master` のまま。
- Netlify の UI での操作なので、手順を書いてユーザーに行ってもらう(こちらからは操作しない)。

### 4. ruleset(`master` と `dev`)

- 必須チェック: `build` と `e2e`。「Require branches to be up to date before merging」を有効にする。
- PR を必須にする。Require linear history は使わない。
- `gh api` で作る(JSON を `docs/` に残し、作り直せるようにする)。
- 管理者(ユーザー)が緊急時に外せるよう、bypass は付けず、ruleset を「無効」に切り替えて対応する(手順を `docs/log.md` に書く)。

### 5. マージ方式

- リポジトリの設定で squash と rebase を無効にし、マージコミットだけにする(`gh api -X PATCH repos/... -f allow_squash_merge=false -f allow_rebase_merge=false`)。
- あわせて「マージ後にブランチを自動で消す」を有効にするかは、ユーザーに確認する(下の「決めてほしいこと」)。

### 6. `mise.toml`

- `hugo-extended = "0.142.0"`(または `hugo = "extended_0.142.0"`。mise のプラグインの書き方を導入時に確かめる)を足す。

## 進め方(チェックリスト)

- [x] 0. この計画への合意(「決めてほしいこと」への回答を含む。2026-12-04)
- [x] 1. 最新の master から `feat/ci-branch-protection` を作る
- [x] 2. `mise.toml` に Hugo を固定し、`hugo` がそのまま動くことを確かめる
- [x] 3. テストを書く: Playwright の e2e(上の表)。今の Deploy Preview に向けて走らせて通ることを確かめる
- [x] 4. 落ちることを確かめる: リダイレクトを 1 行消したコミットを PR に積み、e2e が落ちた出力をここに貼ってから戻す
- [x] 5. `ci.yml` を書く。ページ数の下限チェックが、テーマなしのビルドで落ちることを確かめて出力を貼る
- [x] 6. lychee の既知の壊れたリンクを測り、除外の扱いを決める(件数を `docs/log.md` に記録)
- [x] 7. `e2e.yml` を書き、PR で `build` と `e2e` が緑になることを確かめる
- [x] 8. `dev` を作る。Netlify の branch deploy の手順をユーザーに渡し、有効にしてもらう(`dev--ssc-blog.netlify.app` が表示されることを、#17 のマージ後に確かめた)
- [x] 9. ruleset を作る(`master`・`dev`)。チェックが落ちた PR がマージできないことを確かめる
- [x] 10. マージ方式をマージコミットだけにする
- [x] 11. `docs/log.md` と `docs/status.html` を更新する。PR を `dev` へ出し、承認後にマージ。続けて `dev` → `master`(#17・#19 で dev へ、#20 で master へ。リファクタリングは別セッションの #18)

## 決めてほしいこと(2026-12-04 にすべて「案のとおり」で合意)

1. **e2e の実行場所**: GitHub Actions から Deploy Preview に向けて走らせる案(推奨)でよいか。
2. **Netlify の `dev` の branch deploy**: 有効にしてよいか(ビルド分数が `dev` への push のたびに増える)。
3. **マージ方式**: squash と rebase を無効にしてよいか。あわせて、マージ後のブランチの自動削除を有効にするか。
4. **古いリモートブランチ**: PR で取り込み済みの 13 本を消してよいか(未マージの `feat/refav-rich-visual-cta` と、別のセッションが作業中の `feat/affiliate-disclosure-done` は残す)。この計画とは別の小さな片付けとして行う。

## リスクと対策

| リスク | 対策 |
|---|---|
| Deploy Preview のビルドが遅く、e2e が待ちきれずに落ちる | 待つ上限を 15 分にする。commit status の失敗は即座に落とすので、無駄に待たない |
| A/B の e2e が本物の計測を汚す | Deploy Preview の上だけで走らせる(本番の URL は叩かない)。計測側(x-fav-gellery)が preview のホストを数えていないかを、導入時に一度確かめる |
| 古い記事の壊れた内部リンクで CI が常に赤になる | 最初に件数を測り、既知の分だけを除外して、新しく壊れたものを止める |
| ruleset でユーザー自身が急ぎの修正を入れられなくなる | 緊急修正は共通ルールの hotfix の手順に従う。どうしても必要なら ruleset を一時的に無効にし、`docs/log.md` に記録する |
| テーマの submodule を取り忘れて「成功」する | CI でページ数の下限を検査する |

## 進捗

### 2026-12-04 合意

- ユーザーの回答は「進めて」。4 つとも案のとおりとした: (1) e2e は GitHub Actions から Deploy Preview へ、(2) `dev` の branch deploy を有効にする、(3) squash と rebase を無効にし、マージ後のブランチの自動削除を有効にする、(4) 取り込み済みのリモートブランチ 13 本を消す。
- (4) は計画の外の片付けとして、計画を作ったセッション(`NaoyaTAKIMOTO/全体像の整理`)で済ませた。
- 実装は、セッションの分け方のルールに従い、新しいセッション(Orca のワークツリー `feat/ci-branch-protection`)に引き継いだ。

### 2026-12-04 実装(feat/ci-branch-protection)

判断の理由は `docs/log.md` の同じ日付の節に書いた。計画から変えたのは 2 つ: e2e を `e2e/` の独立した pnpm パッケージにしたこと、Hugo を公式の .deb で入れること。

**2. Hugo の固定**: 足す前の `hugo version`

```
mise ERROR No version is set for shim: hugo. Run `mise use -g hugo@0.142.0` to set a default, or `mise x hugo@0.142.0 -- hugo` to run it once.
```

足した後は `hugo v0.142.0-1f746a872442e66b6afd47c8c04ac42dc92cdb6f+extended darwin/arm64`。ビルドは 1312 ページ、unittest 22 件 OK、`check_affiliate.py` は違反 0。

**5. ページ数の下限**: テストを先に書いて失敗を確かめた。

```
ModuleNotFoundError: No module named 'check_page_count'. Did you mean: 'test_check_page_count'?
Ran 23 tests in 0.003s
FAILED (errors=1)
```

実装後は 27 件 OK。テーマが空のビルド(submodule を取り忘れた状態)で落ちることも確かめた。

```
$ hugo --themesDir <空の beautifulhugo/ を置いたディレクトリ> --destination <tmp>   # 成功(Total in 203 ms)
$ python3 scripts/check_page_count.py <tmp>
HTML が 7 ページしかない(下限 1000)。テーマの submodule を取得したか確かめる: git submodule update --init --recursive
check exit=1
```

**6. lychee**: 既知の壊れた内部リンクは 5 件(`/en/portfolio`・`/en/page/about` が各 222 ページ、古い記事の 3 件)。`lychee.toml` で除外して exit 0。壊れたリンクを足すと落ちる。

```
[ERROR] file:///…/public/lp/nope/ (at 1:59) | File not found. … | Remaps: https://www.subcul-science.com/lp/nope/ --> file:///…/public/lp/nope/
[ERROR] file:///…/public/post/does-not-exist (at 1:22) | File not found. …
🔍 61617 Total 🔗 7404 Unique ✅ 41418 OK 🚫 2 Errors 👻 20197 Excluded
exit=2
```

**8. `dev`**: master(`8a3d4a3`)から作った。Netlify の branch deploy はユーザーに依頼中。

**10. マージ方式**: `gh api -X PATCH` で squash と rebase を無効にし、マージ後のブランチの自動削除を有効にした。返り値は `{"allow_merge_commit":true,"allow_rebase_merge":false,"allow_squash_merge":false,"delete_branch_on_merge":true}`。

**push の止まり**: `.github/workflows/` を含む push が、gh のトークンに `workflow` スコープがないため拒否された。ユーザーが `gh auth refresh -s workflow` を済ませて解消。Netlify の `dev` の branch deploy もユーザーが有効にした。

**3・7. e2e**: PR #17(base `dev`)で build と e2e が緑。e2e は 17 件(主要ページ 4、sitemap 3、広告表記 1、LP 4、301 3、A/B 2)。途中で 2 回落ちた(apt のミラーの遅さで install が止まった、sitemap のテストの誤り)。経緯は `docs/log.md`。手元(mq)の実行は、マシン全体を使う別のジョブの後ろで待ったままになったので、GitHub Actions での実行で確かめた。

**4. e2e が落ちることの確認**: `/lp/x-fav-simple/` の 301 を消したコミット(`dedfbdc`、run 47270718184)。

```
  ✘   4 [chromium] › tests/redirects.spec.ts:7:5 › 301 リダイレクト › /lp/x-fav-simple/ → /lp/x-fav-rich/ (384ms)
  ✘   5 [chromium] › tests/redirects.spec.ts:7:5 › 301 リダイレクト › /lp/x-fav-simple/ → /lp/x-fav-rich/ (retry #1) (297ms)
  1) [chromium] › tests/redirects.spec.ts:7:5 › 301 リダイレクト › /lp/x-fav-simple/ → /lp/x-fav-rich/ ───
    Expected: 301
    Received: 200
  1 failed
  16 passed (7.5s)
```

revert して、build・e2e とも緑に戻った。

**9. ruleset**: 最初は「dev と master の保護」(id 28722436)を 1 つ作った。最終レビューの指摘で、「dev の保護」(28722436、strict あり)と「master の保護」(28722801、strict なし)に分けた(理由は `docs/log.md`)。以下は分ける前の確かめ。`gh api .../rules/branches/dev` で、`required_status_checks` が `build,e2e`・`strict` が true、`pull_request` の `allowed_merge_methods` が `merge` だけであることを確かめた。master にも同じ 4 つのルールが掛かる。e2e が落ちた状態で PR #17 は `BLOCKED`(ドラフトを外した後)、緑に戻すと `CLEAN`。

**最終レビュー**: 指摘と格付けし直した結果は `docs/log.md` に書いた。直したのは 2 つ。

- master の strict をやめ、ruleset を 2 つに分けた。`gh api .../rules/branches/<branch>` の結果は、`dev: … required_status_checks(strict=true,build+e2e)`、`master: … required_status_checks(strict=false,build+e2e)`。
- A/B が両方のアームに振り分けるテストを足した。振り分けを常に rich に壊したコミットで、そのテストだけが落ちた。

```
  ✘  10 [chromium] › tests/redirects.spec.ts:60:3 › A/B の振り分け(/x-fav-ab/) › cookie なしで繰り返すと、両方のアームに振り分けられる (2.2s)
    - Expected  - 1
    + Received  + 0
    -   "/lp/x-fav-browse/",
  1 failed
  17 passed (8.0s)
```

### 2026-12-04 dev へのマージ

- ユーザーの承認(「マージして良い」)を得て、PR #17 をマージコミット `04c0c1b` で dev に入れた。feat ブランチは自動で消えた。
- dev への push で CI(build)が緑。`https://dev--ssc-blog.netlify.app/` が 200 を返し、`/x-fav-ab/` は 302 で `/lp/x-fav-rich/?arm=lp-rich&ct=xfg-lprich` へ飛んだ(完了条件 3)。
- dev の branch deploy には `x-robots-tag: noindex` が付かない(Deploy Preview には付く)。canonical は本番を指すので害は小さい。この計画の範囲外の課題として `docs/status.html` に載せた。
- dev → master の前に、共通ルールの「デプロイ時点」の手順がある。`docs/log.md` にリファクタリングの記録がないため、先に `feat/refactor-2026-12` でリファクタリングを行う。ユーザーと相談し、目的が別なので別セッションに分けた。このセッションは、それが dev に入るのを待ってから、セキュリティチェック → dev の e2e → master への PR(承認後マージ)を行う。

### 2026-12-04 デプロイ時点のセキュリティチェック

リファクタリング(PR #18)が dev に入った後に行った。結果は `docs/log.md`。直したのは、Hugo の .deb のチェックサムの検証と、Action の SHA での固定の 2 つ(最終レビューで後回しにした Minor)。チェックサムの検証が、書き換えた .deb で落ちることを手元で確かめた。

```
hugo_extended_0.142.0_linux-amd64.deb: FAILED
shasum: WARNING: 1 computed checksum did NOT match
tampered exit=1
```

### 2026-12-04 master への反映(完了)

- ユーザーの承認を得て、#19(セキュリティチェック)を dev に(`2025f7a`)、#20(dev → master)を master に(`57e865a`)、マージコミットで入れた。
- dev → master の PR にも Deploy Preview(`deploy-preview-20`)が作られ、e2e が緑になった(最終レビューで「確かめていない」とした点)。
- Netlify は本番のデプロイを GitHub に commit status で報告しない。そのため、本番の反映は配られている HTML で確かめた。旧 master(`8a3d4a3`)と新しいビルドで違う記事 2 ページについて、本番が新しいビルドとバイト単位で一致した。
- 本番で `/x-fav/`・`/lp/x-fav-lp/`・`/lp/x-fav-simple/` が 301 で `/lp/x-fav-rich/`、`/x-fav-ab/` が 302 で振り分け先(`arm`・`ct` つき)、トップが 200。
- 完了条件 1〜7 をすべて満たした。
