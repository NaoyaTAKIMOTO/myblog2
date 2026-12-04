// JS が実行時に作るアフィリエイトリンク(もしもかんたんリンク、VC の jsbanner など)に
// rel="sponsored" を足す。静的な HTML のリンクは layouts/partials/affiliate-rel.html が付ける。
// パターンは data/affiliate.json から埋め込む(resources.ExecuteAsTemplate)。
(function () {
  var re = new RegExp({{ $pats := slice }}{{ range site.Data.affiliate.patterns }}{{ $pats = $pats | append . }}{{ end }}{{ delimit $pats "|" | jsonify | safeJS }});

  function mark(a) {
    var href = a.getAttribute("href") || "";
    if (!re.test(href)) return;
    var rel = (a.getAttribute("rel") || "").split(/\s+/).filter(Boolean);
    if (rel.indexOf("sponsored") === -1) {
      rel.push("sponsored");
      a.setAttribute("rel", rel.join(" "));
    }
  }

  function scan(node) {
    if (node.nodeType !== 1 && node.nodeType !== 9) return;
    if (node.tagName === "A") mark(node);
    node.querySelectorAll("a[href]").forEach(mark);
  }

  scan(document);
  new MutationObserver(function (mutations) {
    mutations.forEach(function (m) {
      if (m.type === "attributes") {
        if (m.target.tagName === "A") mark(m.target);
        return;
      }
      m.addedNodes.forEach(scan);
    });
  }).observe(document.documentElement, {
    childList: true,
    subtree: true,
    attributes: true,
    attributeFilter: ["href"],
  });
})();
