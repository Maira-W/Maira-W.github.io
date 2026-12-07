/* The only script on the page: the light/dark switch. Everything else works without JavaScript. */
(function () {
  var button = document.querySelector(".theme");
  if (!button) return;
  var root = document.documentElement;
  function current() {
    return root.dataset.theme || (window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
  }
  button.addEventListener("click", function () {
    var next = current() === "dark" ? "light" : "dark";
    root.dataset.theme = next;
    try { localStorage.setItem("theme", next); } catch (e) { /* storage can be blocked: the choice then lasts for this visit only */ }
  });
})();
