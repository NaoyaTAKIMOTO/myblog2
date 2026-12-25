---
title: "小さなローカルAIに故障探しを教えた1か月：いちばん手軽に効いたのは、途中の計算を1行書かせることだった"
date: 2026-12-25T22:24:00+09:00
draft: false
tags: [LLM, LoRA, MLX, 強化学習, ローカルLLM]
summary: "Mac miniで動く4Bの小型LLMに、部品の故障を探す手順を1か月教えました。AIどうしを競わせる案も、だんだん難しくする案も期待どおりにいかず、手本に途中の計算を1行足すだけで難問の解決率が64%から84%に。取り組みを畳むまでの試行錯誤の記録です。"
---

## 考え直さないモデルにしらみつぶしを教えたい

手元のMac miniで動く小さなAIに、故障探しを教える実験を1か月続けました。

出発点は「試行錯誤の探索を強化することができないか」という疑問です。小さなモデルは、最初の思いつきでそのまま答えを出しがちです。調べて、候補を消して、残りを調べる。この地道な動きを、後からの学習で伸ばしたいと考えました。

題材としてまず頭にあったのは、質問を重ねて真相を当てる「ウミガメのスープ」でした。

先に結末を書くと、ウミガメのスープまではたどり着いていません。その手前の故障探しで1か月を使い、取り組みは12月に畳みました。当初の本命だった「問題を作るAIと解くAIを競わせる」方法は、効果を確認できませんでした。

いちばん手軽に大きく効いたのは、もっと地味な変更です。手本の書き方を変えて、途中の計算を1行書かせるようにしただけで、難しい問題の解決率が64%から84%になりました。

この記事は、そこに至るまでの経過の記録です。実装と実験の実行はAIエージェントに任せ、私は題材の順番、次に何を試すか、どこでやめるかを決めました。11月15日までの仕組みの話は、[実験基盤の記事](/post/20261115umigame-gan-tech/)と[評価設計の記事](/post/20261115umigame-gan-solution/)に書いています。

<div class="diagram">
<div class="diagram-steps">
  <div class="diagram-step"><span class="diagram-step-date">11月9日</span><span class="diagram-step-what">最適な解き方を手本にして学習</span><span class="diagram-badge diagram-badge--good">56%→83%（参考値）</span></div>
  <div class="diagram-step"><span class="diagram-step-date">11月13日</span><span class="diagram-step-what">問題を作るAIと解くAIを競わせる</span><span class="diagram-badge diagram-badge--none">効果を確認できず</span></div>
  <div class="diagram-step"><span class="diagram-step-date">11月16日</span><span class="diagram-step-what">1手ごとに採点する</span><span class="diagram-badge diagram-badge--good">+2.0ポイント</span></div>
  <div class="diagram-step"><span class="diagram-step-date">11月16〜22日</span><span class="diagram-step-what">伸びが止まったら難しくする</span><span class="diagram-badge diagram-badge--bad">3通りの中で最下位</span></div>
  <div class="diagram-step"><span class="diagram-step-date">同じ時期</span><span class="diagram-step-what">易しい問題と難しい問題を最初から混ぜる</span><span class="diagram-badge diagram-badge--good">+3.7ポイント</span></div>
  <div class="diagram-step"><span class="diagram-step-date">11月23日</span><span class="diagram-step-what">途中の計算を1行書かせる</span><span class="diagram-badge diagram-badge--best">難問で64%→84%</span></div>
  <div class="diagram-step"><span class="diagram-step-date">12月9日</span><span class="diagram-step-what">最後の試しを途中で打ち切る</span><span class="diagram-badge diagram-badge--none">ここで終了</span></div>
</div>
<p class="diagram-caption">図1: 1か月で試したことと結果。測った問題がそれぞれ違うので、数字どうしは比べられません。「64%→84%」は学習1回ずつの結果です。</p>
</div>

## 前段：設定の工夫だけでは約3割だった（10月）

故障探しの前に、別の実験をしていました。自作アプリで過去に実際に行った修正30件を、ローカルのAIにもう一度解かせる実験です。

5日間で224回動かしました。4つのモデルを比べて残ったのは、Qwen3.6の35Bです。そこに思考モード、役割分担、古い出力の圧縮といった工夫を足していきました。

最終評価の20問では、思考モードありが8問、なしが4問でした。2倍の差に見えます。ところが、結果が分かれた8問をもう2回ずつ解かせると、4回対6回で逆転しました。合計は36回中12回と10回で、どちらも約3割です。

学習はさせず、使い方だけを変えた結果がこれでした。11月の実験では、モデルそのものに手を入れています。モデルも課題も違うので、10月の数字と直接は比べられません。

## 題材は答え合わせをコードでできる故障探し（11月9日）

使ったのは、Qwen3の4Bという小さなモデルです。学習も評価も、メモリ48GBのMac mini 1台で行いました。

題材はこういう問題です。Webサーバーはデータベースに、データベースはネットワークに依存している。どれか1つが壊れている。モデルは部品を1つ選んで調べ、結果を見て次を決め、最後に答えます。

調べ方の決まりが、この記事の鍵になります。「データベースを調べたら正常」と返ってきたら、データベースだけでなく、その先のネットワークも正常だと分かります。1回の結果で、候補をまとめて消せるわけです。

<div class="diagram">
<div class="diagram-row diagram-row--steps">
  <div class="diagram-col">
    <strong>調べる前</strong>
    <div class="diagram-chip diagram-chip--left">Webサーバー<span>候補</span></div>
    <div class="diagram-down">↓ 依存</div>
    <div class="diagram-chip diagram-chip--left">データベース<span>候補</span></div>
    <div class="diagram-down">↓ 依存</div>
    <div class="diagram-chip diagram-chip--left">ネットワーク<span>候補</span></div>
  </div>
  <div class="diagram-arrow diagram-arrow--next">→</div>
  <div class="diagram-col">
    <strong>データベースを調べたら正常だった</strong>
    <div class="diagram-chip diagram-chip--left">Webサーバー<span>残った候補</span></div>
    <div class="diagram-down">↓ 依存</div>
    <div class="diagram-chip diagram-chip--ok">データベース<span>正常</span></div>
    <div class="diagram-down">↓ 依存</div>
    <div class="diagram-chip diagram-chip--ok">ネットワーク<span>これも正常</span></div>
  </div>
</div>
<p class="diagram-caption">図2: 1回調べるだけで、その先の部品もまとめて候補から消せます。</p>
</div>

この題材なら、どの候補が残っているかも、答えが合っているかも、コードで正確に判定できます。ウミガメのスープでは、質問への返事や正解の判定にもAIが要ります。

<p class="human-call"><strong>私の判断</strong>故障探し、数学、ウミガメのスープの順に進めることにしました。</p>

学習前のモデルに100問を解かせると、解決率は56%でした。コードで書いた最適な解き方なら100%です。失敗のうち目立ったのは、候補が残っているのに答えて外す（全体の23%）と、すでに消えた部品を答える（12%）でした。

最適な解き方を手本として学習させると、56%は83%まで上がりました。ただし後から調べると、評価の100問のうち7問が学習用の問題と同じ形でした。この数字は参考値です。以後は、問題の形が重ならないように作り直しています。

## 競わせる案は固定の問題集に勝てなかった（11月13日）

ここからは、手本をまねさせるのではなく、実際に解かせて採点しながら鍛える「強化学習」です。本命は、問題を作る側も一緒に育てる方法でした。問題を作るAIと解くAIを交互に育てれば、解く側の弱いところに合った問題が出続けるはずです。

最初に作った512問だけで鍛えた場合と比べました。計算時間をそろえる計画でしたが、実際には512問のほうが平均で約3割長く学習しています。結果は、競わせたほうが2.8ポイント低くなりました（95%区間は −4.8〜−0.9。偶然のぶれを見込んだ差の幅です）。乱数を変えた3回のうち1回は逆の向きだったので、「劣る」とまでは言わず、「効果は確認できなかった」と記録しています。

<div class="diagram">
<div class="diagram-row diagram-row--steps">
  <div class="diagram-col">
    <strong>競わせる</strong>
    <div class="diagram-box"><strong>問題を作るAI</strong>解く側に合わせて問題を出す</div>
    <div class="diagram-down">↑↓ 交互に育てる</div>
    <div class="diagram-box"><strong>解くAI</strong>解いた結果を作る側に返す</div>
  </div>
  <div class="diagram-arrow">対</div>
  <div class="diagram-col">
    <strong>固定の問題集</strong>
    <div class="diagram-box"><strong>最初に作った512問</strong>途中で変えない</div>
    <div class="diagram-down">↓</div>
    <div class="diagram-box"><strong>解くAI</strong>同じ問題集で鍛え続ける</div>
  </div>
</div>
<p class="diagram-caption">図3: 比べた2つの鍛え方。競わせたほうが2.8ポイント低く、3回のうち1回は逆の向きでした。</p>
</div>

## 効いたのは1手ごとの採点（11月16日）

正解したかどうかと手数だけを見る採点に、1手ごとの採点を足しました。残りの候補を正しく書けたら加点し、何も分からない質問は減点します。候補を絞りきらずに答えたときの点も下げました。

こちらは効きました。新しい300問を使った最終評価で +2.0ポイント（95%区間 +0.8〜+3.2）、学習した6回すべてで上回りました。小さいけれど、確かめられた改善です。

## だんだん難しくする案は逆効果だった（11月16〜22日）

問題を難しくする順番も試しました。

<p class="human-call"><strong>私の判断</strong>解く側の伸びが止まったときだけ問題を難しくする、という案を出しました。</p>

比べたのは3通りです。易しい問題だけ、伸びが止まったら難しくする、最初から易しいものと難しいものを混ぜる。学習にかける費用は同じにそろえました。

<div class="diagram">
<div class="diagram-lanes">
  <div class="diagram-lane"><span class="diagram-lane-name">易しい問題だけ</span><span class="diagram-lane-seq"><span class="easy">易</span><span class="easy">易</span><span class="easy">易</span><span class="easy">易</span><span class="easy">易</span><span class="easy">易</span><span class="easy">易</span><span class="easy">易</span></span><span class="diagram-badge diagram-badge--none">78.9%</span></div>
  <div class="diagram-lane"><span class="diagram-lane-name">伸びが止まったら難しくする</span><span class="diagram-lane-seq"><span class="easy">易</span><span class="easy">易</span><span class="easy">易</span><span class="easy">易</span><span class="hard">難</span><span class="easy">易</span><span class="easy">易</span><span class="hard">難</span></span><span class="diagram-badge diagram-badge--bad">76.1%</span></div>
  <div class="diagram-lane"><span class="diagram-lane-name">最初から混ぜる</span><span class="diagram-lane-seq"><span class="easy">易</span><span class="hard">難</span><span class="hard">難</span><span class="easy">易</span><span class="hard">難</span><span class="hard">難</span><span class="easy">易</span><span class="hard">難</span></span><span class="diagram-badge diagram-badge--best">83.4%</span></div>
</div>
<p class="diagram-caption">図4: 問題を出す順番のイメージ（左から右へ進む）と、調整用の難問での解決率。</p>
</div>

調整用の難問では、混ぜる方法が83.4%で最も高く、易しい問題だけが78.9%、私の案は76.1%で最下位でした。なぜ悪くなったのかは、この実験だけでは分けられていません。

一度も使っていない難問200問で確かめても、混ぜる方法は82.6%、易しい問題だけは78.9%でした。差は +3.7ポイント（95%区間 +1.1〜+6.2）です。強化学習の前、手本で学習しただけのモデルは63.5%でした。

そもそも、AIに難しい問題を作らせること自体がうまくいきませんでした。指示だけで狙った難しさを作らせると、384回で0件です。この題材では、コードで作れば済みます。

気になる点も見つかりました。強化学習で伸びたのは「答えを急がない」ことで、残りの候補を正しく書けた割合は、41.7%から46.4%とあまり伸びていません。しかも後から数えると、同じ所を調べ直したり、もう消えた候補を調べたりする対局は、21.7%から50.4%に増えていました。急がなくなった分、うろうろしていたのです。

## 途中の計算を1行書かせたら64%が84%になった（11月23日）

最も成績のよかった「混ぜる方法」のモデルで、失敗した対局を1手ずつ調べると、原因がほぼ1つに集まりました。失敗295局のうち293局で、本当の故障が候補のリストから抜けたまま答えていました。

つまずいていたのは、最初に書いた決まりの計算です。「データベースが正常なら、その先のネットワークも正常」。部品が増えると、この「その先」を何段もたどることになります。モデルはそれを頭の中で一気に済ませようとして、間違えていました。

<p class="human-call"><strong>私の判断</strong>AIエージェントは、2つ目の題材に進むことを勧めました。私は、候補を追う力を直接鍛えるほうを選びました。</p>

変えたのは手本の書式だけです。これまでも「残りの候補」は毎回書かせていました。その前に1行、「この結果で正常と分かった部品」を書き出させます。

<div class="diagram">
<div class="diagram-row diagram-row--steps">
  <div class="diagram-col diagram-col--before">
    <strong>元の手本</strong>
    <div class="diagram-box">調べた結果を受け取る</div>
    <div class="diagram-down">↓</div>
    <div class="diagram-box"><strong>その先をたどる計算は書かない</strong>頭の中で済ませて、間違えやすい</div>
    <div class="diagram-down">↓</div>
    <div class="diagram-box">残りの候補を書く</div>
    <div class="diagram-down">↓</div>
    <div class="diagram-box">次に調べる部品を選ぶ</div>
  </div>
  <div class="diagram-arrow diagram-arrow--next">→</div>
  <div class="diagram-col diagram-col--after">
    <strong>1行足した手本</strong>
    <div class="diagram-box">調べた結果を受け取る</div>
    <div class="diagram-down">↓</div>
    <div class="diagram-box"><strong>正常と分かった部品を1行書く</strong>healthy: worker, dhcp, cache</div>
    <div class="diagram-down">↓</div>
    <div class="diagram-box">残りの候補を書く</div>
    <div class="diagram-down">↓</div>
    <div class="diagram-box">次に調べる部品を選ぶ</div>
  </div>
</div>
<p class="diagram-caption">図5: 手本の書式の違い。足したのは、正常と分かった部品を書く1行だけです。</p>
</div>

```
Result: TEST cache: OK → healthy: worker, dhcp, cache.
Remaining candidates: backup, db, firewall, printer, queue.
TEST backup
```

1行目が新しく足した行です。同じ問題、同じ学習の設定で手本を作り直し、学習させました。

| 調整用の難問（200問×3回） | 元の手本 | 1行足した手本 |
| --- | --- | --- |
| 解決率 | 64.2% | 83.8% |
| 残りの候補を正しく書けた割合 | 41.7% | 68.4% |
| 候補が残っているのに答えた割合 | 48.0% | 24.5% |
| 書いた文字の量（トークン） | 6.4万 | 14.5万 |

解決率の差は +19.7ポイント（95%区間 +14.0〜+25.2）です。さらに2時間半ほどの強化学習をかけて届いた83.4%と、手本の学習だけで同じくらいになりました。この2つを比べることは事前の計画に入れていなかったので、「並んだ」という見た目以上のことは言えません。

![調整用の難問の解決率。手本で学習64.2%、途中から難しくする76.1%、易しい問題だけで強化学習78.9%、最初から混ぜて強化学習83.4%、手本に1行足して学習だけ83.8%](hard-set-rates.png)

*図6: 調整用の難問での解決率。強化学習の3本は学習3回分の平均、手本だけの2本は学習1回の結果です。*

代わりに、書く量は2.3倍に増えています。考えを短くする方向ではなく、省いていた計算を省かせない方向の改善でした。

## その先はあまり伸びなかった（11月24日〜12月9日）

1行足したモデルを、さらに強化学習で鍛えました。同じ費用では、これまでの最良（混ぜる方法）との差は +2.7ポイント（95%区間 −0.5〜+5.9）で、効いたとは言えません。費用を約2倍かけると +4.4ポイント（+1.2〜+7.7）で87.8%になりましたが、効率がよいとは言えない結果です。

もっと大きな問題の手本を足しても、解決率は83.8%のまま動きませんでした。強化学習とは別の学習法（進化戦略）は1回だけ試し、同じ計算時間の混ぜる方法より15.7ポイント低く終わりました。モデルの中間の層を2回通す改造では、元の手本との比較で64.2%から72.5%に上がりましたが、候補を追う力は変わらず、1行足す方法には届きませんでした。

途中で、目的そのものも見直しています。

<p class="human-call"><strong>私の判断</strong>鍛えたいのは「しらみつぶしに原因を潰していく挙動」だと言い直しました。よくある原因から順に調べ、同じ所を回らず、だめなら別の枝に移る。問題を作るAIと競わせるのは、そのための手段の1つに下げました。</p>

そこで、部品ごとの壊れやすさを問題文に書き、よく壊れる順に調べるかを試しました。壊れやすさだけを入れ替えた問題で、調べる順番も入れ替えられたのは、採点を工夫して鍛えたモデルでも960組中1組でした。

ここでも、動いたのは手本を変えたときです。それまでの手本は、壊れやすさを見ない解き方で作っていました。壊れやすさを使って手数を減らす解き方の手本に替えると、調整用の160組中78組で順番を入れ替えられるようになりました。元の手本では160組中0組です。ただし学習は1回だけで、学習を始めるモデルも違います。最初の1手は合っても、途中で選び直すところは2割前後でした。解決率もほとんど変わっていません。

最後に、候補を取りこぼしたときの立て直し方を手本に入れました。調べられない部品を選んでしまった直後の取りこぼしは10.2ポイント減りましたが、解決率の差は学習ごとのばらつきと区別できませんでした。確かめるには、学習と評価にあと約40時間かかる見込みでした。

<p class="human-call"><strong>私の判断</strong>時間がかかる割に分かることが少ないので、ここで打ち切りました。取り組み全体を畳むことは、その4日前に決めています。</p>

<div class="diagram">
<div class="diagram-row diagram-row--three">
  <div class="diagram-col">
    <strong>解決率をさらに上げる</strong>
    <div class="diagram-box"><strong>さらに強化学習</strong>約2倍の費用で87.8%</div>
    <div class="diagram-box"><strong>大きな問題の手本を足す</strong>83.8%のまま</div>
    <div class="diagram-box"><strong>別の学習法や改造</strong>1行足す方法に届かず</div>
  </div>
  <div class="diagram-col">
    <strong>よく壊れる順に調べさせる</strong>
    <div class="diagram-box"><strong>採点を工夫して鍛える</strong>960組中1組だけ</div>
    <div class="diagram-box"><strong>手本を変える</strong>160組中0組から78組へ</div>
    <div class="diagram-box"><strong>解決率</strong>ほとんど変わらず</div>
  </div>
  <div class="diagram-col">
    <strong>取りこぼしから立て直す</strong>
    <div class="diagram-box"><strong>直後の取りこぼし</strong>10.2ポイント減った</div>
    <div class="diagram-box"><strong>解決率</strong>ばらつきと区別できず</div>
    <div class="diagram-box"><strong>確かめるには</strong>約40時間かかる見込み</div>
  </div>
</div>
<p class="diagram-caption">図7: 1行足した後に試した3つの方向と、その結果。「0組から78組」は学習1回だけの結果です。</p>
</div>

## わかったこと

- **途中の計算は、書かせる。** 難しい問題で崩れていた原因は、判断力より前の、候補を消す計算でした。そこを1行書かせる手本に替えるだけで、2時間半の強化学習を足したときと同じくらい伸びました。
- **正解率だけでは、何が伸びたか分からない。** 強化学習で解決率は上がりましたが、候補を追う力はあまり伸びず、うろうろは増えていました。失敗を1手ずつ見て、初めて次の手が決まりました。
- **凝った仕組みより先に、単純な比較相手を置く。** 競わせる案も、だんだん難しくする案も、固定の問題集や最初から混ぜる方法に勝てませんでした。比較相手がなければ、それに気づけませんでした。
- **1回の差は信じない。** 10月の2倍の差は、解き直すと消えました。

## まだわからないこと

- **64%から84%の確かさ。** 調整用の問題での結果で、学習はそれぞれ1回ずつです。別の実験では、乱数の違いとみられる差が4.5ポイント出たこともあります。封印した最終評価用の問題では確かめていません。
- **ほかの題材でも効くか。** 数学の題材は準備までで、同じ書き方が効くかは試していません。
- **ウミガメのスープを解けるようになるか。** 日本語の評価問題130問は用意しましたが、モデルに解かせる仕組みは作らないまま終わりました。故障探しと違い、残りの候補を一覧に書き出せない題材です。1行足す方法がそのまま使えるとは限りません。

手元のAIが調べものや原因探しで空回りするときは、性能のよいモデルに替える前に、「この結果で何が消えたか」を1行書かせてみる価値がありそうです。ほかの題材で確かめた方法ではないので、書かせない場合とも比べてみてください。

{{< lab-cta theme="ai" >}}

## 関連記事

- [4役割のGAN的共進化で小型LLMの探索を鍛える — umigame_GAN の実験基盤](/post/20261115umigame-gan-tech/)
- [「考える前に答える」小型LLMをどう鍛えるか — 4役割の共進化と評価設計](/post/20261115umigame-gan-solution/)

---

**LLM の事後学習や評価設計の相談を承ります**

技術相談や開発サポートを承っています。お気軽にご相談ください。

[ココナラで開発相談を依頼する](https://coconala.com/users/1117897)
