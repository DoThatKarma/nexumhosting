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
// Ambient words: six small, faded capability phrases at a time - calm and
// meditative, each on its own slow rhythm with staggered starts so words
// never swap at the same time. Part of the background layer, behind all
// content. JS-generated so crawlers never see it. Single color per theme:
// dark teal in light mode, neon teal in dark mode. A shared "recently
// shown" list prevents the same word appearing twice at the same time.
(function () {
  var words = [
    "Nexum Hosting", "nexumhosting.net",
    "develop your dreams", "real linux", "your own machine",
    "write together", "cowork", "build tools", "self-built tools",
    "get smarter", "vector memory", "time travel", "branch reality",
    "roll back anytime", "hundreds of models", "pick any model",
    "watch it code", "clone repos", "call subordinates", "orchestrate",
    "explore ideas", "automate", "always learning", "grow together",
    "plan it", "remember"
  ];
  if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  if (document.documentElement.clientWidth < 760) return; // desktop only
  var N = 6;

  var layer = document.createElement("div");
  layer.className = "aw-layer";
  layer.setAttribute("aria-hidden", "true");

  var recent = []; // words currently visible or just shown - never repeat

  function pick() {
    var w = words[Math.floor(Math.random() * words.length)];
    for (var i = 0; i < 14; i++) {
      w = words[Math.floor(Math.random() * words.length)];
      if (recent.indexOf(w) === -1) break;
    }
    recent.push(w);
    if (recent.length > N + 2) recent.shift();
    return w;
  }

  // Slot i keeps its own jittered screen zone so words spread across the
  // page: 6 zones = left/right x top/middle/lower thirds.
  function zonePos(i, est, vw, vh) {
    var fx = (i % 2 === 0 ? 0.06 : 0.55) + Math.random() * (i % 2 === 0 ? 0.16 : 0.20);
    var fy = [0.08, 0.36, 0.64][Math.floor(i / 2)] + Math.random() * 0.12;
    var x = Math.max(10, Math.min(fx * vw, vw - est - 10));
    var y = Math.max(12, Math.min(fy * vh, vh - 50));
    return { x: x, y: y };
  }

  // One word lifecycle: gentle 2.6s fade-in, 6.5-9.5s hold, 2.6s fade-out,
  // quiet 1.5-4.5s rest. Tiny drift ~24px over 16s (~1.5px/s).
  function cycle(el, i) {
    var vw = document.documentElement.clientWidth;
    var vh = document.documentElement.clientHeight;
    if (vw < 760 || vh < 400) {
      setTimeout(function () { cycle(el, i); }, 8000);
      return;
    }
    var word = pick();
    el.className = "aw-word";
    el.textContent = word;
    var fs = 0.72 + Math.random() * 0.33;
    var rot = (Math.random() * 6 - 3).toFixed(1);
    var est = word.length * fs * 11 + 40;
    var pos = zonePos(i, est, vw, vh);
    el.style.fontSize = fs.toFixed(2) + "rem";
    el.style.left = pos.x.toFixed(0) + "px";
    el.style.top = pos.y.toFixed(0) + "px";
    el.style.transition = "none";
    el.style.transform = "translateY(12px) rotate(" + rot + "deg)";
    el.style.opacity = "0";
    void el.offsetWidth;
    el.style.transition = "opacity 2.6s ease, transform 16s linear";
    el.style.opacity = "var(--aw-op)";
    el.style.transform = "translateY(-12px) rotate(" + rot + "deg)";
    var hold = 6500 + Math.random() * 3000;
    var rest = 1500 + Math.random() * 3000;
    setTimeout(function () { el.style.opacity = "0"; }, hold);
    setTimeout(function () { cycle(el, i); }, hold + 2600 + rest);
  }

  function mount() {
    document.body.prepend(layer);
    for (var i = 0; i < N; i++) {
      var el = document.createElement("span");
      el.className = "aw-word";
      layer.appendChild(el);
      (function (idx, node) {
        // Staggered starts (0-2s, 3-5s, 6-8s, ...) keep slots out of sync.
        setTimeout(function () { cycle(node, idx); }, idx * 3000 + Math.random() * 2000);
      })(i, el);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", mount);
  } else {
    mount();
  }
})();

// Cookie notice: show once until the visitor accepts or declines.
// The site sets no tracking cookies; only local settings (theme, this notice).
(function () {
  "use strict";
  var KEY = "nxm-cookie-consent";
  var bar = document.getElementById("cookie-bar");
  if (!bar) return;
  var saved = null;
  try { saved = localStorage.getItem(KEY); } catch (e) {}
  if (saved) return;
  bar.hidden = false;
  bar.addEventListener("click", function (e) {
    var btn = e.target.closest ? e.target.closest("[data-cookie-choice]") : null;
    if (!btn) return;
    try { localStorage.setItem(KEY, btn.getAttribute("data-cookie-choice")); } catch (e2) {}
    bar.hidden = true;
  });
})();
