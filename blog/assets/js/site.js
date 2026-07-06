(function () {
  "use strict";

  // Barre de progression de lecture
  var bar = document.getElementById("progress-bar");
  function updateProgress() {
    var h = document.documentElement;
    var scrolled = h.scrollTop;
    var height = h.scrollHeight - h.clientHeight;
    var pct = height > 0 ? (scrolled / height) * 100 : 0;
    if (bar) bar.style.width = pct + "%";
  }
  document.addEventListener("scroll", updateProgress, { passive: true });
  updateProgress();

  // Scroll-spy : surligne le chapitre en cours dans le sommaire
  var links = Array.prototype.slice.call(document.querySelectorAll("nav.toc a"));
  var sections = links
    .map(function (a) {
      var id = a.getAttribute("href").replace("#", "");
      return document.getElementById(id);
    })
    .filter(Boolean);

  if ("IntersectionObserver" in window && sections.length) {
    var spy = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          var link = links.find(function (a) {
            return a.getAttribute("href") === "#" + entry.target.id;
          });
          if (!link) return;
          if (entry.isIntersecting) {
            links.forEach(function (a) { a.classList.remove("active"); });
            link.classList.add("active");
          }
        });
      },
      { rootMargin: "-15% 0px -70% 0px", threshold: 0 }
    );
    sections.forEach(function (s) { spy.observe(s); });
  }

  // Apparition douce des chapitres au scroll
  var chapters = Array.prototype.slice.call(document.querySelectorAll(".chapter"));
  if ("IntersectionObserver" in window && chapters.length) {
    chapters.forEach(function (c) { c.classList.add("reveal"); });
    var reveal = new IntersectionObserver(
      function (entries, obs) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            obs.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.08 }
    );
    chapters.forEach(function (c) { reveal.observe(c); });
  }
})();
