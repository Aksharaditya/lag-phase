/* Lag Phase: the story page (index.html).
   All the words are in index.html. This file only fills in numbers from site/data/ and draws the year chart. */
(function () {
  'use strict';
  var LP = window.LP;
  if (!LP) return;

  function safe(fn) {
    try { fn(); } catch (e) { if (window.console) console.warn(e); }
  }
  function slot(node, name) { return node.querySelector('[data-k="' + name + '"]'); }
  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (ch) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[ch];
    });
  }

  /* ---------- the split bar: on time against late, by count ---------- */
  function splitBar(s) {
    var bar = document.getElementById('split-bar');
    var on = LP.get(s, 'all.on_time'), late = LP.get(s, 'all.late');
    if (!bar || !LP.isNum(on) || !LP.isNum(late)) { if (bar) bar.hidden = true; return; }
    bar.querySelector('.seg-on').style.flexGrow = on;
    bar.querySelector('.seg-late').style.flexGrow = late;
  }

  /* ---------- year by year: two bar columns sharing one row per year ---------- */
  function niceMax(v, step) { return v > 0 ? Math.ceil(v / step) * step : step; }

  function barPath(x, y, w, h, cls) {
    if (!(w > 0.5)) return '';
    var r = Math.min(3, w, h / 2);
    return '<path class="' + cls + '" d="M' + x + ' ' + y + 'h' + (w - r) +
      'a' + r + ' ' + r + ' 0 0 1 ' + r + ' ' + r + 'v' + (h - 2 * r) +
      'a' + r + ' ' + r + ' 0 0 1 ' + (-r) + ' ' + r + 'h' + (-(w - r)) + 'z"/>';
  }

  function drawYears(box, rows, heads) {
    var W = Math.max(300, Math.floor(box.clientWidth));
    var yearW = 56, gap = 16, room = 66;           // room: space after a bar for its value
    var rowH = 30, barH = 12, axisH = 28;
    var colW = (W - yearW - gap * 2) / 2;
    var len = colW - room;
    var x1 = yearW + gap, x2 = x1 + colW + gap;
    var H = rows.length * rowH + axisH;

    var lateMax = niceMax(Math.max.apply(null, rows.map(function (r) { return r.late_share_pct || 0; })), 10);
    var onMax = niceMax(Math.max.apply(null, rows.map(function (r) { return r.on_time_median_days || 0; })), 1);

    var out = ['<svg width="' + W + '" height="' + H + '" viewBox="0 0 ' + W + ' ' + H + '" aria-hidden="true">'];
    rows.forEach(function (r, i) {
      var y = i * rowH, by = y + (rowH - barH) / 2, ty = y + rowH / 2 + 4.5;
      var late = r.late_share_pct, on = r.on_time_median_days;
      var wl = LP.isNum(late) ? len * late / lateMax : 0;
      var wo = LP.isNum(on) ? len * on / onMax : 0;
      var lateText = LP.isNum(late) ? LP.num(late) + '%' : LP.DASH;
      var onText = LP.days(on);
      out.push('<g class="row"><title>' + esc(r.name + ' · ' + heads[1] + ': ' + lateText + ' · ' + heads[2] + ': ' + onText) + '</title>');
      out.push('<rect class="row-hit" x="0" y="' + y + '" width="' + W + '" height="' + rowH + '"/>');
      out.push('<text class="yr" x="0" y="' + ty + '">' + esc(r.name) + '</text>');
      out.push(barPath(x1, by, wl, barH, 'b-late'));
      out.push('<text x="' + (x1 + wl + 8) + '" y="' + ty + '">' + esc(lateText) + '</text>');
      out.push(barPath(x2, by, wo, barH, 'b-on'));
      out.push('<text x="' + (x2 + wo + 8) + '" y="' + ty + '">' + esc(onText) + '</text>');
      out.push('</g>');
    });
    var axisY = rows.length * rowH;
    [x1, x2].forEach(function (x) {
      out.push('<line class="base" x1="' + (x + .5) + '" x2="' + (x + .5) + '" y1="0" y2="' + (axisY + 6) + '"/>');
    });
    var ty2 = axisY + 22;
    out.push('<text class="tick" x="' + x1 + '" y="' + ty2 + '">0</text>');
    out.push('<text class="tick" x="' + (x1 + len) + '" y="' + ty2 + '" text-anchor="middle">' + esc(LP.num(lateMax) + '%') + '</text>');
    out.push('<text class="tick" x="' + x2 + '" y="' + ty2 + '">0</text>');
    out.push('<text class="tick" x="' + (x2 + len) + '" y="' + ty2 + '" text-anchor="middle">' + esc(LP.days(onMax)) + '</text>');
    out.push('</svg>');

    // The same figures as a plain table, for screen readers.
    var t = ['<table class="vh"><tr>' + heads.map(function (h) { return '<th>' + esc(h) + '</th>'; }).join('') + '</tr>'];
    rows.forEach(function (r) {
      t.push('<tr><td>' + esc(r.name) + '</td><td>' + esc(LP.isNum(r.late_share_pct) ? LP.num(r.late_share_pct) + '%' : LP.DASH) +
        '</td><td>' + esc(LP.days(r.on_time_median_days)) + '</td></tr>');
    });
    t.push('</table>');
    box.innerHTML = out.join('') + t.join('');
  }

  function years(s) {
    var box = document.getElementById('years-chart');
    var rows = (s.by_year || []).slice().sort(function (a, b) { return a.name - b.name; });
    if (!box || !rows.length) return;
    var heads = Array.prototype.map.call(document.querySelectorAll('#years-head span'), function (e) { return e.textContent.trim(); });
    var lastW = 0;
    function draw() {
      var w = Math.floor(box.clientWidth);
      if (w === lastW || w === 0) return;
      lastW = w;
      drawYears(box, rows, heads);
    }
    draw();
    if ('ResizeObserver' in window) new ResizeObserver(draw).observe(box);
    else window.addEventListener('resize', draw);
  }

  /* ---------- where it is slowest: the top five states ---------- */
  function slowest(s) {
    var list = document.getElementById('slow-list'), tpl = document.getElementById('slow-item');
    if (!list || !tpl) return;
    LP.topBy(s.by_state || [], 'over_7_days_at_least_pct', 5).forEach(function (r) {
      var li = tpl.content.cloneNode(true);
      var a = slot(li, 'name');
      a.textContent = r.name;
      a.href = 'table.html#states/' + encodeURIComponent(r.name);
      slot(li, 'pct').textContent = LP.num(r.over_7_days_at_least_pct);
      slot(li, 'bar').style.width = Math.max(0, Math.min(100, r.over_7_days_at_least_pct)) + '%';
      slot(li, 'outbreaks').textContent = LP.num(r.outbreaks);
      list.appendChild(li);
    });
  }

  /* ---------- case files: the longest late waits ---------- */
  function caseFiles(s, reports) {
    var list = document.getElementById('case-list'), tpl = document.getElementById('case-item');
    if (!list || !tpl) return;
    (s.longest_late || []).slice(0, 6).forEach(function (c) {
      var li = tpl.content.cloneNode(true);
      slot(li, 'ref').textContent = LP.caseRef(c);
      slot(li, 'place').textContent = [c.district, c.state].filter(Boolean).join(', ');
      slot(li, 'disease').textContent = LP.diseaseName(c.disease);
      slot(li, 'start').textContent = LP.fmtDate(c.start_date);
      slot(li, 'delay').textContent = LP.num(c.delay_min_days);
      slot(li, 'cases').textContent = LP.num(c.cases);
      slot(li, 'deaths').textContent = LP.num(c.deaths);
      var a = slot(li, 'link'), url = LP.sourceUrl(c.source, c.page, reports);
      if (url) a.href = url; else a.remove();
      list.appendChild(li);
    });
  }

  /* ---------- the map (written by the Animations chat in js/map.js) ---------- */
  function map() {
    var mount = document.getElementById('map-mount'), note = document.getElementById('map-missing');
    if (!mount) return;
    var ctl = null, tried = false, autoPaused = false;
    var still = LP.reducedMotion();
    function start() {
      tried = true;
      if (typeof window.mountMap !== 'function') { if (note) note.hidden = false; return; }
      try { ctl = window.mountMap(mount, { controls: true, autoplay: !still }); }
      catch (e) { ctl = null; if (note) note.hidden = false; if (window.console) console.warn(e); }
    }
    if (!('IntersectionObserver' in window)) { start(); return; }
    new IntersectionObserver(function (entries) {
      var seen = entries[entries.length - 1].isIntersecting;
      if (seen && !tried) start();
      else if (seen && ctl && autoPaused) { autoPaused = false; if (ctl.play) ctl.play(); }
      else if (!seen && ctl && !still && !autoPaused) { if (ctl.pause) ctl.pause(); autoPaused = true; }
    }, { threshold: 0.2 }).observe(mount);
  }

  /* ---------- start ---------- */
  safe(LP.reveal);
  safe(map);
  Promise.all([
    LP.load('summary.json'),
    LP.load('reports.json').catch(function () { return {}; })
  ]).then(function (res) {
    var s = res[0], reports = res[1];
    safe(function () { LP.fill(document, s); });
    safe(function () { splitBar(s); });
    safe(function () { years(s); });
    safe(function () { slowest(s); });
    safe(function () { caseFiles(s, reports); });
  }).catch(function (e) {
    LP.failed();
    if (window.console) console.warn(e);
  });
})();
