/* Check a story (check.html). A real news clipping from 2026 is dealt; you guess whether the
   government's public weekly record lists it; a stamp comes down with the answer and the
   government's row appears beside it. Or type a district or place and see its stamp at once.
   Every number, date, place and disease comes from data/two_records.json (outbreaks). */
(function () {
  'use strict';

  /* ---- The words (Main Chat's; reword only here) ---- */
  var STAMP = {
    'in both': 'IN THE RECORD',
    'under another name': 'IN THE RECORD, AS ANOTHER DISEASE',
    'not in the record': 'NOT IN THE PUBLIC WEEKLY RECORD',
    'too recent to judge': 'TOO RECENT TO JUDGE',
    'after the record ends': 'AFTER THE RECORD ENDS'
  };
  var GUESS = { 'in': 'In the record', 'out': 'Not in the record' };
  var NONE = 'No row of the 2026 reports lists it. A State’s own files may hold it.';
  function tooSoon(ends) { return 'The public record ends on ' + ends + '. It cannot be judged yet.'; }
  function ahead(n) { return 'The news was at least ' + n + ' days ahead of this report.'; }
  // the verdicts a guess can be held against, and what each one means for the guess
  var TRUTH = { 'in both': 'in', 'under another name': 'in', 'not in the record': 'out' };

  var $ = function (id) { return document.getElementById(id); };
  var num = function (v) { return LP.num(v); };
  function isN(v) { return v !== null && v !== '' && v !== undefined && isFinite(Number(v)); }
  var reduce = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);

  var ALL = [], DECK = [], at = 0, ENDS = '', cur = null, answered = false, right = 0, played = 0;

  /* ---- The clipping ---- */
  function facts(o) {
    var bits = [[o.district, o.state].filter(Boolean).join(', ')];
    if (o.disease) bits.push(o.disease);
    if (isN(o.cases_reported)) bits.push(num(Number(o.cases_reported)) + ' ill');
    if (isN(o.deaths_reported)) {
      var d = Number(o.deaths_reported), s = num(d) + (d === 1 ? ' death' : ' deaths') + ' in the news';
      if (isN(o.deaths_official)) s += ' (' + num(Number(o.deaths_official)) + ' by officials’ count)';
      bits.push(s);
    }
    return bits.join(' · ');
  }

  function replay(node, cls) {
    node.classList.remove(cls);
    void node.offsetWidth;   // let the animation start again
    node.classList.add(cls);
  }

  function show(o, judged) {
    cur = o;
    answered = false;
    $('desk').hidden = false;
    $('c-paper').textContent = o.first_press_paper || '';
    $('c-date').textContent = o.first_press_date ? LP.fmtDate(o.first_press_date) : '';
    $('c-head').textContent = o.first_press_headline || o.place || o.disease || '';
    $('c-facts').textContent = facts(o);
    var open = $('c-open');
    if (o.first_press_url && /^https?:\/\//.test(o.first_press_url)) { open.href = o.first_press_url; open.hidden = false; }
    else open.hidden = true;
    $('stamp').hidden = true;
    $('gov').hidden = true;
    $('slot').hidden = false;
    $('guess').hidden = !judged;
    $('after').hidden = true;
    $('said').textContent = '';
    replay($('clip'), 'is-dealt');

    // the links at the foot follow the outbreak on the desk
    var dist = o.district_in_the_record_as || o.district;
    $('l-district').href = 'app.html' + LP.placeHash(o.state, dist);
    $('l-fix').href = 'fix.html#' + encodeURIComponent(o.state);
    $('l-state').textContent = o.state;

    if (!judged) reveal(null);
  }

  /* ---- The stamp and the government's paper ---- */
  function reveal(guess) {
    var o = cur, v = o.verdict;
    answered = true;
    var st = $('stamp');
    $('stamp-words').textContent = STAMP[v] || String(v || '').toUpperCase();
    st.className = 'chk-stamp ' + (v === 'not in the record' ? 'is-red' : (TRUTH[v] ? 'is-ink' : 'is-grey'));
    st.hidden = false;
    replay(st, 'is-down');

    var row = (o.record_rows || [])[0];
    var none = $('g-none');
    if (TRUTH[v] === 'in' && row) {
      $('gov-row').hidden = false;
      none.hidden = true;
      $('g-uid').textContent = row.uid || '';
      $('g-listed').textContent = 'listed as ' + (row.disease || '');
      var c = isN(row.cases) ? Number(row.cases) : o.record_cases, d = isN(row.deaths) ? Number(row.deaths) : o.record_deaths;
      var cn = isN(c) ? Number(c) : null, dn = isN(d) ? Number(d) : null;
      $('g-counts').textContent = (cn == null ? '—' : num(cn)) + (cn === 1 ? ' case' : ' cases') + ' · '
        + (dn == null ? '—' : num(dn)) + (dn === 1 ? ' death' : ' deaths');
      $('g-made').textContent = o.report_made_on ? 'report made on ' + LP.fmtDate(o.report_made_on) : '';
      $('g-made').hidden = !o.report_made_on;
      var a = o.press_ahead_of_the_report_days;
      $('g-ahead').hidden = !(isN(a) && Number(a) > 0);
      if (!$('g-ahead').hidden) $('g-ahead').textContent = ahead(num(Number(a)));
      var go = $('g-open');
      if (row.url && /^https?:\/\//.test(row.url)) { go.href = row.url; go.hidden = false; } else go.hidden = true;
    } else {
      $('gov-row').hidden = true;
      none.hidden = false;
      none.textContent = TRUTH[v] === 'out' ? NONE : tooSoon(ENDS);
    }
    $('slot').hidden = true;
    $('gov').hidden = false;
    replay($('gov'), 'is-in');

    $('guess').hidden = true;
    $('after').hidden = false;
    if (guess) {
      var ok = TRUTH[v] === guess;
      played++;
      if (ok) right++;
      $('said').textContent = 'You said: ' + GUESS[guess] + '. ' + (ok ? 'Right.' : 'The record says otherwise.');
      $('t-right').textContent = right;
      $('t-played').textContent = played;
      $('tally').hidden = false;
    }
    $('deal').focus({ preventScroll: true });
  }

  /* ---- Dealing: random order, no repeats until every clipping has been seen ---- */
  function shuffle(a) {
    for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; }
    return a;
  }
  function deal() {
    if (!DECK.length) return;
    if (at >= DECK.length) { shuffle(DECK); at = 0; }
    show(DECK[at++], true);
    var b = document.querySelector('#guess .chk-btn');
    if (b) b.focus({ preventScroll: true });
  }

  /* ---- The search over all the outbreaks in the news ---- */
  var list = [], sel = -1;
  function label(o) { return [o.district, o.state].filter(Boolean).join(', ') + (o.disease ? ' · ' + o.disease : ''); }
  function hay(o) { return LP.norm([o.district, o.place, o.state, o.first_press_headline, (o.district_other_names || []).join(' ')].join(' ')); }
  function suggest() {
    var q = LP.norm($('q').value), ul = $('q-list');
    ul.textContent = '';
    sel = -1;
    if (!q) { close(); $('q-none').hidden = true; return; }
    var words = q.split(' ');
    list = ALL.filter(function (o) { var h = o._h; return words.every(function (w) { return h.indexOf(w) !== -1; }); })
      .sort(function (a, b) { return (LP.norm(a.district).indexOf(q) === 0 ? 0 : 1) - (LP.norm(b.district).indexOf(q) === 0 ? 0 : 1); })
      .slice(0, 8);
    $('q-none').hidden = list.length > 0;
    list.forEach(function (o, i) {
      var li = document.createElement('li');
      li.id = 'q-o' + i;
      li.setAttribute('role', 'option');
      li.setAttribute('aria-selected', 'false');
      var a = document.createElement('span'); a.className = 'o-name'; a.textContent = label(o);
      var b = document.createElement('span'); b.className = 'o-state'; b.textContent = o.first_press_headline || o.place || '';
      li.appendChild(a); li.appendChild(b);
      li.addEventListener('mousedown', function (e) { e.preventDefault(); pick(i); });
      ul.appendChild(li);
    });
    ul.hidden = !list.length;
    $('q').setAttribute('aria-expanded', list.length ? 'true' : 'false');
  }
  function close() { $('q-list').hidden = true; $('q').setAttribute('aria-expanded', 'false'); $('q').removeAttribute('aria-activedescendant'); }
  function mark(i) {
    var lis = $('q-list').children;
    for (var j = 0; j < lis.length; j++) lis[j].setAttribute('aria-selected', j === i ? 'true' : 'false');
    sel = i;
    if (i >= 0) { $('q').setAttribute('aria-activedescendant', 'q-o' + i); lis[i].scrollIntoView({ block: 'nearest' }); }
  }
  function pick(i) {
    var o = list[i];
    if (!o) return;
    $('q').value = label(o);
    close();
    show(o, false);
  }

  function wire() {
    Array.prototype.forEach.call(document.querySelectorAll('#guess .chk-btn'), function (b) {
      b.addEventListener('click', function () { if (!answered && cur) reveal(b.getAttribute('data-guess')); });
    });
    $('deal').addEventListener('click', deal);
    var q = $('q');
    q.addEventListener('input', suggest);
    q.addEventListener('blur', function () { setTimeout(close, 120); });
    q.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowDown') { e.preventDefault(); if (list.length) mark(Math.min(sel + 1, list.length - 1)); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); if (list.length) mark(Math.max(sel - 1, 0)); }
      else if (e.key === 'Enter') { e.preventDefault(); pick(sel >= 0 ? sel : 0); }
      else if (e.key === 'Escape') { close(); }
    });
    // Space or Enter deals another once the stamp is down (buttons and links keep their own keys)
    document.addEventListener('keydown', function (e) {
      if (!answered || (e.key !== ' ' && e.key !== 'Enter')) return;
      var t = e.target, tag = t && t.tagName;
      if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'BUTTON' || tag === 'A' || tag === 'SELECT') return;
      e.preventDefault();
      deal();
    });
  }

  LP.load('two_records.json').then(function (T) {
    ENDS = T && T.record_ends ? LP.fmtDate(T.record_ends) : '';
    ALL = ((T && T.outbreaks) || []).filter(function (o) { return o && o.state && o.verdict; });
    ALL.forEach(function (o) { o._h = hay(o); });
    DECK = shuffle(ALL.filter(function (o) { return TRUTH[o.verdict] && o.first_press_headline; }));
    wire();
    if (reduce) document.documentElement.classList.add('chk-still');
    deal();
  }).catch(function (e) { if (window.console) console.warn(e); });
})();
