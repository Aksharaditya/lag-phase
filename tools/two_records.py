#!/usr/bin/env python3
"""Two records of India's outbreaks in 2026: the government's, and one built from the news.

The press record (data/press_record_2026.json) was written by AI models reading the news region by
region, in English and in local languages, told not to open the government's weekly reports. Every
entry names the page it came from. This tool holds each entry against the government record:

  in both                  the government record has an outbreak of the same kind, in that district, in
                           those weeks. With the press date and the report week, who had it first.
  under another name       no such row, but a related kind of outbreak began there in the same weeks
  not in the record        neither, in a week the public record already covers
  too recent to judge      reported so close to the end of the public record that a late listing could
                           still come
  after the record ends    reported after the last week the public record covers: it cannot be there yet

The press record is what the models found, not every story printed. It can show that the government
record lacks an outbreak. It cannot show that the press caught everything, and a press count can be wrong.

    python3 tools/two_records.py             # merges ../cache/press_2026/*.json if present, then compares
"""
import collections
import datetime as dt
import difflib
import glob
import json
import os
import re
import statistics as st

import build_data as bd
import press_check as pc

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
SITE = os.path.join(HERE, '..', 'site', 'data')
INBOX = os.path.join(HERE, '..', '..', 'cache', 'press_2026_recovered')    # every entry the readers wrote: see the method page
RECORD = os.path.join(DATA, 'press_record_2026.json')
YEAR = 2026
LATE_LISTING_ROOM = 56          # days: an outbreak reported this close to the record's end may yet be listed late
FAMILIES = set(pc.FAMILY) | {'other'}
# An outbreak that starts and is noticed within days (a feast, a water pipe) must be matched closely in time, or one
# school's food poisoning in March is paired with another's in February. A slow one (jaundice, measles) gets more room.
# The readers were asked for local outbreaks. A few entries are a district's dengue or malaria count for the season:
# the government lists outbreaks, not season totals, so those cannot be held against it and are left out by name.
SEASON = re.compile(r"\bsurge\b|season total|count this season|\bthis year\b|district[- ]wide|since january|[- ]month \w+ count|"
                    r"for the year|climbed from", re.I)
SEARCH_PAGES = True      # tests turn this off: they have no reports to search
QUICK = {'food_poisoning', 'cholera_diarrhoea', 'nipah'}
ROOM = {True: (7, 5), False: (30, 14)}        # days before the start the press gives, days after its first report
LISTED = (45, 150)                           # a row that names the same place counts if listed in this span, whatever its start date
PLAIN = set("""village villages school schools block panchayat panchayats district hostel hostels ward wards nagar colony area areas
primary government residential college hospital municipal corporation town tehsil taluk taluka mandal other gram under police
station several across girls boys students children kendra ashram anganwadi vidyalaya middle higher secondary upper wedding
marriage function feast temple market medical centre center health community slum locality localities settlement hamlet
nearby adjoining rural urban tribal sevashram kasturba gandhi kanya awasiya eklavya model public private high junior senior
south north east west central upazila sub-district subdivision division mohalla basti tola para pada sahi street road
""".split())
# Kinds the readers were not given a family for, found by a word in the press's own name for the disease.
BY_WORD = [('chickenpox|chicken pox|varicella', ['Chickenpox']), ('mumps', ['Mumps']), ('typhoid|enteric fever', ['Typhoid']),
           ('rabies', ['Rabies']), ('chikungunya', ['Chikungunya']), ('anthrax', ['Anthrax']),
           ('hand,? foot|hfmd|tomato f', ['Hand, foot and mouth disease']), ('mening', ['Meningitis']),
           ('zika', ['Zika']), ('crimean|cchf', ['Crimean-Congo fever']), ('whooping|pertussis', ['Whooping cough'])]
LOOSE = ['Other', 'Not stated', 'Fever, cause not established']


def kinds(e):
    """(disease groups of the government record that are the same kind, groups that are a related kind).

    The press says "food poisoning" and the record "acute gastroenteritis" for the same sick schoolchildren: those are
    one kind here. Another name means a different disease: cholera in the press, food poisoning in the record."""
    fam, gut = e['disease_family'], ['Food poisoning', 'Acute diarrhoeal disease', 'Poisoning, other']
    if fam == 'food_poisoning':
        return gut + ['Cholera'], []
    if fam == 'cholera_diarrhoea':
        return (['Cholera'], gut) if re.search('cholera', e['disease'], re.I) else (gut + ['Cholera'], [])
    if fam != 'other':
        return pc.FAMILY[fam], pc.RELATED.get(fam, [])
    for pattern, groups in BY_WORD:
        if re.search(pattern, e['disease'], re.I):
            return groups, LOOSE
    return LOOSE, []


# A disease both records call by its own name is the same kind whatever group the cleaning put it in:
# the record lists "Chandipura Virus" among other diseases, the press calls it encephalitis.
NAMED = ['chandipur', 'nipah', 'anthrax', 'rabies', 'kyasanur|kfd|monkeyfever', 'scrubtyphus', 'leptospir', 'diphtheria', 'measles',
         'mumps', 'chickenpox|varicella', 'typhoid', 'cholera', 'hepatitis|jaundice', 'dengue', 'malaria', 'chikungunya', 'zika',
         'mening', 'guillain|gbs', 'pertussis|whoopingcough', 'influenza|h1n1|h3n2', 'handfoot|hfmd', 'melioidosis', 'brucell',
         'amoebic|naegleria', 'crimean|cchf', 'encephalitis|aes']


def named_alike(press_name, record_name):
    a, b = re.sub(r'[^a-z0-9]', '', press_name.lower()), re.sub(r'[^a-z0-9]', '', record_name.lower())
    return any(re.search(n, a) and re.search(n, b) for n in NAMED)


SOUNDS = [('ee', 'i'), ('oo', 'u'), ('ou', 'u'), ('aa', 'a'), ('y', 'i'), ('w', 'v'), ('z', 'j'), ('ph', 'f'), ('th', 't'),
          ('dh', 'd'), ('bh', 'b'), ('kh', 'k'), ('gh', 'g'), ('sh', 's'), ('ch', 'c'), ('q', 'k')]


def sound(word):
    """A place name with the spelling differences of transliteration taken out: Poonia and Puniya are one village."""
    for a, b in SOUNDS:
        word = word.replace(a, b)
    return re.sub(r'(.)\1', r'\1', word)


def words(text, skip=()):
    return {sound(w) for w in re.findall(r'[a-z]{4,}', (text or '').lower()) if w not in PLAIN and w not in skip}


def where(note):
    """The part of a government note that says where: later sentences name laboratories in other towns."""
    return re.split(r'District (?:and Block )?RRTs?|\binvestigated\b', note or '')[0][:300]


def everyday_words(rows):
    """Words in more than one in 150 of the record's 'reported from' sentences (cases, from, pain, school):
    they are not the name of a place."""
    seen = collections.Counter(w for r in rows for w in words(where(r['comment'])))
    return {w for w, n in seen.items() if n > len(rows) / 150.0}


def names_the_place(place_words, note):
    """Does the government's note say the outbreak was reported from a place the press named?

    Only the sentence that says where is read: later sentences name laboratories in other towns."""
    theirs = words(where(note))
    for w in place_words:
        need = 0.88 if len(w) <= 5 else 0.8
        if w in theirs or any(difflib.SequenceMatcher(None, w, t).ratio() >= need for t in theirs):
            return True
    return False


SECOND_LOOK = os.path.join(DATA, 'two_records_second_look.json')
LOOKED = {}     # what the search of the reports found for each outbreak not matched, kept in data/ (see have_reports)


def have_reports():
    """Are the weekly reports themselves here? They are 500 MB and not in the repository. With them, the second
    look is run afresh and saved; without them (the check job, a fresh clone) the saved result is used, so the
    numbers come out the same."""
    return os.path.exists(os.path.join(pc.PDFS, '%d_01.pdf' % YEAR))


def year_pages(cache={}):
    """The text of every page of the year's weekly reports, letters only, spelling differences taken out."""
    if not cache:
        import pymupdf
        for entry in json.load(open(os.path.join(DATA, 'reports.json'))):
            path = os.path.join(pc.PDFS, entry.get('file') or '-')
            if int(entry['year']) == YEAR and os.path.exists(path):
                cache[entry['file']] = [sound(pc.norm(page.get_text())) for page in pymupdf.open(path)]
    return cache


def place_in_reports(place_words, district_names):
    """Pages of the year's reports that name both the district and one of the places, whatever row they sit in."""
    names, districts = [w for w in place_words if len(w) >= 6], [sound(n) for n in district_names]
    return [{'report': f, 'page': i + 1, 'word': w} for f, pages in sorted(year_pages().items())
            for i, text in enumerate(pages) if any(d in text for d in districts) for w in names if w in text]


def compare(e, rows, places, spellings, made, everyday=frozenset()):
    """Hold one press outbreak against the government record.

    The same outbreak is a row of the same State, district and kind that either names the place the press
    named, or, where none does, began within a few days of the press's dates. A row that names the place wins."""
    press = pc.as_date(e['first_press_date'])
    began = min(pc.as_date(e.get('began')) or press, press)
    before, after = ROOM[e['disease_family'] in QUICK]
    lo, hi = began - dt.timedelta(days=before), press + dt.timedelta(days=after)
    listed_lo, listed_hi = began - dt.timedelta(days=LISTED[0]), press + dt.timedelta(days=LISTED[1])
    state, canon = pc.norm(e['state']), pc.canonical(places, e['state'], e)
    names = pc.names_of(e)
    if canon:
        names |= spellings.get((state, canon), set()) | {pc.norm(canon)}
    place = words(e.get('place')) - words(e['district'] + ' ' + e['state'] + ' ' + (canon or '')) - everyday
    here = [r for r in rows if pc.norm(r['state']) == state
            and ((canon and r['district_matched'] == canon) or pc.norm(r['district']) in names)]
    same_kind, related_kind = kinds(e)
    alike = lambda r: r['disease_group'] in same_kind or named_alike(e['disease'], r['disease'])
    by_place = [r for r in here if (alike(r) or r['disease_group'] in related_kind)
                and listed_lo <= dt.date.fromisoformat(r['week_start']) <= listed_hi
                and dt.date.fromisoformat(r['start_date']) <= press + dt.timedelta(days=21) and names_the_place(place, r['comment'])]
    by_date = [r for r in here if alike(r)      # another disease in another village is another outbreak
               and lo <= dt.date.fromisoformat(r['start_date']) <= hi]
    if len(by_date) > 1:        # no row names the place: take the one row that began nearest, not every row in the span
        day = began if len(str(e.get('began') or '')) >= 10 else press
        by_date = [min(by_date, key=lambda r: abs((dt.date.fromisoformat(r['start_date']) - day).days))]
    got = by_place or by_date
    c = dict(e, district_in_the_record_as=canon, looked_for_a_start_between=[lo.isoformat(), hi.isoformat()])
    c['verdict'] = ('not in the record' if not got else
                    'in both' if any(alike(r) for r in got) else 'under another name')
    c['record_rows'] = [dict(pc.brief(r), note=r['comment'][:400]) for r in sorted(got, key=lambda r: r['start_date'])]
    if got:
        c['matched_by'] = 'the place named' if by_place else 'district, kind and dates'
        c['record_calls_it'] = sorted({' '.join(r['disease'].split()) for r in got})
        c['record_cases'] = sum(pc.number(r['cases']) for r in got)
        c['record_deaths'] = sum(pc.number(r['deaths']) for r in got)
        first = min(got, key=lambda r: r['week_start'])
        c['record_listed_late'] = first['kind'] == 'late'
        told = [dt.date.fromisoformat(r['report_date']) for r in got if r['report_date']]
        if told:        # the day the district reported it to the programme, as the row prints it
            c['record_reporting_date'] = min(told).isoformat()
            c['press_minus_reporting_date_days'] = (press - min(told)).days
        if made.get(first['source']):   # the day the weekly report that lists it was made: nobody outside could read it sooner
            c['report_made_on'] = made[first['source']].isoformat()
            c['press_ahead_of_the_report_days'] = (made[first['source']] - press).days
    elif not SEARCH_PAGES:
        c['reports_searched_for_the_name'], c['reports_naming_the_district'] = pc.search_reports(names, press, began)
    else:
        key = '|'.join((e['state'], e['district'], e['first_press_url']))
        if have_reports():
            searched, hits = pc.search_reports(names, press, began)
            LOOKED[key] = {'reports_searched_for_the_name': searched, 'reports_naming_the_district': hits,
                           'place_words_searched': sorted(w for w in place if len(w) >= 6),
                           'pages_of_the_year_naming_the_place': place_in_reports(place, names)[:8]}
        c.update(LOOKED.get(key, {}))
    return c


def same_place(a, b, if_unnamed=True):
    mine, theirs = words(a.get('place')), words(b.get('place'))
    if not mine or not theirs:
        return if_unnamed
    return any(difflib.SequenceMatcher(None, w, t).ratio() >= 0.8 for w in mine for t in theirs)


def tidy(entry, region):
    """One entry as the tools expect it, or None with the reason it cannot be used."""
    e = dict(entry)
    for k in ('state', 'district', 'disease'):
        if not str(e.get(k) or '').strip():
            return None, 'no ' + k
    when = pc.as_date(e.get('first_press_date'))
    if not when or len(str(e.get('first_press_date'))) < 10:
        return None, 'no dated report'
    if when.year != YEAR:
        return None, 'report not dated in %d' % YEAR
    if not str(e.get('first_press_url') or '').startswith('http'):
        return None, 'no source page'
    if SEASON.search(' '.join(str(e.get(k) or '') for k in ('place', 'disease', 'note'))):
        return None, "a season's count for a whole district or city, not one outbreak"
    e['disease_family'] = e.get('disease_family') if e.get('disease_family') in FAMILIES else 'other'
    e['district_other_names'] = [n for n in (e.get('district_other_names') or []) if isinstance(n, str)]
    for k in ('cases_reported', 'deaths_reported', 'deaths_official'):
        try:
            e[k] = None if e.get(k) in (None, '') else int(float(e[k]))
        except (TypeError, ValueError):
            e[k] = None
    e['region_read'] = region
    e.pop('recovered_from', None) if e.get('recovered_from') not in ('log', 'copy') else None
    return e, ''


def merge_inbox(places):
    """Fold the models' regional lists into one press record, one entry per outbreak."""
    files = sorted(glob.glob(os.path.join(INBOX, '*.json')))
    if not files:
        return None
    kept, dropped = {}, collections.Counter()
    for path in files:
        try:
            got = json.load(open(path))
        except ValueError:
            dropped['file could not be read: ' + os.path.basename(path)] += 1
            continue
        for entry in got.get('outbreaks', []):
            e, why = tidy(entry, got.get('region') or os.path.basename(path)[:-5])
            if not e:
                dropped[why] += 1
                continue
            canon = pc.canonical(places, e['state'], e) or pc.norm(e['district'])
            when = pc.as_date(e['first_press_date'])
            # the same outbreak found by two readers: same district and kind, reports within three weeks, and a
            # place name in common. Two schools in one district in one week are two outbreaks.
            same = [k for k in kept if k[:2] == (pc.norm(e['state']), canon)
                    and ((k[2] == e['disease_family'] and abs((k[3] - when).days) <= 21 and same_place(kept[k], e))
                         # one hostel, one week, reported once as diarrhoea and once as jaundice: one outbreak
                         or (abs((k[3] - when).days) <= 7 and same_place(kept[k], e, if_unnamed=False)))]
            if same:
                old = kept.pop(same[0])
                dropped['same outbreak found twice (kept once)'] += 1
                final = [x for x in (old, e) if x.get('recovered_from') not in ('log', 'copy')]
                if len(final) == 1:      # one is an earlier draft the reader later replaced: the reader's last word stands
                    e = final[0]
                else:
                    first, other = (old, e) if pc.as_date(old['first_press_date']) <= when else (e, old)
                    best = dict(first)
                    for k in ('cases_reported', 'deaths_reported'):
                        if (other.get(k) or 0) > (first.get(k) or 0):
                            best[k], best['peak_url'], best['peak_date'] = other[k], other.get('peak_url') or other['first_press_url'], other.get('peak_date') or other['first_press_date']
                    if best.get('deaths_official') is None:
                        best['deaths_official'] = other.get('deaths_official')
                    best['region_read'] = first['region_read'] if first['region_read'] == other['region_read'] else first['region_read'] + ' + ' + other['region_read']
                    e = best
                when = pc.as_date(e['first_press_date'])
            kept[(pc.norm(e['state']), canon, e['disease_family'], when, len(kept) + sum(dropped.values()))] = e
    compiled = (json.load(open(RECORD)).get('compiled_on') if os.path.exists(RECORD) else None) or dt.date.today().isoformat()
    record = {
        'compiled_on': compiled,
        'about': 'A press record of disease outbreaks in India in %d. Compiled on %s by AI models (Claude Sonnet) reading the '
                 'news region by region, in English and in local languages, told not to open the weekly outbreak reports. '
                 'Each entry names the page it came from. It is what the models found, not every story printed.' % (YEAR, compiled),
        'readers': 6,
        'entries_left_out': dict(dropped),
        'outbreaks': sorted(({k: v for k, v in e.items() if k != 'recovered_from'} for e in kept.values()), key=lambda e: e['first_press_date']),
    }
    json.dump(record, open(RECORD, 'w'), indent=1, ensure_ascii=False)
    return record


def read_by_eye():
    """Entries whose news page was opened and read after the code check could not confirm it."""
    path = os.path.join(DATA, 'press_sources_read_by_eye.json')
    return json.load(open(path)) if os.path.exists(path) else {'entries': {}}


def correct(record):
    """Where a page was read and prints a different count from the entry, the entry takes the page's count."""
    read, before = read_by_eye()['entries'], json.dumps(record, sort_keys=True)
    for e in record['outbreaks']:
        fix = (read.get('|'.join((e['state'], e['district'], e['first_press_url']))) or {}).get('corrected')
        if fix:
            for k, v in fix.items():
                e[k] = v['now']
            e['corrected_after_reading_the_page'] = fix
    if json.dumps(record, sort_keys=True) != before:
        json.dump(record, open(RECORD, 'w'), indent=1, ensure_ascii=False)
    return record


def main():
    places = bd.Places()
    record = correct(merge_inbox(places) or json.load(open(RECORD)))
    compiled_on = dt.date.fromisoformat(record['compiled_on'])
    if os.path.exists(SECOND_LOOK):
        LOOKED.update(json.load(open(SECOND_LOOK)))
    rows = pc.load_rows()
    record_ends = max(dt.date.fromisoformat(r['week_start']) for r in rows) + dt.timedelta(days=6)
    spellings = {}
    for r in rows:
        if r['district_matched'] and r['match'] in ('exact', 'close'):
            spellings.setdefault((pc.norm(r['state']), r['district_matched']), set()).add(pc.norm(r['district']))
    spellings = {k: {n for n in v if len(n) >= 5} for k, v in spellings.items()}

    made = {}
    for line in open(os.path.join(DATA, 'outbreaks_raw_files.jsonl')):
        f = json.loads(line)
        if bd.pdf_date(f.get('created', '')):
            made[f['file']] = bd.pdf_date(f['created'])

    everyday = everyday_words(rows)
    out = []
    for e in record['outbreaks']:
        press = pc.as_date(e['first_press_date'])
        began = min(pc.as_date(e.get('began')) or press, press)
        if began > record_ends:
            c = dict(e, verdict='after the record ends', district_in_the_record_as=pc.canonical(places, e['state'], e))
        else:
            c = compare(e, rows, places, spellings, made, everyday)
            if c['verdict'] == 'not in the record' and press > record_ends - dt.timedelta(days=LATE_LISTING_ROOM):
                c['verdict'] = 'too recent to judge'
        out.append(c)

    if SEARCH_PAGES and have_reports():
        keep = {'|'.join((c['state'], c['district'], c['first_press_url'])) for c in out}
        json.dump({k: LOOKED[k] for k in sorted(LOOKED) if k in keep}, open(SECOND_LOOK, 'w'), indent=1, ensure_ascii=False)

    by_rows = collections.OrderedDict()
    for c in out:
        key = tuple(sorted(r['uid'] for r in c.get('record_rows', []))) if c.get('matched_by') == 'the place named' else id(c)
        by_rows.setdefault(key, []).append(c)
    out, folded = [], 0
    for group in by_rows.values():
        group.sort(key=lambda c: c['first_press_date'])
        first = group[0]
        for later in group[1:]:          # the government rows are the same: keep the first report, and the highest counts
            folded += 1
            first.setdefault('later_press_reports', []).append({'date': later['first_press_date'], 'url': later['first_press_url'],
                                                                'disease': later['disease'], 'deaths_reported': later.get('deaths_reported')})
            first.setdefault('counts_in_the_first_report', {k: first.get(k) for k in ('cases_reported', 'deaths_reported', 'deaths_official')})
            for k in ('cases_reported', 'deaths_reported'):
                if (later.get(k) or 0) > (first.get(k) or 0):
                    first[k], first['peak_url'], first['peak_date'] = later[k], later.get('peak_url') or later['first_press_url'], later.get('peak_date') or later['first_press_date']
            if later.get('deaths_official') is not None:
                first['deaths_official'] = max(first.get('deaths_official') or 0, later['deaths_official'])
        out.append(first)
    record.setdefault('entries_left_out', {})
    if folded:
        record['entries_left_out']['a later report of an outbreak already listed (kept once)'] = folded

    for c in out:                    # where to draw it on the map: the district's point, as for the government's rows
        for name in [c['district']] + c.get('district_other_names', []):
            spot = places.find(c['state'], name)
            if spot[3] in ('exact', 'close'):
                c['lat'], c['lon'] = spot[1], spot[2]
                break

    by_hand = os.path.join(DATA, 'press_record_checked_by_hand.json')
    if os.path.exists(by_hand):          # sources opened and read again by hand: a note beside the entry, no count changed
        notes = json.load(open(by_hand))['entries']
        for c in out:
            note = notes.get('|'.join((c['state'], c['district'], c['first_press_url'])))
            if note:
                c['sources_read_again'] = note
    heads = os.path.join(DATA, 'press_headlines.json')
    if os.path.exists(heads):            # the headline each news page gives for itself (tools/fetch_press_headlines.py)
        heads = json.load(open(heads))['headlines']
        for c in out:
            got = heads.get(c['first_press_url'])
            if got:
                c['first_press_headline'] = ' '.join(got['headline'].split())
                c['first_press_paper'] = got['paper'].lstrip('@').split(' - ')[0].strip()
    eye = read_by_eye()
    for c in out:                        # pages the code check could not confirm, opened and read
        seen = eye['entries'].get('|'.join((c['state'], c['district'], c['first_press_url'])))
        if seen:
            c['source_read_by_eye'] = {k: seen[k] for k in ('finding', 'what_the_page_says', 'corrected') if k in seen}

    urls = {e['file']: e['url'] for e in json.load(open(os.path.join(DATA, 'reports.json'))) if e.get('file')}
    for c in out:
        for r in c.get('record_rows', []):
            if urls.get(r['source']):
                r['url'] = '%s#page=%s' % (urls[r['source']], r['page'])

    def count(v):
        return sum(c['verdict'] == v for c in out)
    IN = ('in both', 'under another name')
    judged = [c for c in out if c['verdict'] in IN + ('not in the record',)]
    both = [c for c in out if c['verdict'] in IN]
    sure = [c for c in both if c.get('matched_by') == 'the place named']
    ahead = [c['press_ahead_of_the_report_days'] for c in sure if 'press_ahead_of_the_report_days' in c]
    told = [c['press_minus_reporting_date_days'] for c in sure if 'press_minus_reporting_date_days' in c]
    deaths = lambda cs: sum(c.get('deaths_reported') or 0 for c in cs)
    with_deaths = [c for c in sure if (c.get('deaths_reported') or 0) > 0]
    weeks = collections.OrderedDict()
    day = dt.date.fromisocalendar(YEAR, 1, 1)
    while day <= compiled_on:
        weeks[day] = collections.Counter()
        day += dt.timedelta(days=7)
    for c in out:
        press = pc.as_date(c['first_press_date'])
        monday = press - dt.timedelta(days=press.weekday())
        if monday in weeks:
            weeks[monday][c['verdict']] += 1
    gov_weeks = collections.Counter()
    for r in rows:
        if not r['left_out_because'] and r['start_date'][:4] == str(YEAR):
            d = dt.date.fromisoformat(r['start_date'])
            gov_weeks[d - dt.timedelta(days=d.weekday())] += 1
    languages = collections.Counter(c.get('source_language') or 'not stated' for c in out)
    summary = {
        'about': record['about'],
        'limits': 'The press record is what the models found, not every story printed. It can show that the government record '
                  'lacks an outbreak; it cannot show that the press caught everything. A press count can be wrong. '
                  '"Not in the record" means the public weekly outbreak record: a State\'s own files, or the national '
                  'programme for that disease, may hold it.',
        'made_on': compiled_on.isoformat(),
        'year': YEAR,
        'record_ends': record_ends.isoformat(),
        'press_record_outbreaks': len(out),
        'from_sources_not_in_english': sum(v for k, v in languages.items() if k.lower() not in ('english', 'not stated')),
        'source_languages': dict(languages.most_common()),
        'could_be_judged': len(judged),
        'in_the_record': len(both),
        'in_the_record_pct': round(100.0 * len(both) / len(judged), 1) if judged else None,
        'matched_by_the_place_named': len(sure),
        'matched_by_district_kind_and_dates_only': len(both) - len(sure),
        'in_both': count('in both'),
        'under_another_name': count('under another name'),
        'not_in_the_record': count('not in the record'),
        'too_recent_to_judge': count('too recent to judge'),
        'after_the_record_ends': count('after the record ends'),
        # what the press outbreaks were, by kind of illness: the front page's "where they start" row reads this
        'by_kind': [{'kind': k,
                     'outbreaks': n,
                     'people_reported_ill': sum(c.get('cases_reported') or 0 for c in out if c['disease_family'] == k),
                     'not_in_the_record': sum(c['verdict'] == 'not in the record' for c in out if c['disease_family'] == k)}
                    for k, n in collections.Counter(c['disease_family'] for c in out).most_common()],
        'who_had_it_first': {
            'about': 'For outbreaks in both records where the government row names the place the press named. "Report made" is the creation date inside the weekly report that lists the '
                     'outbreak: nobody outside could read the record sooner. "Reporting date" is the day the row says the district '
                     'reported it to the programme; rows listed late print none.',
            'with_a_report_date': len(ahead),
            'press_ahead_of_the_report_days_median': st.median(ahead) if ahead else None,
            'press_ahead_of_the_report_days_least': min(ahead) if ahead else None,
            'with_a_reporting_date': len(told),
            'reported_to_the_programme_before_the_press': sum(d > 0 for d in told),
            'same_day': sum(d == 0 for d in told),
            'press_before_the_reporting_date': sum(d < 0 for d in told),
            'listed_late_by_the_record': sum(c.get('record_listed_late', False) for c in sure),
        },
        'deaths': {
            'about': 'The record prints deaths as known when the outbreak was listed; the press count is the highest a named '
                     'source gave (residents, local officials or the reporter), with the count officials confirmed beside it where the press gave one, and it can be wrong. Outbreaks in both records, matched by the place named, '
                     'where the press reported at least one death.',
            'outbreaks_with_press_deaths': len(with_deaths),
            'press': deaths(with_deaths),
            'press_counting_only_what_officials_confirmed': sum(c['deaths_reported'] if c.get('deaths_official') is None else c['deaths_official'] for c in with_deaths),
            'outbreaks_where_the_press_gives_an_official_count': sum(c.get('deaths_official') is not None for c in with_deaths),
            'record': sum(c['record_deaths'] for c in with_deaths),
            'record_shows_none': sum(c['record_deaths'] == 0 for c in with_deaths),
            'press_deaths_not_in_the_record': deaths([c for c in out if c['verdict'] == 'not in the record']),
            'press_deaths_after_the_record_ends': deaths([c for c in out if c['verdict'] == 'after the record ends']),
        },
        'not_in_the_record_checked_again': {
            'about': 'For each press outbreak the code did not find, every page of the year\'s weekly reports was searched for a page '
                     'that names both the district and the village, block or ward the press named, with spelling differences allowed.',
            'searched': sum('pages_of_the_year_naming_the_place' in c for c in out if c['verdict'] == 'not in the record'),
            'pages_naming_district_and_place': len({(h['report'], h['page']) for c in out if c['verdict'] == 'not in the record'
                                                    for h in c.get('pages_of_the_year_naming_the_place', [])}),
            'read_by_eye': json.load(open(os.path.join(DATA, 'two_records_checked.json'))) if os.path.exists(os.path.join(DATA, 'two_records_checked.json')) else None,
            'place_named_on_no_page': sum(c.get('pages_of_the_year_naming_the_place') == [] and bool(c.get('place_words_searched'))
                                          for c in out if c['verdict'] == 'not in the record'),
            'with_deaths_and_named_on_no_page': [
                {'district': c['district'], 'state': c['state'], 'deaths_reported': c['deaths_reported'], 'deaths_official': c.get('deaths_official')}
                for c in out if c['verdict'] == 'not in the record' and (c.get('deaths_reported') or 0) > 0
                and c.get('pages_of_the_year_naming_the_place') == [] and c.get('place_words_searched')],
        },
        'source_links': ({k: v for k, v in json.load(open(os.path.join(DATA, 'press_links.json'))).items() if k != 'did_not_open'}
                         if os.path.exists(os.path.join(DATA, 'press_links.json')) else None),
        'sources_checked_by_code': ({k: v for k, v in json.load(open(os.path.join(DATA, 'press_sources_check.json'))).items()
                                     if k not in ('entries_checked', 'to_read_by_eye')}
                                    if os.path.exists(os.path.join(DATA, 'press_sources_check.json')) else None),
        'sources_read_by_eye': ({k: eye[k] for k in ('about', 'read_on', 'read_by', 'entries_read', 'findings')} if eye['entries'] else None),
        'cases_reported_after_the_record_ends': sum(c.get('cases_reported') or 0 for c in out if c['verdict'] == 'after the record ends'),
        'entries_left_out_of_the_press_record': record.get('entries_left_out', {}),
        'weeks': [{'week_start': w.isoformat(), 'government_record': gov_weeks.get(w, 0) if w <= record_ends else None,
                   'press': dict(v)} for w, v in weeks.items()],
        'outbreaks': sorted(out, key=lambda c: c['first_press_date'], reverse=True),
    }
    for folder in (DATA, SITE):
        with open(os.path.join(folder, 'two_records.json'), 'w') as fh:
            json.dump(summary, fh, separators=(',', ':'), ensure_ascii=False)
    print({k: v for k, v in summary.items() if k not in ('outbreaks', 'weeks', 'about', 'limits')})


if __name__ == '__main__':
    main()
