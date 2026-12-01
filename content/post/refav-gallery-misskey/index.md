---
title: "Misskeyのリアクション画像をRefav Galleryで見返す方法"
date: 2026-12-01T17:00:00+09:00
draft: false
tags: [Refav Gallery, Misskey]
summary: "Misskeyでリアクションしたノートの画像を、Xのいいね・ブックマークと同じギャラリーで見返すための連携手順です。"
---

Refav Galleryでは、Xでいいね・ブックマークした画像に加え、**Misskeyでリアクションしたノートの画像**も同じギャラリーで見返せます。RefavへのログインにはXアカウントが必要です。Misskeyの連携はWeb版の設定から行えます。

- 初めて使う方は [Xでログインして設定を開く](https://x-fav-gellery.com/login?next=%2Fsettings%23import&utm_source=subcul_science&utm_medium=referral&utm_campaign=refav_misskey_guide_202612)
- ログイン済みの方は [設定の「データ取り込み」を開く](https://x-fav-gellery.com/settings#import)

## Misskeyを連携する

1. Refav Galleryの **設定 → データ取り込み → Misskey のリアクションを取り込む** を開きます。
2. 使っているサーバーのホスト名（例：`misskey.io`）を入力して、**連携する**を押します。
3. Misskeyに移動したら、使いたいアカウントでRefav Galleryの読み取りを許可します。
4. Refav Galleryに戻り、設定に連携したアカウントが表示されることを確認します。すぐに取り込みたいときは**今すぐ同期**を押します。同期後は [本日の取り込み](https://x-fav-gellery.com/imported) やギャラリーで画像を確認できます。

Misskeyの取り込みにブラウザー拡張は不要です。過去のリアクションは順次取り込まれます。現在の対象はリアクションしたノートの画像です。お気に入りやクリップは対象外です。

## 連携を解除する

同じ設定欄の**連携を解除**からいつでも解除できます。解除すると今後の同期は止まり、取り込み済みの画像はギャラリーに残ります。
