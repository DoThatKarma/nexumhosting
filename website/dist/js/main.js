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
// Ambient words: a few capability words at a time, each on its own timer,
// fading in/out at different places - part of the background layer,
// behind all content. JS-generated so crawlers never see it.
// Two styles (solid / outlined) with per-theme colors - visible in both
// light and dark mode.
(function () {
  var pools = {
    b: ["vector-based", "tools", "skills", "linux", "plugins", "git", "memory", "code", "agent"],
    l: ["custom plugins", "orchestrator", "subordinates", "python", "github", "markdown", "research", "automation", "docs", "plan", "write", "learn", "api", "backup"],
    d: ["kali", "root environment", "shell", "terminal", "bash", "sandbox", "encrypted", "isolation", "sudo", "cron"]
  };
  if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  var N = document.documentElement.clientWidth < 760 ? 3 : 4;

  var layer = document.createElement("div");
  layer.className = "aw-layer";
  layer.setAttribute("aria-hidden", "true");

  // Slot i gets its own screen zone so words spread across the page:
  // 0 top-left, 1 top-right, 2 bottom-left, 3 bottom-right (jittered).
  function zonePos(i, est, vw, vh) {
    var fx = (i % 2 === 0 ? 0.10 : 0.55) + Math.random() * 0.16;
    var fy = (i < 2 ? 0.14 : 0.52) + Math.random() * 0.16;
    var x = Math.max(12, Math.min(fx * vw, vw - est - 12));
    var y = Math.max(14, Math.min(fy * vh, vh - 60));
    return { x: x, y: y };
  }

  function cycle(el, i) {
    var vw = document.documentElement.clientWidth;
    var vh = document.documentElement.clientHeight;
    if (vw < 760 || vh < 400) {
      setTimeout(function () { cycle(el, i); }, 3000);
      return;
    }
    var dark = document.documentElement.classList.contains("dark");
    var poolKey = Math.random() < 0.42 ? "b" : (dark ? "d" : "l");
    var list = pools[poolKey];
    var word = list[Math.floor(Math.random() * list.length)];
    var outline = Math.random() < 0.5;
    el.className = "aw-word " + (outline ? "aw-outline" : "aw-solid");
    el.textContent = word;
    var fs = (outline ? 1.2 : 0.9) + Math.random() * (outline ? 1.3 : 0.8);
    var rot = (Math.random() * 10 - 5).toFixed(1);
    var est = word.length * fs * 11 + 40;
    var pos = zonePos(i, est, vw, vh);
    el.style.fontSize = fs.toFixed(2) + "rem";
    el.style.left = pos.x.toFixed(0) + "px";
    el.style.top = pos.y.toFixed(0) + "px";
    el.style.transition = "none";
    el.style.transform = "translateY(16px) rotate(" + rot + "deg)";
    el.style.opacity = "0";
    void el.offsetWidth;
    el.style.transition = "opacity 1.1s ease, transform 6s linear";
    el.style.opacity = "var(--aw-op)";
    el.style.transform = "translateY(-14px) rotate(" + rot + "deg)";
    var hold = 2600 + Math.random() * 1400;
    setTimeout(function () { el.style.opacity = "0"; }, 1000 + hold);
    // Independent timer per slot: gap 1.3-3.1s before its next word.
    setTimeout(function () { cycle(el, i); }, 1000 + hold + 1300 + Math.random() * 1800);
  }

  function mount() {
    document.body.prepend(layer);
    for (var i = 0; i < N; i++) {
      var el = document.createElement("span");
      el.className = "aw-word";
      layer.appendChild(el);
      (function (idx, node) {
        setTimeout(function () { cycle(node, idx); }, idx * 1400 + Math.random() * 1200);
      })(i, el);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mount);
  } else {
    mount();
  }
})();
