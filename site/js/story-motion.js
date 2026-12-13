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
  // Also the year screen, the three instruments, the old story's title and its map screen.
  var SCREENS = '.tr-year, .tr-case, .tr-one, .tr-deaths, .tr-after, .tr-count, #front .tr-screen, section#title, section.map-screen';
  var NUMS = '.tr-huge, .two-n';
  var RISE_GAPS = [0, 130, 240, 330, 400, 460, 510];   // ms: each part a little after the last, gaps closing
  var PAPER_GAP = 450;     // ms between the two pieces of paper on the Indore screen
  var PAPER_LAND = 700;    // ms for one to land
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
    // Indore: the news clipping lands, then the government's row; the numbers wait for both.
    var hold = 0, pair = scr.querySelector('.case-pair');
    if (pair) {
      var pairAt = +(pair.getAttribute('data-sm-at') || 0), cuts = pair.querySelectorAll('.case-cut');
      for (var c = 0; c < cuts.length; c++) cuts[c].style.transitionDelay = (pairAt + 150 + c * PAPER_GAP) + 'ms';
      hold = pairAt + 150 + (cuts.length - 1) * PAPER_GAP + PAPER_LAND;
      var ring = pair.querySelector('.case-ring');
      if (ring) ring.style.transitionDelay = (hold + CLIMB + RED_AFTER + 200) + 'ms';
    }
    // Plain numbers climb as their line arrives; red ones wait for them to land.
    var nums = scr.querySelectorAll(NUMS), reds = [];
    for (var j = 0; j < nums.length; j++) {
      var part = nums[j];
      while (part.parentElement && part.parentElement !== scr) part = part.parentElement;
      var d = Math.max(+(part.getAttribute('data-sm-at') || 0) + 150, hold);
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

  // ---- The old story's screens (.screen): js/site.js brings each direct part in as it is seen.
  // Where a part holds several blocks (a list, a quote and its source, a row of numbers), its
  // blocks follow it one after another, so every screen comes in piece by piece.
  function subStagger() {
    var parts = document.querySelectorAll('section.screen > [data-reveal]');
    for (var i = 0; i < parts.length; i++) {
      var p = parts[i], kids = p.children;
      if (p.tagName === 'FIGURE' || kids.length < 2) continue;   // charts have their own motion
      var base = parseFloat(p.style.transitionDelay) || 0;
      for (var k = 0; k < kids.length && k < 14; k++) {
        if (kids[k].tagName === 'TEMPLATE') continue;
        kids[k].classList.add('sm-sub');
        kids[k].style.transitionDelay = Math.round(base + 120 + Math.min(k, 9) * 70) + 'ms';
      }
    }
  }

  // ---- The opening screen: alive the moment the page loads. The headline arrives line by line,
  // then the label, the sentence and the cue (story-motion.css), over faint red points that
  // appear and ring out across the dark, like outbreaks being noticed. The points stop while
  // the screen is out of view.
  function openTitle() {
    var t = document.querySelector('.tr-title');
    if (!t) return;
    var h = t.querySelector('.tr-claim');
    if (h && !h.querySelector('.sm-w')) {
      var walker = document.createTreeWalker(h, NodeFilter.SHOW_TEXT, null), texts = [], n;
      while ((n = walker.nextNode())) texts.push(n);
      texts.forEach(function (node) {
        var frag = document.createDocumentFragment();
        node.textContent.split(/(\s+)/).forEach(function (w) {
          if (!w) return;
          if (/^\s+$/.test(w)) { frag.appendChild(document.createTextNode(w)); return; }
          var o = document.createElement('span');
          o.className = 'sm-w';
          o.textContent = w;
          frag.appendChild(o);
        });
        node.parentNode.replaceChild(frag, node);
      });
      // One line after another: words on the same line share a start, a hair apart.
      var words = h.querySelectorAll('.sm-w'), top = null, line = -1, inLine = 0;
      for (var i = 0; i < words.length; i++) {
        var y = words[i].offsetTop;
        if (top === null || Math.abs(y - top) > 4) { top = y; line++; inLine = 0; }
        words[i].style.animationDelay = (120 + line * 170 + inLine * 22) + 'ms';
        inLine++;
      }
    }
    t.classList.add('sm-open');
    // the points
    var box = document.createElement('div');
    box.className = 'sm-pings';
    box.setAttribute('aria-hidden', 'true');
    function place(el) { el.style.left = (4 + Math.random() * 92) + '%'; el.style.top = (6 + Math.random() * 88) + '%'; }
    for (var p = 0; p < 11; p++) {
      var dot = document.createElement('i');
      dot.className = 'sm-ping';
      place(dot);
      dot.style.animationDelay = (0.6 + p * 0.47 + Math.random() * 0.3).toFixed(2) + 's';
      dot.addEventListener('animationiteration', function (e) { if (e.target === e.currentTarget) place(e.currentTarget); });
      box.appendChild(dot);
    }
    t.insertBefore(box, t.firstChild);
    var io = new IntersectionObserver(function (entries) {
      box.classList.toggle('sm-paused', !entries[entries.length - 1].isIntersecting);
    });
    io.observe(t);
  }

  function ready() {
    openTitle();
    var screens = document.querySelectorAll(SCREENS);
    for (var s = 0; s < screens.length; s++) armScreen(screens[s]);
    // The lists are filled once the data arrives, so look again a little later (it is cheap and idempotent).
    subStagger();
    setTimeout(subStagger, 1500);
    setTimeout(subStagger, 4000);
    window.addEventListener('load', subStagger);
    arm(document.getElementById('years-chart'));
    var plots = document.querySelectorAll('.ba-plot');
    for (var i = 0; i < plots.length; i++) arm(plots[i]);
    arm(document.getElementById('slow-list'));
    arm(document.getElementById('waited-chart'));
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ready);
  else ready();
})();
