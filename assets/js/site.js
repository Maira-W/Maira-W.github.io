/* Small enhancements. Every page still works without JavaScript: the three sections of the home page are then shown one under the other,
   the pictures open as plain image files and the share and copy buttons are not shown. What this file adds: the dark / light switch, the
   tabs of the profile page, the share and copy buttons, the reading-progress line and section marker of the project pages, the skills
   filter and the picture viewer. */
(function () {
  "use strict";
  var root = document.documentElement;
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* dark / light: dark is the default, as on the profile this page follows */
  var themeButton = document.querySelector(".theme");
  var themeMeta = document.querySelector('meta[name="theme-color"]');
  function theme() { return root.dataset.theme === "light" ? "light" : "dark"; }
  function paintTheme() {
    var t = theme();
    if (themeButton) themeButton.setAttribute("aria-label", t === "dark" ? "Switch to light colours" : "Switch to dark colours");
    if (themeMeta) themeMeta.setAttribute("content", t === "dark" ? "#252525" : "#ffffff");
  }
  if (themeButton) {
    themeButton.addEventListener("click", function () {
      var next = theme() === "dark" ? "light" : "dark";
      root.dataset.theme = next;
      try { localStorage.setItem("theme", next); } catch (e) { /* storage can be blocked: the choice then lasts for this visit only */ }
      paintTheme();
    });
  }
  paintTheme();

  /* the tabs of the profile page: Projects, Skills, Info */
  var tabs = [].slice.call(document.querySelectorAll('.tabs [role="tab"]'));
  function panelOf(tab) { return document.getElementById(tab.getAttribute("aria-controls")); }
  function select(tab, focus) {
    tabs.forEach(function (t) {
      var on = t === tab, p = panelOf(t);
      t.setAttribute("aria-selected", on ? "true" : "false");
      if (on) t.removeAttribute("tabindex"); else t.setAttribute("tabindex", "-1");
      if (p) p.classList.toggle("is-on", on);
    });
    if (focus) tab.focus();
  }
  function remember(tab) {
    try { history.replaceState(null, "", "#" + panelOf(tab).id); } catch (e) { /* not possible on some local files: the tab still changes */ }
  }
  function route() {
    if (!tabs.length) return;
    var id = "";
    try { id = decodeURIComponent(location.hash.slice(1)); } catch (e) { return; }
    var el = id ? document.getElementById(id) : null;
    var panel = el ? el.closest(".tabpanel") : null;
    var tab = panel ? document.getElementById("tab-" + panel.id) : null;
    if (!tab) return;
    select(tab);
    var target = el === panel ? document.querySelector(".tabs") : el;
    if (target) target.scrollIntoView({ behavior: "auto", block: "start" });
  }
  if (tabs.length) {
    tabs.forEach(function (t) {
      t.addEventListener("click", function () { select(t); remember(t); });
    });
    document.querySelector('.tabs[role="tablist"]').addEventListener("keydown", function (e) {
      var i = tabs.indexOf(document.activeElement), j = -1;
      if (i < 0) return;
      if (e.key === "ArrowRight") j = (i + 1) % tabs.length;
      else if (e.key === "ArrowLeft") j = (i - 1 + tabs.length) % tabs.length;
      else if (e.key === "Home") j = 0;
      else if (e.key === "End") j = tabs.length - 1;
      if (j < 0) return;
      e.preventDefault();
      select(tabs[j], true);
      remember(tabs[j]);
    });
    window.addEventListener("hashchange", route);
    route();
  }

  /* share buttons: copy the address of the page */
  function legacyCopy(text) {                                  /* for browsers and embedded views that refuse the clipboard API */
    var box = document.createElement("textarea"), ok = false, before = document.activeElement;
    box.value = text;
    box.setAttribute("readonly", "");
    box.style.cssText = "position:fixed;left:-9999px;top:0;opacity:0";
    document.body.appendChild(box);
    box.select();
    try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
    document.body.removeChild(box);
    if (before && before.focus) before.focus();
    return ok;
  }
  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text).catch(function (err) { if (!legacyCopy(text)) throw err; });
    }
    return new Promise(function (resolve, reject) { if (legacyCopy(text)) resolve(); else reject(new Error("copy not allowed")); });
  }
  [].forEach.call(document.querySelectorAll("[data-share]"), function (btn) {
    var label = btn.querySelector(".share-label");
    var note = btn.parentNode.querySelector("[data-share-status]");
    var original = label ? label.textContent : "";
    var timer = 0;
    function say(short, long) {
      if (label) label.textContent = short;
      if (note) note.textContent = long;
      clearTimeout(timer);
      timer = setTimeout(function () {
        if (label) label.textContent = original;
        if (note) note.textContent = "";
      }, 2400);
    }
    btn.addEventListener("click", function () {
      var url = btn.getAttribute("data-share");
      copyText(url).then(function () { say("Copied", "Link copied to the clipboard."); },
                         function () { say("Copy failed", "Could not copy the link. The address is " + url); });
    });
  });

  /* the profile card stays in view while the projects are read, but only when all of it fits in the window (a taller card would hide its links) */
  var card = document.querySelector(".p-card");
  if (card) {
    var wide = window.matchMedia("(min-width: 861px)");
    var fit = function () { card.classList.toggle("stick", wide.matches && card.offsetHeight + 100 <= window.innerHeight); };
    var aboutBox = card.querySelector("details");
    window.addEventListener("resize", fit);
    if (aboutBox) aboutBox.addEventListener("toggle", fit);
    fit();
  }

  /* copy buttons: copy the email address */
  [].forEach.call(document.querySelectorAll("[data-copy]"), function (btn) {
    var note = btn.parentNode.querySelector("[data-copy-status]");
    var plain = btn.querySelector(".copy-ico"), done = btn.querySelector(".copy-ok");
    var timer = 0;
    function flash(ok, message) {
      if (plain) plain.hidden = ok;
      if (done) done.hidden = !ok;
      if (note) note.textContent = message;
      clearTimeout(timer);
      if (message) timer = setTimeout(function () { flash(false, ""); }, 2400);
    }
    btn.addEventListener("click", function () {
      var text = btn.getAttribute("data-copy");
      copyText(text).then(function () { flash(true, "Email address copied to the clipboard."); },
                          function () { flash(false, "Could not copy. The address is " + text); });
    });
  });

  /* project pages: a reading-progress line under the top bar, and the bar of sections marks the section being read */
  var secbar = document.querySelector(".secbar");
  var line = document.querySelector(".progress span");
  if (secbar || line) {
    var secLinks = secbar ? [].slice.call(secbar.querySelectorAll('a[href^="#"]')) : [];
    var secTargets = secLinks.map(function (a) { return document.getElementById(a.getAttribute("href").slice(1)); });
    var queued = false, shown = -1;
    var paint = function () {
      queued = false;
      var doc = document.documentElement;
      if (line) {
        var room = doc.scrollHeight - window.innerHeight;
        line.style.transform = "scaleX(" + (room > 0 ? Math.min(1, Math.max(0, window.scrollY / room)) : 0) + ")";
      }
      if (!secLinks.length) return;
      var edge = secbar.getBoundingClientRect().bottom + 24, now = -1;
      secTargets.forEach(function (t, i) { if (t && t.getBoundingClientRect().top <= edge) now = i; });
      if (window.innerHeight + window.scrollY >= doc.scrollHeight - 4) now = secLinks.length - 1;       /* at the very end the last section is the one being read */
      if (now === shown) return;
      shown = now;
      secLinks.forEach(function (a, i) { if (i === now) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); });
      var a = secLinks[now], list = a ? a.closest("ul") : null;
      if (a && list) list.scrollTo({ left: a.offsetLeft - (list.clientWidth - a.offsetWidth) / 2, behavior: reduceMotion ? "auto" : "smooth" });
    };
    var queue = function () { if (!queued) { queued = true; window.requestAnimationFrame(paint); } };
    window.addEventListener("scroll", queue, { passive: true });
    window.addEventListener("resize", queue);
    paint();
  }

  /* skills filter: choose a skill to see only the projects that show it */
  var buttons = [].slice.call(document.querySelectorAll(".skill-filter"));
  var status = document.getElementById("filter-status");
  var cards = [].slice.call(document.querySelectorAll(".pcard"));
  if (buttons.length && status && cards.length) {
    var active = null;
    buttons.forEach(function (b) { b.hidden = false; b.setAttribute("aria-pressed", "false"); });
    var apply = function (rowId, skill) {
      active = rowId;
      cards.forEach(function (c) { c.hidden = rowId ? (c.getAttribute("data-rows") || "").split(" ").indexOf(rowId) < 0 : false; });
      buttons.forEach(function (b) {
        var on = b.getAttribute("data-row") === rowId;
        b.setAttribute("aria-pressed", on ? "true" : "false");
        b.textContent = on ? "Show all projects" : "Show projects";
      });
      [].forEach.call(document.querySelectorAll(".matrix tr[data-row]"), function (tr) {
        tr.classList.toggle("on", tr.getAttribute("data-row") === rowId);
      });
      status.textContent = "";
      if (rowId) {
        var shown = cards.filter(function (c) { return !c.hidden; }).length;
        status.appendChild(document.createTextNode("Showing " + shown + " of " + cards.length + " projects that show: " + skill + "."));
        var clear = document.createElement("button");
        clear.type = "button";
        clear.textContent = "Show all projects";
        clear.addEventListener("click", function () { apply(null, ""); });
        status.appendChild(clear);
        status.hidden = false;
      } else {
        status.hidden = true;
      }
    };
    buttons.forEach(function (b) {
      b.addEventListener("click", function () {
        var id = b.getAttribute("data-row") === active ? null : b.getAttribute("data-row");
        apply(id, b.closest("tr").querySelector(".skill-name").textContent);
        if (id) {
          var projectsTab = document.getElementById("tab-projects");
          if (projectsTab) { select(projectsTab); remember(projectsTab); }
          status.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "start" });
        }
      });
    });
  }

  /* picture viewer: the figures and report pages open large, and the arrow keys move between them */
  var shotLinks = [].slice.call(document.querySelectorAll("a[data-lightbox]"));
  if (shotLinks.length && typeof HTMLDialogElement === "function") {
    var dlg = null, big = null, cap = null, group = [], at = 0;
    var svg = function (d) {
      return '<svg class="ico" width="22" height="22" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="' + d +
             '" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
    };
    var show = function (n) {
      at = (n + group.length) % group.length;
      var a = group[at], im = a.querySelector("img"), fig = a.closest("figure"), fc = fig ? fig.querySelector("figcaption") : null;
      big.src = a.getAttribute("href");
      big.alt = im ? im.alt : "";
      cap.textContent = (at + 1) + " of " + group.length + (fc ? ": " + fc.textContent : "");
    };
    var build = function () {
      dlg = document.createElement("dialog");
      dlg.className = "lightbox";
      dlg.setAttribute("aria-label", "Image viewer");
      dlg.innerHTML =
        '<button class="lb-btn lb-close" type="button" aria-label="Close the image">' + svg("M6 6l12 12M18 6 6 18") + '</button>' +
        '<div class="lb"><div class="lb-img"><img alt=""></div><div class="lb-bar">' +
        '<button class="lb-btn lb-prev" type="button" aria-label="Previous image">' + svg("m14.5 6-6 6 6 6") + '</button>' +
        '<p class="lb-cap" aria-live="polite"></p>' +
        '<button class="lb-btn lb-next" type="button" aria-label="Next image">' + svg("m9.5 6 6 6-6 6") + '</button></div></div>';
      document.body.appendChild(dlg);
      big = dlg.querySelector("img");
      cap = dlg.querySelector(".lb-cap");
      dlg.querySelector(".lb-close").addEventListener("click", function () { dlg.close(); });
      dlg.querySelector(".lb-prev").addEventListener("click", function () { show(at - 1); });
      dlg.querySelector(".lb-next").addEventListener("click", function () { show(at + 1); });
      dlg.addEventListener("click", function (e) {
        var c = e.target.classList;
        if (e.target === dlg || c.contains("lb") || c.contains("lb-img")) dlg.close();
      });
      dlg.addEventListener("keydown", function (e) {
        if (e.key === "ArrowLeft") { e.preventDefault(); show(at - 1); }
        else if (e.key === "ArrowRight") { e.preventDefault(); show(at + 1); }
      });
      dlg.addEventListener("close", function () { root.style.overflow = ""; });
    };
    shotLinks.forEach(function (a) {
      a.addEventListener("click", function (e) {
        if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;       /* "open in a new tab" keeps working */
        e.preventDefault();
        if (!dlg) build();
        group = [].slice.call((a.closest("ul") || document).querySelectorAll("a[data-lightbox]"));
        dlg.querySelector(".lb-prev").hidden = group.length < 2;
        dlg.querySelector(".lb-next").hidden = group.length < 2;
        show(group.indexOf(a));
        root.style.overflow = "hidden";
        dlg.showModal();
      });
    });
  }
})();
