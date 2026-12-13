/*
  Lag Phase story page: extra motion by the Animations chat. Load after story.js.

  Two things. (1) The Two records screens at the top of the page: parts come up one after
  another and big numbers climb, the first time each screen is seen (see below).
  (2) The bars that the page's own motion does not already grow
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

  // ---- The Two records screens on the front page (index.html: .tr-case, .tr-one, .tr-deaths,
  // .tr-after, .tr-count; js/front.js fills their numbers). The first time a screen is seen,
  // its label, number, sentence and links come up one after another, and its big numbers
  // climb from zero to the value front.js wrote. A red number (what the government's record
  // holds, or lacks) climbs last, after the others have landed, so the gap is seen opening.
  // Each number ends on front.js's own text, character for character.
  var SCREENS = '.tr-case, .tr-one, .tr-deaths, .tr-after, .tr-count';
  var NUMS = '.tr-huge, .two-n';
  var RISE_GAPS = [0, 110, 200, 270, 330, 380, 420];   // ms: each part a little after the last, gaps closing
  var CLIMB = 1100;        // ms for a number to climb
  var RED_AFTER = 250;     // ms after the other numbers land before a red one starts
  var RED_CLIMB = 900;

  function isRed(n) { return n.classList.contains('red') || !!(n.parentElement && n.parentElement.closest('.red')); }

  // Waits until front.js has written a number into el (it starts as an ellipsis).
  function whenFilled(el, fn) {
    if (/\d/.test(el.textContent)) { fn(); return; }
    var mo = new MutationObserver(function () {
      if (!/\d/.test(el.textContent)) return;
      mo.disconnect();
      fn();
    });
    mo.observe(el, { childList: true, characterData: true, subtree: true });
  }

  function climb(el, delay, dur) {
    whenFilled(el, function () {
      var final = el.textContent;
      var m = /^(\D*?)([\d,]+)(.*)$/.exec(final);
      var to = m ? +m[2].replace(/,/g, '') : NaN;
      if (!(to > 0)) return;   // nothing to climb (a dash, or zero)
      var fmt = function (v) { return m[1] + v.toLocaleString('en-IN') + m[3]; };
      el.textContent = fmt(0);
      setTimeout(function () {
        var t0 = null;
        function step(t) {
          if (t0 == null) t0 = t;
          var p = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - p, 3);   // fast, then settling
          if (p < 1) { el.textContent = fmt(Math.round(to * e)); requestAnimationFrame(step); }
          else el.textContent = final;   // front.js's own text, exactly
        }
        requestAnimationFrame(step);
      }, delay);
    });
  }

  function showScreen(scr) {
    var parts = scr.children, at = 0, lastPlain = 0;
    for (var i = 0; i < parts.length; i++) {
      at += RISE_GAPS[Math.min(i, RISE_GAPS.length - 1)] - (i ? RISE_GAPS[Math.min(i - 1, RISE_GAPS.length - 1)] : 0);
      parts[i].style.transitionDelay = at + 'ms';
      parts[i].setAttribute('data-sm-at', at);
    }
    // Plain numbers climb as their line arrives; red ones wait for them to land.
    var nums = scr.querySelectorAll(NUMS), reds = [];
    for (var j = 0; j < nums.length; j++) {
      var part = nums[j];
      while (part.parentElement && part.parentElement !== scr) part = part.parentElement;
      var d = +(part.getAttribute('data-sm-at') || 0) + 150;
      if (isRed(nums[j])) { reds.push([nums[j], d]); continue; }
      climb(nums[j], d, CLIMB);
      lastPlain = Math.max(lastPlain, d + CLIMB);
    }
    for (var k = 0; k < reds.length; k++) climb(reds[k][0], Math.max(reds[k][1], lastPlain + RED_AFTER), RED_CLIMB);
    requestAnimationFrame(function () {
      requestAnimationFrame(function () { scr.classList.add('sm-in'); });
    });
  }

  function armScreen(scr) {
    scr.classList.add('sm-screen');
    var io = new IntersectionObserver(function (entries) {
      if (!entries[entries.length - 1].isIntersecting) return;
      io.disconnect();
      showScreen(scr);
    }, { threshold: 0.3 });
    io.observe(scr);
  }

  function ready() {
    var screens = document.querySelectorAll(SCREENS);
    for (var s = 0; s < screens.length; s++) armScreen(screens[s]);
    arm(document.getElementById('years-chart'));
    var plots = document.querySelectorAll('.ba-plot');
    for (var i = 0; i < plots.length; i++) arm(plots[i]);
    arm(document.getElementById('slow-list'));
    arm(document.getElementById('waited-chart'));
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ready);
  else ready();
})();
