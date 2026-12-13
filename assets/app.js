/* =========================================================================
   줍줍레터 — 공통 스크립트 (프레임워크 없음, 약 200줄)
   1) 테마 전환(라이트/다크, 시스템 기본값 존중)
   2) 목록 검색·카테고리 필터
   3) 글 목차 생성 + 현재 위치 표시
   4) 읽기 진행 바 / 맨 위로 / 링크 복사·공유
   ========================================================================= */
(function () {
  "use strict";

  var root = document.documentElement;
  var STORE_KEY = "jjl-theme";

  /* --------------------------------------------------- 1. 테마 */
  function applyTheme(mode) {
    if (mode === "light" || mode === "dark") {
      root.setAttribute("data-theme", mode);
    } else {
      root.removeAttribute("data-theme");
    }
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) {
      var dark = mode === "dark" ||
        (!mode && window.matchMedia("(prefers-color-scheme: dark)").matches);
      meta.setAttribute("content", dark ? "#0f1013" : "#fcfbf8");
    }
    document.querySelectorAll("[data-theme-toggle]").forEach(function (btn) {
      var dark = root.getAttribute("data-theme") === "dark" ||
        (!root.getAttribute("data-theme") &&
          window.matchMedia("(prefers-color-scheme: dark)").matches);
      btn.setAttribute("aria-pressed", dark ? "true" : "false");
      btn.setAttribute("aria-label", dark ? "라이트 모드로 보기" : "다크 모드로 보기");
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
    if (saved === "light" || saved === "dark") applyTheme(saved);
    else applyTheme(null);
  } catch (e) {
    applyTheme(null);
  }

  document.querySelectorAll("[data-theme-toggle]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var isDark = root.getAttribute("data-theme") === "dark" ||
        (!root.getAttribute("data-theme") &&
          window.matchMedia("(prefers-color-scheme: dark)").matches);
      var next = isDark ? "light" : "dark";
      applyTheme(next);
      try { localStorage.setItem(STORE_KEY, next); } catch (e) {}
    });
  });

  /* --------------------------------------------------- 2. 검색·필터 */
  var searchInput = document.getElementById("search");
  var cards = Array.prototype.slice.call(document.querySelectorAll("[data-card]"));
  var chips = Array.prototype.slice.call(document.querySelectorAll("[data-cat]"));
  var countEl = document.getElementById("list-count");
  var emptyEl = document.getElementById("empty-state");
  var featured = document.getElementById("featured");
  var activeCat = "전체";

  function normalize(s) {
    return (s || "").toLowerCase().replace(/\s+/g, "");
  }

  function runFilter() {
    if (!cards.length) return;
    var q = normalize(searchInput ? searchInput.value : "");
    var shown = 0;
    cards.forEach(function (card) {
      var hay = normalize(
        (card.getAttribute("data-title") || "") + " " +
        (card.getAttribute("data-tags") || "") + " " +
        (card.getAttribute("data-cat") || "") + " " +
        (card.getAttribute("data-excerpt") || "")
      );
      var catOk = activeCat === "전체" || card.getAttribute("data-cat") === activeCat;
      var qOk = !q || hay.indexOf(q) !== -1;
      var visible = catOk && qOk;
      card.hidden = !visible;
      if (visible) shown++;
    });
    if (featured) {
      var fCat = featured.getAttribute("data-cat") || "";
      var fHay = normalize(featured.getAttribute("data-title") || "");
      var fVisible = (activeCat === "전체" || fCat === activeCat) && (!q || fHay.indexOf(q) !== -1);
      featured.hidden = !fVisible;
    }
    if (countEl) countEl.textContent = shown + "편";
    if (emptyEl) emptyEl.hidden = shown !== 0;
  }

  if (searchInput) {
    searchInput.addEventListener("input", runFilter);
    document.addEventListener("keydown", function (e) {
      if (e.key === "/" && document.activeElement !== searchInput) {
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

  // 헤더의 검색 버튼: 목록 페이지로 이동 후 검색창 포커스
  document.querySelectorAll("[data-search-jump]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var target = btn.getAttribute("data-search-jump");
      location.href = target;
    });
  });

  if (searchInput && location.hash === "#search") {
    searchInput.focus();
  }

  /* --------------------------------------------------- 3. 목차 */
  var body = document.querySelector(".article__body");
  if (body) {
    var headings = Array.prototype.slice.call(body.querySelectorAll("h2, h3"));
    headings.forEach(function (h, i) {
      if (!h.id) h.id = "section-" + (i + 1);
    });

    var tocHtml = headings.map(function (h) {
      var lvl = h.tagName === "H3" ? 3 : 2;
      var text = h.textContent.replace(/\s+/g, " ").trim();
      return '<li class="lvl-' + lvl + '"><a href="#' + h.id + '">' + escapeHtml(text) + "</a></li>";
    }).join("");

    ["toc-list", "toc-list-mobile"].forEach(function (id) {
      var el = document.getElementById(id);
      if (el) el.innerHTML = tocHtml;
    });

    var tocWrap = document.querySelector(".toc--aside");
    var tocMobile = document.querySelector(".toc--mobile");
    if (!headings.length) {
      if (tocWrap) tocWrap.hidden = true;
      if (tocMobile) tocMobile.hidden = true;
    }

    var links = Array.prototype.slice.call(document.querySelectorAll(".toc a"));
    if (links.length && "IntersectionObserver" in window) {
      var byId = {};
      links.forEach(function (a) {
        byId[a.getAttribute("href").slice(1)] = a;
      });
      var current = null;
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            var link = byId[entry.target.id];
            if (link && link !== current) {
              if (current) current.classList.remove("is-active");
              link.classList.add("is-active");
              current = link;
            }
          }
        });
      }, { rootMargin: "-88px 0px -72% 0px", threshold: 0 });
      headings.forEach(function (h) { io.observe(h); });
    }

    /* --------------------------------------------- 4. 진행 바 */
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

  /* --------------------------------------------------- 5. 공유·복사 */
  document.querySelectorAll("[data-copy-link]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var url = location.href.split("#")[0];
      var done = function () {
        var original = btn.getAttribute("data-label") || btn.textContent;
        btn.setAttribute("data-label", original);
        btn.textContent = "복사됨";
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
          shareBtn.textContent = "링크 복사됨";
          setTimeout(function () { shareBtn.textContent = "공유"; }, 1600);
        }, function () {});
      }
    });
  }

  function escapeHtml(str) {
    return str.replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  /* --------------------------------------------------- 6. 연도 표시 */
  document.querySelectorAll("[data-year]").forEach(function (el) {
    el.textContent = String(new Date().getFullYear());
  });
})();
