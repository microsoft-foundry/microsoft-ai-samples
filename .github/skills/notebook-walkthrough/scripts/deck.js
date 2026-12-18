/* Copyright (c) Microsoft Corporation. Licensed under the MIT License. */
/* Walkthrough deck behavior: fit each slide to the frame, and add a little motion. */
(function () {
  var calm = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Shrink the content under the header when a slide is taller than the frame, so nothing
  // scrolls while you record and the header never moves. Hidden fragments still take space,
  // so the slide doesn't jump when they appear.
  function fit() {
    var slide = Reveal.getCurrentSlide();
    if (!slide || !slide.querySelector('.wt-header')) return;
    var parts = Array.prototype.filter.call(slide.children, function (el) {
      return !el.querySelector('.wt-header') && !el.matches('aside');
    });
    parts.forEach(function (el) { el.style.zoom = 1; });
    var top = slide.querySelector('.wt-header').closest('.jp-Cell').offsetHeight;
    var room = Reveal.getConfig().height - top - 24, need = slide.scrollHeight - top;
    if (need > room) {
      var zoom = Math.max(0.5, room / need).toFixed(3);
      parts.forEach(function (el) { el.style.zoom = zoom; });
    }
  }

  function stage() {
    Reveal.getSlides().forEach(function (slide) {
      var special = slide.querySelector('.wt-cover, .wt-thanks');
      if (special) {
        slide.classList.add('wt-special');
        if (!calm) slide.setAttribute('data-transition', 'zoom-in fade-out');
      } else if (!calm) {
        // Keep the header still between content slides; only the title text changes.
        slide.setAttribute('data-transition', 'fade');
      }
    });
    document.querySelectorAll('.reveal .fragment').forEach(function (el) {
      if (!calm) el.classList.add('fade-up');
    });
  }

  var wait = setInterval(function () {
    if (window.Reveal && Reveal.isReady && Reveal.isReady()) {
      clearInterval(wait);
      stage();
      Reveal.on('slidechanged', fit);
      fit();
    }
  }, 100);
})();
