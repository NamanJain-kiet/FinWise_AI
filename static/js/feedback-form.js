/**
 * FinWise_AI feedback — star rating visual state, live character count, submit state.
 */
(function () {
  'use strict';

  var form = document.getElementById('spft-feedback-form');
  if (!form) return;

  var starsWrap = document.getElementById('spft-feedback-stars');
  var ratingHint = document.getElementById('fb-rating-hint');
  var msg = document.getElementById('fb-msg');
  var usedEl = document.getElementById('fb-msg-used');
  var countWrap = document.getElementById('fb-msg-count');
  var submitBtn = document.getElementById('fb-submit');
  var maxLen = 4000;

  var labels = ['', 'Needs work', 'Okay', 'Good', 'Great', 'Love it'];

  function syncStarsFromRadios() {
    if (!starsWrap) return;
    var sel = starsWrap.querySelector('input[name="rating"]:checked');
    var v = sel ? parseInt(sel.value, 10) : 0;
    starsWrap.setAttribute('data-rating', String(v));
    if (ratingHint) {
      ratingHint.textContent = v
        ? 'Selected: ' + v + ' of 5 — ' + (labels[v] || '')
        : 'Choose 1–5 stars to continue.';
    }
  }

  function onStarHover(val) {
    if (!starsWrap) return;
    starsWrap.setAttribute('data-preview', String(val));
  }

  function clearStarPreview() {
    if (!starsWrap) return;
    starsWrap.removeAttribute('data-preview');
  }

  if (starsWrap) {
    starsWrap.querySelectorAll('input[name="rating"]').forEach(function (inp) {
      inp.addEventListener('change', syncStarsFromRadios);
      inp.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          inp.click();
        }
      });
    });
    starsWrap.querySelectorAll('.spft-feedback-star-wrap').forEach(function (wrap) {
      var inp = wrap.querySelector('input');
      if (!inp) return;
      wrap.addEventListener('mouseenter', function () {
        onStarHover(parseInt(inp.value, 10));
      });
    });
    starsWrap.addEventListener('mouseleave', clearStarPreview);
    syncStarsFromRadios();
  }

  function syncCharCount() {
    if (!msg || !usedEl) return;
    var n = (msg.value || '').length;
    usedEl.textContent = String(n);
    if (countWrap) {
      countWrap.classList.toggle('is-near', n > maxLen - 200);
      countWrap.classList.toggle('is-full', n >= maxLen);
    }
  }

  if (msg) {
    msg.addEventListener('input', syncCharCount);
    syncCharCount();
  }

  form.addEventListener('submit', function () {
    if (submitBtn) submitBtn.classList.add('is-busy');
  });

  (function initFeedbackTopicSelect() {
    var wrap = document.getElementById('spft-feedback-topic-wrap');
    var hidden = document.getElementById('fb-topic');
    var labelEl = document.getElementById('fb-topic-label');
    var toggleBtn = document.getElementById('fb-topic-btn');
    var labels = {
      '': 'General / mixed',
      bug: 'Bug or error',
      feature: 'Feature idea',
      ux: 'UX & clarity',
      content: 'Content & copy',
      praise: 'Praise / thanks',
      other: 'Other',
    };
    function applyUi(value) {
      var key = value === undefined || value === null ? '' : String(value);
      if (!Object.prototype.hasOwnProperty.call(labels, key)) {
        key = '';
        if (hidden) hidden.value = '';
      }
      if (labelEl) labelEl.textContent = labels[key];
      if (!wrap) return;
      wrap.querySelectorAll('.spft-custom-select-option').forEach(function (b) {
        var v = b.getAttribute('data-value');
        if (v === null) v = '';
        var on = v === key;
        b.classList.toggle('active', on);
        b.setAttribute('aria-selected', on ? 'true' : 'false');
      });
    }
    function setValue(value) {
      var key = value === undefined || value === null ? '' : String(value);
      if (!Object.prototype.hasOwnProperty.call(labels, key)) key = '';
      if (!hidden) return;
      hidden.value = key;
      applyUi(key);
      if (toggleBtn && window.bootstrap && window.bootstrap.Dropdown) {
        var inst = window.bootstrap.Dropdown.getInstance(toggleBtn);
        if (inst) inst.hide();
      }
    }
    if (wrap && hidden) {
      wrap.querySelectorAll('.spft-custom-select-option').forEach(function (btn) {
        btn.addEventListener('click', function () {
          var raw = btn.getAttribute('data-value');
          setValue(raw === null ? '' : raw);
        });
      });
      applyUi(hidden.value);
    }
  })();

  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    document.querySelectorAll('.spft-feedback-hints__item').forEach(function (el) {
      el.style.animation = 'none';
      el.style.opacity = '1';
      el.style.transform = 'none';
    });
  }
})();
