#!/usr/bin/env python3
"""Open the source page of every outbreak in the press record and write down which ones opened.

A page that does not open here may only be refusing automatic readers: the count is a floor.

    python3 tools/check_press_links.py        # writes data/press_links.json
"""
import collections
import datetime as dt
import json
import os
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
AGENT = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'


def status(url):
    for method in ('GET',):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': AGENT, 'Accept': 'text/html,*/*'}, method=method)
            with urllib.request.urlopen(req, timeout=12) as r:
                r.read(2048)
                return r.status
        except urllib.error.HTTPError as e:
            return e.code
        except Exception as e:           # no answer, bad certificate, timed out
            return type(e).__name__


def main():
    record = json.load(open(os.path.join(DATA, 'press_record_2026.json')))
    urls = sorted({e['first_press_url'] for e in record['outbreaks']})
    got = {}
    for i, url in enumerate(urls):
        got[url] = status(url)
        time.sleep(0.4)
    opened = [u for u, s in got.items() if s == 200]
    out = {'about': __doc__.split('\n\n')[0] + ' ' + 'A page that does not open here may only be refusing automatic readers.',
           'checked_on': dt.date.today().isoformat(), 'tried': len(urls), 'opened': len(opened),
           'answers': dict(collections.Counter(str(s) for s in got.values()).most_common()),
           'did_not_open': {u: s for u, s in got.items() if s != 200}}
    json.dump(out, open(os.path.join(DATA, 'press_links.json'), 'w'), indent=1)
    print({k: v for k, v in out.items() if k not in ('did_not_open', 'about')})


if __name__ == '__main__':
    main()
