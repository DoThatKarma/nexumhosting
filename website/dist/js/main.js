/* Nexum static site — minimal vanilla JS.
   1. Theme toggle (light default; html.dark class + localStorage).
   2. Language toggle is a plain link (no JS needed).
   3. Mobile nav toggle. */
(function () {
  "use strict";

  // Theme toggle
  var root = document.documentElement;
  var tbtn = document.querySelector(".theme-toggle");
  if (tbtn) {
    tbtn.addEventListener("click", function () {
      var dark = root.classList.toggle("dark");
      try { localStorage.setItem("nxm-theme", dark ? "dark" : "light"); } catch (e) {}
    });
  }

  // Open the details element targeted by the URL hash (e.g. #pro-faq from "Read more")
  function openHashTarget() {
    if (!location.hash) return;
    var el = document.getElementById(location.hash.slice(1));
    if (el && el.tagName === "DETAILS") el.open = true;
  }
  window.addEventListener("hashchange", openHashTarget);
  openHashTarget();

  // Linkify email addresses and Telegram handles in FAQ answers
  document.querySelectorAll("details.clip p").forEach(function (p) {
    var html = p.innerHTML;
    html = html.replace(/([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})/g, '<a href="mailto:$1">$1</a>');
    html = html.replace(/\bt\.me\/NexumBjorn\b/g, '<a href="https://t.me/NexumBjorn" rel="noopener">t.me/NexumBjorn</a>');
    html = html.replace(/(?<!t.me\/)@NexumBjorn\b/g, '<a href="https://t.me/NexumBjorn" rel="noopener">@NexumBjorn</a>');
    p.innerHTML = html;
  });

  // Mobile nav toggle
  var nbtn = document.querySelector(".nav-toggle");
  var nav = document.querySelector(".site-header nav");
  if (nbtn && nav) {
    nbtn.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      nbtn.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }
})();

// Lightbox for agent-page screenshots: click to enlarge, click/Esc to close
(function () {
  function initLightbox() {
    if (document.getElementById('lightbox-overlay')) return;
    var overlay = document.createElement('div');
    overlay.id = 'lightbox-overlay';
    overlay.className = 'lightbox-overlay';
    var img = document.createElement('img');
    overlay.appendChild(img);
    document.body.appendChild(overlay);
    function close() { overlay.classList.remove('open'); }
    overlay.addEventListener('click', close);
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
    document.querySelectorAll('.shot-frame img').forEach(function (el) {
      el.addEventListener('click', function () {
        img.src = el.src;
        img.alt = el.alt || '';
        overlay.classList.add('open');
      });
    });
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initLightbox);
  } else {
    initLightbox();
  }
})();


// Compare slider: drag (or use arrow keys) to reveal light mode over dark mode
(function () {
  "use strict";
  function initCompare() {
    document.querySelectorAll(".cmp-frame").forEach(function (frame) {
      var input = frame.querySelector('input[type="range"]');
      if (!input || frame.dataset.cmpInit) return;
      frame.dataset.cmpInit = "1";
      input.addEventListener("input", function () {
        frame.style.setProperty("--cmp", input.value + "%");
      });
    });
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initCompare);
  } else {
    initCompare();
  }
})();


// Decorative background keywords: scattered capability words behind the
// page content. Generated here (not in HTML) so crawlers never see it.
// Pools: .kw-b in both themes, .kw-l light-only, .kw-d dark-only -
// theme switching is pure CSS via html.dark.
(function () {
  function initKeywords() {
    if (document.getElementById("kw-field")) return;
    var pools = {
      b: ["vector-based", "tools", "skills", "linux", "plugins", "git", "memory", "code", "self-built tools", "agent"],
      l: ["custom plugins", "orchestrator", "subordinates", "python", "github", "markdown", "research", "automation", "docs", "plan", "write", "learn", "api", "backup"],
      d: ["kali", "root environment", "shell", "terminal", "bash", "sandbox", "encrypted", "isolation", "sudo", "cron"]
    };
    var vw = window.innerWidth, vh = window.innerHeight;
    var cell = 200, rowH = 150;
    var cols = Math.max(2, Math.ceil(vw / cell));
    var rows = Math.max(2, Math.ceil(vh / rowH));
    var fill = vw < 720 ? 0.3 : 0.42;
    var budget = Math.max(8, Math.min(42, Math.round(cols * rows * fill)));
    var field = document.createElement("div");
    field.id = "kw-field";
    field.setAttribute("aria-hidden", "true");
    var recent = [];
    var placed = 0;
    function pick(pool) {
      var list = pools[pool];
      var w = list[Math.floor(Math.random() * list.length)];
      for (var i = 0; i < 12; i++) {
        w = list[Math.floor(Math.random() * list.length)];
        if (recent.indexOf(w) === -1) break;
      }
      recent.push(w);
      if (recent.length > 6) recent.shift();
      return w;
    }
    outer:
    for (var r = 0; r < rows; r++) {
      for (var c = 0; c < cols; c++) {
        if (placed >= budget) break outer;
        if (Math.random() > fill) continue;
        var roll = Math.random();
        var pool = roll < 0.42 ? "b" : (roll < 0.72 ? "l" : "d");
        var span = document.createElement("span");
        span.className = "kw-" + pool;
        span.textContent = pick(pool);
        var x = (c + 0.05 + Math.random() * 0.85) * cell;
        var y = (r + 0.08 + Math.random() * 0.82) * rowH;
        span.style.left = Math.max(8, Math.min(x, vw - 90)) + "px";
        span.style.top = Math.max(8, Math.min(y, vh - 40)) + "px";
        span.style.fontSize = (0.6 + Math.random() * 0.5).toFixed(2) + "rem";
        span.style.transform = "rotate(" + (Math.random() * 18 - 9).toFixed(1) + "deg)";
        field.appendChild(span);
        placed++;
      }
    }
    document.body.prepend(field);
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initKeywords);
  } else {
    initKeywords();
  }
  var rt;
  window.addEventListener("resize", function () {
    clearTimeout(rt);
    rt = setTimeout(function () {
      var f = document.getElementById("kw-field");
      if (f) f.remove();
      initKeywords();
    }, 250);
  });
})();
