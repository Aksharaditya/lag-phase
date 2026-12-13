/* Lag Phase: the front of the story page (index.html), the auditor's three instruments.
   Every number comes from site/data: nowcast.json (the Dark Count), press_check.json (press against
   record), reports.json (links to report pages) and summary.json (the districts for the look-up).
   The words are Main Chat's and live in index.html. A panel whose file does not load stays hidden. */
(function () {
  'use strict';
  var LP = window.LP;
  if (!LP) return;

  var DAY = 864e5;
  var MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

  function $(id) { return document.getElementById(id); }
  function all(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  function utc(s) {
    var m = /^(\d{4})-(\d{2})-(\d{2})/.exec(String(s || ''));
    return m ? Date.UTC(+m[1], +m[2] - 1, +m[3]) : NaN;
  }
  function show(v) { return LP.isNum(v) ? LP.num(v) : (v == null || v === '' ? LP.DASH : String(v)); }
  /* Fill every [attr] inside root from obj, by the path the attribute names. */
  function fill(root, attr, obj) {
    all('[' + attr + ']', root).forEach(function (n) { n.textContent = show(LP.get(obj, n.getAttribute(attr))); });
  }
  function safeUrl(u) { return /^https?:\/\//.test(String(u || '')) ? u : null; }

  /* ---------- a. the Dark Count ---------- */

  /* The estimate made on made_on, counted on by the day: every day after made_on, up to the reader's
     today, adds that day's week's expected_in_all / 7 (weeks_ahead). Days past the last week add nothing. */
  function darkToday(N, now) {
    var base = N.estimate, made = utc(N.made_on);
    if (!LP.isNum(base) || isNaN(made)) return null;
    var today = Date.UTC(now.getFullYear(), now.getMonth(), now.getDate());
    var weeks = (N.weeks_ahead || []).map(function (w) { return { from: utc(w.week_start), v: w.expected_in_all }; });
    var add = 0;
    for (var d = made + DAY; d <= today; d += DAY) {
      for (var i = 0; i < weeks.length; i++) {
        if (d >= weeks[i].from && d < weeks[i].from + 7 * DAY) {
          if (LP.isNum(weeks[i].v)) add += weeks[i].v / 7;
          break;
        }
      }
    }
    return Math.round(base + add);
  }

  /* One column per week: the solid part is what the record holds, the outlined part on top of it
     is what is expected but not listed yet. All columns share one scale. */
  function strip(box, weeks) {
    var rows = (weeks || []).filter(function (w) { return w && (LP.isNum(w.in_the_record) || LP.isNum(w.expected_not_yet_listed)); });
    if (!box || !rows.length) return null;
    var val = function (v) { return LP.isNum(v) && v > 0 ? v : 0; };
    var top = Math.max.apply(null, rows.map(function (w) { return val(w.in_the_record) + val(w.expected_not_yet_listed); })) || 1;
    box.textContent = '';
    rows.forEach(function (w) {
      var col = document.createElement('span'), out = document.createElement('span'), inn = document.createElement('span');
      col.className = 'wk';
      out.className = 'wk-out';
      inn.className = 'wk-in';
      out.style.height = (val(w.expected_not_yet_listed) / top * 100) + '%';
      inn.style.height = (val(w.in_the_record) / top * 100) + '%';
      col.appendChild(out);
      col.appendChild(inn);
      box.appendChild(col);
    });
    return rows;
  }

  /* The big number climbs to its value once, the first time it is seen (not for readers who ask
     for less motion). Until then, and without motion, it shows the value itself. */
  function climbWhenSeen(el, to) {
    el.textContent = LP.num(to);
    if (LP.reducedMotion() || !('IntersectionObserver' in window) || !window.requestAnimationFrame) return;
    var io = new IntersectionObserver(function (entries) {
      if (!entries[entries.length - 1].isIntersecting) return;
      io.disconnect();
      var t0 = null, dur = 1200;
      function step(t) {
        if (t0 == null) t0 = t;
        var p = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - p, 3);
        el.textContent = LP.num(Math.round(to * e));
        if (p < 1) requestAnimationFrame(step);
      }
      requestAnimationFrame(step);
    }, { threshold: 0.6 });
    io.observe(el);
  }

  function fillDark(N) {
    var panel = $('dark');
    var n = panel ? darkToday(N, new Date()) : null;
    if (!LP.isNum(n)) return;
    fill(panel, 'data-k', N);
    $('dark-ends').textContent = LP.fmtDate(N.record_ends);
    $('dark-about').textContent = LP.num(n);
    var rows = strip($('dark-bars'), N.weeks);
    if (rows) {
      $('dark-from').textContent = LP.fmtDate(rows[0].week_start);
      $('dark-to').textContent = LP.fmtDate(rows[rows.length - 1].week_start);
    } else {
      panel.querySelector('.dark-strip').hidden = true;
    }
    panel.hidden = false;
    climbWhenSeen($('dark-num'), n);
  }

  /* ---------- b. press against record ---------- */

  function monthYear(s) {
    var m = /^(\d{4})-(\d{2})/.exec(String(s || ''));
    return m ? MONTHS[+m[2] - 1] + ' ' + m[1] : LP.DASH;
  }

  /* The lead case, side by side: what the press reported, and what the weekly record holds. */
  function fillLead(o, reports) {
    var box = $('press-lead');
    var rows = o.record_rows_related_kind_same_weeks || [];
    if (!box || !rows.length) return;
    var kinds = [];
    rows.forEach(function (r) { if (r.disease && kinds.indexOf(r.disease) === -1) kinds.push(r.disease); });
    var vals = {
      deaths_reported: o.deaths_reported,
      deaths_official: o.deaths_official,
      cases_reported: o.cases_reported,
      record_disease: kinds.join(' and '),
      cases_on_record: o.cases_on_record,
      record_deaths_any_kind: o.record_deaths_any_kind
    };
    fill(box, 'data-l', vals);
    $('lead-place').textContent = [o.district, o.state].filter(Boolean).join(', ');
    $('lead-when').textContent = monthYear(o.first_press_date || o.began);

    var press = $('lead-press-link'), url = safeUrl(o.peak_url || o.first_press_url);
    if (url) press.href = url; else press.remove();
    var rec = $('lead-record-link'), page = LP.sourceUrl(rows[0].source, rows[0].page, reports);
    if (page) rec.href = page; else rec.remove();
    box.hidden = false;
  }

  function fillMissing(list) {
    var box = $('press-missing'), tpl = $('press-item');
    if (!box || !tpl) return;
    box.textContent = '';
    list.forEach(function (o) {
      var li = tpl.content.firstElementChild.cloneNode(true);
      var vals = {
        district: o.district,
        state: o.state,
        disease: o.disease,
        year: String(o.began || '').slice(0, 4) || null,
        deaths: o.deaths_reported
      };
      all('[data-m]', li).forEach(function (n) {
        var k = n.getAttribute('data-m');
        if (k === 'link') {
          var url = safeUrl(o.peak_url || o.first_press_url);
          if (url) n.href = url; else n.remove();
        } else if (k === 'deaths-w') {
          n.textContent = o.deaths_reported === 1 ? 'death' : 'deaths';
        } else {
          n.textContent = show(vals[k]);
        }
      });
      box.appendChild(li);
    });
  }

  function fillPress(P, reports) {
    var panel = $('press');
    if (!panel || !LP.isNum(P.outbreaks_checked)) return;
    fill(panel.querySelector('.press-head'), 'data-k', P);
    var list = P.outbreaks || [];
    var lead = list.filter(function (o) { return LP.norm(o.district) === 'jajpur'; })[0];
    if (lead) fillLead(lead, reports);
    var missing = list.filter(function (o) { return o.verdict === 'not found'; });
    fillMissing(missing);
    panel.querySelector('.press-sub').hidden = !missing.length;
    panel.hidden = false;
  }

  /* ---------- c. look up a district ---------- */

  function fillLook(S) {
    var form = $('look-form'), q = $('look-q'), list = $('look-list'), said = $('look-said');
    var rows = ((S && S.by_district) || []).filter(function (r) { return r && r.name && r.state; });
    if (!form || !rows.length) return;
    var label = function (r) { return r.name + ', ' + r.state; };
    var frag = document.createDocumentFragment();
    rows.slice().sort(function (a, b) { return label(a).localeCompare(label(b), 'en', { sensitivity: 'base' }); })
      .forEach(function (r) {
        var o = document.createElement('option');
        o.value = label(r);
        frag.appendChild(o);
      });
    list.appendChild(frag);

    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var text = q.value.trim();
      if (!text) { q.focus(); return; }
      var want = LP.norm(text);
      var hit = rows.filter(function (r) { return LP.norm(label(r)) === want; })[0] ||
        LP.findPlaces(rows, text.split(',')[0], 1)[0];
      if (!hit) {
        said.textContent = 'No district by that name on record. Try the first few letters.';
        return;
      }
      said.textContent = '';
      window.location.href = 'app.html' + LP.placeHash(hit.state, hit.name);
    });
    q.addEventListener('input', function () { said.textContent = ''; });
  }

  /* ---------- Two records (two_records.json): Main Chat's sentences, every number from the file ---------- */

  var SHORT = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  var ORDER = ['in both', 'under another name', 'not in the record', 'too recent to judge', 'after the record ends'];
  var KIND = { 'in both': 'both', 'under another name': 'both', 'not in the record': 'missing', 'too recent to judge': 'open', 'after the record ends': 'after' };

  function longDate(s) {
    var m = /^(\d{4})-(\d{2})-(\d{2})/.exec(String(s || ''));
    return m ? (+m[3]) + ' ' + MONTHS[+m[2] - 1] + ' ' + m[1] : LP.DASH;
  }
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }

  /* The year in two lanes: the government's bars on top (hatched where there is no report yet),
     the press marks below, one per outbreak, coloured by what the government record holds. */
  function twoYear(t) {
    var gov = $('two-gov'), press = $('two-press'), months = $('two-months');
    var weeks = t.weeks || [];
    if (!gov || !weeks.length) return;
    var top = Math.max.apply(null, weeks.map(function (w) { return w.government_record || 0; })) || 1;
    var last = -1;
    var monthOf = function (w) { var m = /^\d{4}-(\d{2})/.exec((w && w.week_start) || ''); return m ? +m[1] : -1; };
    // a lone first week from the month before (late December) gets no label, so it cannot crowd January's
    if (weeks.length > 1 && monthOf(weeks[0]) !== monthOf(weeks[1])) last = monthOf(weeks[0]);
    weeks.forEach(function (w) {
      var g = el('span');
      if (w.government_record == null) g.className = 'off';
      else { var bar = el('i'); bar.style.height = (100 * w.government_record / top) + '%'; g.appendChild(bar); }
      gov.appendChild(g);
      var p = el('span');
      ORDER.forEach(function (v) {
        for (var i = 0; i < ((w.press || {})[v] || 0); i++) p.appendChild(el('b', KIND[v]));
      });
      press.appendChild(p);
      var m = /^\d{4}-(\d{2})/.exec(w.week_start || ''), tick = el('span');
      if (m && +m[1] !== last) { last = +m[1]; tick.textContent = SHORT[last - 1]; }
      months.appendChild(tick);
    });
  }

  function fillTwo(t) {
    var panel = $('two');
    if (!panel || !LP.isNum(t.press_record_outbreaks)) return;
    var n = LP.num;
    var langs = Object.keys(t.source_languages || {}).filter(function (l) { return l !== 'not stated'; });
    var sub = $('two-sub');
    sub.textContent = 'AI models read the news of ' + t.year + ' in ' + langs.length + ' languages and found ' +
      n(t.press_record_outbreaks) + ' outbreaks. Code held each one against the government\'s weekly record.';
    sub.hidden = false;

    twoYear(t);
    $('n-both').textContent = n(t.in_both);
    $('n-other').textContent = n(t.under_another_name);
    $('n-missing').textContent = n(t.not_in_the_record);
    $('n-after').textContent = n(t.after_the_record_ends);
    $('two-limits').textContent = t.limits || '';

    var f = t.who_had_it_first || {}, d = t.deaths || {};
    $('two-held').textContent = 'Of ' + n(t.could_be_judged) + ' press outbreaks from weeks the government record already covers, ' +
      n(t.in_the_record) + ' are in it and ' + n(t.not_in_the_record) + ' are not.';
    $('two-ahead').textContent = 'For half of the outbreaks in both records, the news had reported it at least ' +
      n(f.press_ahead_of_the_report_days_median) + ' days before the government\'s weekly report was even made.';
    $('two-deaths').textContent = 'In ' + n(d.outbreaks_with_press_deaths) + ' outbreaks that are in both records, the news reported ' +
      n(d.press) + ' deaths, or ' + n(d.press_counting_only_what_officials_confirmed) + ' counting only what officials confirmed. ' +
      'The government\'s rows for the same outbreaks show ' + n(d.record) + '.';
    $('two-ends').textContent = 'The government\'s public record ends on ' + longDate(t.record_ends) + '. The press record does not stop: ' +
      n(t.after_the_record_ends) + ' outbreaks since then, ' + n(t.cases_reported_after_the_record_ends) + ' people reported ill.';
    panel.hidden = false;
  }

  /* ---------- start ---------- */

  LP.load('two_records.json').then(fillTwo).catch(function (e) { if (window.console) console.warn(e); });
  LP.load('nowcast.json').then(fillDark).catch(function (e) { if (window.console) console.warn(e); });
  Promise.all([
    LP.load('press_check.json'),
    LP.load('reports.json').catch(function () { return {}; })
  ]).then(function (res) { fillPress(res[0], res[1]); })
    .catch(function (e) { if (window.console) console.warn(e); });
  LP.load('summary.json').then(fillLook).catch(function (e) { if (window.console) console.warn(e); });
})();
