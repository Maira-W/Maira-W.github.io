/* Small enhancements; every page still works without JavaScript: the light/dark switch, the phone menu, the current-section link
   and the skills filter on the home page. */
(function () {
  "use strict";
  var root = document.documentElement;

  /* light / dark */
  var themeButton = document.querySelector(".theme");
  function current() {
    return root.dataset.theme || (window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  }
  if (themeButton) {
    themeButton.addEventListener("click", function () {
      var next = current() === "dark" ? "light" : "dark";
      root.dataset.theme = next;
      try { localStorage.setItem("theme", next); } catch (e) { /* storage can be blocked: the choice then lasts for this visit only */ }
    });
  }

  /* phone menu */
  var menu = document.querySelector(".menu"), nav = document.getElementById("site-nav");
  if (menu && nav) {
    var setOpen = function (open) {
      menu.setAttribute("aria-expanded", open ? "true" : "false");
      nav.classList.toggle("open", open);
    };
    menu.addEventListener("click", function () { setOpen(menu.getAttribute("aria-expanded") !== "true"); });
    nav.addEventListener("click", function (e) { if (e.target.closest("a")) setOpen(false); });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && menu.getAttribute("aria-expanded") === "true") { setOpen(false); menu.focus(); }
    });
  }

  /* the link of the section being read */
  var links = Array.prototype.slice.call(document.querySelectorAll("#site-nav a[data-section]"));
  if (links.length && "IntersectionObserver" in window) {
    var byId = {};
    links.forEach(function (l) { byId[l.getAttribute("data-section")] = l; });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        links.forEach(function (l) { l.removeAttribute("aria-current"); });
        var l = byId[en.target.id];
        if (l) l.setAttribute("aria-current", "true");
      });
    }, { rootMargin: "-35% 0px -55% 0px" });
    Object.keys(byId).forEach(function (id) { var s = document.getElementById(id); if (s) io.observe(s); });
  }

  /* skills filter: choose a skill to see only the projects that show it */
  var buttons = Array.prototype.slice.call(document.querySelectorAll(".skill-filter"));
  var status = document.getElementById("filter-status");
  var cards = Array.prototype.slice.call(document.querySelectorAll(".project"));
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
      Array.prototype.forEach.call(document.querySelectorAll(".matrix tr[data-row]"), function (tr) {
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
          var target = document.getElementById("projects");
          if (target) target.scrollIntoView({ behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
        }
      });
    });
  }
})();
