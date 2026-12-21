/**
 * Rotate Hinglish slogans in FinWise_AI footer (non-blocking).
 */
(function () {
  "use strict";
  var el = document.querySelector("[data-spft-hinglish]");
  if (!el) return;

  var lines = [
    "Paisa sambhalo, future banao!",
    "Smart bano, savings badhao!",
    "Apni finance journey ko next level pe le jao!",
    "Bharat ke liye smart savings — aur discipline! 💪",
  ];
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  var i = 0;
  el.style.transition = "opacity 0.22s ease";

  setInterval(function () {
    i = (i + 1) % lines.length;
    el.style.opacity = "0";
    setTimeout(function () {
      el.textContent = lines[i];
      el.style.opacity = "1";
    }, 220);
  }, 4500);
})();
