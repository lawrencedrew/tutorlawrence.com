// Tutor Lawrence — small behaviours only. The site works without this file.
(function () {
  document.documentElement.classList.add("js");

  // Mobile menu
  var button = document.querySelector(".menu-button");
  var nav = document.getElementById("site-nav");
  if (button && nav) {
    button.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      button.setAttribute("aria-expanded", open ? "true" : "false");
      button.textContent = open ? "Close" : "Menu";
    });
    document.addEventListener("keydown", function (e) {
      if (e.key !== "Escape" || !nav.classList.contains("open")) return;
      button.click();
      button.focus();
    });
  }

  // Marked page: tabs switch the example; corrections are written in once.
  document.querySelectorAll("[data-marked]").forEach(function (block) {
    var tabs = block.querySelectorAll('[role="tab"]');
    var panels = block.querySelectorAll('[role="tabpanel"]');
    function show(tab) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute("aria-selected", on ? "true" : "false");
        t.tabIndex = on ? 0 : -1;
      });
      panels.forEach(function (p) {
        var on = p.id === tab.getAttribute("aria-controls");
        p.hidden = !on;
        p.classList.remove("play");
        if (on) { void p.offsetWidth; p.classList.add("play"); }
      });
    }
    tabs.forEach(function (tab, i) {
      tab.addEventListener("click", function () { show(tab); });
      tab.addEventListener("keydown", function (e) {
        if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
        var next = tabs[(i + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length];
        next.focus();
        show(next);
      });
    });
    var first = block.querySelector('[role="tabpanel"]:not([hidden])');
    if (first) first.classList.add("play");
  });

  // Guides: the contents list is open beside the text on wide screens.
  var toc = document.querySelector("details.toc");
  if (toc && window.matchMedia("(min-width: 64rem)").matches) toc.open = true;

  // Tables wider than the screen: let keyboard users scroll them.
  var wraps = document.querySelectorAll(".table-wrap");
  function markTables() {
    wraps.forEach(function (w) {
      if (w.scrollWidth > w.clientWidth + 1) {
        var heads = Array.prototype.map.call(w.querySelectorAll("thead th"), function (h) { return h.textContent.trim(); });
        w.tabIndex = 0;
        w.setAttribute("role", "group");
        w.setAttribute("aria-label", "Table, scrolls sideways" + (heads.length ? ": " + heads.filter(Boolean).join(", ") : ""));
      } else {
        ["tabindex", "role", "aria-label"].forEach(function (a) { w.removeAttribute(a); });
      }
    });
  }
  if (wraps.length) {
    markTables();
    window.addEventListener("resize", markTables);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(markTables);
  }

  // Guides index: filter the list as you type.
  var search = document.querySelector(".guide-search");
  if (search) {
    var q = search.querySelector("input");
    var count = search.querySelector(".guide-search-count");
    var groups = document.querySelectorAll(".guide-group");
    search.hidden = false;
    q.addEventListener("input", function () {
      var words = q.value.toLowerCase().split(/\s+/).filter(Boolean);
      var total = 0;
      groups.forEach(function (g) {
        var topic = g.querySelector("h2").textContent.toLowerCase();
        var shown = 0;
        g.querySelectorAll(".guide-item").forEach(function (item) {
          var text = topic + " " + item.textContent.toLowerCase();
          var ok = words.every(function (w) { return text.indexOf(w) !== -1; });
          item.hidden = !ok;
          if (ok) shown++;
        });
        g.hidden = shown === 0;
        total += shown;
      });
      count.textContent = !words.length ? "" : total === 0
        ? "No guide matches that yet. Try a shorter word."
        : total + (total === 1 ? " guide" : " guides");
    });
  }
})();
