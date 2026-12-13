#!/usr/bin/env python3
"""The headline each news page of the press record carries, in the page's own words and script.

Opens the first source page of every entry and reads the headline the page gives for itself (its
og:title, else its <title>) and the name of the paper (og:site_name, else the host). Nothing is written
by a model. A page that refuses automatic readers, or gives an error page, gets no headline.

    python3 tools/fetch_press_headlines.py      # writes data/press_headlines.json   (network only; a few minutes)
"""
import datetime as dt
import html
import json
import os
import re
import subprocess
import time
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
AGENT = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'
NOT_A_HEADLINE = re.compile(r'access denied|just a moment|attention required|not found|forbidden|error|are you a robot|captcha|^\s*$', re.I)


def meta(raw, name):
    for pat in (r'<meta[^>]+(?:property|name)=["\']%s["\'][^>]*content=["\']([^"\']*)["\']' % name,
                r'<meta[^>]+content=["\']([^"\']*)["\'][^>]*(?:property|name)=["\']%s["\']' % name):
        m = re.search(pat, raw, re.I)
        if m and m.group(1).strip():
            return html.unescape(m.group(1)).strip()
    return None


def tidy(title, paper):
    """Drop the paper's own name from the end of a headline: 'X - The Hindu' is 'X'."""
    parts = [p.strip() for p in re.split(r'\s+[|–—-]\s+', title) if p.strip()]
    words = set(re.findall(r'[a-z]{4,}', (paper or '').lower()))
    while len(parts) > 1 and (len(parts[-1]) < 45 and (words & set(re.findall(r'[a-z]{4,}', parts[-1].lower())) or re.search(r'news|times|online|\.com|\.in\b', parts[-1], re.I))):
        parts.pop()
    return max(parts[:2], key=len) if len(parts) > 1 and len(parts[0]) < 20 else parts[0]


def read(url):
    try:
        raw = subprocess.run(['curl', '-sL', '-m', '20', '-A', AGENT, '-H', 'Accept-Language: en-IN,en;q=0.9', url],
                             capture_output=True, timeout=30).stdout.decode('utf-8', 'ignore')
    except Exception:
        return None
    host = re.sub(r'^www\.', '', urlparse(url).netloc)
    paper = meta(raw, 'og:site_name') or host
    m = re.search(r'<title[^>]*>(.*?)</title>', raw, re.S | re.I)
    title = meta(raw, 'og:title') or (html.unescape(re.sub(r'\s+', ' ', m.group(1))).strip() if m else '')
    if not title or NOT_A_HEADLINE.search(title) or len(title) < 12:
        return None
    return {'headline': tidy(title, paper)[:220], 'paper': paper, 'host': host}


def main():
    record = json.load(open(os.path.join(DATA, 'press_record_2026.json')))
    out = {}
    for e in record['outbreaks']:
        got = read(e['first_press_url'])
        if got:
            out[e['first_press_url']] = got
        time.sleep(0.3)
    json.dump({'about': __doc__.split('\n\n')[1].replace('\n', ' '), 'read_on': dt.date.today().isoformat(),
               'entries': len(record['outbreaks']), 'with_a_headline': len(out), 'headlines': out},
              open(os.path.join(DATA, 'press_headlines.json'), 'w'), indent=1, ensure_ascii=False)
    print(len(record['outbreaks']), 'entries;', len(out), 'with a headline')


if __name__ == '__main__':
    main()
