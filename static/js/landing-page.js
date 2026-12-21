/**
 * FinWise_AI landing (/) — full-screen carousel tuning, 3D hero parallax.
 * Card tilt: global initSpftCardTilt in app.js (data-tilt-card).
 */
(function () {
  'use strict';

  if (!document.querySelector('.spft-landing')) return;

  function pauseCarouselIfReduced() {
    var car = document.getElementById('spftLandingCarousel');
    if (!car || !window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    if (typeof bootstrap === 'undefined' || !bootstrap.Carousel) return;
    var inst = bootstrap.Carousel.getInstance(car);
    if (inst) {
      inst.pause();
      return;
    }
    window.setTimeout(pauseCarouselIfReduced, 40);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', pauseCarouselIfReduced);
  } else {
    pauseCarouselIfReduced();
  }

  var scene = document.getElementById('spft-landing-3d');
  var inner = scene && scene.querySelector('.spft-landing-3d__inner');
  if (!scene || !inner) return;

  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    return;
  }

  var baseX = 52;
  var baseZ = -38;

  function onMove(e) {
    var r = scene.getBoundingClientRect();
    var x = (e.clientX - r.left) / r.width - 0.5;
    var y = (e.clientY - r.top) / r.height - 0.5;
    var dx = y * -10;
    var dy = x * 14;
    inner.style.transform =
      'rotateX(' + (baseX + dx) + 'deg) rotateZ(' + baseZ + 'deg) rotateY(' + dy + 'deg) translateZ(0)';
  }

  function onLeave() {
    inner.style.transform = '';
  }

  if (window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
    scene.addEventListener('mousemove', onMove);
    scene.addEventListener('mouseleave', onLeave);
  }
})();
