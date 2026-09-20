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



// Ambient word: ONE capability word at a time, fading gently in and out at
// random positions - part of the background layer, behind all content.
// Generated in JS so crawlers never see it. Pools: b = both themes,
// l = light-only, d = dark-only (theme switch is pure CSS via html.dark).
(function () {
  var pools = {
    b: ["vector-based", "tools", "skills", "linux", "plugins", "git", "memory", "code", "agent"],
    l: ["custom plugins", "orchestrator", "subordinates", "python", "github", "markdown", "research", "automation", "docs", "plan", "write", "learn", "api", "backup"],
    d: ["kali", "root environment", "shell", "terminal", "bash", "sandbox", "encrypted", "isolation", "sudo", "cron"]
  };
  if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  var layer = document.createElement("div");
  layer.className = "aw-layer";
  layer.setAttribute("aria-hidden", "true");
  var el = document.createElement("span");
  el.className = "aw-word";
  layer.appendChild(el);
  function mount() { document.body.prepend(layer); }
  function cycle() {
    var vw = document.documentElement.clientWidth;
    var vh = document.documentElement.clientHeight;
    if (vw < 760 || vh < 400) { setTimeout(cycle, 4000); return; }
    var dark = document.documentElement.classList.contains("dark");
    var pool = Math.random() < 0.42 ? "b" : (dark ? "d" : "l");
    var list = pools[pool];
    var word = list[Math.floor(Math.random() * list.length)];
    el.textContent = word;
    el.className = "aw-word aw-" + pool;
    var fs = 0.9 + Math.random() * 1.2;
    var rot = (Math.random() * 10 - 5).toFixed(1);
    var est = word.length * fs * 11 + 40;
    var x = 12 + Math.random() * Math.max(40, vw - est - 24);
    var y = 14 + Math.random() * Math.max(40, vh - fs * 22 - 28);
    el.style.fontSize = fs.toFixed(2) + "rem";
    el.style.left = Math.min(x, vw - 60).toFixed(0) + "px";
    el.style.top = Math.min(y, vh - 50).toFixed(0) + "px";
    el.style.transition = "none";
    el.style.transform = "translateY(16px) rotate(" + rot + "deg)";
    el.style.opacity = "0";
    void el.offsetWidth;
    el.style.transition = "opacity 1.4s ease, transform 6.5s linear";
    el.style.opacity = "var(--aw-op)";
    el.style.transform = "translateY(-14px) rotate(" + rot + "deg)";
    setTimeout(function () { el.style.opacity = "0"; }, 4300);
    setTimeout(cycle, 6300 + Math.random() * 1400);
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", function () { mount(); cycle(); });
  } else {
    mount(); cycle();
  }
})();
