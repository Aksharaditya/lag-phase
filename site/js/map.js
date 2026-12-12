/*
  Lag Phase: the map where every outbreak stays dark until somebody reports it.

  Plain script: no modules, no libraries, no build step. Usage:

    var map = mountMap(document.getElementById('map'), { autoplay: true });
    map.play(); map.pause(); map.toggle();
    map.seek('2013-03-14');            // or a day number counted from day_zero
    map.setSpeed(90);                  // days per second
    map.setFilter({ disease: 'Cholera', state: 'Odisha' });   // null or 'all' clears one
    map.destroy();

  Options: dataUrl, outlineUrl, autoplay, speed, start (YYYY-MM-DD), controls,
  loop, hud (date and counters, default true), legend (default true),
  globalKeys (space toggles play anywhere on the page, default false),
  look (overrides for the LOOK numbers below).

  Every count, date range, disease and state comes from the data at load time.
  The pure logic (dates, projection, window search, dark counts) touches no
  page and is exported for Node checks.
*/
(function () {
  'use strict';

  var TAU = Math.PI * 2;
  var DEG = Math.PI / 180;
  var MONTHS = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'];

  // How the marks look and move. Times are in days on the map clock, with a
  // floor in real seconds so the red is still visible at fast speeds.
  var LOOK = {
    darkAlpha: 0.5,        // the unreported dot: barely there
    ringAlpha: 0.2,        // the faint ring that widens while an outbreak waits
    ringStartDays: 3,      // waits shorter than this get no ring
    ringGrowth: 0.9,       // ring radius grows with the square root of days waited
    ringMax: 6,            // ...up to this many mark-widths
    flashDays: 1,          // the brighter flash when it is reported...
    flashSeconds: 0.3,     // ...lasts at least this long in real time
    fadeDays: 56,          // then it settles and fades over about eight weeks...
    fadeSeconds: 1.2,      // ...or at least this long in real time
    litAlpha: 0.9
  };

  var SPEEDS = [7, 30, 90, 365];
  var DEFAULT_SPREAD = 0.15;   // degrees, for state-centre points when the state outline is unknown

  var FALLBACK = {
    bg: '#0a0808', ink: '#a8a29e', dim: '#6b6460', red: '#8f1d1d', redHot: '#c1272d', line: '#241c1c',
    mono: "ui-monospace, 'DejaVu Sans Mono', Menlo, Consolas, monospace"
  };

  // ------------------------------------------------------------------ dates

  // Days since 1970-01-01 for a calendar date (H. Hinnant's algorithm).
  function daysFromCivil(y, m, d) {
    y -= m <= 2 ? 1 : 0;
    var era = Math.floor(y / 400);
    var yoe = y - era * 400;
    var doy = Math.floor((153 * (m + (m > 2 ? -3 : 9)) + 2) / 5) + d - 1;
    var doe = yoe * 365 + Math.floor(yoe / 4) - Math.floor(yoe / 100) + doy;
    return era * 146097 + doe - 719468;
  }

  // Writes [year, month 1-12, day] for days since 1970-01-01 into out.
  function civilFromDays(z, out) {
    z += 719468;
    var era = Math.floor(z / 146097);
    var doe = z - era * 146097;
    var yoe = Math.floor((doe - Math.floor(doe / 1460) + Math.floor(doe / 36524) - Math.floor(doe / 146096)) / 365);
    var doy = doe - (365 * yoe + Math.floor(yoe / 4) - Math.floor(yoe / 100));
    var mp = Math.floor((5 * doy + 2) / 153);
    var m = mp + (mp < 10 ? 3 : -9);
    out[0] = yoe + era * 400 + (m <= 2 ? 1 : 0);
    out[1] = m;
    out[2] = doy - Math.floor((153 * mp + 2) / 5) + 1;
    return out;
  }

  // 'YYYY-MM-DD' -> days since 1970-01-01, or NaN.
  function parseISO(s) {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(s == null ? '' : s).trim());
    if (!m) return NaN;
    var y = +m[1], mo = +m[2], d = +m[3];
    if (mo < 1 || mo > 12 || d < 1 || d > 31) return NaN;
    return daysFromCivil(y, mo, d);
  }

  var ymd = [0, 0, 0];

  // Day number (days since day_zero) -> '14 MAR 2013'.
  function formatDay(day, zero) {
    civilFromDays(zero + day, ymd);
    return (ymd[2] < 10 ? '0' : '') + ymd[2] + ' ' + MONTHS[ymd[1] - 1] + ' ' + ymd[0];
  }

  // Day number -> 'YYYY-MM-DD'.
  function isoDay(day, zero) {
    civilFromDays(zero + day, ymd);
    return ymd[0] + '-' + (ymd[1] < 10 ? '0' : '') + ymd[1] + '-' + (ymd[2] < 10 ? '0' : '') + ymd[2];
  }

  // --------------------------------------------------------------- searching

  // First index with arr[i] >= v.
  function lowerBound(arr, n, v) {
    var lo = 0, hi = n;
    while (lo < hi) { var mid = (lo + hi) >>> 1; if (arr[mid] < v) lo = mid + 1; else hi = mid; }
    return lo;
  }

  // First index with arr[i] > v.
  function upperBound(arr, n, v) {
    var lo = 0, hi = n;
    while (lo < hi) { var mid = (lo + hi) >>> 1; if (arr[mid] <= v) lo = mid + 1; else hi = mid; }
    return lo;
  }

  // ------------------------------------------------------------------ hashing

  function hash32(str) {
    var h = 2166136261;
    for (var i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); }
    return h >>> 0;
  }

  function mix32(h) {
    h ^= h >>> 16; h = Math.imul(h, 0x7feb352d);
    h ^= h >>> 15; h = Math.imul(h, 0x846ca68b);
    h ^= h >>> 16;
    return h >>> 0;
  }

  // Moves a state-centre point to a spot inside a disc of radius R degrees.
  // The spot depends only on the key, so it is the same every time.
  function spreadPoint(lat, lon, R, key, out) {
    var h = hash32(key);
    var u1 = mix32(h) / 4294967296;
    var u2 = mix32(h ^ 0x9e3779b9) / 4294967296;
    var r = R * Math.sqrt(u2), a = TAU * u1;
    out[0] = lat + r * Math.sin(a);
    out[1] = lon + r * Math.cos(a) / Math.max(0.2, Math.cos(lat * DEG));
    return out;
  }

  // --------------------------------------------------------------- geography

  function eachRing(geom, fn) {
    if (!geom) return;
    var polys = geom.type === 'Polygon' ? [geom.coordinates] : geom.type === 'MultiPolygon' ? geom.coordinates : [];
    for (var p = 0; p < polys.length; p++) for (var r = 0; r < polys[p].length; r++) fn(polys[p][r]);
  }

  function boundsOf(features) {
    var b = { minLon: Infinity, maxLon: -Infinity, minLat: Infinity, maxLat: -Infinity };
    for (var f = 0; f < features.length; f++) {
      eachRing(features[f].geometry, function (ring) {
        for (var i = 0; i < ring.length; i++) {
          var lon = ring[i][0], lat = ring[i][1];
          if (lon < b.minLon) b.minLon = lon; if (lon > b.maxLon) b.maxLon = lon;
          if (lat < b.minLat) b.minLat = lat; if (lat > b.maxLat) b.maxLat = lat;
        }
      });
    }
    return b;
  }

  // Spread radius (degrees) for each state, from the size of its outline.
  function stateRadii(geo, states) {
    var out = [];
    var feats = (geo && geo.features) || [];
    for (var f = 0; f < feats.length; f++) {
      var name = feats[f].properties && feats[f].properties.name;
      var i = states.indexOf(name);
      if (i < 0) continue;
      var b = boundsOf([feats[f]]);
      if (!isFinite(b.minLon)) continue;   // empty outline: the default spread is used
      var w =(b.maxLon - b.minLon) * Math.cos((b.minLat + b.maxLat) / 2 * DEG);
      var h = b.maxLat - b.minLat;
      out[i] = Math.min(0.45, Math.max(0.04, 0.12 * Math.min(w, h)));
    }
    return out;
  }

  // Equirectangular projection with a cos(latitude) correction, fitted to the
  // bounds inside a width x height box with padding [top, right, bottom, left].
  function fitProjection(b, width, height, pad) {
    var latMid = (b.minLat + b.maxLat) / 2, lonMid = (b.minLon + b.maxLon) / 2;
    var c = Math.cos(latMid * DEG);
    var w = Math.max(1e-6, (b.maxLon - b.minLon) * c), h = Math.max(1e-6, b.maxLat - b.minLat);
    var boxW = Math.max(1, width - pad[1] - pad[3]), boxH = Math.max(1, height - pad[0] - pad[2]);
    var k = Math.min(boxW / w, boxH / h);
    return { k: k, c: c, lonMid: lonMid, latMid: latMid, cx: pad[3] + boxW / 2, cy: pad[0] + boxH / 2 };
  }

  function projectX(p, lon) { return p.cx + (lon - p.lonMid) * p.c * p.k; }
  function projectY(p, lat) { return p.cy - (lat - p.latMid) * p.k; }

  // -------------------------------------------------------------------- data

  var NEEDED = ['start_day', 'delay', 'late', 'lat', 'lon', 'state', 'disease', 'cases', 'deaths',
    'placed_at_state_centre', 'district', 'ref'];

  function columnIndex(columns) {
    var c = {};
    for (var i = 0; i < NEEDED.length; i++) c[NEEDED[i]] = columns ? columns.indexOf(NEEDED[i]) : -1;
    if (c.start_day < 0 || c.delay < 0 || c.lat < 0 || c.lon < 0) throw new Error('outbreaks.json is missing a column the map needs');
    return c;
  }

  function num(v) { v = +v; return isFinite(v) ? v : 0; }

  function lookup(v, list) {
    if (v == null) return -1;
    if (typeof v === 'string') return list.indexOf(v);
    return v | 0;
  }

  // Turns outbreaks.json into flat arrays sorted by start day.
  function buildModel(data, radii) {
    var cols = columnIndex(data.columns);
    var pts = data.points || [];
    var n = pts.length;
    var states = data.states || [], diseases = data.diseases || [];
    var zero = parseISO(data.day_zero);
    if (!isFinite(zero)) throw new Error('outbreaks.json has no day_zero');

    var order = new Array(n), sorted = true;
    for (var i = 0; i < n; i++) {
      order[i] = i;
      if (i && num(pts[i][cols.start_day]) < num(pts[i - 1][cols.start_day])) sorted = false;
    }
    if (!sorted) order.sort(function (a, b) { return num(pts[a][cols.start_day]) - num(pts[b][cols.start_day]) || a - b; });

    var m = {
      n: n, cols: cols, points: pts, zero: zero, states: states, diseases: diseases,
      raw: new Int32Array(n), start: new Int32Array(n), delay: new Int32Array(n), late: new Uint8Array(n),
      lat: new Float64Array(n), lon: new Float64Array(n), state: new Int32Array(n), disease: new Int32Array(n),
      cases: new Float64Array(n), centre: new Uint8Array(n),
      maxDelay: 0, firstStart: 0, lastReport: 0
    };
    var tmp = [0, 0], first = Infinity, last = -Infinity;
    for (var j = 0; j < n; j++) {
      var r = order[j], p = pts[r];
      var s = Math.round(num(p[cols.start_day])), d = Math.max(0, Math.round(num(p[cols.delay])));
      m.raw[j] = r;
      m.start[j] = s;
      m.delay[j] = d;
      m.late[j] = cols.late >= 0 && +p[cols.late] === 1 ? 1 : 0;
      m.state[j] = cols.state >= 0 ? lookup(p[cols.state], states) : -1;
      m.disease[j] = cols.disease >= 0 ? lookup(p[cols.disease], diseases) : -1;
      m.cases[j] = cols.cases >= 0 ? Math.max(0, num(p[cols.cases])) : 0;
      m.centre[j] = cols.placed_at_state_centre >= 0 && +p[cols.placed_at_state_centre] === 1 ? 1 : 0;
      var la = num(p[cols.lat]), lo = num(p[cols.lon]);
      if (m.centre[j]) {
        var R = radii && m.state[j] >= 0 && radii[m.state[j]] > 0 ? radii[m.state[j]] : DEFAULT_SPREAD;
        spreadPoint(la, lo, R, String(cols.ref >= 0 ? p[cols.ref] : '') + '#' + r, tmp);
        la = tmp[0]; lo = tmp[1];
      }
      m.lat[j] = la;
      m.lon[j] = lo;
      if (d > m.maxDelay) m.maxDelay = d;
      if (s < first) first = s;
      if (s + d > last) last = s + d;
    }
    m.firstStart = n ? first : 0;
    m.lastReport = n ? last : 0;
    return m;
  }

  // The outbreaks that pass a filter, as arrays ready for binary search.
  // keep(i) -> true to include outbreak i; null keeps all.
  function buildIndex(m, keep) {
    var ids = new Int32Array(m.n), starts = new Int32Array(m.n), reports = new Int32Array(m.n);
    var k = 0, maxDelay = 0;
    for (var i = 0; i < m.n; i++) {
      if (keep && !keep(i)) continue;
      ids[k] = i;
      starts[k] = m.start[i];
      reports[k] = m.start[i] + m.delay[i];
      if (m.delay[i] > maxDelay) maxDelay = m.delay[i];
      k++;
    }
    return {
      n: k, maxDelay: maxDelay,
      ids: ids.subarray(0, k), starts: starts.subarray(0, k),
      reportsSorted: reports.slice(0, k).sort()   // typed-array sort is numeric
    };
  }

  // How many outbreaks have started by day D but are not yet reported.
  // An outbreak is dark on day D when start <= D < start + delay.
  function darkOn(index, day) {
    var D = Math.floor(day);
    return upperBound(index.starts, index.n, D) - upperBound(index.reportsSorted, index.n, D);
  }

  // How many outbreaks have been reported by day D (start + delay <= D).
  function reportedBy(index, day) {
    return upperBound(index.reportsSorted, index.n, Math.floor(day));
  }

  // Index range [lo, hi) of outbreaks that started in the last spanDays days
  // up to day D. Everything visible on day D lies inside it.
  function windowFor(index, day, spanDays, out) {
    var D = Math.floor(day);
    out[0] = lowerBound(index.starts, index.n, D - spanDays);
    out[1] = upperBound(index.starts, index.n, D);
    return out;
  }

  // Length of the flash and of the fade, in days, at a given speed.
  function timing(look, speed, out) {
    out = out || {};
    out.flash = Math.max(look.flashDays, look.flashSeconds * speed);
    out.fade = Math.max(look.fadeDays, look.fadeSeconds * speed, out.flash * 2);
    return out;
  }

  function fmtInt(n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }

  function plural(n, one, many) { return fmtInt(n) + ' ' + (n === 1 ? one : many); }

  function diseaseName(list, i) {
    var s = i >= 0 && i < list.length ? list[i] : '';
    return s ? s : 'Not stated';
  }

  // ------------------------------------------------------------------- page

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }

  function readPalette(node) {
    var cs = getComputedStyle(node);
    function v(name, fb) { var x = cs.getPropertyValue(name).trim(); return x || fb; }
    return {
      bg: v('--bg', FALLBACK.bg), ink: v('--ink', FALLBACK.ink), dim: v('--dim', FALLBACK.dim),
      red: v('--red', FALLBACK.red), redHot: v('--red-hot', FALLBACK.redHot), line: v('--line', FALLBACK.line)
    };
  }

  function getJSON(url) {
    return fetch(url).then(function (r) {
      if (!r.ok) throw new Error(url + ' answered ' + r.status);
      return r.json();
    });
  }

  function mountMap(root, options) {
    options = options || {};
    var opt = {
      dataUrl: options.dataUrl || 'data/outbreaks.json',
      outlineUrl: options.outlineUrl || 'data/india_states.json',
      autoplay: !!options.autoplay,
      speed: +options.speed > 0 ? +options.speed : 30,
      start: options.start || null,
      controls: options.controls !== false,
      loop: !!options.loop,
      hud: options.hud !== false,
      legend: options.legend !== false,
      globalKeys: !!options.globalKeys
    };
    var look = {};
    for (var key in LOOK) look[key] = options.look && options.look[key] != null ? +options.look[key] : LOOK[key];

    // ---- state
    var destroyed = false, ready = false;
    var model = null, index = null, geo = null, bounds = null, featureByName = {};
    var filter = { disease: -1, state: -1 };
    var playing = opt.autoplay, speed = opt.speed, clock = 0, loopStart = 0, rangeStart = 0, endDay = 0;
    var pendingSeek = null;
    var rafId = 0, lastNow = 0, hidden = document.hidden, offscreen = false;
    var cssW = 1, cssH = 1, dpr = 1, W = 1, H = 1, base = 2, proj = null;
    var px = null, py = null, rad = null;
    var win = [0, 0], tm = { flash: 1, fade: 1 };
    var pendingFilter = null;
    var lastHudDay = NaN, hudDirty = true, lastDark = -1, lastReported = -1;
    var pointer = { inside: false, x: 0, y: 0, touch: false };
    var hoverId = -1, hoverDay = NaN, dragging = false;
    var pal = readPalette(root);

    // ---- DOM
    root.classList.add('lp-map');
    if (!opt.controls) root.classList.add('lp-clean');
    while (root.firstChild) root.removeChild(root.firstChild);

    var stage = el('div', 'lp-stage');
    var outlineCanvas = el('canvas', 'lp-outline');
    var marksCanvas = el('canvas', 'lp-marks');
    outlineCanvas.setAttribute('aria-hidden', 'true');
    marksCanvas.setAttribute('role', 'img');
    marksCanvas.setAttribute('aria-label', 'Map of India. Each outbreak appears as a dark mark on the day it started and turns red on the day it was reported.');
    stage.appendChild(outlineCanvas);
    stage.appendChild(marksCanvas);
    var octx = outlineCanvas.getContext('2d');
    var ctx = marksCanvas.getContext('2d');

    var hud = el('div', 'lp-hud');
    var dateEl = el('div', 'lp-date', '');
    var countWrap = el('div', 'lp-count');
    var darkNum = el('span', 'lp-count-num', '');
    var darkLbl = el('span', 'lp-count-label', 'outbreaks under way, not yet reported');
    countWrap.appendChild(darkNum);
    countWrap.appendChild(darkLbl);
    var totalWrap = el('div', 'lp-total');
    var repNum = el('span', 'lp-total-num', '');
    totalWrap.appendChild(repNum);
    totalWrap.appendChild(document.createTextNode(' reported so far'));
    hud.appendChild(dateEl);
    hud.appendChild(countWrap);
    hud.appendChild(totalWrap);
    if (opt.hud) stage.appendChild(hud);

    var legend = el('div', 'lp-legend');
    function legendRow(swatch, text) {
      var row = el('div', 'lp-legend-row');
      row.appendChild(el('span', 'lp-swatch ' + swatch));
      row.appendChild(el('span', null, text));
      legend.appendChild(row);
    }
    legendRow('lp-swatch-dark', 'Under way, not yet reported');
    legendRow('lp-swatch-ontime', 'Reported on time: delay measured');
    legendRow('lp-swatch-late', 'Listed as reported late: delay is at least this long');
    if (opt.legend) stage.appendChild(legend);

    var tip = el('div', 'lp-tip');
    tip.setAttribute('role', 'status');
    stage.appendChild(tip);

    var msg = el('div', 'lp-msg', 'Loading the outbreaks…');
    stage.appendChild(msg);
    root.appendChild(stage);

    var bar = null, playBtn = null, scrub = null, speedSel = null, diseaseSel = null, stateSel = null;

    // ---- loading
    Promise.all([getJSON(opt.dataUrl), getJSON(opt.outlineUrl)]).then(function (res) {
      if (destroyed) return;
      var data = res[0];
      geo = res[1];
      var feats = (geo && geo.features) || [];
      for (var f = 0; f < feats.length; f++) {
        var nm = feats[f].properties && feats[f].properties.name;
        if (nm) featureByName[nm] = feats[f];
      }
      bounds = boundsOf(feats);
      if (!isFinite(bounds.minLon)) throw new Error(opt.outlineUrl + ' has no outlines');
      model = buildModel(data, stateRadii(geo, data.states || []));
      index = buildIndex(model, null);
      px = new Float32Array(model.n);
      py = new Float32Array(model.n);
      rad = new Float32Array(model.n);

      rangeStart = model.firstStart;
      endDay = Math.max(model.lastReport, rangeStart) + 1;
      var s = opt.start != null ? parseISO(opt.start) - model.zero : NaN;
      loopStart = isFinite(s) ? Math.min(Math.max(s, rangeStart), endDay) : rangeStart;
      clock = loopStart;
      if (pendingSeek != null) { clock = clampDay(toDay(pendingSeek)); pendingSeek = null; }

      stage.removeChild(msg);
      if (opt.controls) buildControls();
      ready = true;
      updateHud();   // fill the counters first so their height is known when the map is fitted
      resize();
      root.classList.add('lp-ready');
      if (pendingFilter) { var pf = pendingFilter; pendingFilter = null; setFilter(pf); }
      syncControls();
      ensureLoop();
    }).catch(function (err) {
      if (destroyed) return;
      msg.textContent = 'The map could not load its data (' + (err && err.message ? err.message : 'unknown error') + ').' +
        (location.protocol === 'file:' ? ' Open the site through a web server, not as a file.' : '');
      msg.classList.add('lp-msg-error');
      if (typeof console !== 'undefined') console.error(err);
    });

    // ---- controls
    function option(sel, value, text) {
      var o = el('option', null, text);
      o.value = String(value);
      sel.appendChild(o);
    }

    function labelled(control, text) {
      var lab = el('label', 'lp-field');
      lab.appendChild(el('span', 'lp-sr', text));
      lab.appendChild(control);
      return lab;
    }

    function buildControls() {
      bar = el('div', 'lp-controls');

      playBtn = el('button', 'lp-btn', 'PLAY');
      playBtn.type = 'button';
      playBtn.addEventListener('click', function () { toggle(); });

      scrub = el('input', 'lp-scrub');
      scrub.type = 'range';
      scrub.min = String(rangeStart);
      scrub.max = String(endDay);
      scrub.step = '1';
      scrub.addEventListener('input', function () { seek(+scrub.value); });
      scrub.addEventListener('pointerdown', function () { dragging = true; });
      scrub.addEventListener('pointerup', function () { dragging = false; });
      scrub.addEventListener('pointercancel', function () { dragging = false; });
      scrub.addEventListener('blur', function () { dragging = false; });

      speedSel = el('select', 'lp-select');
      var speeds = SPEEDS.slice();
      if (speeds.indexOf(speed) < 0) { speeds.push(speed); speeds.sort(function (a, b) { return a - b; }); }
      for (var i = 0; i < speeds.length; i++) option(speedSel, speeds[i], fmtInt(speeds[i]) + (speeds[i] === 1 ? ' day' : ' days') + ' per second');
      speedSel.addEventListener('change', function () { setSpeed(+speedSel.value); });

      // Diseases and states that actually occur, alphabetical; "Not stated" last.
      var dCount = [], sCount = [];
      for (var j = 0; j < model.n; j++) {
        if (model.disease[j] >= 0) dCount[model.disease[j]] = (dCount[model.disease[j]] || 0) + 1;
        if (model.state[j] >= 0) sCount[model.state[j]] = (sCount[model.state[j]] || 0) + 1;
      }
      diseaseSel = el('select', 'lp-select');
      option(diseaseSel, 'all', 'All diseases');
      var dl = [], blank = [];
      for (var d = 0; d < model.diseases.length; d++) {
        if (!dCount[d]) continue;
        (model.diseases[d] && model.diseases[d] !== 'Not stated' ? dl : blank).push(d);
      }
      dl.sort(function (a, b) { return model.diseases[a].localeCompare(model.diseases[b]); });
      dl = dl.concat(blank);
      for (var q = 0; q < dl.length; q++) option(diseaseSel, dl[q], diseaseName(model.diseases, dl[q]));
      diseaseSel.addEventListener('change', function () {
        setFilter({ disease: diseaseSel.value === 'all' ? null : +diseaseSel.value });
      });

      stateSel = el('select', 'lp-select');
      option(stateSel, 'all', 'All states');
      var sl = [];
      for (var st = 0; st < model.states.length; st++) if (sCount[st]) sl.push(st);
      sl.sort(function (a, b) { return String(model.states[a]).localeCompare(String(model.states[b])); });
      for (var w = 0; w < sl.length; w++) option(stateSel, sl[w], model.states[sl[w]]);
      stateSel.addEventListener('change', function () {
        setFilter({ state: stateSel.value === 'all' ? null : +stateSel.value });
      });

      var row1 = el('div', 'lp-row lp-row-time');
      row1.appendChild(playBtn);
      row1.appendChild(labelled(scrub, 'Date'));
      var row2 = el('div', 'lp-row lp-row-pick');
      row2.appendChild(labelled(speedSel, 'Speed'));
      row2.appendChild(labelled(diseaseSel, 'Disease'));
      row2.appendChild(labelled(stateSel, 'State'));
      bar.appendChild(row1);
      bar.appendChild(row2);
      root.appendChild(bar);
    }

    function syncControls() {
      if (!bar) return;
      playBtn.textContent = playing ? 'PAUSE' : 'PLAY';
      playBtn.setAttribute('aria-label', playing ? 'Pause' : 'Play');
      speedSel.value = String(speed);
      diseaseSel.value = filter.disease >= 0 ? String(filter.disease) : 'all';
      stateSel.value = filter.state >= 0 ? String(filter.state) : 'all';
      syncScrub();
    }

    function syncScrub() {
      if (!scrub || dragging) return;
      var D = Math.floor(clock);
      scrub.value = String(D);
      scrub.setAttribute('aria-valuetext', formatDay(D, model.zero));
    }

    // ---- sizing
    function resize() {
      if (!ready || destroyed) return;
      var rect = stage.getBoundingClientRect();
      cssW = Math.max(1, rect.width);
      cssH = Math.max(1, rect.height);
      dpr = Math.min(2, window.devicePixelRatio || 1);
      W = Math.max(1, Math.round(cssW * dpr));
      H = Math.max(1, Math.round(cssH * dpr));
      outlineCanvas.width = W; outlineCanvas.height = H;
      marksCanvas.width = W; marksCanvas.height = H;

      var edge = Math.max(12, Math.min(cssW, cssH) * 0.05);
      var pad = [edge, edge, edge, edge];
      if (cssW / cssH < 1.1) {   // tall screens: keep the map clear of the counters and the legend
        if (opt.hud) pad[0] = Math.max(edge, hud.offsetTop + hud.offsetHeight + 12);
        if (opt.legend) pad[2] = Math.max(edge, cssH - legend.offsetTop + 12);
      }
      for (var i = 0; i < 4; i++) pad[i] *= dpr;
      proj = fitProjection(bounds, W, H, pad);

      base = Math.min(3.2, Math.max(1.3, Math.min(cssW, cssH) / 300)) * dpr;
      for (var j = 0; j < model.n; j++) {
        px[j] = projectX(proj, model.lon[j]);
        py[j] = projectY(proj, model.lat[j]);
        rad[j] = base * Math.min(2.6, Math.max(0.75, 0.75 + Math.sqrt(model.cases[j]) / 10));
      }
      drawOutline();
      hudDirty = true;
      requestDraw();
    }

    function traceFeature(c, f) {
      eachRing(f.geometry, function (ring) {
        for (var i = 0; i < ring.length; i++) {
          var x = projectX(proj, ring[i][0]), y = projectY(proj, ring[i][1]);
          if (i) c.lineTo(x, y); else c.moveTo(x, y);
        }
        c.closePath();
      });
    }

    function drawOutline() {
      octx.setTransform(1, 0, 0, 1, 0, 0);
      octx.clearRect(0, 0, W, H);
      var feats = geo.features || [];
      octx.beginPath();
      for (var f = 0; f < feats.length; f++) traceFeature(octx, feats[f]);
      octx.globalAlpha = 0.35;
      octx.fillStyle = pal.line;
      octx.fill('evenodd');
      octx.globalAlpha = 1;
      octx.strokeStyle = pal.line;
      octx.lineWidth = dpr;
      octx.lineJoin = 'round';
      octx.stroke();
      var name = filter.state >= 0 ? model.states[filter.state] : null;
      if (name && featureByName[name]) {
        octx.beginPath();
        traceFeature(octx, featureByName[name]);
        octx.globalAlpha = 0.7;
        octx.strokeStyle = pal.dim;
        octx.stroke();
        octx.globalAlpha = 1;
      }
    }

    // ---- the clock and the loop
    function running() { return playing && !hidden && !offscreen && ready && !destroyed; }

    function ensureLoop() {
      if (!rafId && ready && !destroyed) rafId = requestAnimationFrame(frame);
    }

    function requestDraw() { ensureLoop(); }

    function frame(now) {
      rafId = 0;
      if (running()) {
        if (lastNow) advance(Math.min(0.1, (now - lastNow) / 1000));
        lastNow = now;
      } else {
        lastNow = 0;
      }
      render();
      if (running()) rafId = requestAnimationFrame(frame);
    }

    function advance(dt) {
      clock += dt * speed;
      if (clock >= endDay) {
        if (opt.loop) clock = loopStart;
        else { clock = endDay; playing = false; syncControls(); }
      }
    }

    function render() {
      drawMarks();
      updateHud();
      if (pointer.inside && (playing || Math.floor(clock) !== hoverDay)) updateHover();
    }

    // Date and counters change only when the day does.
    function updateHud() {
      var D = Math.floor(clock);
      if (D === lastHudDay && !hudDirty) return;
      lastHudDay = D;
      hudDirty = false;
      dateEl.textContent = formatDay(D, model.zero);
      var dark = darkOn(index, D), rep = reportedBy(index, D);
      if (dark !== lastDark) { lastDark = dark; darkNum.textContent = fmtInt(dark); }
      if (rep !== lastReported) { lastReported = rep; repNum.textContent = fmtInt(rep); }
      syncScrub();
    }

    // Is outbreak i visible at time t? 1 = dark, 2 = reported and fading, 0 = no.
    function visibility(i, t, fade) {
      var s = model.start[i];
      if (s > t) return 0;
      var rep = s + model.delay[i];
      if (t < rep) return 1;
      return t - rep < fade ? 2 : 0;
    }

    function waitRing(i, days) {
      return rad[i] + base * Math.min(look.ringMax, look.ringGrowth * Math.sqrt(days));
    }

    function drawMarks() {
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.clearRect(0, 0, W, H);
      if (!index.n) return;
      var t = clock;
      timing(look, speed, tm);
      windowFor(index, t, index.maxDelay + Math.ceil(tm.fade) + 1, win);
      var lo = win[0], hi = win[1], ids = index.ids, S = model.start, Dl = model.delay;
      var i, id, x, y, r, rep, age;

      // 1. Unreported outbreaks: one dim dot each, all in one path.
      ctx.globalAlpha = look.darkAlpha;
      ctx.fillStyle = pal.dim;
      ctx.beginPath();
      for (i = lo; i < hi; i++) {
        id = ids[i];
        if (t >= S[id] + Dl[id]) continue;
        x = px[id]; y = py[id]; r = rad[id];
        ctx.moveTo(x + r, y);
        ctx.arc(x, y, r, 0, TAU);
      }
      ctx.fill();

      // 2. The longer one waits, the wider its faint ring.
      ctx.globalAlpha = look.ringAlpha;
      ctx.strokeStyle = pal.dim;
      ctx.lineWidth = dpr;
      ctx.beginPath();
      for (i = lo; i < hi; i++) {
        id = ids[i];
        if (t >= S[id] + Dl[id]) continue;
        age = t - S[id];
        if (age < look.ringStartDays) continue;
        x = px[id]; y = py[id]; r = waitRing(id, age);
        ctx.moveTo(x + r, y);
        ctx.arc(x, y, r, 0, TAU);
      }
      ctx.stroke();

      // 3. Reported: a hot flash (the waiting ring snaps shut), then dull red, fading.
      for (i = lo; i < hi; i++) {
        id = ids[i];
        rep = S[id] + Dl[id];
        if (t < rep) continue;
        var since = t - rep;
        if (since >= tm.fade) continue;
        x = px[id]; y = py[id]; r = rad[id];
        var late = model.late[id] === 1;
        var colour, alpha, size;
        if (since < tm.flash) {
          var p = since / tm.flash;
          if (Dl[id] >= look.ringStartDays) {
            var r0 = waitRing(id, Dl[id]);
            ctx.globalAlpha = 0.6 * (1 - p);
            ctx.strokeStyle = pal.redHot;
            ctx.lineWidth = dpr;
            ctx.beginPath();
            ctx.arc(x, y, r0 + (r - r0) * p, 0, TAU);
            ctx.stroke();
          }
          colour = pal.redHot;
          alpha = look.litAlpha;
          size = r * (1 + 0.7 * (1 - p));
        } else {
          var q = (since - tm.flash) / (tm.fade - tm.flash);
          colour = pal.red;
          alpha = look.litAlpha * (1 - q) * (1 - q);
          size = r;
        }
        ctx.globalAlpha = alpha;
        ctx.beginPath();
        if (late) {
          ctx.strokeStyle = colour;
          ctx.lineWidth = 1.4 * dpr;
          ctx.arc(x, y, size, 0, TAU);
          ctx.stroke();
        } else {
          ctx.fillStyle = colour;
          ctx.arc(x, y, size, 0, TAU);
          ctx.fill();
        }
      }

      // 4. The mark under the pointer.
      if (hoverId >= 0 && visibility(hoverId, t, tm.fade)) {
        ctx.globalAlpha = 0.9;
        ctx.strokeStyle = pal.ink;
        ctx.lineWidth = dpr;
        ctx.beginPath();
        ctx.arc(px[hoverId], py[hoverId], rad[hoverId] + 3 * dpr, 0, TAU);
        ctx.stroke();
      }
      ctx.globalAlpha = 1;
    }

    // ---- hover and tap
    function hitTest(x, y) {
      var t = clock;
      timing(look, speed, tm);
      windowFor(index, t, index.maxDelay + Math.ceil(tm.fade) + 1, win);
      var best = -1, bestD = Infinity, ids = index.ids;
      var reach = (pointer.touch ? 14 : 7) * dpr;
      for (var i = win[0]; i < win[1]; i++) {
        var id = ids[i];
        if (!visibility(id, t, tm.fade)) continue;
        var dx = px[id] - x, dy = py[id] - y, d2 = dx * dx + dy * dy;
        var lim = rad[id] + reach;
        if (d2 <= lim * lim && d2 < bestD) { bestD = d2; best = id; }
      }
      return best;
    }

    function updateHover() {
      var id = hitTest(pointer.x * dpr, pointer.y * dpr);
      var D = Math.floor(clock);
      if (id !== hoverId || (id >= 0 && D !== hoverDay)) {
        hoverId = id;
        hoverDay = D;
        if (id >= 0) tip.textContent = caseFile(id, D);
        tip.classList.toggle('lp-tip-on', id >= 0);
        if (!running()) requestDraw();
      }
      if (hoverId >= 0) placeTip();
    }

    function placeTip() {
      var tw = tip.offsetWidth, th = tip.offsetHeight;
      var x = pointer.x + 14, y = pointer.y + 14;
      if (x + tw > cssW - 8) x = pointer.x - tw - 14;
      if (y + th > cssH - 8) y = pointer.y - th - 14;
      tip.style.transform = 'translate(' + Math.max(8, x) + 'px,' + Math.max(8, y) + 'px)';
    }

    // The hover text: one outbreak, read like a line from a case file.
    function caseFile(id, D) {
      var c = model.cols, p = model.points[model.raw[id]];
      var district = c.district >= 0 && p[c.district] ? String(p[c.district]) : 'District not stated';
      var state = model.state[id] >= 0 && model.states[model.state[id]] ? model.states[model.state[id]] : 'State not stated';
      var deaths = c.deaths >= 0 ? Math.max(0, Math.round(num(p[c.deaths]))) : null;
      var cases = Math.round(model.cases[id]);
      var d = model.delay[id];
      var lines = [
        district + ', ' + state,
        c.disease >= 0 ? diseaseName(model.diseases, model.disease[id]) : 'Disease not stated',
        plural(cases, 'case', 'cases') + (deaths != null ? ' · ' + plural(deaths, 'death', 'deaths') : ''),
        'started ' + formatDay(model.start[id], model.zero),
        model.late[id] ? 'delay at least ' + plural(d, 'day', 'days') + ' (listed as reported late)'
          : 'delay ' + plural(d, 'day', 'days')
      ];
      if (D < model.start[id] + d) lines.push('not yet reported: ' + plural(D - model.start[id], 'day', 'days') + ' so far');
      if (c.ref >= 0 && p[c.ref]) lines.push(String(p[c.ref]));
      if (model.centre[id]) lines.push('district not placed');
      return lines.join('\n');
    }

    function pointerAt(e) {
      var rect = stage.getBoundingClientRect();
      pointer.x = e.clientX - rect.left;
      pointer.y = e.clientY - rect.top;
    }

    function onMove(e) {
      if (!ready || e.pointerType === 'touch') return;
      pointer.touch = false;
      pointer.inside = true;
      pointerAt(e);
      updateHover();
    }

    function onLeave(e) {
      if (e.pointerType === 'touch') return;
      clearHover();
    }

    function onDown(e) {
      if (!ready || e.pointerType === 'mouse') return;
      pointer.touch = true;
      pointer.inside = true;
      pointerAt(e);
      updateHover();
      if (hoverId < 0) clearHover();
    }

    function clearHover() {
      pointer.inside = false;
      if (hoverId >= 0) { hoverId = -1; tip.classList.remove('lp-tip-on'); requestDraw(); }
    }

    // ---- keys, visibility, resizing
    function onKey(e) {
      if (e.key !== ' ' && e.code !== 'Space') return;
      if (e.defaultPrevented || e.ctrlKey || e.metaKey || e.altKey) return;
      var tg = e.target, tag = tg && tg.tagName;
      if (tag === 'SELECT' || tag === 'TEXTAREA' || tag === 'BUTTON' || (tg && tg.isContentEditable)) return;
      if (tag === 'INPUT' && tg.type !== 'range') return;
      if (!opt.globalKeys && !root.contains(tg)) return;
      e.preventDefault();
      toggle();
    }

    function onVisibility() {
      hidden = document.hidden;
      lastNow = 0;
      if (!hidden) ensureLoop();
    }

    var resizeQueued = false;
    function queueResize() {
      if (resizeQueued) return;
      resizeQueued = true;
      requestAnimationFrame(function () { resizeQueued = false; resize(); });
    }

    stage.addEventListener('pointermove', onMove);
    stage.addEventListener('pointerleave', onLeave);
    stage.addEventListener('pointerdown', onDown);
    document.addEventListener('keydown', onKey);
    document.addEventListener('visibilitychange', onVisibility);
    var ro = null, io = null;
    if (typeof ResizeObserver !== 'undefined') { ro = new ResizeObserver(queueResize); ro.observe(stage); }
    else window.addEventListener('resize', queueResize);
    if (typeof IntersectionObserver !== 'undefined') {
      io = new IntersectionObserver(function (entries) {
        offscreen = !entries[entries.length - 1].isIntersecting;
        lastNow = 0;
        if (!offscreen) ensureLoop();
      });
      io.observe(root);
    }

    // ---- controller
    function toDay(v) {
      if (v instanceof Date) return Math.floor(v.getTime() / 86400000) - model.zero;
      if (typeof v === 'number') return v;
      return parseISO(v) - model.zero;
    }

    function clampDay(d) {
      return isFinite(d) ? Math.min(Math.max(d, rangeStart), endDay) : clock;
    }

    function play() {
      if (ready && !opt.loop && clock >= endDay) clock = loopStart;
      playing = true;
      lastNow = 0;
      syncControls();
      ensureLoop();
    }

    function pause() {
      playing = false;
      syncControls();
      requestDraw();
    }

    function toggle() { if (playing) pause(); else play(); }

    function seek(v) {
      if (!ready) { pendingSeek = v; return; }
      clock = clampDay(toDay(v));
      lastNow = 0;
      hudDirty = true;
      requestDraw();
    }

    function setSpeed(v) {
      v = +v;
      if (!(v > 0)) return;
      speed = v;
      if (speedSel && !speedSel.querySelector('option[value="' + v + '"]')) option(speedSel, v, fmtInt(v) + ' days per second');
      syncControls();
      requestDraw();
    }

    function resolveFilterValue(v, list, isDisease) {
      if (v == null || v === 'all' || v === '') return -1;
      if (typeof v === 'number') return v >= 0 && v < list.length ? v : -1;
      var i = list.indexOf(v);
      if (i < 0 && isDisease && v === 'Not stated') i = list.indexOf('');
      return i;
    }

    function applyFilter() {
      var fd = filter.disease, fs = filter.state;
      index = buildIndex(model, fd < 0 && fs < 0 ? null : function (i) {
        return (fd < 0 || model.disease[i] === fd) && (fs < 0 || model.state[i] === fs);
      });
    }

    function setFilter(f) {
      f = f || {};
      if (!ready) {   // remember it until the lists are known
        pendingFilter = pendingFilter || {};
        if ('disease' in f) pendingFilter.disease = f.disease;
        if ('state' in f) pendingFilter.state = f.state;
        return;
      }
      if ('disease' in f) filter.disease = resolveFilterValue(f.disease, model.diseases, true);
      if ('state' in f) filter.state = resolveFilterValue(f.state, model.states, false);
      applyFilter();
      hoverId = -1;
      tip.classList.remove('lp-tip-on');
      lastDark = lastReported = -1;
      hudDirty = true;
      drawOutline();
      syncControls();
      requestDraw();
    }

    function getState() {
      if (!ready) return { ready: false, playing: playing, speed: speed };
      var D = Math.floor(clock);
      return {
        ready: true, playing: playing, speed: speed, day: D, date: isoDay(D, model.zero),
        dark: darkOn(index, D), reported: reportedBy(index, D)
      };
    }

    function destroy() {
      destroyed = true;
      if (rafId) cancelAnimationFrame(rafId);
      rafId = 0;
      document.removeEventListener('keydown', onKey);
      document.removeEventListener('visibilitychange', onVisibility);
      window.removeEventListener('resize', queueResize);
      if (ro) ro.disconnect();
      if (io) io.disconnect();
      while (root.firstChild) root.removeChild(root.firstChild);
      root.classList.remove('lp-map', 'lp-clean', 'lp-ready');
    }

    return {
      play: play, pause: pause, toggle: toggle, seek: seek, setSpeed: setSpeed,
      setFilter: setFilter, destroy: destroy, getState: getState
    };
  }

  // ----------------------------------------------------------------- exports

  var core = {
    LOOK: LOOK, daysFromCivil: daysFromCivil, civilFromDays: civilFromDays, parseISO: parseISO,
    formatDay: formatDay, isoDay: isoDay, lowerBound: lowerBound, upperBound: upperBound,
    hash32: hash32, spreadPoint: spreadPoint, boundsOf: boundsOf, stateRadii: stateRadii,
    fitProjection: fitProjection, projectX: projectX, projectY: projectY,
    buildModel: buildModel, buildIndex: buildIndex, darkOn: darkOn, reportedBy: reportedBy,
    windowFor: windowFor, timing: timing
  };

  if (typeof module === 'object' && module.exports) module.exports = core;
  if (typeof window !== 'undefined') {
    window.mountMap = mountMap;
    window.LagPhaseMap = core;
  }
})();
