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
