// aarifnepz.github.io: 404 language, theme toggle, menus, header state, back-to-top
(function () {
  "use strict";
  var root = document.documentElement;

  function store(key, value) {
    try { localStorage.setItem(key, value); } catch (e) { /* private mode or blocked storage */ }
  }

  var themeBtn = document.querySelector(".theme-btn");

  /* ---------- 404: one page for every language, chosen by the URL prefix ---------- */
  var nfData = document.getElementById("nf-i18n");
  if (nfData) {
    try {
      var all = JSON.parse(nfData.textContent);
      var seg = location.pathname.split("/")[1];
      var t = Object.prototype.hasOwnProperty.call(all, seg) ? all[seg] : null;
      if (t) {
        root.lang = seg;
        document.title = t.title;
        Array.prototype.forEach.call(document.querySelectorAll("[data-nf]"), function (el) {
          var v = t[el.getAttribute("data-nf")];
          if (typeof v === "string") el.textContent = v;
        });
        Array.prototype.forEach.call(document.querySelectorAll("[data-nf-href]"), function (el) {
          var v = t[el.getAttribute("data-nf-href")];
          if (typeof v === "string") el.setAttribute("href", v);
        });
        if (themeBtn) {
          themeBtn.setAttribute("data-dark", t.theme_dark);
          themeBtn.setAttribute("data-light", t.theme_light);
          themeBtn.setAttribute("data-system", t.theme_system);
          themeBtn.setAttribute("data-aria", t.theme_aria);
        }
      }
    } catch (e) { /* keep the English page */ }
  }

  /* ---------- theme: dark -> light -> system ---------- */
  var ORDER = ["dark", "light", "system"];
  var metaTheme = document.querySelector('meta[name="theme-color"]');

  function effective(theme) {
    if (theme !== "system") return theme;
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark";
  }
  function paintTheme(theme) {
    root.dataset.theme = theme;
    if (metaTheme) metaTheme.setAttribute("content", effective(theme) === "light" ? "#ffffff" : "#0c0c0c");
    if (themeBtn) {
      var next = ORDER[(ORDER.indexOf(theme) + 1) % ORDER.length];
      // labels come from the page's language (data-dark, data-light, data-system, data-aria)
      var label = function (name) { return themeBtn.getAttribute("data-" + name) || name; };
      var aria = themeBtn.getAttribute("data-aria") || "Color theme: {cur}. Switch to {next}.";
      themeBtn.querySelector(".theme-label").textContent = label(theme);
      themeBtn.setAttribute("aria-label", aria.replace("{cur}", label(theme)).replace("{next}", label(next)));
    }
  }
  var current = ORDER.indexOf(root.dataset.theme) >= 0 ? root.dataset.theme : "dark";
  paintTheme(current);
  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      current = ORDER[(ORDER.indexOf(current) + 1) % ORDER.length];
      paintTheme(current);
      store("theme", current);
    });
  }
  if (window.matchMedia) {
    var mq = window.matchMedia("(prefers-color-scheme: light)");
    var onScheme = function () { if (current === "system") paintTheme("system"); };
    if (mq.addEventListener) mq.addEventListener("change", onScheme);
  }

  /* ---------- language switcher (<details>) ---------- */
  var langBox = document.querySelector("details.lang");
  if (langBox) {
    langBox.addEventListener("toggle", function () {
      if (langBox.open && nav && nav.classList.contains("open")) setMenu(false, false);
    });
    document.addEventListener("click", function (e) {
      if (langBox.open && !langBox.contains(e.target)) langBox.open = false;
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && langBox.open) {
        langBox.open = false;
        langBox.querySelector("summary").focus();
      }
    });
  }

  /* ---------- mobile menu ---------- */
  var nav = document.querySelector(".nav");
  var menuBtn = nav && nav.querySelector(".menu-btn");
  var list = nav && nav.querySelector("ul");
  var mobile = window.matchMedia("(max-width: 1040px)");

  function setMenu(open, returnFocus) {
    if (!nav) return;
    nav.classList.toggle("open", open);
    menuBtn.setAttribute("aria-expanded", String(open));
    root.classList.toggle("menu-open", open);
    if (open) {
      if (langBox) langBox.open = false;
      var first = list.querySelector("a");
      if (first) first.focus();
    } else if (returnFocus) {
      menuBtn.focus();
    }
  }
  if (menuBtn) {
    menuBtn.addEventListener("click", function () {
      setMenu(!nav.classList.contains("open"), true);
    });
    list.addEventListener("click", function (e) {
      if (e.target.closest("a")) setMenu(false, false);
    });
    document.addEventListener("click", function (e) {
      if (nav.classList.contains("open") && !nav.contains(e.target)) setMenu(false, false);
    });
    document.addEventListener("keydown", function (e) {
      if (!nav.classList.contains("open")) return;
      if (e.key === "Escape") { setMenu(false, true); return; }
      if (e.key === "Tab") {
        // keep focus inside the menu button and its links while open
        var items = [menuBtn].concat(Array.prototype.slice.call(list.querySelectorAll("a")));
        var i = items.indexOf(document.activeElement);
        if (e.shiftKey && i <= 0) { e.preventDefault(); items[items.length - 1].focus(); }
        else if (!e.shiftKey && i === items.length - 1) { e.preventDefault(); items[0].focus(); }
      }
    });
    var onBreakpoint = function () { if (!mobile.matches) setMenu(false, false); };
    if (mobile.addEventListener) mobile.addEventListener("change", onBreakpoint);
  }

  /* ---------- header border, back-to-top, current section ---------- */
  var header = document.querySelector(".top");
  var toTop = document.querySelector(".to-top");
  var links = nav ? Array.prototype.slice.call(nav.querySelectorAll('a[href^="#"]')) : [];
  var sections = links.map(function (a) { return document.querySelector(a.getAttribute("href")); });

  var ticking = false;
  function onScroll() {
    ticking = false;
    var y = window.scrollY || window.pageYOffset;
    if (header) header.classList.toggle("scrolled", y > 8);
    if (toTop) toTop.hidden = y < window.innerHeight;

    var mark = y + (header ? header.offsetHeight : 0) + 80;
    var active = -1;
    sections.forEach(function (s, i) { if (s && s.offsetTop <= mark) active = i; });
    if ((window.innerHeight + y) >= document.documentElement.scrollHeight - 4) active = sections.length - 1;
    links.forEach(function (a, i) {
      if (i === active) { a.classList.add("active"); a.setAttribute("aria-current", "location"); }
      else { a.classList.remove("active"); a.removeAttribute("aria-current"); }
    });
  }
  window.addEventListener("scroll", function () {
    if (!ticking) { ticking = true; window.requestAnimationFrame(onScroll); }
  }, { passive: true });
  onScroll();

  if (toTop) {
    toTop.addEventListener("click", function (e) {
      e.preventDefault();
      var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      window.scrollTo({ top: 0, behavior: reduce ? "auto" : "smooth" });
      var main = document.getElementById("main");
      if (main) main.focus({ preventScroll: true });
    });
  }

  /* ---------- 404: show the path that was asked for ---------- */
  var missing = document.querySelector("[data-missing-path]");
  if (missing) {
    var path = location.pathname;
    try { path = decodeURIComponent(path); } catch (e) { /* keep it encoded */ }
    missing.textContent = path;
  }
})();
