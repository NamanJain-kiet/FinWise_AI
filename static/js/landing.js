/**
 * FinWise_AI marketing landing — scroll reveals, decorative chart bars (no metric animation).
 * Scoped to .spft-lp only.
 */
(function () {
  'use strict';

  var root = document.querySelector('.spft-lp');
  if (!root) return;

  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function revealInit() {
    if (reduceMotion) {
      root.querySelectorAll('[data-spft-reveal]').forEach(function (el) {
        el.classList.add('is-visible');
      });
      return;
    }

    var nodes = root.querySelectorAll('[data-spft-reveal]');
    if (!nodes.length || !('IntersectionObserver' in window)) {
      nodes.forEach(function (el) {
        el.classList.add('is-visible');
      });
      return;
    }

    var io = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          entry.target.classList.add('is-visible');
          io.unobserve(entry.target);
        });
      },
      { root: null, rootMargin: '0px 0px -8% 0px', threshold: 0.08 }
    );

    nodes.forEach(function (el) {
      io.observe(el);
    });
  }

  function previewChartInit() {
    var preview = root.querySelector('.spft-lp-preview');
    if (!preview) return;

    function showBars() {
      preview.classList.add('is-visible');
    }

    if (reduceMotion) {
      showBars();
      return;
    }

    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(
        function (entries) {
          entries.forEach(function (e) {
            if (e.isIntersecting) {
              showBars();
              io.disconnect();
            }
          });
        },
        { threshold: 0.2 }
      );
      io.observe(preview);
    } else {
      showBars();
    }
  }

  function spotBannerCarouselInit() {
    var el = root.querySelector('[data-spft-lp-spot-carousel]');
    if (!el || typeof window.bootstrap === 'undefined' || !window.bootstrap.Carousel) return;
    window.bootstrap.Carousel.getOrCreateInstance(el, {
      interval: reduceMotion ? false : 5600,
      keyboard: true,
      pause: 'hover',
      touch: true,
      wrap: true,
      ride: reduceMotion ? false : true,
    });
  }

  function heroSceneInit() {
    var hero = root.querySelector('[data-spft-lp-hero-scene]');
    var fw = root.querySelector('.spft-lp-hero__float-wrap');
    if (!hero || !fw || reduceMotion) return;
    if (!window.matchMedia('(hover: hover) and (pointer: fine)').matches) return;
    fw.style.transition = 'transform 0.2s ease-out';
    fw.style.transformStyle = 'preserve-3d';
    hero.addEventListener(
      'mousemove',
      function (e) {
        var r = hero.getBoundingClientRect();
        var x = (e.clientX - r.left) / Math.max(r.width, 1) - 0.5;
        var y = (e.clientY - r.top) / Math.max(r.height, 1) - 0.5;
        fw.style.transform =
          'perspective(960px) rotateY(' + (x * 10).toFixed(2) + 'deg) rotateX(' + (-y * 8).toFixed(2) + 'deg)';
      },
      { passive: true }
    );
    hero.addEventListener(
      'mouseleave',
      function () {
        fw.style.transform = '';
      },
      { passive: true }
    );
  }

  revealInit();
  previewChartInit();
  spotBannerCarouselInit();
  heroSceneInit();
})();
