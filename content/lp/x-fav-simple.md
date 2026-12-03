---
title: "X Favorites Gallery"
subtitle: "いいねした投稿を、AIが整理・レコメンドするパーソナルギャラリー"
comments: false
canonicalURL: "https://www.subcul-science.com/lp/x-fav-rich/"
sitemap:
  disable: true
build:
  list: never
---

<!-- ═══════════════════════════════
     GA4 + 計測 (2026-06-05 追加、AB テスト用 / cta_location='lp_x_fav_lp')
═══════════════════════════════ -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-XL5G30FP5R"></script>
<script defer src="/js/xfg-lp-tracking.js"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-XL5G30FP5R');
</script>
<script>
!function(e,t,n,s,u,a){e.twq||(s=e.twq=function(){s.exe?s.exe.apply(s,arguments):s.queue.push(arguments);
},s.version='1.1',s.queue=[],u=t.createElement(n),u.async=!0,u.src='https://static.ads-twitter.com/uwt.js',
a=t.getElementsByTagName(n)[0],a.parentNode.insertBefore(u,a))}(window,document,'script');
twq('config','okhzr');
</script>

<div id="sIntro" class="lp-section-anchor"></div>

## X/Twitterのいいね、見返せていますか？

X（Twitter）でいいねした投稿が、流れていくだけになっていませんか。
**X Favorites Gallery** は、いいねした画像・動画・テキストを自動収集し、
AIレコメンドで新たな発見ができるパーソナルギャラリーアプリです。

<div style="text-align: center; margin: 2rem 0;">
  <!-- iOS のみ表示: iPhone アプリ (App Store)。末尾 JS で iOS 判定して表示。
       href は /install/ios 経由 (302) でクリック実数をサーバに残す -->
  <a href="https://x-fav-gellery.com/install/ios?utm_source=subcul-science&utm_medium=lp&utm_campaign=x-fav-simple&utm_content=hero_ios" target="_blank" rel="noopener noreferrer"
     id="ctaIosInstallHero" data-cta="hero_ios_appstore"
     style="background-color: #1DA1F2; color: white; padding: 14px 36px; border-radius: 8px; font-size: 1.1rem; font-weight: bold; text-decoration: none; display: none;">
    iPhoneアプリを入手 →
  </a>
  <div id="ctaIosInstallHeroSub" style="display: none; color: #888; font-size: 0.85rem; margin: 0.6rem 0 1rem;">App Store から無料でインストール</div>
  <a href="https://x-fav-gellery.com/?utm_source=subcul-science&utm_medium=lp&utm_campaign=x-fav-simple&utm_content=hero" target="_blank" rel="noopener noreferrer"
     id="ctaOpenAppHero" data-cta="hero_main"
     style="background-color: #1DA1F2; color: white; padding: 14px 36px; border-radius: 8px; font-size: 1.1rem; font-weight: bold; text-decoration: none; display: inline-block;">
    今すぐギャラリーをつくる →
  </a>
</div>

<div style="text-align: center; margin: 2.5rem 0;">
  <img src="/img/IMG_3883.png" alt="X Favorites Gallery ギャラリー画面" style="max-width: 320px; width: 100%; border-radius: 16px; box-shadow: 0 8px 32px rgba(0,0,0,0.18); border: 1px solid #e0e0e0;">
  <p style="color: #888; font-size: 0.9rem; margin-top: 0.75rem;">いいねした画像がギャラリー形式で一覧表示される</p>
</div>

---

<div id="sWhy" class="lp-section-anchor"></div>

## なぜ必要なのか

Xのいいねは「あとで見る」のつもりで押すことが多いですが、タイムラインに埋もれて実際に見返す機会はほとんどありません。公式の「いいね一覧」は検索もできず、コンテンツの種類で絞り込む機能もありません。

**X Favorites Gallery** を使えば：

- いいねした画像・動画がギャラリー形式で見返せる
- AIが「この画像が好きならこれも好きかも」と類似コンテンツを提示する
- 自分だけのパーソナルなコンテンツコレクションとして蓄積される

---

<div id="sFeatures" class="lp-section-anchor"></div>

## 具体的にできること

### Chrome拡張で自動収集
インストール後、Xのいいねページを開くだけで自動スクレイピングが始まります。画像・動画・テキストのいずれにも対応しており、動画はサムネイルを自動生成します。

### AIによる類似コンテンツのレコメンド
Meta製の最先端ビジョンモデル **DINOv2** による画像埋め込みを使用。閲覧中の画像に視覚的に似たコンテンツをリアルタイムで提示します。「あの絵柄の作品をもっと見たい」という使い方ができます。

<div style="display: flex; gap: 1.5rem; justify-content: center; flex-wrap: wrap; margin: 1.5rem 0;">
  <div style="text-align: center;">
    <img src="/img/IMG_3884.png" alt="ツイート詳細とおすすめ表示" style="max-width: 240px; width: 100%; border-radius: 12px; box-shadow: 0 4px 16px rgba(0,0,0,0.15); border: 1px solid #e0e0e0;">
    <p style="color: #888; font-size: 0.85rem; margin-top: 0.5rem;">投稿の詳細とおすすめアカウントを表示</p>
  </div>
  <div style="text-align: center;">
    <img src="/img/IMG_3886.png" alt="類似コンテンツのレコメンド" style="max-width: 240px; width: 100%; border-radius: 12px; box-shadow: 0 4px 16px rgba(0,0,0,0.15); border: 1px solid #e0e0e0;">
    <p style="color: #888; font-size: 0.85rem; margin-top: 0.5rem;">画像をクリックするとAIが類似コンテンツを10件提示</p>
  </div>
</div>

### NSFWフィルタリング
NSFW分類モデルによる自動フィルタリングを搭載。センシティブなコンテンツを適切に管理できます。

### 公式アーカイブのインポート
X公式の「データのダウンロード」で取得したZIPファイルをアップロードすれば、過去のいいね履歴を一括で取り込めます。

---

<div id="sHowto" class="lp-section-anchor"></div>

## 使い方

1. **ログイン** — [x-fav-gellery.com](https://x-fav-gellery.com/?utm_source=subcul-science&utm_medium=lp&utm_campaign=x-fav-simple&utm_content=text) にアクセスし、Xアカウントでログイン（Googleアカウントにも対応）
2. **Chrome拡張のセットアップ** — 設定画面でAPIキーを発行し、Chrome拡張に登録
3. **収集開始** — XのいいねページをChromeで開くと自動スクレイピングが走る
4. **閲覧・発見** — ギャラリーで好きな画像をクリックすると、AIが類似コンテンツをレコメンド

---

<div id="sTech" class="lp-section-anchor"></div>

## 技術スタック

| レイヤー | 技術 |
|---------|------|
| フロントエンド | Next.js / React / Tailwind CSS |
| データベース | PostgreSQL + pgvector（ベクトル検索） |
| AI | DINOv2 埋め込み / NSFW分類 |
| 認証 | X OAuth 2.0 / Firebase Google OAuth |
| Chrome拡張 | TypeScript + Vite (Manifest V3) |
| インフラ | Docker Compose + Caddy（自動SSL） |

---

<div id="sClosingCta" class="lp-section-anchor"></div>

## あなたのいいねを、資産にしよう

押しっぱなしのいいねが、自分だけのコンテンツライブラリになります。
AIレコメンドが、好みに合った新たな出会いを届けます。

<div style="text-align: center; margin: 2rem 0;">
  <a href="https://x-fav-gellery.com/install/ios?utm_source=subcul-science&utm_medium=lp&utm_campaign=x-fav-simple&utm_content=closing_ios" target="_blank" rel="noopener noreferrer"
     id="ctaIosInstallClosing" data-cta="closing_ios_appstore"
     style="background-color: #1DA1F2; color: white; padding: 14px 36px; border-radius: 8px; font-size: 1.1rem; font-weight: bold; text-decoration: none; display: none;">
    iPhoneアプリを入手 →
  </a>
  <div id="ctaIosInstallClosingSub" style="display: none; color: #888; font-size: 0.85rem; margin: 0.6rem 0 1rem;">App Store から無料でインストール</div>
  <a href="https://x-fav-gellery.com/?utm_source=subcul-science&utm_medium=lp&utm_campaign=x-fav-simple&utm_content=footer" target="_blank" rel="noopener noreferrer"
     id="ctaOpenAppClosing" data-cta="closing_main"
     style="background-color: #1DA1F2; color: white; padding: 14px 36px; border-radius: 8px; font-size: 1.1rem; font-weight: bold; text-decoration: none; display: inline-block;">
    X Favorites Gallery を使ってみる →
  </a>
</div>

<!-- ═══════════════════════════════
     離脱位置 / funnel 計測 (2026-06-05 追加、AB テスト用)
═══════════════════════════════ -->
<script>
(function() {
  // variant_id を 全 event に含めることで、Round 2 以降の simple 系 variant
  // (例: simple-v2) を 同じ event 構造で比較できる。
  const EXPERIMENT_PROPS = {
    experiment_id: 'lp_design_2026_06',
    variant_id: 'simple',
    variant_version: 'v1',
    cta_location: 'lp_x_fav_simple',
  };

  // app DB mirror は /js/xfg-lp-tracking.js で共通化。
  // window.xfgLpTracking?.mirror(eventName, props) で送信する (rich/simple 共通)。
  const mirrorToAppDb = (eventName, props) => {
    if (window.xfgLpTracking) window.xfgLpTracking.mirror(eventName, props);
  };
  const SECTIONS = [
    { id: 'sIntro', label: 'intro' },
    { id: 'sWhy', label: 'why' },
    { id: 'sFeatures', label: 'features' },
    { id: 'sHowto', label: 'howto' },
    { id: 'sTech', label: 'tech' },
    { id: 'sClosingCta', label: 'closing_cta' },
  ];

  const sectionEnterTimes = {};
  let currentSection = null;

  // 現在の section を判定 (viewport 上部 30% を通過した最後のセクション)
  const updateCurrentSection = () => {
    let activeIdx = -1;
    SECTIONS.forEach(({ id }, idx) => {
      const el = document.getElementById(id);
      if (!el) return;
      const rect = el.getBoundingClientRect();
      if (rect.top < window.innerHeight * 0.3) {
        activeIdx = idx;
      }
    });
    if (activeIdx < 0) return;
    const activeSection = SECTIONS[activeIdx];
    if (activeSection.id === currentSection) return;

    // 前 section の section_exit
    if (currentSection && sectionEnterTimes[currentSection]) {
      const prevIdx = SECTIONS.findIndex(s => s.id === currentSection);
      const duration = Date.now() - sectionEnterTimes[currentSection];
      sectionEnterTimes[currentSection] = null;
      if (duration >= 500) {
        const sceneExitProps = {
          scene_id: currentSection,
          scene_label: SECTIONS[prevIdx].label,
          scene_index: prevIdx,
          duration_ms: duration,
          ...EXPERIMENT_PROPS,
        };
        if (typeof gtag === 'function') gtag('event', 'scene_exit', sceneExitProps);
        mirrorToAppDb('scene_exit', sceneExitProps);
      }
    }

    currentSection = activeSection.id;
    sectionEnterTimes[currentSection] = Date.now();
    const el = document.getElementById(currentSection);
    if (el && !el.dataset.gaViewed) {
      el.dataset.gaViewed = '1';
      const sceneViewProps = {
        scene_id: currentSection,
        scene_label: activeSection.label,
        scene_index: activeIdx,
        ...EXPERIMENT_PROPS,
      };
      if (typeof gtag === 'function') gtag('event', 'scene_view', sceneViewProps);
      mirrorToAppDb('scene_view', sceneViewProps);
    }
  };

  let updatePending = false;
  const onScroll = () => {
    if (updatePending) return;
    updatePending = true;
    requestAnimationFrame(() => {
      updatePending = false;
      updateCurrentSection();
    });
  };
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('load', updateCurrentSection);
  // 初期化 (load 前でも 1 回走らせる、SSR でなくとも static は load 前 paint あり)
  updateCurrentSection();

  // lp_exit: pagehide / visibility hidden で最後にいた section を送信
  const sendLpExit = () => {
    if (window.__lpExitSent) return;
    if (!currentSection) return;
    window.__lpExitSent = true;
    const idx = SECTIONS.findIndex(s => s.id === currentSection);
    const lpExitProps = {
      exit_scene: currentSection,
      exit_scene_index: idx,
      ...EXPERIMENT_PROPS,
      transport_type: 'beacon',
    };
    if (typeof gtag === 'function') gtag('event', 'lp_exit', lpExitProps);
    mirrorToAppDb('lp_exit', lpExitProps);
  };
  window.addEventListener('pagehide', sendLpExit);
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'hidden') sendLpExit();
  });

  // scroll_milestone: 25 / 50 / 75 / 100%
  const scrollMilestones = new Set();
  const checkScrollMilestone = () => {
    const docHeight = document.documentElement.scrollHeight - window.innerHeight;
    if (docHeight <= 0) return;
    const scrollPct = Math.round((window.scrollY / docHeight) * 100);
    [25, 50, 75, 100].forEach((m) => {
      if (scrollPct >= m && !scrollMilestones.has(m)) {
        scrollMilestones.add(m);
        const scrollProps = {
          milestone_pct: m,
          ...EXPERIMENT_PROPS,
        };
        if (typeof gtag === 'function') gtag('event', 'scroll_milestone', scrollProps);
        mirrorToAppDb('scroll_milestone', scrollProps);
      }
    });
  };
  let scrollMilestonePending = false;
  window.addEventListener('scroll', () => {
    if (scrollMilestonePending) return;
    scrollMilestonePending = true;
    requestAnimationFrame(() => {
      scrollMilestonePending = false;
      checkScrollMilestone();
    });
  }, { passive: true });

  // cta_click: data-cta 属性ベース (GA4 + app DB mirror)
  document.addEventListener('click', (ev) => {
    const target = ev.target.closest('[data-cta]');
    if (!target) return;
    const label = target.getAttribute('data-cta');
    const ctaProps = {
      cta_label: label,
      ...EXPERIMENT_PROPS,
      link_url: target.getAttribute('href') || '',
    };
    if (typeof gtag === 'function') gtag('event', 'cta_click', ctaProps);
    mirrorToAppDb('cta_click', ctaProps);
  });

  // iOS 端末では iPhone アプリ (App Store) CTA を表示し、web「ギャラリーをつくる」を副次スタイルに。
  // 非 iOS (Android 等) では iOS CTA は非表示のまま、web CTA が主。
  (function () {
    var isIOS = /iPhone|iPad|iPod/.test(navigator.userAgent) ||
      (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
    if (!isIOS) return;
    var show = function (id, disp) { var el = document.getElementById(id); if (el) el.style.display = disp; };
    var secondary = function (id) {
      var el = document.getElementById(id);
      if (el) { el.style.backgroundColor = 'transparent'; el.style.color = '#1DA1F2'; el.style.border = '1px solid #1DA1F2'; }
    };
    show('ctaIosInstallHero', 'inline-block'); show('ctaIosInstallHeroSub', 'block'); secondary('ctaOpenAppHero');
    show('ctaIosInstallClosing', 'inline-block'); show('ctaIosInstallClosingSub', 'block'); secondary('ctaOpenAppClosing');
  })();
})();
</script>
