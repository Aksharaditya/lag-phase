/*
  Lag Phase story page: extra motion by the Animations chat. Load after story.js.

  One thing only: the bars of the two year charts grow into place the first
  time each chart comes into view, one after another, so the change over the
  years is seen happening rather than all at once. Off for reduced motion.

  Needs these to stay as they are (story.js and index.html):
    #years-chart with .b-late and .b-on (its bars, drawn as paths)
    .ba-plot with rect.before, rect.since, line.cut and its text labels
*/
(function () {
  'use strict';

  var reduce = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  if (reduce || !('IntersectionObserver' in window)) return;

  document.documentElement.classList.add('lp-sm');

  var BARS = '.b-late, .b-on, rect.before, rect.since';
  var GROW = 900;          // ms for one bar to grow (matches story-motion.css)
  var LEAD = 250;          // ms before the first bar, while the screen finishes fading in
  var SPREAD = 700;        // ms over which the start of every bar is spread

  // Each bar starts a little after the one before it, in the order they are drawn.
  function start(box) {
    var bars = box.querySelectorAll(BARS);
    var step = bars.length > 1 ? Math.min(45, SPREAD / (bars.length - 1)) : 0;
    for (var i = 0; i < bars.length; i++) bars[i].style.transitionDelay = Math.round(LEAD + i * step) + 'ms';
    box.style.setProperty('--sm-after', Math.round(LEAD + (bars.length - 1) * step + GROW * 0.6) + 'ms');
    // Two frames, so the folded state is painted before the bars are let go.
    requestAnimationFrame(function () {
      requestAnimationFrame(function () { box.classList.add('sm-in'); });
    });
  }

  // When the chart is drawn after it is already in view, wait for its bars.
  function whenDrawn(box, fn) {
    if (box.querySelector(BARS)) { fn(); return; }
    var mo = new MutationObserver(function () {
      if (!box.querySelector(BARS)) return;
      mo.disconnect();
      fn();
    });
    mo.observe(box, { childList: true, subtree: true });
  }

  function arm(box) {
    if (!box) return;
    box.classList.add('sm-wait');
    var io = new IntersectionObserver(function (entries) {
      if (!entries[entries.length - 1].isIntersecting) return;
      io.disconnect();
      whenDrawn(box, function () { start(box); });
    }, { threshold: 0.35 });
    io.observe(box);
  }

  function ready() {
    arm(document.getElementById('years-chart'));
    var plots = document.querySelectorAll('.ba-plot');
    for (var i = 0; i < plots.length; i++) arm(plots[i]);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ready);
  else ready();
})();
