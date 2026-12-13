/* =========================================================================
   StackSignal — shared script (no dependencies)
   1) Theme toggle (respects the system preference)
   2) Search and category filter on the listing page
   3) Active section in the table of contents
   4) Reading progress, back-to-top, copy link, native share
   ========================================================================= */
(function () {
  "use strict";

  var root = document.documentElement;
  var STORE_KEY = "stacksignal-theme";
  var mq = window.matchMedia("(prefers-color-scheme: dark)");

  /* ------------------------------------------------------- 1. theme */
  function isDark() {
    var attr = root.getAttribute("data-theme");
    if (attr === "dark") return true;
    if (attr === "light") return false;
    return mq.matches;
  }

  function applyTheme(mode) {
    if (mode === "light" || mode === "dark") root.setAttribute("data-theme", mode);
    else root.removeAttribute("data-theme");

    var dark = isDark();
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", dark ? "#08090c" : "#ffffff");

    document.querySelectorAll("[data-theme-toggle]").forEach(function (btn) {
      btn.setAttribute("aria-pressed", dark ? "true" : "false");
      btn.setAttribute("aria-label", dark ? "Switch to light mode" : "Switch to dark mode");
      var sun = btn.querySelector(".icon-sun");
      var moon = btn.querySelector(".icon-moon");
      if (sun && moon) {
        sun.style.display = dark ? "inline" : "none";
        moon.style.display = dark ? "none" : "inline";
      }
    });
  }

  try {
    var saved = localStorage.getItem(STORE_KEY);
    applyTheme(saved === "light" || saved === "dark" ? saved : null);
  } catch (e) {
    applyTheme(null);
  }

  document.querySelectorAll("[data-theme-toggle]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var next = isDark() ? "light" : "dark";
      applyTheme(next);
      try { localStorage.setItem(STORE_KEY, next); } catch (e) {}
    });
  });

  if (mq.addEventListener) {
    mq.addEventListener("change", function () {
      var saved = null;
      try { saved = localStorage.getItem(STORE_KEY); } catch (e) {}
      if (saved !== "light" && saved !== "dark") applyTheme(null);
    });
  }

  /* ------------------------------------------------------- 2. search + filter */
  var searchInput = document.getElementById("search");
  var cards = Array.prototype.slice.call(document.querySelectorAll(".card[data-card]"));
  var chips = Array.prototype.slice.call(document.querySelectorAll(".chip[data-cat]"));
  var countEl = document.getElementById("list-count");
  var emptyEl = document.getElementById("empty-state");
  var featured = document.getElementById("featured");
  var activeCat = "All";

  function normalize(s) {
    return (s || "").toLowerCase().replace(/\s+/g, " ");
  }

  function runFilter() {
    if (!cards.length) return;
    var q = normalize(searchInput ? searchInput.value : "").trim();
    var shown = 0;

    cards.forEach(function (card) {
      var hay = normalize(
        (card.getAttribute("data-title") || "") + " " +
        (card.getAttribute("data-tags") || "") + " " +
        (card.getAttribute("data-cat") || "") + " " +
        (card.getAttribute("data-excerpt") || "")
      );
      var catOk = activeCat === "All" || card.getAttribute("data-cat") === activeCat;
      var qOk = !q || hay.indexOf(q) !== -1;
      var visible = catOk && qOk;
      card.hidden = !visible;
      if (visible) shown++;
    });

    if (featured) {
      var fCat = featured.getAttribute("data-cat") || "";
      var fHay = normalize(featured.getAttribute("data-title") || "");
      var fVisible = (activeCat === "All" || fCat === activeCat) && (!q || fHay.indexOf(q) !== -1);
      featured.hidden = !fVisible;
      if (!q && activeCat === "All") featured.hidden = false;
      if (fVisible) shown++;
    }

    if (countEl) countEl.textContent = shown + (shown === 1 ? " post" : " posts");
    if (emptyEl) emptyEl.hidden = shown !== 0;
  }

  if (searchInput) {
    searchInput.addEventListener("input", runFilter);
    document.addEventListener("keydown", function (e) {
      var tag = (document.activeElement && document.activeElement.tagName) || "";
      var typing = tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT";
      if (e.key === "/" && !typing) {
        e.preventDefault();
        searchInput.focus();
        searchInput.select();
      }
      if (e.key === "Escape" && document.activeElement === searchInput) {
        searchInput.value = "";
        runFilter();
        searchInput.blur();
      }
    });
  }

  chips.forEach(function (chip) {
    chip.addEventListener("click", function () {
      activeCat = chip.getAttribute("data-cat");
      chips.forEach(function (c) {
        c.setAttribute("aria-pressed", c === chip ? "true" : "false");
      });
      runFilter();
    });
  });

  // Deep links such as /#ai-models open the listing pre-filtered.
  function applyHash() {
    var id = (location.hash || "").replace("#", "");
    if (!id) return;
    var chip = chips.filter(function (c) { return c.id === id; })[0];
    if (chip) chip.click();
  }
  applyHash();
  window.addEventListener("hashchange", applyHash);

  document.querySelectorAll("[data-search-jump]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var target = btn.getAttribute("data-search-jump");
      if (document.getElementById("search")) {
        document.getElementById("search").focus();
        document.getElementById("search").scrollIntoView({ behavior: "smooth", block: "center" });
      } else {
        location.href = target;
      }
    });
  });

  if (searchInput && location.hash === "#search") searchInput.focus();

  /* ------------------------------------------------------- 3. TOC highlighting */
  var body = document.querySelector(".article__body");
  if (body) {
    var headings = Array.prototype.slice.call(body.querySelectorAll("h2[id], h3[id]"));
    var links = Array.prototype.slice.call(document.querySelectorAll(".toc a"));
    if (links.length && headings.length && "IntersectionObserver" in window) {
      var byId = {};
      links.forEach(function (a) { byId[a.getAttribute("href").slice(1)] = a; });
      var current = null;
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          var link = byId[entry.target.id];
          if (link && link !== current) {
            if (current) current.classList.remove("is-active");
            link.classList.add("is-active");
            current = link;
          }
        });
      }, { rootMargin: "-84px 0px -70% 0px", threshold: 0 });
      headings.forEach(function (h) { io.observe(h); });
    }

    /* --------------------------------------------------- 4. progress + top */
    var bar = document.getElementById("progress");
    var toTop = document.getElementById("to-top");
    var ticking = false;

    function onScroll() {
      var top = window.scrollY || document.documentElement.scrollTop;
      var height = document.documentElement.scrollHeight - window.innerHeight;
      var ratio = height > 0 ? Math.min(1, Math.max(0, top / height)) : 0;
      if (bar) {
        bar.classList.add("is-active");
        bar.style.transform = "scaleX(" + ratio.toFixed(4) + ")";
      }
      if (toTop) toTop.classList.toggle("is-visible", top > 620);
      ticking = false;
    }
    window.addEventListener("scroll", function () {
      if (!ticking) {
        ticking = true;
        window.requestAnimationFrame(onScroll);
      }
    }, { passive: true });
    onScroll();

    if (toTop) {
      toTop.addEventListener("click", function () {
        window.scrollTo({ top: 0, behavior: "smooth" });
      });
    }
  }

  /* ------------------------------------------------------- 5. share + copy */
  document.querySelectorAll("[data-copy-link]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var url = location.href.split("#")[0];
      var original = btn.getAttribute("data-label") || "Copy link";
      var done = function () {
        btn.textContent = "Copied";
        setTimeout(function () { btn.textContent = original; }, 1600);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(url).then(done, function () {});
      }
    });
  });

  var shareBtn = document.querySelector("[data-share]");
  if (shareBtn) {
    shareBtn.addEventListener("click", function () {
      var data = { title: document.title, url: location.href.split("#")[0] };
      if (navigator.share) {
        navigator.share(data).catch(function () {});
      } else if (navigator.clipboard) {
        navigator.clipboard.writeText(data.url).then(function () {
          shareBtn.textContent = "Link copied";
          setTimeout(function () { shareBtn.textContent = "Share"; }, 1600);
        }, function () {});
      }
    });
  }

  /* ------------------------------------------------------- 6. year */
  document.querySelectorAll("[data-year]").forEach(function (el) {
    el.textContent = String(new Date().getFullYear());
  });
})();
