/* An accessibility audit of the rendered page, in plain JavaScript (no outside code). Paste it into the browser console on any page, or
   run it from a test browser: it returns {theme, contrastFailures, namelessControls, smallTargets, duplicateIds, landmarks, headings, ...}.
   It measures what the browser actually drew: the contrast of every piece of text against the colour behind it (4.5, or 3 for large text),
   whether every button, link, select and chart has a name, whether tap targets are at least 24 px, and whether ids repeat.
   It only sees what is showing: on the home page open each of the three tabs in turn and run it again. */
(function () {
  function parse(c) {
    var m = c.match(/rgba?\(([^)]+)\)/);
    if (m) {
      var p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number);
      return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 };
    }
    m = c.match(/color\(srgb ([^)]+)\)/);                    // what the browser reports for colours made with color-mix()
    if (!m) return null;
    var q = m[1].split(/[ \/]+/).filter(Boolean).map(Number);
    return { r: q[0] * 255, g: q[1] * 255, b: q[2] * 255, a: q.length > 3 ? q[3] : 1 };
  }
  function blend(top, under) {
    var a = top.a;
    return { r: top.r * a + under.r * (1 - a), g: top.g * a + under.g * (1 - a), b: top.b * a + under.b * (1 - a), a: 1 };
  }
  function lum(c) {
    var f = function (v) { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b);
  }
  function ratio(a, b) { var x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); }
  function backdrop(el) {
    var layers = [], n = el;
    while (n && n.nodeType === 1) {
      var bg = parse(getComputedStyle(n).backgroundColor);
      if (bg && bg.a > 0) layers.push(bg);
      if (bg && bg.a === 1) break;
      n = n.parentElement;
    }
    var base = { r: 255, g: 255, b: 255, a: 1 };
    var page = parse(getComputedStyle(document.body).backgroundColor);
    if (page && page.a > 0) base = page;
    for (var i = layers.length - 1; i >= 0; i--) base = blend(layers[i], base);
    return base;
  }
  var out = { theme: document.documentElement.dataset.theme === "light" ? "light" : "dark (the default)", viewport: innerWidth + "x" + innerHeight,
              horizontalOverflow: document.documentElement.scrollWidth > innerWidth };
  var fails = [], checked = 0, seen = new Set();
  var walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    var node = walker.currentNode, el = node.parentElement;
    if (!node.nodeValue.trim() || !el || seen.has(el)) continue;
    var cs = getComputedStyle(el);
    if (cs.visibility === "hidden" || cs.display === "none" || el.closest("[hidden], script, style, noscript") || el.closest(".sr-only")) continue;
    if (cs.webkitTextFillColor === "rgba(0, 0, 0, 0)" && cs.backgroundClip === "text") continue;      // the gradient headline: its two ends are checked by tools/check_contrast.py
    var rect = el.getBoundingClientRect();
    if (rect.width === 0 || rect.height === 0) continue;
    seen.add(el);
    var isSvg = el instanceof SVGElement;
    var fg = parse(isSvg ? cs.fill : cs.color);
    if (!fg) continue;
    var bg = backdrop(isSvg ? el.closest("svg").parentElement : el);
    if (fg.a < 1) fg = blend(fg, bg);
    var size = parseFloat(cs.fontSize), bold = parseInt(cs.fontWeight, 10) >= 700, large = size >= 24 || (size >= 18.66 && bold);
    var need = large ? 3 : 4.5, r = ratio(fg, bg);
    checked++;
    if (r < need) fails.push({ text: node.nodeValue.trim().slice(0, 40), ratio: +r.toFixed(2), need: need, el: el.tagName + "." + String(el.className.baseVal !== undefined ? el.className.baseVal : el.className).slice(0, 30) });
  }
  out.textChecked = checked;
  out.contrastFailures = fails.slice(0, 12);
  out.contrastFailureCount = fails.length;
  var nameOf = function (el) {
    return (el.getAttribute("aria-label") || el.getAttribute("aria-labelledby") || el.textContent || el.getAttribute("title") || (el.querySelector && el.querySelector("img[alt]") && el.querySelector("img[alt]").alt) || "").trim();
  };
  out.namelessControls = Array.prototype.filter.call(document.querySelectorAll("a[href], button, [role=button]"), function (el) { return !nameOf(el); })
    .map(function (el) { return el.outerHTML.slice(0, 80); });
  out.selectsWithoutLabel = Array.prototype.filter.call(document.querySelectorAll("select"), function (s) { return !s.closest("label") && !s.getAttribute("aria-label"); }).length;
  out.chartsWithoutName = Array.prototype.filter.call(document.querySelectorAll("svg.plot"), function (s) { return !s.getAttribute("aria-label"); }).length;
  out.smallTargets = Array.prototype.filter.call(document.querySelectorAll("a[href], button, select, summary"), function (el) {
    var r = el.getBoundingClientRect(), cs = getComputedStyle(el);
    if (r.width === 0 || r.height === 0 || cs.display === "inline" || el.closest(".sr-only") || el.closest("p, li, .readme, .site-footer, .crumbs, .legend, .matrix-legend, .pager-card")) return false;
    return r.width < 24 || r.height < 24;
  }).map(function (el) { return el.tagName + ":" + (el.textContent.trim().slice(0, 20) || el.getAttribute("aria-label")) + " " + Math.round(el.getBoundingClientRect().width) + "x" + Math.round(el.getBoundingClientRect().height); });
  var ids = {}, dup = [];
  Array.prototype.forEach.call(document.querySelectorAll("[id]"), function (e) { if (ids[e.id]) dup.push(e.id); ids[e.id] = 1; });
  out.duplicateIds = dup;
  out.landmarks = ["header", "nav", "main", "footer"].map(function (t) { return t + ":" + document.querySelectorAll(t).length; }).join(" ");
  out.lang = document.documentElement.lang;
  out.imagesWithoutAlt = Array.prototype.filter.call(document.images, function (i) { return !i.alt; }).length;
  out.tablesWithoutHeaders = Array.prototype.filter.call(document.querySelectorAll("table"), function (t) { return !t.querySelector("th"); }).length;
  return out;
})();
