// FinWise_AI — FinTech UI (FinWise_AI)
document.addEventListener('DOMContentLoaded', function() {
  const themeSwitch = document.getElementById('theme-switch');
  const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const spftThemeStorageKey =
    (window.__spftThemeStorageKey && String(window.__spftThemeStorageKey)) || 'theme';
  const spftVariantStorageKey =
    (window.__spftVariantStorageKey && String(window.__spftVariantStorageKey)) || 'spftUiVariant';

  initSpftToasts();
  initSidebarCollapse();
  initSidebarNavWidthSnap();
  initSpftFabCluster();
  initSpftPublicAiFab();
  initSpftUiVariantBinding();
  initSpftNavbarNotifications();
  initSpftProfileVariantPanel();
  initSpftOnboardingTour();
  initSpftCardTilt();
  initSpftChildLocationGuard();
  initSpftSavingGoalReminders();
  initSpftDashboardBankBalanceMask();

  /**
   * Light mode: when the dark footer scrolls under the fixed navbar, switch nav
   * chrome to light-on-dark so links stay readable (see .spft-nav-over-footer).
   */
  function initSpftNavFooterContrast() {
    var footer = document.getElementById('spft-pro-footer');
    var nav = document.querySelector('.glassy-nav');
    if (!footer || !nav) return null;

    function tick() {
      if (!document.body.classList.contains('light-theme')) {
        document.body.classList.remove('spft-nav-over-footer');
        return;
      }
      var navH = nav.getBoundingClientRect().height;
      var ftTop = footer.getBoundingClientRect().top;
      document.body.classList.toggle('spft-nav-over-footer', ftTop <= navH + 1);
    }

    window.addEventListener('scroll', tick, { passive: true });
    window.addEventListener('resize', tick, { passive: true });
    if (window.ResizeObserver) {
      try {
        var ro = new ResizeObserver(tick);
        ro.observe(nav);
        ro.observe(footer);
      } catch (e) {}
    }
    tick();
    return tick;
  }

  var spftNavFooterContrastTick = initSpftNavFooterContrast();

  if (!prefersReducedMotion) {
    document.addEventListener(
      'click',
      function (e) {
        const btn = e.target.closest('.btn-gradient');
        if (!btn || btn.disabled) return;
        const r = document.createElement('span');
        r.className = 'click-ripple';
        const rect = btn.getBoundingClientRect();
        r.style.left = e.clientX - rect.left + 'px';
        r.style.top = e.clientY - rect.top + 'px';
        btn.appendChild(r);
        setTimeout(function () {
          r.remove();
        }, 700);
      },
      true
    );
  }

  function applyThemeClasses(isDark) {
    document.documentElement.style.colorScheme = isDark ? 'dark' : 'light';
    if (isDark) {
      document.body.classList.add('dark-theme');
      document.body.classList.remove('light-theme');
    } else {
      document.body.classList.remove('dark-theme');
      document.body.classList.add('light-theme');
    }
    if (themeSwitch) {
      themeSwitch.classList.toggle('is-dark', isDark);
      themeSwitch.setAttribute('aria-checked', isDark ? 'true' : 'false');
    }
    if (spftNavFooterContrastTick) {
      requestAnimationFrame(spftNavFooterContrastTick);
    }
  }

  if (themeSwitch) {
    function beginThemeSwitchTransition() {
      themeSwitch.classList.add('theme-switch--instant');
      document.documentElement.classList.add('spft-theme-switching');
      // Failsafe: never let hover transitions stay disabled.
      setTimeout(function () {
        document.documentElement.classList.remove('spft-theme-switching');
        themeSwitch.classList.remove('theme-switch--instant');
      }, 220);
    }

    function endThemeSwitchTransition() {
      requestAnimationFrame(function () {
        requestAnimationFrame(function () {
          document.documentElement.classList.remove('spft-theme-switching');
          themeSwitch.classList.remove('theme-switch--instant');
        });
      });
    }

    function hydrateThemeWithoutToggleMotion(fn) {
      beginThemeSwitchTransition();
      try {
        fn();
      } finally {
        endThemeSwitchTransition();
      }
    }

    hydrateThemeWithoutToggleMotion(function () {
      const saved = localStorage.getItem(spftThemeStorageKey) || localStorage.getItem('theme');
      if (saved === 'dark') {
        applyThemeClasses(true);
      } else if (saved === 'light') {
        applyThemeClasses(false);
      } else {
        applyThemeClasses(document.body.classList.contains('dark-theme'));
      }
    });

    themeSwitch.addEventListener('click', function() {
      const nextDark = !document.body.classList.contains('dark-theme');
      const mode = nextDark ? 'dark' : 'light';
      localStorage.setItem(spftThemeStorageKey, mode);
      beginThemeSwitchTransition();
      applyThemeClasses(nextDark);
      endThemeSwitchTransition();
      if (document.body.getAttribute('data-server-theme') !== null) {
        document.body.setAttribute('data-server-theme', mode);
        fetch('/profile/theme-mode', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
          body: JSON.stringify({ theme_mode: mode }),
          credentials: 'same-origin',
        }).catch(function () {});
      }
    });
  }

  function initSpftToasts() {
    var host = document.querySelector('.toast-host');
    if (!host || typeof bootstrap === 'undefined' || !bootstrap.Toast) return;
    document.querySelectorAll('.spft-flash-source').forEach(function (wrap) {
      var cat = wrap.getAttribute('data-flash') || 'info';
      var clone = wrap.cloneNode(true);
      clone.querySelectorAll('.btn-close').forEach(function (b) { b.remove(); });
      var text = (clone.textContent || '').replace(/\s+/g, ' ').trim();
      if (!text) return;
      var bg = 'primary';
      if (cat === 'success') bg = 'success';
      else if (cat === 'danger' || cat === 'error') bg = 'danger';
      else if (cat === 'warning') bg = 'warning';
      else if (cat === 'info') bg = 'info';
      var t = document.createElement('div');
      t.className = 'toast fade text-white bg-' + bg + ' border-0';
      t.setAttribute('role', 'status');
      var flex = document.createElement('div');
      flex.className = 'd-flex';
      var body = document.createElement('div');
      body.className = 'toast-body fw-medium';
      body.textContent = text;
      var close = document.createElement('button');
      close.type = 'button';
      close.className = 'btn-close btn-close-white me-2 m-auto';
      close.setAttribute('data-bs-dismiss', 'toast');
      flex.appendChild(body);
      flex.appendChild(close);
      t.appendChild(flex);
      host.appendChild(t);
      wrap.classList.add('d-none');
      wrap.setAttribute('aria-hidden', 'true');
      var toast = new bootstrap.Toast(t, { delay: 5600 });
      toast.show();
      t.addEventListener('hidden.bs.toast', function () { t.remove(); });
    });
  }

  function initSidebarCollapse() {
    var sidebar = document.getElementById('app-sidebar');
    var btn = document.getElementById('sidebar-collapse-btn');
    if (!sidebar || !btn) return;
    function syncSidebarCollapseBtn() {
      var collapsed = sidebar.classList.contains('is-collapsed');
      var label = collapsed ? 'Expand sidebar' : 'Collapse sidebar';
      btn.setAttribute('aria-label', label);
      btn.setAttribute('title', label);
    }
    try {
      if (localStorage.getItem('spftSidebarCollapsed') === '1') sidebar.classList.add('is-collapsed');
    } catch (e) {}
    syncSidebarCollapseBtn();
    btn.addEventListener('click', function () {
      sidebar.style.transition = '';
      sidebar.style.width = '';
      sidebar.classList.toggle('is-collapsed');
      try {
        localStorage.setItem('spftSidebarCollapsed', sidebar.classList.contains('is-collapsed') ? '1' : '0');
      } catch (e) {}
      syncSidebarCollapseBtn();
    });
  }

  /** Desktop: avoid layout “glitch” when following a nav link mid sidebar width transition */
  function initSidebarNavWidthSnap() {
    var sidebar = document.getElementById('app-sidebar');
    if (!sidebar) return;
    function isDesktopSidebar() {
      return window.matchMedia('(min-width: 992px)').matches;
    }
    function snapWidthBeforeNavigate() {
      if (!isDesktopSidebar()) return;
      var collapsed = sidebar.classList.contains('is-collapsed');
      sidebar.style.transition = 'none';
      sidebar.style.width = collapsed ? 'var(--sidebar-width-collapsed)' : 'var(--sidebar-width)';
    }
    sidebar.querySelectorAll('a.sidebar-item[href]').forEach(function (link) {
      link.addEventListener(
        'click',
        function () {
          snapWidthBeforeNavigate();
        },
        true
      );
    });
  }

  function initMobileSidebarDrawer() {
    var sidebar =
      document.getElementById('app-sidebar') || document.querySelector('.sidebar');
    if (!sidebar) return;

    var menuBtn = document.getElementById('spft-mobile-menu-btn');
    if (!menuBtn) return;

    var backdrop = document.getElementById('sidebar-backdrop');
    if (!backdrop) {
      backdrop = document.createElement('div');
      backdrop.id = 'sidebar-backdrop';
      backdrop.className = 'sidebar-backdrop';
      backdrop.setAttribute('aria-hidden', 'true');
      document.body.appendChild(backdrop);
    }

    function mqMobile() {
      return window.matchMedia('(max-width: 991.98px)').matches;
    }

    function closeDrawer() {
      sidebar.classList.remove('show');
      backdrop.classList.remove('is-visible');
      backdrop.setAttribute('aria-hidden', 'true');
      document.body.style.overflow = '';
      menuBtn.classList.remove('is-drawer-open');
      menuBtn.setAttribute('aria-expanded', 'false');
      menuBtn.setAttribute('aria-label', 'Open navigation menu');
    }

    function openDrawer() {
      if (!mqMobile()) return;
      sidebar.classList.add('show');
      backdrop.classList.add('is-visible');
      backdrop.setAttribute('aria-hidden', 'false');
      document.body.style.overflow = 'hidden';
      menuBtn.classList.add('is-drawer-open');
      menuBtn.setAttribute('aria-expanded', 'true');
      menuBtn.setAttribute('aria-label', 'Close navigation menu');
    }

    function toggleDrawer() {
      if (!mqMobile()) return;
      if (sidebar.classList.contains('show')) closeDrawer();
      else openDrawer();
    }

    menuBtn.addEventListener('click', function (e) {
      e.stopPropagation();
      toggleDrawer();
    });

    backdrop.addEventListener('click', closeDrawer);

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && sidebar.classList.contains('show')) closeDrawer();
    });

    window.addEventListener(
      'resize',
      function () {
        if (!mqMobile()) closeDrawer();
      },
      { passive: true }
    );

    sidebar.querySelectorAll('a.sidebar-item').forEach(function (link) {
      link.addEventListener('click', function () {
        if (mqMobile()) closeDrawer();
      });
    });
  }

  initMobileSidebarDrawer();

  const aiAssistantBtn = document.getElementById('ai-assistant-btn');
  if (aiAssistantBtn) {
    aiAssistantBtn.addEventListener('click', function() {
      openAIAssistant();
    });
  }

  initCurrencyConversion();
  initLocationCapture();
  initAutoLocationOnTransactionSubmit();

  window.addEventListener(
    'pageshow',
    function (ev) {
      if (!ev.persisted) return;
      var sb = document.getElementById('app-sidebar');
      if (sb) {
        sb.style.transition = '';
        sb.style.width = '';
      }
    },
    { passive: true }
  );
});

function initSpftPublicAiFab() {
  var btn = document.getElementById('spft-public-ai-fab-btn');
  if (!btn) return;
  btn.addEventListener('click', function () {
    openAIAssistant();
  });
}

function spftIsAiGuestMode() {
  try {
    return document.body.getAttribute('data-spft-ai-guest') === '1';
  } catch (e) {
    return false;
  }
}

function spftAiChatStorageKey() {
  return spftIsAiGuestMode() ? 'spftAiChatGuest' : 'spftAiChat';
}

function initSpftFabCluster() {
  var cluster = document.getElementById('spft-fab-cluster');
  var main = document.getElementById('spft-fab-main');
  var aiBtn = document.getElementById('ai-fab');
  if (!cluster || !main) return;

  function setOpen(open) {
    cluster.classList.toggle('is-open', open);
    main.setAttribute('aria-expanded', open ? 'true' : 'false');
    var panel = document.getElementById('spft-fab-actions');
    if (panel) {
      panel.setAttribute('aria-hidden', open ? 'false' : 'true');
    }
  }

  main.addEventListener('click', function (e) {
    e.stopPropagation();
    setOpen(!cluster.classList.contains('is-open'));
  });

  if (aiBtn) {
    aiBtn.addEventListener('click', function (e) {
      e.preventDefault();
      e.stopPropagation();
      setOpen(false);
      openAIAssistant();
    });
  }

  cluster.querySelectorAll('.spft-fab-action[href]').forEach(function (a) {
    a.addEventListener('click', function () {
      setOpen(false);
    });
  });

  document.addEventListener('click', function () {
    setOpen(false);
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') setOpen(false);
  });
  cluster.addEventListener('click', function (e) {
    e.stopPropagation();
  });
}

function initSpftUiVariantBinding() {
  try {
    if (window.__spftForceFintechVariant) {
      document.documentElement.setAttribute('data-ui-variant', 'fintech');
      return;
    }
    var key =
      (window.__spftVariantStorageKey && String(window.__spftVariantStorageKey)) || 'spftUiVariant';
    var v;
    if (document.body && document.body.classList.contains('spft-session')) {
      v = localStorage.getItem(key) || 'fintech';
    } else {
      v = localStorage.getItem(key) || localStorage.getItem('spftUiVariant') || 'fintech';
    }
    if (v !== 'fintech' && v !== 'pastel' && v !== 'high-contrast') v = 'fintech';
    document.documentElement.setAttribute('data-ui-variant', v);
  } catch (e) {}
}

function setSpftUiVariant(variant) {
  var v = variant === 'pastel' || variant === 'high-contrast' ? variant : 'fintech';
  var key =
    (window.__spftVariantStorageKey && String(window.__spftVariantStorageKey)) || 'spftUiVariant';
  try {
    localStorage.setItem(key, v);
  } catch (e) {}
  document.documentElement.setAttribute('data-ui-variant', v);
}

function initSpftProfileVariantPanel() {
  var panel = document.getElementById('spft-ui-variant-panel');
  if (!panel) return;
  var key =
    (window.__spftVariantStorageKey && String(window.__spftVariantStorageKey)) || 'spftUiVariant';
  var cur =
    document.body.classList.contains('spft-session') && !window.__spftForceFintechVariant
      ? localStorage.getItem(key) || 'fintech'
      : localStorage.getItem(key) || localStorage.getItem('spftUiVariant') || 'fintech';
  panel.querySelectorAll('input[name="spft_ui_variant"]').forEach(function (inp) {
    if (inp.value === cur) inp.checked = true;
    inp.addEventListener('change', function () {
      if (inp.checked) setSpftUiVariant(inp.value);
    });
  });
}

function spftSetNavbarNotifCount(count) {
  var badge = document.getElementById('spft-notif-badge');
  var bell = document.getElementById('spft-notif-bell');
  var summary = document.getElementById('spft-notif-summary');
  var n = typeof count === 'number' && count >= 0 ? count : 0;
  if (badge) {
    if (n < 1) {
      badge.classList.add('d-none');
      badge.textContent = '0';
    } else {
      badge.classList.remove('d-none');
      badge.textContent = n > 9 ? '9+' : String(n);
    }
  }
  if (bell) {
    bell.setAttribute('aria-label', n > 0 ? 'Notifications, ' + n + ' unread' : 'Notifications');
  }
  if (summary) {
    summary.innerHTML =
      n > 0
        ? 'You have <strong class="text-body">' + n + '</strong> unread notification(s).'
        : "You're all caught up.";
  }
}

function spftBumpNotifBadge() {
  var badge = document.getElementById('spft-notif-badge');
  if (!badge) return;
  var cur = parseInt(badge.textContent, 10);
  if (isNaN(cur) || cur < 0) cur = 0;
  var n = cur + 1;
  spftSetNavbarNotifCount(n);
}

/** Navbar bell badge — notifications live on /notifications (no dropdown). */
function initSpftNavbarNotifications() {
  var bell = document.getElementById('spft-notif-bell');
  if (!bell) return;
  function syncBadge() {
    fetch('/api/notifications', { credentials: 'same-origin' })
      .then(function (r) {
        return r.ok ? r.json() : [];
      })
      .then(function (data) {
        var unread = Array.isArray(data) ? data.filter(function (x) { return !x.is_read; }).length : 0;
        spftSetNavbarNotifCount(unread);
      })
      .catch(function () {});
  }
  syncBadge();
}

/** Dashboard linked bank cards: mask INR by default; eye toggle reveals amount (sessionStorage per bank). */
function initSpftDashboardBankBalanceMask() {
  var cards = document.querySelectorAll('.spft-dash-bank-card');
  if (!cards.length) return;

  var MASKED = '₹ ••••••';

  function formatInr(raw) {
    var x = parseFloat(String(raw != null ? raw : '0'), 10);
    if (!Number.isFinite(x)) x = 0;
    return (
      '₹' +
      x.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
    );
  }

  cards.forEach(function (card) {
    var display = card.querySelector('[data-spft-bank-balance]');
    var btn = card.querySelector('.spft-dash-bank-balance-toggle');
    if (!display || !btn) return;

    var raw = display.getAttribute('data-spft-bank-balance');
    var bankId = display.getAttribute('data-bank-id') || '0';
    var iconShow = btn.querySelector('.spft-dash-bank-balance-toggle__icon--show');
    var iconHide = btn.querySelector('.spft-dash-bank-balance-toggle__icon--hide');
    var storageKey = 'spftDashShowBal_' + bankId;

    function setVisible(show) {
      display.textContent = show ? formatInr(raw) : MASKED;
      btn.setAttribute('aria-pressed', show ? 'true' : 'false');
      btn.setAttribute('aria-label', show ? 'Hide balance' : 'Show balance');
      if (iconShow) iconShow.hidden = show;
      if (iconHide) iconHide.hidden = !show;
    }

    var saved = false;
    try {
      saved = sessionStorage.getItem(storageKey) === '1';
    } catch (e) {}
    setVisible(saved);

    btn.addEventListener('click', function () {
      var on = btn.getAttribute('aria-pressed') === 'true';
      var next = !on;
      setVisible(next);
      try {
        sessionStorage.setItem(storageKey, next ? '1' : '0');
      } catch (e) {}
    });
  });
}

function initSpftOnboardingTour() {
  try {
    if (localStorage.getItem('spftOnboardingDone') === '1') return;
  } catch (e) {
    return;
  }
  if (!document.body.classList.contains('theme-body') || !document.getElementById('app-sidebar')) return;

  var tip = document.createElement('div');
  tip.className = 'alert alert-info shadow position-fixed spft-onboard-tip';
  tip.style.cssText = 'bottom:96px;left:16px;right:16px;z-index:1070;max-width:420px;margin:auto;border-radius:16px;';
  tip.setAttribute('role', 'status');
  tip.innerHTML =
    '<div class="d-flex flex-column gap-2"><strong>Welcome to FinWise_AI</strong><span class="small">Use the <strong>+</strong> button for quick pay, the monthly HTML report, and the AI assistant. Set color presets in Profile → Interface style.</span><button type="button" class="btn btn-sm btn-primary align-self-end" id="spft-onboard-dismiss">Got it</button></div>';
  document.body.appendChild(tip);
  document.getElementById('spft-onboard-dismiss').addEventListener('click', function () {
    tip.remove();
    try {
      localStorage.setItem('spftOnboardingDone', '1');
    } catch (e) {}
  });
}

function initSpftSavingGoalReminders() {
  fetch('/check_goal_status', { credentials: 'same-origin' })
    .then(function (r) {
      return r.json();
    })
    .then(function (data) {
      if (!data || !data.ok) return;
      var gid = data.goal_id;
      var onGoals = window.location.pathname.indexOf('/goals') === 0;

      if (data.celebration && data.completed && gid) {
        try {
          var ck = 'spftGoalCelebrate_' + gid;
          if (!sessionStorage.getItem(ck)) {
            sessionStorage.setItem(ck, '1');
            if (typeof confetti === 'function') {
              confetti({
                particleCount: 130,
                spread: 72,
                origin: { y: 0.62 },
                disableForReducedMotion: true,
              });
              setTimeout(function () {
                confetti({
                  particleCount: 70,
                  angle: 55,
                  spread: 50,
                  origin: { x: 0 },
                  disableForReducedMotion: true,
                });
                confetti({
                  particleCount: 70,
                  angle: 125,
                  spread: 50,
                  origin: { x: 1 },
                  disableForReducedMotion: true,
                });
              }, 240);
            }
            if (typeof showNotification === 'function') {
              showNotification(
                'Goal achieved',
                'You hit your saving goal — great work!',
                'success'
              );
            }
          }
        } catch (e) {}
        return;
      }

      if (!gid && !data.has_goal) return;
      if (onGoals) return;
      if (typeof bootstrap === 'undefined' || !bootstrap.Modal) return;

      var today = new Date().toISOString().slice(0, 10);
      var rem = data.reminder;

      if (rem && rem.show) {
        var modalEl = document.getElementById('spftGoalReminderModal');
        if (!modalEl) return;
        var dismissKey = 'spftGoalRemindDismiss_' + gid + '_' + today;
        try {
          if (sessionStorage.getItem(dismissKey)) return;
        } catch (e) {}

        var body = document.getElementById('spftGoalReminderBody');
        if (!body) return;
        var need = Math.max(0, Math.round(rem.remaining || 0));
        var daysMsg =
          rem.days_left === 0
            ? 'Last day to catch up.'
            : rem.days_left + ' day' + (rem.days_left === 1 ? '' : 's') + ' left.';
        body.innerHTML =
          '<p class="mb-2">You need about <strong>₹' +
          need.toLocaleString('en-IN') +
          '</strong> more to reach your goal.</p><p class="mb-0 text-muted small">Save before <strong>' +
          (rem.end_pretty || '') +
          '</strong> · ' +
          daysMsg +
          ' 💰</p>';
        if (data.suggestion_daily) {
          body.innerHTML +=
            '<p class="mt-3 mb-0 small"><span aria-hidden="true">💡</span> Try saving about <strong>₹' +
            data.suggestion_daily +
            '</strong> each day to stay on track.</p>';
        }

        var modal = bootstrap.Modal.getOrCreateInstance(modalEl, {
          backdrop: true,
          keyboard: true,
        });
        modal.show();

        var dismissBtn = document.getElementById('spftGoalReminderDismiss');
        if (dismissBtn) {
          dismissBtn.addEventListener(
            'click',
            function () {
              try {
                sessionStorage.setItem(dismissKey, '1');
              } catch (e) {}
            },
            { once: true }
          );
        }
        return;
      }

      if (data.completed) return;

      var nudgeEl = document.getElementById('spftGoalNudgeModal');
      if (!nudgeEl) return;

      var nudgeKey = 'spftGoalNudgeDismiss_' + gid + '_' + today;
      try {
        if (sessionStorage.getItem(nudgeKey)) return;
      } catch (e) {}

      var target = Number(data.target_amount || 0);
      var saved = Number(data.saved_amount || 0);
      var remaining = Math.max(0, Math.round(target - saved));
      var pct =
        data.progress_pct != null ? Number(data.progress_pct) : target > 0 ? Math.min(100, (saved / target) * 100) : 0;

      var nudgeBody = document.getElementById('spftGoalNudgeBody');
      if (!nudgeBody) return;

      nudgeBody.innerHTML =
        '<p class="mb-2">About <strong>₹' +
        remaining.toLocaleString('en-IN') +
        '</strong> left to hit your target (<strong>' +
        (Math.round(pct * 10) / 10) +
        '%</strong> done).</p>';
      if (data.suggestion_daily) {
        nudgeBody.innerHTML +=
          '<p class="mb-0 small text-muted"><span aria-hidden="true">💡</span> Try saving about <strong>₹' +
          data.suggestion_daily +
          '</strong> per day to reach your goal faster.</p>';
      }

      var nudgeModal = bootstrap.Modal.getOrCreateInstance(nudgeEl, {
        backdrop: true,
        keyboard: true,
      });
      setTimeout(function () {
        nudgeModal.show();
      }, 420);

      var nudgeDismiss = document.getElementById('spftGoalNudgeDismiss');
      if (nudgeDismiss) {
        nudgeDismiss.addEventListener(
          'click',
          function () {
            try {
              sessionStorage.setItem(nudgeKey, '1');
            } catch (e) {}
          },
          { once: true }
        );
      }
    })
    .catch(function () {});
}

function initSpftCardTilt() {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  document.querySelectorAll('[data-tilt-card]').forEach(function (card) {
    card.addEventListener('mousemove', function (e) {
      var r = card.getBoundingClientRect();
      var x = e.clientX - r.left;
      var y = e.clientY - r.top;
      var px = (x / r.width - 0.5) * 8;
      var py = (y / r.height - 0.5) * -8;
      card.style.transform =
        'perspective(900px) rotateY(' + px + 'deg) rotateX(' + py + 'deg) translateZ(0)';
    });
    card.addEventListener('mouseleave', function () {
      card.style.transform = '';
    });
  });
}

function openAIAssistant() {
  if (document.getElementById('aiAssistantModal')) return;
  var guest = spftIsAiGuestMode();
  var headerIcon = guest ? '🤖' : '✨';
  var headerTitle = guest ? 'FinWise_AI Guide' : 'FinWise_AI Assistant';
  var footerHint = guest
    ? 'Product help only until you sign in — then the assistant can use your real balances &amp; UPI history.'
    : 'History saved on this device for the session.';
  var placeholder = guest ? 'Ask about FinWise_AI, UPI, reports, family tools…' : 'Ask anything…';

  const modal = document.createElement('div');
  modal.className = 'modal fade';
  modal.id = 'aiAssistantModal';
  modal.innerHTML =
    '<div class="modal-dialog modal-lg modal-dialog-centered modal-dialog-spft-ai">' +
    '<div class="modal-content border-0 spft-ai-assistant-shell">' +
    '<div class="modal-header border-0 spft-ai-assistant-header">' +
    '<h5 class="modal-title fw-bold d-flex align-items-center gap-2 mb-0">' +
    '<span class="spft-ai-assistant-brand-icon" aria-hidden="true">' +
    headerIcon +
    '</span>' +
    '<span class="spft-ai-assistant-title">' +
    headerTitle +
    '</span>' +
    '</h5>' +
    '<button type="button" class="btn-close spft-ai-assistant-close" data-bs-dismiss="modal" aria-label="Close"></button>' +
    '</div>' +
    '<div class="modal-body spft-ai-assistant-body">' +
    '<div id="ai-chat" class="ai-chat-panel mb-3" role="log" aria-live="polite" aria-relevant="additions"></div>' +
    '<div class="d-flex flex-wrap gap-2 mb-2 spft-ai-suggestions" id="ai-suggestions" aria-label="Suggested questions"></div>' +
    '<div class="d-flex gap-2 align-items-stretch spft-ai-composer">' +
    '<input type="text" id="ai-input" class="form-control form-control-lg spft-ai-input" placeholder="' +
    placeholder +
    '" autocomplete="off" />' +
    '<button type="button" class="btn btn-gradient px-4 spft-ai-send-btn flex-shrink-0" onclick="sendAIMessage()">Send</button>' +
    '</div>' +
    '<div class="mt-3 d-flex justify-content-between align-items-center flex-wrap gap-2 spft-ai-footer-row">' +
    '<small class="text-muted spft-ai-foot-hint">' +
    footerHint +
    '</small>' +
    '<button type="button" class="btn btn-link btn-sm p-0 spft-ai-clear-chat" id="ai-clear-history">Clear chat</button>' +
    '</div>' +
    '</div>' +
    '</div>' +
    '</div>';
  document.body.appendChild(modal);
  const bsModal = new bootstrap.Modal(modal);
  bsModal.show();
  modal.addEventListener('hidden.bs.modal', function () {
    modal.remove();
  });

  var chat = document.getElementById('ai-chat');
  var history = [];
  try {
    history = JSON.parse(sessionStorage.getItem(spftAiChatStorageKey()) || '[]');
  } catch (e) {}
  if (!history.length) {
    history.push({
      role: 'bot',
      text: guest
        ? 'Hi! I explain <strong>FinWise_AI</strong> — multi-bank money tracking, UPI-style pay &amp; receive, IST HTML reports, budgets, goals, and family tools. Pick a suggestion or ask freely. <a href="/register">Register</a> or <a href="/login">sign in</a> when you are ready for your own data.'
        : 'Hello! Ask about UPI spending, your budget, or say <strong>help</strong> for ideas.',
    });
  }
  history.forEach(function (m) {
    var el = document.createElement('div');
    el.className = m.role === 'user' ? 'ai-msg-user' : 'ai-msg-bot';
    el.innerHTML = m.text;
    chat.appendChild(el);
  });
  chat.scrollTop = chat.scrollHeight;

  var suggestions = guest
    ? [
        'What is FinWise_AI and who is it for?',
        'How do I register or sign in?',
        'How do UPI and bank accounts work here?',
        'What are Report download and IST?',
        'help',
      ]
    : ['How much did I spend via UPI?', 'What is my balance this month?', 'help'];
  var sugHost = document.getElementById('ai-suggestions');
  suggestions.forEach(function (s) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'btn btn-sm rounded-pill spft-ai-suggestion-chip';
    b.textContent = s;
    b.addEventListener('click', function () {
      document.getElementById('ai-input').value = s;
      sendAIMessage();
    });
    sugHost.appendChild(b);
  });

  document.getElementById('ai-clear-history').addEventListener('click', function () {
    try {
      sessionStorage.removeItem(spftAiChatStorageKey());
    } catch (e) {}
    chat.innerHTML = '';
    history = [];
    var el = document.createElement('div');
    el.className = 'ai-msg-bot';
    el.innerHTML = guest
      ? 'Chat cleared. Ask anything about FinWise_AI — or open <a href="/register">Register</a> / <a href="/login">Login</a>.'
      : 'Chat cleared. How can I help?';
    chat.appendChild(el);
  });

  document.getElementById('ai-input').addEventListener('keypress', function (e) {
    if (e.key === 'Enter') {
      sendAIMessage();
    }
  });
}

function spftPersistAiChat(userHtml, botHtml) {
  try {
    var key = spftAiChatStorageKey();
    var raw = sessionStorage.getItem(key);
    var h = raw ? JSON.parse(raw) : [];
    h.push({ role: 'user', text: userHtml });
    h.push({ role: 'bot', text: botHtml });
    if (h.length > 40) h = h.slice(-40);
    sessionStorage.setItem(key, JSON.stringify(h));
  } catch (e) {}
}

function spftAppendTyping(chat) {
  var t = document.createElement('div');
  t.className = 'ai-msg-bot ai-typing';
  t.innerHTML = '<span class="spft-typing-dots"><span>.</span><span>.</span><span>.</span></span>';
  chat.appendChild(t);
  chat.scrollTop = chat.scrollHeight;
  return t;
}

// AI Message Handler
function sendAIMessage() {
  const input = document.getElementById('ai-input');
  const message = input.value.trim();
  if (!message) return;

  const chat = document.getElementById('ai-chat');
  
  const userMsg = document.createElement('div');
  userMsg.className = 'ai-msg-user';
  userMsg.textContent = message;
  chat.appendChild(userMsg);

  input.value = '';
  chat.scrollTop = chat.scrollHeight;

  processAICommand(message, chat);
}

function processAIGuestCommand(command, chat) {
  const lowerCmd = command.toLowerCase();
  let response = '';

  function finishBot(html) {
    var typing = chat.querySelector('.ai-typing');
    if (typing) typing.remove();
    const aiMsg = document.createElement('div');
    aiMsg.className = 'ai-msg-bot';
    aiMsg.innerHTML = html;
    chat.appendChild(aiMsg);
    chat.scrollTop = chat.scrollHeight;
    var lastUser = '';
    var nodes = chat.querySelectorAll('.ai-msg-user');
    if (nodes.length) lastUser = nodes[nodes.length - 1].textContent || '';
    spftPersistAiChat(lastUser, html);
  }

  if (
    lowerCmd.includes('what is') ||
    lowerCmd.includes('who is') ||
    lowerCmd.includes('about spft') ||
    lowerCmd === 'spft'
  ) {
    response =
      '<strong>FinWise_AI</strong> (FinWise_AI) is an India-first workspace: link multiple banks (IFSC catalog), use <strong>UPI-style</strong> pay &amp; receive, track budgets &amp; saving goals, export <strong>IST-aware HTML</strong> transaction reports, and use <strong>family</strong> roles with approvals for parents and children. <a href="/about">About FinWise_AI</a> · <a href="/register">Create account</a>';
  } else if (
    lowerCmd.includes('register') ||
    lowerCmd.includes('sign up') ||
    lowerCmd.includes('create account') ||
    lowerCmd.includes('new account')
  ) {
    response =
      'Use <a href="/register"><strong>Get Started / Register</strong></a> to create your profile. You can choose individual, parent, or child flows depending on how you use money at home. After sign-in, the <strong>+</strong> menu unlocks pay, reports, and the full assistant with your data.';
  } else if (
    lowerCmd.includes('login') ||
    lowerCmd.includes('sign in') ||
    lowerCmd.includes('signin')
  ) {
    response =
      'Open <a href="/login"><strong>Login</strong></a> with your email and password. Optional email OTP is available if your deployment enables it. Forgot password flows are on the login screen.';
  } else if (lowerCmd.includes('upi')) {
    response =
      'FinWise_AI links your <strong>Indian bank accounts</strong> and a verified <strong>VPA</strong> for UPI-style payments: pay, receive, QR, and history next to your ledger. You must <a href="/register">sign in</a> to link accounts — this public guide cannot read your personal UPI history.';
  } else if (
    lowerCmd.includes('bank') ||
    lowerCmd.includes('ifsc') ||
    lowerCmd.includes('account')
  ) {
    response =
      'Add accounts from a familiar <strong>IFSC</strong> catalog, set a <strong>primary</strong> bank for UPI defaults, and see balances together. Everything stays in your workspace after <a href="/login">login</a>.';
  } else if (
    lowerCmd.includes('report') ||
    lowerCmd.includes('html') ||
    lowerCmd.includes('export') ||
    lowerCmd.includes('ist') ||
    lowerCmd.includes('download')
  ) {
    response =
      '<strong>Report download</strong> builds branded <strong>HTML</strong> workbooks for a calendar month, full IST year, or custom book-date range — sort, filter, themes, frozen columns, and copy visible rows as <strong>TSV</strong> for Excel or your CA. Available after sign-in from the dashboard.';
  } else if (
    lowerCmd.includes('family') ||
    lowerCmd.includes('child') ||
    lowerCmd.includes('parent') ||
    lowerCmd.includes('approval')
  ) {
    response =
      'Parents can add <strong>child</strong> profiles, approvals, and limits; children get age-appropriate wording. Adults can stay on an <strong>individual</strong> profile without family screens. Configure after <a href="/register">registration</a>.';
  } else if (lowerCmd.includes('budget') || lowerCmd.includes('goal') || lowerCmd.includes('saving')) {
    response =
      '<strong>Budgets</strong> and <strong>saving goals</strong> use the same ledger as UPI and cash/card entries — nudges near your cap and progress on goals. Sign in to set yours.';
  } else if (
    lowerCmd.includes('balance') ||
    lowerCmd.includes('spend') ||
    lowerCmd.includes('transaction') ||
    lowerCmd.includes('how much')
  ) {
    response =
      'Personal totals and UPI insights need your <strong>signed-in</strong> account. <a href="/login">Sign in</a> — then ask the same assistant from the <strong>+</strong> menu for real numbers.';
  } else if (lowerCmd.includes('security') || lowerCmd.includes('2fa') || lowerCmd.includes('password')) {
    response =
      'FinWise_AI uses secure sessions, password hashing, and optional <strong>2FA</strong>. Sensitive fields can be masked in lists. Details: <a href="/support">Support</a> and in-app Security notes.';
  } else if (lowerCmd.includes('support') || lowerCmd.includes('help') || lowerCmd.includes('contact')) {
    response =
      'Browse <a href="/support">Support</a> for workflows, or <a href="/about">About FinWise_AI</a> for the full picture. Shortcuts: <strong>UPI &amp; banks</strong>, <strong>reports</strong>, <strong>family</strong>, <strong>register</strong>, <strong>login</strong>.';
  } else if (lowerCmd.includes('map') || lowerCmd.includes('location')) {
    response =
      'Optional <strong>map</strong> notes on spends are available after login for supported flows — see Support for privacy expectations.';
  } else {
    response =
      'I can explain FinWise_AI features (UPI, banks, reports, family, goals). Try: <strong>What is FinWise_AI?</strong> · <strong>How do I register?</strong> · <strong>UPI</strong> · <strong>Report download</strong>. Or read <a href="/about">About</a> and <a href="/support">Support</a>.';
  }

  var t3 = spftAppendTyping(chat);
  window.setTimeout(function () {
    t3.remove();
    finishBot(response.replace(/\n/g, '<br>'));
  }, 420);
}

// Process AI Commands
function processAICommand(command, chat) {
  if (spftIsAiGuestMode()) {
    processAIGuestCommand(command, chat);
    return;
  }

  const lowerCmd = command.toLowerCase();
  let response = '';

  function finishBot(html) {
    var typing = chat.querySelector('.ai-typing');
    if (typing) typing.remove();
    const aiMsg = document.createElement('div');
    aiMsg.className = 'ai-msg-bot';
    aiMsg.innerHTML = html;
    chat.appendChild(aiMsg);
    chat.scrollTop = chat.scrollHeight;
    var lastUser = '';
    var nodes = chat.querySelectorAll('.ai-msg-user');
    if (nodes.length) lastUser = nodes[nodes.length - 1].textContent || '';
    spftPersistAiChat(lastUser, html);
  }

  if (lowerCmd.includes('upi')) {
    var typingEl = spftAppendTyping(chat);
    fetch('/api/ai/upi?q=' + encodeURIComponent(command), { credentials: 'same-origin' })
      .then(function (r) {
        return r.json();
      })
      .then(function (data) {
        typingEl.remove();
        var text = data && data.reply ? data.reply : 'No UPI data.';
        finishBot(text.replace(/\n/g, '<br>'));
      })
      .catch(function () {
        typingEl.remove();
        finishBot('Could not load UPI summary. Try again.');
      });
    return;
  }

  if (lowerCmd.includes('balance') || lowerCmd.includes('net worth')) {
    var t2 = spftAppendTyping(chat);
    fetch('/api/transactions', { credentials: 'same-origin' })
      .then(function (r) {
        return r.json();
      })
      .then(function (rows) {
        t2.remove();
        if (!Array.isArray(rows)) {
          finishBot('No transaction data available.');
          return;
        }
        var now = new Date();
        var ym = now.getFullYear() + '-' + String(now.getMonth() + 1).padStart(2, '0');
        var inc = 0;
        var exp = 0;
        rows.forEach(function (tx) {
          if (!tx.date || tx.date.slice(0, 7) !== ym) return;
          if (tx.type === 'income') inc += Number(tx.amount) || 0;
          if (tx.type === 'expense') exp += Number(tx.amount) || 0;
        });
        var net = inc - exp;
        finishBot(
          'This month (approx. from your ledger): <strong>Income</strong> ₹' +
            inc.toLocaleString('en-IN') +
            '</strong>, <strong>Expenses</strong> ₹' +
            exp.toLocaleString('en-IN') +
            '. <strong>Net</strong> ₹' +
            net.toLocaleString('en-IN') +
            '.'
        );
      })
      .catch(function () {
        t2.remove();
        finishBot('Could not calculate balance. Open your dashboard for full detail.');
      });
    return;
  }

  // Voice command patterns
  if (lowerCmd.includes('add expense') || lowerCmd.includes('add transaction')) {
    const amountMatch = command.match(/₹?(\d+)/);
    const categoryMatch = command.match(/(food|transport|entertainment|shopping|bills|other)/i);
    
    if (amountMatch) {
      const amount = amountMatch[1];
      const category = categoryMatch ? categoryMatch[1] : 'other';
      response = `I'll help you add an expense of ₹${amount} for ${category}. Please use the transaction form on the dashboard to complete this.`;
    } else {
      response = 'I can help you add an expense. Please specify the amount, for example: "Add expense ₹500 Food"';
    }
  } else if (lowerCmd.includes('today') && (lowerCmd.includes('spending') || lowerCmd.includes('expense'))) {
    response = 'To see today\'s spending, check your dashboard. I can help you analyze your spending patterns if you need insights.';
  } else if (lowerCmd.includes('budget') || lowerCmd.includes('limit')) {
    response = 'Your budget information is available on the dashboard. Would you like me to help you set up a new budget or analyze your current spending?';
  } else if (lowerCmd.includes('export') || lowerCmd.includes('download')) {
    response = 'Open Report download (sidebar, dashboard quick action, or + menu) to pick month, year, or custom dates, then download the HTML sheet — use Copy visible (TSV) inside it for spreadsheets.';
  } else if (lowerCmd.includes('help')) {
    response = 'I can help you with:\n- Adding transactions\n- Checking spending\n- Budget management\n- Exporting data\n- Financial insights\n\nTry asking: "Show today\'s spending" or "Add expense ₹500 Food"';
  } else {
    response =
      'I understand you\'re asking about: "' +
      command +
      '". Try <strong>UPI spending</strong>, <strong>balance</strong>, or <strong>help</strong>.';
  }

  var t3 = spftAppendTyping(chat);
  window.setTimeout(function () {
    t3.remove();
    finishBot(response.replace(/\n/g, '<br>'));
  }, 520);
}

// Currency Conversion
function initCurrencyConversion() {
  const currencySelects = document.querySelectorAll('[data-currency-convert]');
  currencySelects.forEach(select => {
    select.addEventListener('change', function() {
      convertDisplayedCurrency(this.value);
    });
  });
}

async function convertDisplayedCurrency(targetCurrency) {
  const amounts = document.querySelectorAll('[data-amount]');
  const baseCurrency = 'INR'; // Default base currency

  try {
    const response = await fetch('/api/currency/convert', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        amount: 1,
        from_currency: baseCurrency,
        to_currency: targetCurrency
      })
    });

    if (response.ok) {
      const data = await response.json();
      const rate = data.exchange_rate;

      amounts.forEach(el => {
        const originalAmount = parseFloat(el.getAttribute('data-amount'));
        const converted = originalAmount * rate;
        const symbol = getCurrencySymbol(targetCurrency);
        el.textContent = `${symbol}${converted.toFixed(2)}`;
      });
    }
  } catch (error) {
    console.error('Currency conversion error:', error);
  }
}

function getCurrencySymbol(currency) {
  const symbols = {
    'INR': '₹',
    'USD': '$',
    'EUR': '€',
    'GBP': '£'
  };
  return symbols[currency] || currency;
}

// Location Capture
function initLocationCapture() {
  const locationInputs = document.querySelectorAll('[data-location-capture]');
  
  function setLocationBtnIdle(btn) {
    btn.classList.remove('is-loading', 'is-success');
    btn.disabled = false;
    btn.removeAttribute('aria-busy');
    btn.innerHTML =
      '<span class="spft-loc-icon" aria-hidden="true">📍</span><span>Get location</span>';
  }

  function setLocationBtnLoading(btn) {
    btn.classList.remove('is-success');
    btn.classList.add('is-loading');
    btn.disabled = true;
    btn.setAttribute('aria-busy', 'true');
    btn.innerHTML =
      '<span class="spinner-border spinner-border-sm text-primary" role="status" aria-hidden="true"></span><span>Finding you…</span>';
  }

  function setLocationBtnSuccess(btn) {
    btn.classList.remove('is-loading');
    btn.classList.add('is-success');
    btn.disabled = false;
    btn.removeAttribute('aria-busy');
    btn.innerHTML =
      '<span class="spft-loc-icon" aria-hidden="true">✓</span><span>Location added</span>';
  }

  locationInputs.forEach(function (input) {
    const captureBtn = document.createElement('button');
    captureBtn.type = 'button';
    captureBtn.className = 'spft-location-capture-btn';
    captureBtn.setAttribute('aria-label', 'Use device location to fill address');
    setLocationBtnIdle(captureBtn);

    captureBtn.addEventListener('click', function () {
      if (!navigator.geolocation) {
        alert('Geolocation is not supported by your browser.');
        return;
      }
      setLocationBtnLoading(captureBtn);

        navigator.geolocation.getCurrentPosition(
        function (position) {
            const lat = position.coords.latitude;
            const lng = position.coords.longitude;
            
            const latInput = input.form.querySelector('[name="location_lat"]');
            const lngInput = input.form.querySelector('[name="location_lng"]');
            
            if (latInput) latInput.value = lat;
            if (lngInput) lngInput.value = lng;
            
          reverseGeocode(lat, lng, input)
            .then(function () {
              setLocationBtnSuccess(captureBtn);
            })
            .catch(function () {
              setLocationBtnSuccess(captureBtn);
            });
        },
        function (error) {
          setLocationBtnIdle(captureBtn);
            alert('Unable to get your location. Please enter it manually.');
            console.error('Geolocation error:', error);
        },
        { enableHighAccuracy: false, timeout: 15000, maximumAge: 120000 }
        );
    });
    
    input.parentElement.appendChild(captureBtn);
  });
}

/** Reverse geocode: tries /api/geocode/reverse (Google when configured server-side), then Nominatim. */
async function reverseGeocode(lat, lng, locationContext) {
  const formEl =
    locationContext && locationContext.form
      ? locationContext.form
      : locationContext && locationContext.querySelector
        ? locationContext
        : null;
  let address = '';

  try {
    const r = await fetch('/api/geocode/reverse', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ lat: lat, lng: lng }),
      credentials: 'same-origin',
    });
    if (r.ok) {
      const data = await r.json();
      if (data.ok && data.address) {
        address = String(data.address);
      }
    }
  } catch (err) {
    console.warn('Server reverse geocode:', err);
  }

  if (!address) {
  try {
    const response = await fetch(
      `https://nominatim.openstreetmap.org/reverse?lat=${lat}&lon=${lng}&format=json`,
      {
        headers: {
            'User-Agent': 'SPFT App',
          },
      }
    );
    
    if (response.ok) {
      const data = await response.json();
        address = data.display_name || `${lat}, ${lng}`;
    }
  } catch (error) {
    console.error('Reverse geocoding error:', error);
  }
  }

  if (!address) {
    address = `${lat}, ${lng}`;
  }

  if (!formEl) return;

  const addressInput = formEl.querySelector('[name="location_address"]');
  if (addressInput) {
    addressInput.value = address;
  }
}

/**
 * Before POST, optionally capture geolocation and fill location_* fields (dashboard + UPI).
 */
function initAutoLocationOnTransactionSubmit() {
  document.querySelectorAll('form[data-spft-auto-location]').forEach(function (form) {
    var optIn = form.querySelector('[data-spft-location-opt-in]');
    var forceLocation = form.getAttribute('data-spft-force-location') === '1';
    if (!optIn && !forceLocation) return;

    form.addEventListener(
      'submit',
      function (e) {
        if (form.getAttribute('data-spft-loc-pass') === '1') {
          form.removeAttribute('data-spft-loc-pass');
          return;
        }

        if (optIn && !optIn.checked) {
          var la = form.querySelector('[name="location_lat"]');
          var ln = form.querySelector('[name="location_lng"]');
          if (la) la.value = '';
          if (ln) ln.value = '';
          return;
        }

        if (!navigator.geolocation) {
          if (forceLocation) {
            alert('Location permission is required for child account transactions.');
            return;
          }
          return;
        }

        e.preventDefault();

        navigator.geolocation.getCurrentPosition(
          function (pos) {
            var lat = pos.coords.latitude;
            var lng = pos.coords.longitude;
            var latInput = form.querySelector('[name="location_lat"]');
            var lngInput = form.querySelector('[name="location_lng"]');
            if (latInput) latInput.value = String(lat);
            if (lngInput) lngInput.value = String(lng);

            var addrField = form.querySelector('[name="location_address"]');
            reverseGeocode(lat, lng, addrField || form).finally(function () {
              form.setAttribute('data-spft-loc-pass', '1');
              if (typeof form.requestSubmit === 'function') {
                form.requestSubmit();
              } else {
                form.submit();
              }
            });
          },
          function () {
            if (forceLocation) {
              alert('Location is required for child account transactions. Please allow location access and try again.');
              return;
            }
            form.setAttribute('data-spft-loc-pass', '1');
            if (typeof form.requestSubmit === 'function') {
              form.requestSubmit();
            } else {
              form.submit();
            }
          },
          { timeout: 15000, maximumAge: 120000, enableHighAccuracy: false }
        );
      },
      true
    );
  });
}

/**
 * Child accounts: require device location to be available before using the app for
 * payments and money actions. Shows a blocking modal until geolocation succeeds.
 * Skipped in parent "view child" mode (no data-spft-child-loc-guard on body).
 */
function initSpftChildLocationGuard() {
  var body = document.body;
  if (!body || body.getAttribute('data-spft-child-loc-guard') !== '1') return;
  var modalEl = document.getElementById('spftChildLocationRequiredModal');
  if (!modalEl || typeof bootstrap === 'undefined' || !bootstrap.Modal) return;

  var detailEl = document.getElementById('spftChildLocationModalBody');
  var retryBtn = document.getElementById('spftChildLocationRetryBtn');
  var modalInstance = null;
  var lastPassiveCheck = 0;
  var passiveThrottleMs = 7000;
  var geoOpts = { enableHighAccuracy: false, timeout: 14000, maximumAge: 0 };
  var pingTimer = null;

  function postChildLocationPing(status) {
    fetch('/api/child/location_ping', {
      method: 'POST',
      credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ status: status || 'unknown' }),
    }).catch(function () {});
  }

  function startChildLocationPingInterval() {
    if (pingTimer) clearInterval(pingTimer);
    pingTimer = setInterval(function () {
      if (document.documentElement.getAttribute('data-spft-child-loc-ok') === '1') {
        postChildLocationPing('on');
      }
    }, 45000);
  }

  function stopChildLocationPingInterval() {
    if (pingTimer) {
      clearInterval(pingTimer);
      pingTimer = null;
    }
  }

  function getModal() {
    if (!modalInstance) {
      modalInstance = new bootstrap.Modal(modalEl, { backdrop: 'static', keyboard: false });
      modalEl.addEventListener('shown.bs.modal', function () {
        var backs = document.getElementsByClassName('modal-backdrop');
        for (var i = 0; i < backs.length; i++) {
          backs[i].style.zIndex = '11990';
        }
      });
    }
    return modalInstance;
  }

  function setDetail(text) {
    if (!detailEl) return;
    var s = (text || '').trim();
    detailEl.textContent = s;
    detailEl.classList.toggle('d-none', !s);
  }

  function markOk(ok) {
    if (ok) {
      document.documentElement.setAttribute('data-spft-child-loc-ok', '1');
    } else {
      document.documentElement.removeAttribute('data-spft-child-loc-ok');
    }
  }

  function hideModal() {
    var inst = bootstrap.Modal.getInstance(modalEl);
    if (inst) inst.hide();
  }

  function failMessage(err) {
    var code = err && typeof err.code === 'number' ? err.code : 0;
    if (code === 1) {
      return 'FinWise_AI still can’t use your location. Open your phone or tablet settings, turn Location on, and tap “Allow” if FinWise_AI asks. Then tap the big button below.';
    }
    return 'We couldn’t get your location this time. Go somewhere with a better signal, check that Location is on, then tap the big button below.';
  }

  function verifyLocation(opts) {
    opts = opts || {};
    var force = !!opts.force;
    var fromRetry = !!opts.fromRetry;
    var now = Date.now();
    var wasOk = document.documentElement.getAttribute('data-spft-child-loc-ok') === '1';

    if (!force) {
      if (now - lastPassiveCheck < passiveThrottleMs) return;
      if (wasOk) {
        lastPassiveCheck = Date.now();
        navigator.geolocation.getCurrentPosition(
          function () {
            postChildLocationPing('on');
          },
          function (err) {
            markOk(false);
            stopChildLocationPingInterval();
            postChildLocationPing(err && err.code === 1 ? 'denied' : 'unavailable');
            setDetail(failMessage(err));
            getModal().show();
          },
          geoOpts
        );
        return;
      }
      return verifyLocation({ force: true, fromRetry: false });
    }

    lastPassiveCheck = Date.now();

    if (!navigator.geolocation) {
      markOk(false);
      stopChildLocationPingInterval();
      postChildLocationPing('unavailable');
      setDetail('This device can’t share location here. Try another phone or tablet, or ask a parent to help.');
      getModal().show();
      return;
    }

    if (fromRetry) {
      setDetail('One moment — we’re checking your location…');
      getModal().show();
    }

    navigator.geolocation.getCurrentPosition(
      function () {
        markOk(true);
        setDetail('');
        hideModal();
        postChildLocationPing('on');
        startChildLocationPingInterval();
      },
      function (err) {
        markOk(false);
        stopChildLocationPingInterval();
        postChildLocationPing(err && err.code === 1 ? 'denied' : 'unavailable');
        setDetail(failMessage(err));
        getModal().show();
      },
      geoOpts
    );
  }

  if (retryBtn) {
    retryBtn.addEventListener('click', function () {
      lastPassiveCheck = 0;
      verifyLocation({ force: true, fromRetry: true });
    });
  }

  document.addEventListener('visibilitychange', function () {
    if (document.visibilityState === 'visible') {
      verifyLocation({ force: false });
    }
  });

  window.addEventListener('pageshow', function (ev) {
    if (ev.persisted) {
      lastPassiveCheck = 0;
      verifyLocation({ force: true });
    }
  });

  verifyLocation({ force: true });
}

// Voice Command Support
let recognition = null;

function initVoiceCommands() {
  if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
    recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = 'en-IN';

    recognition.onresult = function(event) {
      const command = event.results[0][0].transcript;
      processVoiceCommand(command);
    };

    recognition.onerror = function(event) {
      console.error('Speech recognition error:', event.error);
    };
  }
}

function startVoiceCommand() {
  if (recognition) {
    recognition.start();
    return true;
  } else {
    alert('Voice recognition is not supported in your browser.');
    return false;
  }
}

function processVoiceCommand(command) {
  const lower = (command || '').toLowerCase();
  if (lower.includes('upi') && (lower.includes('spend') || lower.includes('payment'))) {
    openAIAssistant();
    setTimeout(function () {
      var inp = document.getElementById('ai-input');
      if (inp) {
        inp.value = 'Show my UPI spending';
        sendAIMessage();
      }
    }, 450);
    return;
  }
  if (lower.includes('balance')) {
    openAIAssistant();
    setTimeout(function () {
      var inp = document.getElementById('ai-input');
      if (inp) {
        inp.value = 'What is my balance?';
        sendAIMessage();
      }
    }, 450);
    return;
  }
  const aiInput = document.getElementById('ai-input');
  if (aiInput) {
    aiInput.value = command;
    sendAIMessage();
  } else {
    openAIAssistant();
    setTimeout(function () {
      var el = document.getElementById('ai-input');
      if (el) {
        el.value = command;
      sendAIMessage();
      }
    }, 500);
  }
}

// Export function for voice button
window.startVoiceCommand = startVoiceCommand;
window.initVoiceCommands = initVoiceCommands;

// Initialize voice commands on page load
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initVoiceCommands);
} else {
  initVoiceCommands();
}

// WebSocket Support
let socket = null;

function initWebSocket() {
  if (typeof io === 'undefined' || socket) {
    return;
  }
    socket = io();
    
    socket.on('connect', function() {
      console.log('WebSocket connected');
    });
    
    socket.on('new_approval_request', function(data) {
      showNotification('New Approval Request', data.message, 'warning');
    });
    
    socket.on('approval_update', function(data) {
      showNotification('Approval Update', data.message, data.status === 'approved' ? 'success' : 'info');
      // Reload page after 2 seconds to show updated status
      setTimeout(() => {
        if (window.location.pathname.includes('approvals')) {
          window.location.reload();
        }
      }, 2000);
    });

    socket.on('app_notification', function(data) {
      var t = data.title || 'FinWise_AI';
      var m = data.body || '';
      var ty = (data.category === 'upi') ? 'success' : 'info';
      showNotification(t, m, ty);
      spftBumpNotifBadge();
    });

    socket.on('upi_payment_update', function(data) {
      var st = (data && data.status) || 'updated';
      showNotification('UPI update', 'Transaction ' + (data.transaction_id || '') + ': ' + st, st === 'success' ? 'success' : 'warning');
      setTimeout(function() {
        if (window.location.pathname.includes('dashboard') || window.location.pathname.includes('upi')) {
          window.location.reload();
        }
      }, 1500);
    });
    
    socket.on('disconnect', function() {
      console.log('WebSocket disconnected');
    });
}

function showNotification(title, message, type) {
  const alertDiv = document.createElement('div');
  alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
  alertDiv.style.top = '80px';
  alertDiv.style.right = '20px';
  alertDiv.style.zIndex = '9999';
  alertDiv.style.minWidth = '300px';
  alertDiv.innerHTML = `
    <strong>${title}</strong><br>
    ${message}
    <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
  `;
  document.body.appendChild(alertDiv);
  
  // Auto-dismiss after 5 seconds
  setTimeout(() => {
    alertDiv.remove();
  }, 5000);
}

function tryInitSpftSocket() {
  if (typeof io === 'undefined') return;
  initWebSocket();
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', tryInitSpftSocket);
} else {
  tryInitSpftSocket();
}
