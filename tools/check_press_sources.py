#!/usr/bin/env python3
"""Does each news page say what the press record says it does?

The press record was written by AI models, and a model can misread a story or name a page that does not
carry it. This opens the source page of every entry again, with plain code and no model, and looks for
two things in the page's own text: the place the entry names, and the count it gives (people ill, or deaths).

It is a floor, not a verdict. A page in Hindi or Odia writes the place in its own script, so the place
test is run only on pages in English. A count can be on the page as a word ("a dozen") or in a later
report (the entry's second link is opened too). A page that refuses automatic readers cannot be checked.

    python3 tools/check_press_sources.py        # writes data/press_sources_check.json   (network only; about five minutes)
"""
import collections
import datetime as dt
import html
import json
import os
import re
import time
import urllib.request

import two_records as tr

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
AGENT = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'
WORDS = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten',
         11: 'eleven', 12: 'twelve', 13: 'thirteen', 14: 'fourteen', 15: 'fifteen', 20: 'twenty'}
DEVANAGARI = str.maketrans('०१२३४५६७८९', '0123456789')


def page_text(url, cache={}):
    """The words on a page, or None if it would not open."""
    if url not in cache:
        try:
            req = urllib.request.Request(url, headers={'User-Agent': AGENT, 'Accept': 'text/html,*/*'})
            with urllib.request.urlopen(req, timeout=15) as r:
                raw = r.read(3_000_000).decode('utf-8', 'ignore')
            raw = re.sub(r'<(script|style|noscript)[^>]*>.*?</\1>', ' ', raw, flags=re.S | re.I)
            cache[url] = html.unescape(re.sub(r'<[^>]+>', ' ', raw)).translate(DEVANAGARI)
        except Exception:
            cache[url] = None
        time.sleep(0.3)
    return cache[url]


def names_place(entry, text):
    """Is a place the entry names (village, ward, school, district) written on the page?"""
    wanted = tr.words(' '.join([entry.get('place') or '', entry['district']] + list(entry.get('district_other_names') or [])))
    wanted = {w for w in wanted if len(w) >= 5}
    on_page = {tr.sound(w) for w in re.findall(r'[a-z]{4,}', text.lower())}
    return bool(wanted & on_page), sorted(wanted)


def has_number(n, text):
    if n is None or n <= 0:
        return None
    digits = r'(?<![\d,.])%s(?![\d,])' % re.sub(r'(?<=\d)(?=(\d{3})+$)', ',?', str(n))
    if re.search(digits, text):
        return True
    return bool(n in WORDS and re.search(r'\b%s\b' % WORDS[n], text, re.I))


def check(entry):
    urls = [entry['first_press_url']] + ([entry['peak_url']] if entry.get('peak_url') and entry['peak_url'] != entry['first_press_url'] else [])
    texts = [page_text(u) for u in urls]
    opened = [t for t in texts if t]
    out = {'state': entry['state'], 'district': entry['district'], 'first_press_date': entry['first_press_date'],
           'first_press_url': entry['first_press_url'], 'language': entry.get('source_language') or 'not stated',
           'pages_tried': len(urls), 'pages_opened': len(opened)}
    if not opened:
        return out
    both = ' '.join(opened)
    out['place_named'], out['place_words'] = names_place(entry, both)
    ill, dead = has_number(entry.get('cases_reported'), both), has_number(entry.get('deaths_reported'), both)
    out['count_found'] = None if ill is None and dead is None else bool(ill or dead)
    out['counts_looked_for'] = {'ill': entry.get('cases_reported'), 'deaths': entry.get('deaths_reported')}
    return out


def main():
    record = json.load(open(os.path.join(DATA, 'press_record_2026.json')))
    rows = [check(e) for e in record['outbreaks']]
    opened = [r for r in rows if r['pages_opened']]
    english = [r for r in opened if r['language'].lower() == 'english']
    counted = [r for r in opened if r.get('count_found') is not None]
    out = {
        'about': __doc__.split('\n\n')[1].replace('\n', ' '),
        'limits': __doc__.split('\n\n')[2].replace('\n', ' '),
        'checked_on': dt.date.today().isoformat(),
        'entries': len(rows),
        'page_opened': len(opened),
        'page_did_not_open': len(rows) - len(opened),
        'in_english_and_opened': len(english),
        'in_english_and_names_the_place': sum(r['place_named'] for r in english),
        'opened_with_a_count_to_look_for': len(counted),
        'count_found_on_the_page': sum(r['count_found'] for r in counted),
        'in_english_place_and_count_both_found': sum(r['place_named'] and r.get('count_found') is not False for r in english),
        'by_language_opened': dict(collections.Counter(r['language'] for r in opened).most_common()),
        'to_read_by_eye': [r for r in english if not r['place_named']] + [r for r in counted if r['count_found'] is False],
        'entries_checked': rows,
    }
    json.dump(out, open(os.path.join(DATA, 'press_sources_check.json'), 'w'), indent=1, ensure_ascii=False)
    print({k: v for k, v in out.items() if k not in ('entries_checked', 'to_read_by_eye', 'about', 'limits')}, len(out['to_read_by_eye']))


if __name__ == '__main__':
    main()
