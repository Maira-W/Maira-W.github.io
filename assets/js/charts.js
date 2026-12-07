/* The interactive chart on a case-study page. It draws from the JSON in #chart-data (a copy of the project's own result tables) with plain SVG:
   no libraries, no network. Every chart has controls that work from the keyboard, a text readout, and a table of the numbers below it. */
(function () {
  "use strict";
  var NS = "http://www.w3.org/2000/svg";
  var card = document.querySelector(".chart-card");
  var dataEl = document.getElementById("chart-data");
  if (!card || !dataEl) return;
  var D;
  try { D = JSON.parse(dataEl.textContent); } catch (e) { return; }
  card.textContent = "";
  card.classList.add("ready");

  /* ---------- helpers ---------- */
  function S(tag, attrs, parent) {
    var e = document.createElementNS(NS, tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }
  function T(parent, x, y, text, cls, anchor) {
    var e = S("text", { x: x, y: y, "class": cls || "t" }, parent);
    if (anchor) e.setAttribute("text-anchor", anchor);
    e.textContent = text;
    return e;
  }
  function H(tag, attrs, parent, text) {
    var e = document.createElement(tag);
    for (var k in attrs) { if (attrs[k] !== null) e.setAttribute(k, attrs[k]); }
    if (text) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }
  function lin(d0, d1, r0, r1) {
    var f = function (v) { return r0 + (v - d0) * (r1 - r0) / (d1 - d0); };
    f.inv = function (p) { return d0 + (p - r0) * (d1 - d0) / (r1 - r0); };
    return f;
  }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function minus(s) { return String(s).replace("-", "−"); }
  function fx(x, d) { return minus(x.toFixed(d)); }
  function sg(x, d) { return (x >= 0 ? "+" : "") + minus(x.toFixed(d)); }
  function commas(n) { return Math.round(n).toLocaleString("en-US"); }
  var MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  function ym(d) { var p = d.split("-"); return MONTHS[+p[1] - 1] + " " + p[0]; }
  function ordinal(n) { var s = ["th", "st", "nd", "rd"], v = n % 100; return n + (s[(v - 20) % 10] || s[v] || s[0]); }
  function ticks(a, b, n) {
    var step = Math.pow(10, Math.floor(Math.log10((b - a) / n))), err = (b - a) / n / step;
    step *= err >= 7.5 ? 10 : err >= 3.5 ? 5 : err >= 1.5 ? 2 : 1;
    var out = [];
    for (var v = Math.ceil(a / step) * step; v <= b + 1e-9; v += step) out.push(Math.round(v / step) * step);
    return out;
  }

  var tip = H("div", { "class": "tip", role: "presentation", hidden: "" }, card);
  function showTip(html, ev) {
    tip.innerHTML = html;
    tip.hidden = false;
    var r = card.getBoundingClientRect(), w = tip.offsetWidth;
    tip.style.left = Math.max(4, Math.min(ev.clientX - r.left + 12, r.width - w - 4)) + "px";
    tip.style.top = (ev.clientY - r.top + 14) + "px";
  }
  function hideTip() { tip.hidden = true; }
  function onResize(fn) {
    var w = card.clientWidth, raf = 0;
    function go() { if (card.clientWidth === w) return; w = card.clientWidth; cancelAnimationFrame(raf); raf = requestAnimationFrame(fn); }
    if (window.ResizeObserver) new ResizeObserver(go).observe(card); else window.addEventListener("resize", go);
  }
  function control(labelText, parent) {
    var wrap = H("label", { "class": "ctl" }, parent);
    H("span", {}, wrap, labelText);
    return wrap;
  }
  function select(labelText, options, value, onChange, parent) {
    var wrap = control(labelText, parent), sel = H("select", {}, wrap);
    options.forEach(function (o) { var op = H("option", { value: o[0] }, sel, o[1]); if (o[0] === value) op.selected = true; });
    sel.addEventListener("change", function () { onChange(sel.value); });
    return sel;
  }
  function segmented(labelText, options, value, onChange, parent, role) {
    var group = H("div", { "class": "seg", role: "group", "aria-label": labelText }, parent), btns = [];
    options.forEach(function (o) {
      var b = H("button", { type: "button", "aria-pressed": o[0] === value ? "true" : "false" }, group, o[1]);
      b.addEventListener("click", function () { btns.forEach(function (x, i) { x.setAttribute("aria-pressed", options[i][0] === o[0] ? "true" : "false"); }); onChange(o[0]); });
      btns.push(b);
    });
    return group;
  }
  function frame(width, height, label) {
    var svg = S("svg", { viewBox: "0 0 " + width + " " + height, width: width, height: height, role: "img", "aria-label": label, "class": "plot" });
    return svg;
  }

  /* ---------- 1. income and account ownership (project 1) ---------- */
  function scatter() {
    var pts = D.points, byCode = {};
    pts.forEach(function (p) { byCode[p.c] = p; });
    var regions = Array.from(new Set(pts.map(function (p) { return p.region; }))).sort();
    var names = pts.slice().sort(function (a, b) { return a.n < b.n ? -1 : 1; });
    var st = { sel: D.home, hl: "peers" };
    var bar = H("div", { "class": "controls" }, card);
    var selHl = select("Highlight", [["peers", "Pakistan and South Asia"], ["all", "All economies"]].concat(regions.map(function (r) { return ["r:" + r, r]; })), st.hl,
      function (v) { st.hl = v; draw(); }, bar);
    var selCountry = select("Country", names.map(function (p) { return [p.c, p.n]; }), st.sel, function (v) { st.sel = v; draw(); }, bar);
    var host = H("div", { "class": "plot-host" }, card);
    var readout = H("p", { "class": "readout", "aria-live": "polite" }, card);

    function draw() {
      host.textContent = "";
      var W = Math.max(290, host.clientWidth), Hh = Math.round(Math.max(310, Math.min(470, W * 0.64))), m = { l: 44, r: 12, t: 12, b: 44 };
      var svg = frame(W, Hh, "Scatter chart of account ownership against income per person for " + pts.length + " economies. Pakistan sits far below the line that income predicts.");
      host.appendChild(svg);
      var gmin = Math.min.apply(null, pts.map(function (p) { return p.gdp; })), gmax = Math.max.apply(null, pts.map(function (p) { return p.gdp; }));
      var xs = lin(Math.log(gmin * 0.85), Math.log(gmax * 1.15), m.l, W - m.r), ys = lin(0, 100, Hh - m.b, m.t);
      var clip = S("clipPath", { id: "plot-clip" }, S("defs", {}, svg));
      S("rect", { x: m.l, y: m.t, width: W - m.l - m.r, height: Hh - m.t - m.b }, clip);
      var g = S("g", { "class": "grid" }, svg);
      for (var v = 0; v <= 100; v += 20) { S("line", { x1: m.l, x2: W - m.r, y1: ys(v), y2: ys(v) }, g); T(svg, m.l - 6, ys(v) + 4, v + "%", "t", "end"); }
      [1000, 2000, 5000, 10000, 20000, 50000, 100000].forEach(function (v2) {
        if (v2 < gmin * 0.85 || v2 > gmax * 1.15) return;
        S("line", { x1: xs(Math.log(v2)), x2: xs(Math.log(v2)), y1: m.t, y2: Hh - m.b }, g);
        T(svg, xs(Math.log(v2)), Hh - m.b + 16, "$" + (v2 >= 1000 ? v2 / 1000 + "k" : v2), "t", "middle");
      });
      T(svg, (m.l + W - m.r) / 2, Hh - 6, "Income per person (PPP dollars, log scale)", "t axis", "middle");
      var yt = T(svg, 12, (m.t + Hh - m.b) / 2, "Adults with an account", "t axis", "middle");
      yt.setAttribute("transform", "rotate(-90 12 " + (m.t + Hh - m.b) / 2 + ")");
      var sorted = pts.slice().sort(function (a, b) { return a.gdp - b.gdp; });
      var plot = S("g", { "clip-path": "url(#plot-clip)" }, svg);
      var band = sorted.map(function (p, i) { return (i ? "L" : "M") + xs(Math.log(p.gdp)).toFixed(1) + "," + ys(p.hi).toFixed(1); }).join("") +
        sorted.slice().reverse().map(function (p) { return "L" + xs(Math.log(p.gdp)).toFixed(1) + "," + ys(p.lo).toFixed(1); }).join("") + "Z";
      S("path", { d: band, "class": "band" }, plot);
      S("polyline", { points: sorted.map(function (p) { return xs(Math.log(p.gdp)).toFixed(1) + "," + ys(p.exp).toFixed(1); }).join(" "), "class": "expect" }, plot);
      var peers = D.peers, hlRegion = st.hl.indexOf("r:") === 0 ? st.hl.slice(2) : null;
      function cls(p) {
        if (p.c === D.home) return "pt home";
        if (st.hl === "peers") return peers.indexOf(p.c) >= 0 ? "pt peer" : "pt";
        if (st.hl === "all") return "pt on";
        return p.region === hlRegion ? "pt on" : "pt";
      }
      var order = pts.slice().sort(function (a, b) { return (cls(a).length) - (cls(b).length); });
      order.forEach(function (p) { S("circle", { cx: xs(Math.log(p.gdp)), cy: ys(p.acc), r: p.c === D.home ? 6 : cls(p) === "pt" ? 3.2 : 4.4, "class": cls(p) }, plot); });
      var s = byCode[st.sel];
      S("circle", { cx: xs(Math.log(s.gdp)), cy: ys(s.acc), r: 9, "class": "ring" }, plot);
      var labelled = (st.hl === "peers" ? [D.home].concat(peers) : [D.home]).concat(st.sel === D.home ? [] : [st.sel]);
      labelled.forEach(function (c) {
        var p = byCode[c], x = xs(Math.log(p.gdp)), right = x < W - 110;
        T(plot, right ? x + 9 : x - 9, ys(p.acc) + 4, p.n, c === D.home ? "t lab home" : "t lab", right ? "start" : "end");
      });
      var hit = S("rect", { x: m.l, y: m.t, width: W - m.l - m.r, height: Hh - m.t - m.b, fill: "transparent", style: "cursor:crosshair" }, svg);
      function nearest(ev) {
        var r = svg.getBoundingClientRect(), px = (ev.clientX - r.left) * (W / r.width), py = (ev.clientY - r.top) * (Hh / r.height), best = null, bd = 1e9;
        pts.forEach(function (p) { var d = Math.hypot(xs(Math.log(p.gdp)) - px, ys(p.acc) - py); if (d < bd) { bd = d; best = p; } });
        return bd < 16 ? best : null;
      }
      hit.addEventListener("pointermove", function (ev) {
        var p = nearest(ev);
        if (!p) return hideTip();
        showTip("<b>" + esc(p.n) + "</b><br>" + fx(p.acc, 1) + "% have an account<br>income predicts " + fx(p.exp, 1) + "% (" + sg(p.acc - p.exp, 1) + " points)", ev);
      });
      hit.addEventListener("pointerleave", hideTip);
      hit.addEventListener("click", function (ev) { var p = nearest(ev); if (p) { st.sel = p.c; selCountry.value = p.c; draw(); } });
      var gap = s.acc - s.exp, rank = s.rk;
      readout.textContent = s.n + ": " + fx(s.acc, 1) + "% of adults have an account; its income would predict " + fx(s.exp, 1) + "%, a gap of " + sg(gap, 1) +
        " points. " + ordinal(rank) + " lowest of " + pts.length + " economies for account ownership.";
    }
    draw();
    onResize(draw);
    selHl.value = st.hl;
  }

  /* ---------- 2. remittance corridors (project 2) ---------- */
  function bars() {
    var rows = D.rows;
    var regions = ["Gulf (GCC)", "Europe", "North America", "Asia-Pacific", "Other"];
    var metrics = { share: { label: "Share of FY26 total", key: "share", fmt: function (v) { return fx(v, 1) + "%" }, axis: "Share of FY26 remittances (%)" },
                    growth: { label: "Growth on FY25", key: "growth", fmt: function (v) { return sg(v, 1) + "%" }, axis: "Growth on FY25 (%)" },
                    added: { label: "Dollars added in FY26", key: "added", fmt: function (v) { return sg(v, 0) }, axis: "Added in FY26 (US$ million)" } };
    var st = { m: "share", sel: null };
    var bar = H("div", { "class": "controls" }, card);
    segmented("Measure", [["share", "Share of FY26"], ["growth", "Growth on FY25"], ["added", "Dollars added"]], st.m, function (v) { st.m = v; draw(); }, bar);
    var legend = H("ul", { "class": "legend" }, card);
    regions.forEach(function (r, i) { var li = H("li", {}, legend); H("span", { "class": "sw c" + i }, li); li.appendChild(document.createTextNode(r)); });
    var host = H("div", { "class": "plot-host" }, card);
    var readout = H("p", { "class": "readout", "aria-live": "polite" }, card);

    function describe(r) {
      return r.n + " (" + r.region + "): US$" + commas(r.usd) + " million in FY26, " + fx(r.share, 1) + "% of the total, " + sg(r.growth, 1) + "% on FY25, " +
        (r.added >= 0 ? "adding US$" : "losing US$") + commas(Math.abs(r.added)) + " million.";
    }
    function draw() {
      host.textContent = "";
      var mt = metrics[st.m], list = rows.slice().sort(function (a, b) { return b[mt.key] - a[mt.key]; });
      var W = Math.max(290, host.clientWidth), rh = 22, m = { l: Math.min(118, W * 0.3), r: 56, t: 8, b: 40 }, Hh = m.t + m.b + rh * list.length;
      var svg = frame(W, Hh, "Bar chart of " + mt.axis + " for " + list.length + " remittance corridors, largest first.");
      host.appendChild(svg);
      var vals = list.map(function (r) { return r[mt.key]; }), lo = Math.min(0, Math.min.apply(null, vals) * 1.15), hi = Math.max.apply(null, vals) * 1.05;
      var xs = lin(lo, hi, m.l, W - m.r);
      var g = S("g", { "class": "grid" }, svg);
      ticks(lo, hi, 5).forEach(function (v) { S("line", { x1: xs(v), x2: xs(v), y1: m.t, y2: Hh - m.b }, g); T(svg, xs(v), Hh - m.b + 15, minus(v), "t", "middle"); });
      S("line", { x1: xs(0), x2: xs(0), y1: m.t, y2: Hh - m.b, "class": "zero" }, svg);
      T(svg, (m.l + W - m.r) / 2, Hh - 6, mt.axis, "t axis", "middle");
      list.forEach(function (r, i) {
        var y = m.t + i * rh, v = r[mt.key], x0 = xs(Math.min(0, v)), w = Math.abs(xs(v) - xs(0));
        var row = S("g", { "class": "row" + (st.sel === r.n ? " on" : "") }, svg);
        S("rect", { x: 0, y: y, width: W, height: rh, "class": "rowbg" }, row);
        T(row, m.l - 8, y + rh / 2 + 4, r.n, "t", "end");
        S("rect", { x: x0, y: y + 3, width: Math.max(1.5, w), height: rh - 6, rx: 3, "class": "bar c" + Math.max(0, regions.indexOf(r.region)) }, row);
        T(row, v >= 0 ? xs(v) + 5 : xs(v) - 5, y + rh / 2 + 4, mt.fmt(v), "t val", v >= 0 ? "start" : "end");
        row.addEventListener("pointermove", function (ev) { showTip("<b>" + esc(r.n) + "</b><br>" + esc(describe(r).slice(r.n.length + 2)), ev); });
        row.addEventListener("pointerleave", hideTip);
        row.addEventListener("click", function () { st.sel = r.n; draw(); });
      });
      var top4 = rows.slice().sort(function (a, b) { return b.share - a.share; }).slice(0, 4);
      readout.textContent = st.sel ? describe(list.filter(function (r) { return r.n === st.sel; })[0]) :
        "The four largest corridors (" + top4.map(function (r) { return r.n; }).join(", ") + ") carry " +
        fx(top4.reduce(function (s, r) { return s + r.share; }, 0), 0) + "% of FY26 remittances. Click a bar for its details.";
    }
    draw();
    onResize(draw);
  }

  /* ---------- 3. how sure is the sector ranking (project 3) ---------- */
  function sectors() {
    var rows = D.rows.slice().sort(function (a, b) { return b.sharpe - a.sharpe; });
    var st = { sel: rows[0].n };
    var bar = H("div", { "class": "controls" }, card);
    var sel = select("Sector", rows.map(function (r) { return [r.n, r.n]; }), st.sel, function (v) { st.sel = v; draw(); }, bar);
    var wrap = H("div", { "class": "two-plots" }, card);
    var left = H("div", { "class": "plot-host" }, wrap), right = H("div", { "class": "plot-host" }, wrap);
    var readout = H("p", { "class": "readout", "aria-live": "polite" }, card);

    function draw() {
      var cur = rows.filter(function (r) { return r.n === st.sel; })[0];
      left.textContent = "";
      var W = Math.max(290, left.clientWidth), rh = 21, m = { l: Math.min(176, W * 0.44), r: 14, t: 22, b: 36 }, Hh = m.t + m.b + rh * rows.length;
      var svg = frame(W, Hh, "Sharpe ratio with its 95% range for each of " + rows.length + " sectors, best first. The ranges overlap.");
      left.appendChild(svg);
      var lo = Math.min.apply(null, rows.map(function (r) { return r.lo; })) - 0.1, hi = Math.max.apply(null, rows.map(function (r) { return r.hi; })) + 0.1;
      var xs = lin(lo, hi, m.l, W - m.r), g = S("g", { "class": "grid" }, svg);
      ticks(lo, hi, 6).forEach(function (v) { S("line", { x1: xs(v), x2: xs(v), y1: m.t, y2: Hh - m.b }, g); T(svg, xs(v), Hh - m.b + 15, minus(v.toFixed(1)), "t", "middle"); });
      T(svg, (m.l + W - m.r) / 2, Hh - 5, W < 440 ? "Sharpe ratio" : "Sharpe ratio (return above cash per unit of risk)", "t axis", "middle");
      S("line", { x1: xs(D.market), x2: xs(D.market), y1: m.t - 4, y2: Hh - m.b, "class": "marketline" }, svg);
      T(svg, xs(D.market), m.t - 8, "whole market " + D.market.toFixed(2), "t lab", "middle");
      rows.forEach(function (r, i) {
        var y = m.t + i * rh + rh / 2, on = r.n === st.sel;
        var row = S("g", { "class": "row" + (on ? " on" : ""), tabindex: "-1" }, svg);
        S("rect", { x: 0, y: y - rh / 2, width: W, height: rh, "class": "rowbg" }, row);
        var label = r.n.length > 27 && W < 520 ? r.n.slice(0, 25) + "…" : r.n;
        T(row, m.l - 8, y + 4, label, on ? "t sel" : "t", "end");
        S("line", { x1: xs(r.lo), x2: xs(r.hi), y1: y, y2: y, "class": "ci" }, row);
        S("circle", { cx: xs(r.sharpe), cy: y, r: on ? 5.6 : 4.2, "class": on ? "pt home" : "pt on" }, row);
        row.addEventListener("pointermove", function (ev) { showTip("<b>" + esc(r.n) + "</b><br>Sharpe " + fx(r.sharpe, 2) + " (95% range " + fx(r.lo, 2) + " to " + fx(r.hi, 2) + ")", ev); });
        row.addEventListener("pointerleave", hideTip);
        row.addEventListener("click", function () { st.sel = r.n; sel.value = r.n; draw(); });
      });
      right.textContent = "";
      var W2 = Math.max(290, right.clientWidth), H2 = 260, m2 = { l: 40, r: 10, t: 24, b: 36 };
      var svg2 = frame(W2, H2, "How often resampling put " + cur.n + " in each rank from 1 to " + cur.ranks.length + ".");
      right.appendChild(svg2);
      var top = Math.max.apply(null, cur.ranks), ymax = Math.ceil(top * 10) / 10 + 0.02;
      var xs2 = lin(0, cur.ranks.length, m2.l, W2 - m2.r), ys2 = lin(0, ymax, H2 - m2.b, m2.t), g2 = S("g", { "class": "grid" }, svg2);
      ticks(0, ymax, 4).forEach(function (v) { S("line", { x1: m2.l, x2: W2 - m2.r, y1: ys2(v), y2: ys2(v) }, g2); T(svg2, m2.l - 6, ys2(v) + 4, Math.round(v * 100) + "%", "t", "end"); });
      T(svg2, (m2.l + W2 - m2.r) / 2, H2 - 5, "Rank (1 is best)", "t axis", "middle");
      T(svg2, m2.l, 14, "Chance of each rank: " + cur.n, "t lab", "start");
      cur.ranks.forEach(function (p, i) {
        var x = xs2(i), w = xs2(i + 1) - xs2(i) - 2;
        S("rect", { x: x + 1, y: ys2(p), width: Math.max(1, w), height: Math.max(0, H2 - m2.b - ys2(p)), "class": "bar c" + (i === 0 ? 2 : 0) }, svg2);
        if ([1, 5, 10, 15, 20, cur.ranks.length].indexOf(i + 1) >= 0) T(svg2, x + (w + 2) / 2, H2 - m2.b + 15, String(i + 1), "t", "middle");
      });
      var topThree = cur.ranks.slice(0, 3).reduce(function (a, b) { return a + b; }, 0);
      readout.textContent = cur.n + ": Sharpe ratio " + fx(cur.sharpe, 2) + " (95% range " + fx(cur.lo, 2) + " to " + fx(cur.hi, 2) + "), against " + D.market.toFixed(2) +
        " for the whole market. Resampling put it first " + fx(cur.ranks[0] * 100, 0) + "% of the time and in the top three " + fx(topThree * 100, 0) + "% of the time.";
    }
    draw();
    onResize(draw);
  }

  /* ---------- 4. where a lender draws the line (project 4) ---------- */
  function credit() {
    var st = { tab: "curve", scen: D.scenarios[D.scenarios.length - 1].date };
    var bar = H("div", { "class": "controls" }, card);
    segmented("View", [["curve", "Profit curve"], ["scen", "Policy-rate scenarios"]], st.tab, function (v) { st.tab = v; draw(); }, bar);
    var selWrap = H("span", { "class": "inline-ctl" }, bar);
    var sel = select("Date", D.scenarios.map(function (s) { return [s.date, ym(s.date) + " (policy rate " + fx(s.rate * 100, 2) + "%)"]; }), st.scen, function (v) { st.scen = v; draw(); }, selWrap);
    var host = H("div", { "class": "plot-host" }, card);
    var readout = H("p", { "class": "readout", "aria-live": "polite" }, card);

    function curve() {
      var W = Math.max(290, host.clientWidth), Hh = Math.round(Math.max(290, Math.min(420, W * 0.55))), m = { l: 52, r: 14, t: 14, b: 44 };
      var svg = frame(W, Hh, "Line chart of profit per account against the share of accounts approved, for the scorecard and gradient boosting.");
      host.appendChild(svg);
      var all = D.lines["Scorecard"].concat(D.lines["Gradient boosting"]), ymin = Math.floor(Math.min.apply(null, all.map(function (p) { return p[1]; })) / 100) * 100,
        ymax = Math.ceil(Math.max.apply(null, all.map(function (p) { return p[1]; })) / 50) * 50;
      var xs = lin(0, 1, m.l, W - m.r), ys = lin(ymin, ymax, Hh - m.b, m.t), g = S("g", { "class": "grid" }, svg);
      ticks(ymin, ymax, 6).forEach(function (v) { S("line", { x1: m.l, x2: W - m.r, y1: ys(v), y2: ys(v), "class": v === 0 ? "zero" : "" }, g); T(svg, m.l - 6, ys(v) + 4, minus(v), "t", "end"); });
      [0, 0.2, 0.4, 0.6, 0.8, 1].forEach(function (v) { T(svg, xs(v), Hh - m.b + 16, Math.round(v * 100) + "%", "t", "middle"); });
      T(svg, (m.l + W - m.r) / 2, Hh - 6, "Share of accounts approved (safest first)", "t axis", "middle");
      var yt = T(svg, 12, (m.t + Hh - m.b) / 2, "Profit per account a month (NT$)", "t axis", "middle");
      yt.setAttribute("transform", "rotate(-90 12 " + (m.t + Hh - m.b) / 2 + ")");
      var names = ["Scorecard", "Gradient boosting"];
      names.forEach(function (n, k) {
        S("polyline", { points: D.lines[n].map(function (p) { return xs(p[0]).toFixed(1) + "," + ys(p[1]).toFixed(1); }).join(" "), "class": "line c" + (k === 0 ? 0 : 2) }, svg);
        var mk = D.marks[n];
        S("circle", { cx: xs(mk.share), cy: ys(mk.profit), r: 5.5, "class": "mark c" + (k === 0 ? 0 : 2) }, svg);
      });
      names.forEach(function (n, k) { var li = k * 16; S("line", { x1: m.l + 10, x2: m.l + 30, y1: m.t + 12 + li, y2: m.t + 12 + li, "class": "line c" + (k === 0 ? 0 : 2) }, svg); T(svg, m.l + 36, m.t + 16 + li, n, "t lab", "start"); });
      var cross = S("line", { y1: m.t, y2: Hh - m.b, "class": "cross", visibility: "hidden" }, svg);
      var hit = S("rect", { x: m.l, y: m.t, width: W - m.l - m.r, height: Hh - m.t - m.b, fill: "transparent", style: "cursor:crosshair" }, svg);
      function near(arr, x) { var b = arr[0]; arr.forEach(function (p) { if (Math.abs(p[0] - x) < Math.abs(b[0] - x)) b = p; }); return b; }
      hit.addEventListener("pointermove", function (ev) {
        var r = svg.getBoundingClientRect(), x = xs.inv((ev.clientX - r.left) * (W / r.width));
        if (x < 0 || x > 1) return hideTip();
        var a = near(D.lines["Scorecard"], x), b = near(D.lines["Gradient boosting"], x);
        cross.setAttribute("x1", xs(x)); cross.setAttribute("x2", xs(x)); cross.setAttribute("visibility", "visible");
        showTip("<b>Approve " + fx(x * 100, 0) + "% of accounts</b><br>Scorecard: NT$" + fx(a[1], 0) + " per account, " + fx(a[2] * 100, 1) + "% of approved default<br>Gradient boosting: NT$" + fx(b[1], 0) + ", " + fx(b[2] * 100, 1) + "%", ev);
      });
      hit.addEventListener("pointerleave", function () { hideTip(); cross.setAttribute("visibility", "hidden"); });
      var a = D.marks["Scorecard"], b = D.marks["Gradient boosting"];
      readout.textContent = "The circles mark the break-even cut-off, where an account is worth approving only while its chance of default is under " + fx(a.cutoff * 100, 1) +
        "%. The scorecard then approves " + fx(a.share * 100, 0) + "% of accounts and earns NT$" + fx(a.profit, 0) + " per account a month; gradient boosting approves " + fx(b.share * 100, 0) +
        "% and earns NT$" + fx(b.profit, 0) + ". Beyond it, every extra account approved loses money.";
    }
    function scen() {
      var rows = D.scenarios, W = Math.max(290, host.clientWidth), Hh = Math.round(Math.max(290, Math.min(400, W * 0.55))), m = { l: 52, r: 14, t: 16, b: 58 };
      var svg = frame(W, Hh, "Grouped bars of profit per account on six policy-rate dates, with the cut-off reset and with the first cut-off kept.");
      host.appendChild(svg);
      var vals = rows.reduce(function (a, r) { return a.concat([r.profit, r.kept]); }, []), ymin = Math.min(0, Math.floor(Math.min.apply(null, vals) / 50) * 50), ymax = Math.ceil(Math.max.apply(null, vals) / 50) * 50;
      var ys = lin(ymin, ymax, Hh - m.b, m.t), gw = (W - m.l - m.r) / rows.length, g = S("g", { "class": "grid" }, svg);
      ticks(ymin, ymax, 6).forEach(function (v) { S("line", { x1: m.l, x2: W - m.r, y1: ys(v), y2: ys(v), "class": v === 0 ? "zero" : "" }, g); T(svg, m.l - 6, ys(v) + 4, minus(v), "t", "end"); });
      var yt = T(svg, 12, (m.t + Hh - m.b) / 2, "Profit per account a month (NT$)", "t axis", "middle");
      yt.setAttribute("transform", "rotate(-90 12 " + (m.t + Hh - m.b) / 2 + ")");
      rows.forEach(function (r, i) {
        var x = m.l + i * gw, on = r.date === st.scen, bw = Math.min(26, gw / 3);
        var grp = S("g", { "class": "row" + (on ? " on" : "") }, svg);
        S("rect", { x: x + 2, y: m.t, width: gw - 4, height: Hh - m.t - m.b, "class": "rowbg" }, grp);
        [[r.profit, "c0"], [r.kept, "c1"]].forEach(function (b, k) {
          var bx = x + gw / 2 + (k ? 2 : -bw - 2), y0 = ys(0), y1 = ys(b[0]);
          S("rect", { x: bx, y: Math.min(y0, y1), width: bw, height: Math.max(1, Math.abs(y1 - y0)), rx: 2, "class": "bar " + b[1] }, grp);
          T(grp, bx + bw / 2, b[0] >= 0 ? y1 - 4 : y1 + 12, fx(b[0], 0), "t val", "middle");
        });
        T(grp, x + gw / 2, Hh - m.b + 16, fx(r.rate * 100, 2) + "%", "t", "middle");
        T(grp, x + gw / 2, Hh - m.b + 30, ym(r.date), "t sub", "middle");
        grp.addEventListener("click", function () { st.scen = r.date; sel.value = r.date; draw(); });
        grp.addEventListener("pointermove", function (ev) { showTip("<b>" + r.date + ", policy rate " + fx(r.rate * 100, 2) + "%</b><br>Cut-off reset: NT$" + fx(r.profit, 0) + "<br>First cut-off kept: NT$" + fx(r.kept, 0), ev); });
        grp.addEventListener("pointerleave", hideTip);
      });
      T(svg, (m.l + W - m.r) / 2, Hh - 4, "Policy rate and date", "t axis", "middle");
      [["Cut-off reset for each date", "c0"], ["First cut-off (" + ym(rows[0].date) + ") kept", "c1"]].forEach(function (l, k) {
        S("rect", { x: m.l + 8 + k * 200, y: 2, width: 12, height: 12, rx: 2, "class": "bar " + l[1] }, svg); T(svg, m.l + 26 + k * 200, 12, l[0], "t lab", "start");
      });
      var c = rows.filter(function (r) { return r.date === st.scen; })[0];
      readout.textContent = ym(c.date) + ", policy rate " + fx(c.rate * 100, 2) + "%: an account is worth approving only while its chance of default is under " + fx(c.pd * 100, 1) + "%, which approves " +
        fx(c.share * 100, 0) + "% of accounts and earns NT$" + fx(c.profit, 0) + " per account a month. Keeping the " + ym(rows[0].date) + " cut-off instead would earn NT$" + fx(c.kept, 0) + ".";
    }
    function draw() { host.textContent = ""; selWrap.hidden = st.tab !== "scen"; (st.tab === "curve" ? curve : scen)(); }
    draw();
    onResize(draw);
  }

  /* ---------- 5. the wallet funnel and the first experiment (project 5) ---------- */
  function funnel() {
    var st = { tab: "funnel", who: "gap" };
    var bar = H("div", { "class": "controls" }, card);
    segmented("View", [["funnel", "Funnel"], ["exp", "Experiment 1"]], st.tab, function (v) { st.tab = v; draw(); }, bar);
    var whoWrap = H("span", { "class": "inline-ctl" }, bar);
    segmented("Who", [["gap", "Women and men"], ["all", "Everyone"]], st.who, function (v) { st.who = v; draw(); }, whoWrap);
    var host = H("div", { "class": "plot-host" }, card);
    var readout = H("p", { "class": "readout", "aria-live": "polite" }, card);

    function fun() {
      var steps = D.steps, W = Math.max(290, host.clientWidth), rh = st.who === "gap" ? 46 : 38, m = { l: Math.min(118, W * 0.3), r: 56, t: 22, b: 36 }, Hh = m.t + m.b + rh * steps.length;
      var svg = frame(W, Hh, "Bars of the share of installs reaching each step of the sign-up funnel within 30 days.");
      host.appendChild(svg);
      var xs = lin(0, 1, m.l, W - m.r), g = S("g", { "class": "grid" }, svg);
      [0, 0.25, 0.5, 0.75, 1].forEach(function (v) { S("line", { x1: xs(v), x2: xs(v), y1: m.t, y2: Hh - m.b }, g); T(svg, xs(v), Hh - m.b + 15, Math.round(v * 100) + "%", "t", "middle"); });
      T(svg, (m.l + W - m.r) / 2, Hh - 5, "Share of installs reaching the step within 30 days", "t axis", "middle");
      steps.forEach(function (s, i) {
        var y = m.t + i * rh;
        T(svg, m.l - 8, y + rh / 2 + 4, s.n, "t", "end");
        var series = st.who === "gap" ? [["Women", D.women[i], "c1"], ["Men", D.men[i], "c0"]] : [["Everyone", s.share, "c0"]];
        series.forEach(function (b, k) {
          var bh = st.who === "gap" ? 16 : 22, by = y + (rh - bh * series.length - (series.length - 1) * 3) / 2 + k * (bh + 3);
          var grp = S("g", { "class": "row" }, svg);
          S("rect", { x: m.l, y: by, width: Math.max(1.5, xs(b[1]) - m.l), height: bh, rx: 3, "class": "bar " + b[2] }, grp);
          T(grp, xs(b[1]) + 5, by + bh / 2 + 4, fx(b[1] * 100, 1) + "%", "t val", "start");
          if (st.who === "all") { S("line", { x1: xs(s.lo), x2: xs(s.hi), y1: by + bh / 2, y2: by + bh / 2, "class": "ci inv" }, grp); }
          grp.addEventListener("pointermove", function (ev) { showTip("<b>" + esc(s.n) + "</b><br>" + b[0] + ": " + fx(b[1] * 100, 1) + "% of installs" + (st.who === "all" ? " (" + commas(s.users) + " people, 95% range " + fx(s.lo * 100, 1) + " to " + fx(s.hi * 100, 1) + "%)" : ""), ev); });
          grp.addEventListener("pointerleave", hideTip);
        });
      });
      if (st.who === "gap") {
        [["Women", "c1"], ["Men", "c0"]].forEach(function (l, k) { S("rect", { x: m.l + k * 90, y: 2, width: 12, height: 12, rx: 2, "class": "bar " + l[1] }, svg); T(svg, m.l + 18 + k * 90, 12, l[0], "t lab", "start"); });
      }
      var last = steps.length - 1;
      readout.textContent = "Of " + commas(steps[0].users) + " installs with their full 30 days, " + fx(steps[last].share * 100, 1) + "% make a first transaction. The biggest single loss is at " +
        steps.slice(1).reduce(function (a, s, i) { var l = steps[i].share - s.share; return l > a[1] ? [s.n, l] : a; }, ["", 0])[0] + ". Women make a first transaction " + fx(D.women[last] * 100, 1) +
        "% of the time against " + fx(D.men[last] * 100, 1) + "% for men, " + fx(D.women[last] / D.men[last], 2) + " times as often.";
    }
    function exp() {
      var rows = D.exp, W = Math.max(290, host.clientWidth), rh = 34, m = { l: Math.min(170, W * 0.38), r: 16, t: 14, b: 40 }, Hh = m.t + m.b + rh * rows.length;
      var svg = frame(W, Hh, "Forest plot of the effect of a simpler CNIC check on each funnel step and on the fraud guardrail, with 95% ranges.");
      host.appendChild(svg);
      var lo = Math.min(-1, Math.min.apply(null, rows.map(function (r) { return r.lo; })) - 0.5), hi = Math.max.apply(null, rows.map(function (r) { return r.hi; })) + 0.5;
      var xs = lin(lo, hi, m.l, W - m.r), g = S("g", { "class": "grid" }, svg);
      ticks(lo, hi, 6).forEach(function (v) { S("line", { x1: xs(v), x2: xs(v), y1: m.t, y2: Hh - m.b, "class": v === 0 ? "zero" : "" }, g); T(svg, xs(v), Hh - m.b + 15, (v > 0 ? "+" : "") + minus(v), "t", "middle"); });
      T(svg, (m.l + W - m.r) / 2, Hh - 5, "Treatment minus control (percentage points)", "t axis", "middle");
      rows.forEach(function (r, i) {
        var y = m.t + i * rh + rh / 2, guard = r.role === "guardrail", grp = S("g", { "class": "row" }, svg);
        var label = r.n.replace(" within 30 days", "").replace(" (of verified accounts)", "");
        T(grp, m.l - 8, y + 4, label, "t", "end");
        S("line", { x1: xs(r.lo), x2: xs(r.hi), y1: y, y2: y, "class": "ci" }, grp);
        S("circle", { cx: xs(r.diff), cy: y, r: 5.5, "class": "pt " + (guard ? "home" : "on") }, grp);
        grp.addEventListener("pointermove", function (ev) { showTip("<b>" + esc(label) + "</b><br>" + fx(r.p0 * 100, 2) + "% to " + fx(r.p1 * 100, 2) + "%: " + sg(r.diff, 2) + " points<br>95% range " + sg(r.lo, 2) + " to " + sg(r.hi, 2), ev); });
        grp.addEventListener("pointerleave", hideTip);
      });
      var main = rows.filter(function (r) { return r.role === "primary"; })[0], fraud = rows.filter(function (r) { return r.role === "guardrail"; })[0];
      readout.textContent = "The main measure, a first transaction within 30 days, rose " + sg(main.diff, 1) + " points (95% range " + sg(main.lo, 1) + " to " + sg(main.hi, 1) +
        "). The fraud guardrail (orange) moved " + sg(fraud.diff, 2) + " points, with a range from " + sg(fraud.lo, 2) + " to " + sg(fraud.hi, 2) + ": the data cannot rule out a larger rise.";
    }
    function draw() { host.textContent = ""; whoWrap.hidden = st.tab !== "funnel"; (st.tab === "funnel" ? fun : exp)(); }
    draw();
    onResize(draw);
  }

  var kinds = { scatter: scatter, bars: bars, sectors: sectors, credit: credit, funnel: funnel };
  if (kinds[D.kind]) kinds[D.kind]();
})();
