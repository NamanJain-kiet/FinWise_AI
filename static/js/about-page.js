/**
 * FinWise_AI About — scroll-triggered reveals (respects prefers-reduced-motion).
 */
(function () {
  'use strict';

  function revealAll() {
    document.querySelectorAll('[data-spft-reveal]').forEach(function (el) {
      el.classList.add('is-visible');
    });
  }

  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    revealAll();
    var heroSvg = document.querySelector('.spft-about-hero-logo__svg');
    if (heroSvg && typeof heroSvg.pauseAnimations === 'function') {
      heroSvg.pauseAnimations();
    }
    return;
  }

  var els = document.querySelectorAll('[data-spft-reveal]');
  if (!els.length) return;

  if (!('IntersectionObserver' in window)) {
    revealAll();
    return;
  }

  var io = new IntersectionObserver(
    function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        e.target.classList.add('is-visible');
        io.unobserve(e.target);
      });
    },
    { threshold: 0.08, rootMargin: '0px 0px -32px 0px' }
  );

  els.forEach(function (el) {
    io.observe(el);
  });
})();
