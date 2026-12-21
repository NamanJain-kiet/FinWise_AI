/**
 * FinWise_AI auth pages — playground tabs, family stepper, ambient pointer.
 */
(function () {
  'use strict';

  function prefersReducedMotion() {
    return window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  }

  function initPlayground() {
    var root = document.querySelector('.spft-auth-playground');
    if (!root) return;

    var tabs = root.querySelectorAll('[role="tab"]');
    var panels = root.querySelectorAll('[role="tabpanel"]');
    if (!tabs.length || !panels.length) return;

    function activate(id) {
      tabs.forEach(function (t) {
        var on = t.getAttribute('aria-controls') === id;
        t.setAttribute('aria-selected', on ? 'true' : 'false');
        t.tabIndex = on ? 0 : -1;
      });
      panels.forEach(function (p) {
        var show = p.id === id;
        p.classList.toggle('spft-auth-playground__panel--active', show);
        p.hidden = !show;
      });
    }

    tabs.forEach(function (tab) {
      tab.addEventListener('click', function () {
        var id = tab.getAttribute('aria-controls');
        if (id) activate(id);
      });
      tab.addEventListener('keydown', function (e) {
        var keys = ['ArrowLeft', 'ArrowRight', 'Home', 'End'];
        if (keys.indexOf(e.key) === -1) return;
        e.preventDefault();
        var i = Array.prototype.indexOf.call(tabs, tab);
        var n = tabs.length;
        if (e.key === 'Home') i = 0;
        else if (e.key === 'End') i = n - 1;
        else if (e.key === 'ArrowRight') i = (i + 1) % n;
        else i = (i - 1 + n) % n;
        tabs[i].focus();
        var pid = tabs[i].getAttribute('aria-controls');
        if (pid) activate(pid);
      });
    });

    var first = tabs[0] && tabs[0].getAttribute('aria-controls');
    if (first) activate(first);
  }

  function initFamilyDemo() {
    var root = document.querySelector('.spft-auth-family-demo');
    if (!root) return;
    var btns = root.querySelectorAll('[data-set-step]');
    function setStep(n) {
      root.setAttribute('data-step', String(n));
      btns.forEach(function (b) {
        var s = b.getAttribute('data-set-step');
        b.setAttribute('aria-pressed', s === String(n) ? 'true' : 'false');
      });
    }
    btns.forEach(function (b) {
      b.addEventListener('click', function () {
        var n = parseInt(b.getAttribute('data-set-step'), 10);
        if (!isNaN(n)) setStep(n);
      });
    });
    setStep(1);
  }

  function initPasswordToggle() {
    document.querySelectorAll('.spft-password-wrap').forEach(function (wrap) {
      var input = wrap.querySelector('input[type="password"], input[type="text"]');
      var btn = wrap.querySelector('.spft-password-toggle');
      if (!input || !btn || btn.getAttribute('data-spft-pw-init') === '1') return;
      btn.setAttribute('data-spft-pw-init', '1');
      var iconShow = btn.querySelector('.spft-password-toggle__icon--show');
      var iconHide = btn.querySelector('.spft-password-toggle__icon--hide');
      function sync() {
        var visible = input.type === 'text';
        btn.setAttribute('aria-pressed', visible ? 'true' : 'false');
        btn.setAttribute('aria-label', visible ? 'Hide password' : 'Show password');
        if (iconShow) iconShow.hidden = visible;
        if (iconHide) iconHide.hidden = !visible;
      }
      btn.addEventListener('click', function () {
        input.type = input.type === 'password' ? 'text' : 'password';
        sync();
      });
      sync();
    });
  }

  function initAmbientPointer() {
    if (prefersReducedMotion() || !window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
      return;
    }
    var zone = document.querySelector('.spft-auth-ambient');
    if (!zone) return;
    var host = zone.closest('.spft-auth-copy-col');
    var handler = function (e) {
      var r = zone.getBoundingClientRect();
      var x = ((e.clientX - r.left) / Math.max(r.width, 1) - 0.5) * 2;
      var y = ((e.clientY - r.top) / Math.max(r.height, 1) - 0.5) * 2;
      zone.style.setProperty('--spft-amb-x', x.toFixed(3));
      zone.style.setProperty('--spft-amb-y', y.toFixed(3));
    };
    var target = host || zone;
    target.addEventListener('mousemove', handler, { passive: true });
  }

  function boot() {
    initPlayground();
    initFamilyDemo();
    initPasswordToggle();
    initAmbientPointer();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
