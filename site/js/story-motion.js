/*
  Lag Phase story page: extra motion by the Animations chat. Load after story.js.

  One thing only: the bars that the page's own motion does not already grow
  (the year-by-year chart, the before-and-after chart, the slowest states and
  the longer-it-waited chart)
  grow into place, one after another, the first time each comes into view, so
  a ranking or a change over the years is seen happening rather than all at once.
  The same curve and timing as the page's other bars (story.css: --ease, 1.2s,
  0.4s in). Runs once per chart, never loops, and is off for reduced motion.

  Needs these to stay as they are (story.js and index.html):
    #years-chart with .b-late and .b-on (its bars, drawn as paths)
    .ba-plot with rect.before, rect.since, line.cut and its text labels
    #slow-list with .track span (each row's bar)
    #waited-chart with .step-bar (anchored to the bottom) and .step-v (its value)
*/
(function () {
  'use strict';

  var reduce = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  if (reduce || !('IntersectionObserver' in window)) return;

  document.documentElement.classList.add('lp-sm');

  var BARS = '.b-late, .b-on, rect.before, rect.since, .track span, .step-bar';
  var GROW = 1200;         // ms for one bar to grow (story-motion.css, and story.css's own bars)
  var LEAD = 400;          // ms before the first bar, while the screen finishes fading in
  var SPREAD = 700;        // ms over which the starts of a long run of bars are spread
  var STEP = 60;           // ms between bars in a short run

  // Each bar starts a little after the one before it, in the order they are drawn.
  function start(box) {
    var bars = box.querySelectorAll(BARS);
    var step = bars.length > 1 ? Math.min(STEP, SPREAD / (bars.length - 1)) : 0;
    for (var i = 0; i < bars.length; i++) bars[i].style.transitionDelay = Math.round(LEAD + i * step) + 'ms';
    box.style.setProperty('--sm-after', Math.round(LEAD + (bars.length - 1) * step + GROW * 0.5) + 'ms');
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
    arm(document.getElementById('slow-list'));
    arm(document.getElementById('waited-chart'));
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ready);
  else ready();
})();
