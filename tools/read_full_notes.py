#!/usr/bin/env python3
"""Recover the full text of each outbreak's note for the reports of 2016 onward.

In these reports the table finder splits the "Comments / action taken" column into one cell per printed
line, and the reader kept only the first line or two. Every outbreak from 2016 on has a printed code
(for example OR/JAJ/2025/24/1042), so the note can be recovered from the words on the page without the
table finder: the note is every word in the last column between the top of one code and the top of the
next, running on to the top of the following page when a row is split across pages.

A recovered note is used only if it begins with the same words the reader already has for that row, so a
row can never be given another row's note. Writes data/notes_full.json: {"report|code": note}.

    python3 tools/read_full_notes.py            # reads only reports not yet in the file
"""
import collections
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')
PDFS = os.environ.get('LAG_PHASE_PDFS', os.path.join(HERE, '..', '..', 'cache', 'idsp_pdfs'))
OUT = os.path.join(DATA, 'notes_full.json')

CODE = re.compile(r'^[A-Z]{2}/[A-Z]{2,5}/+20\d\d/\d')
STOP = re.compile(r'DISEASE OUTBREAKS OF PREVIOUS|FOLLOW[- ]?UP OF DISEASE|OUTBREAKS OF PREVIOUS WEEKS|COVID-19 STATUS', re.I)
squash = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())


def lines_of(words):
    """Words grouped into printed lines, top to bottom; each line is (top, [words left to right])."""
    out = []
    for w in sorted(words, key=lambda w: (round(w[1]), w[0])):
        if out and abs(out[-1][0] - w[1]) < 4:
            out[-1][1].append(w)
        else:
            out.append([w[1], [w]])
    return [(top, sorted(ws, key=lambda w: w[0])) for top, ws in out]


def rules_of(page):
    """Horizontal ruled lines of the page's tables: [(y, x from, x to)]."""
    out = []
    for d in page.get_drawings():
        for item in d['items']:
            if item[0] == 'l':
                a, b = item[1], item[2]
                if abs(a.y - b.y) < 1.5 and abs(a.x - b.x) > 30:
                    out.append((a.y, min(a.x, b.x), max(a.x, b.x)))
            elif item[0] == 're':
                r = item[1]
                if r.width > 30:
                    if r.height < 3:
                        out.append(((r.y0 + r.y1) / 2, r.x0, r.x1))
                    else:
                        out += [(r.y0, r.x0, r.x1), (r.y1, r.x0, r.x1)]
    return out


def note_boxes(page):
    """The filled boxes of the last column: one per row in the layouts of 2019 onward."""
    W, out = page.rect.width, set()
    for d in page.get_drawings():
        for item in d['items']:
            if item[0] == 're':
                r = item[1]
                if r.x0 > 0.5 * W and r.width > 80 and r.height > 15:
                    out.add((round(r.x0, 1), round(r.y0, 1), round(r.x1, 1), round(r.y1, 1)))
    if not out:
        return []
    right = max(b[2] for b in out)
    return sorted((b for b in out if b[2] > right - 6), key=lambda b: b[1])     # the rightmost column only


def page_rows(page):
    """For one page: its words, its outbreak rows as (code, top edge, bottom edge), and its stop lines.

    A row's edges are the ruled lines just above and below its code, so it does not matter whether the
    code is printed at the top of the row or in the middle of it."""
    words = page.get_text('words')
    rules = rules_of(page)
    codes = [w for w in words if CODE.match(w[4]) and w[0] < page.rect.width * 0.3]
    codes.sort(key=lambda w: w[1])
    boxes = note_boxes(page)
    rows = []
    for i, c in enumerate(codes):
        over = [y for y, xa, xb in rules if xa <= c[2] and xb >= c[0]]
        above = [y for y in over if y <= c[1] + 2]
        below = [y for y in over if y >= c[3] + 6]              # +6: a code on two lines has no rule between them
        top = max(above) if above else c[1] - 14
        bottom = min(below) if below else (codes[i + 1][1] if i + 1 < len(codes) else page.rect.height)
        tail = [w for w in words if c[1] + 4 < w[1] < bottom - 2 and w[0] >= c[0] - 8 and w[2] <= c[2] + 8 and re.fullmatch(r'[\dA-Z/]{1,8}', w[4])]
        code = c[4] + ''.join(w[4] for w in sorted(tail, key=lambda w: w[1]))
        plain_bottom = codes[i + 1][1] - 14 if i + 1 < len(codes) else page.rect.height
        middle = (c[1] + c[3]) / 2
        box = [b for b in boxes if b[1] - 1 <= middle <= b[3] + 1]
        box = min(box, key=lambda b: b[3] - b[1]) if box else None
        rows.append((code.replace(' ', ''), top, bottom, c[1] - 14, plain_bottom, box))
    used = {r[5] for r in rows if r[5]}
    first_row_top = min([r[5][1] for r in rows if r[5]] or [page.rect.height])
    # boxes above the first row that hold no code: the end of a note begun on the page before
    carried = [b for b in boxes if b not in used and b[3] <= first_row_top + 1 and b[1] > 30
               and not any(u[1] - 1 <= b[1] and b[3] <= u[3] + 1 for u in used)]
    words_in = lambda b: [w for w in words if w[0] >= b[0] - 1 and w[2] <= b[2] + 3 and w[1] >= b[1] - 2 and w[3] <= b[3] + 3]
    page_rows.carried = [w for b in carried for w in words_in(b) if not re.search(r'Comments|Action|Taken', w[4])]
    stops = [top for top, ws in lines_of(words) if STOP.search(' '.join(w[4] for w in ws))]
    return words, rows, stops


def notes_in(path, have):
    """{code: note} for one report. `have` maps each code the reader found to the start of its note."""
    import pymupdf
    doc = pymupdf.open(path)
    pages, carried = [], []
    for p in doc:
        pages.append(page_rows(p))
        carried.append(page_rows.carried)
    found = {}
    for n, (words, rows, stops) in enumerate(pages):
        width = doc[n].rect.width
        for i, row in enumerate(rows):
            code = row[0]
            start = have.get(code)
            if not start or not start.split():
                continue
            first = start.split()[0]
            best = ''
            # two ways to bound the row: the ruled lines round its code, or from its code to the next code
            # (for layouts that print the code at the top of the row). The longest note that begins with
            # the words the reader already has is kept; one that ends in a full stop is preferred.
            whole = lambda t: t.rstrip().endswith(('.', ')'))
            if row[5]:                                   # the row's own box in the last column
                b = row[5]
                take = [w for w in words if w[0] >= b[0] - 1 and w[2] <= b[2] + 3 and w[1] >= b[1] - 2 and w[3] <= b[3] + 3]
                if i + 1 == len(rows) and n + 1 < len(pages) and carried[n + 1]:
                    take = take + [(w[0], w[1] + 10000, w[2], w[3] + 10000, w[4]) for w in carried[n + 1]]
                text = ' '.join(' '.join(w[4] for w in ws) for _, ws in lines_of(take)).strip()
                if squash(text).startswith(squash(start)[:45]):
                    best = text
            for top, bottom in ((row[1], row[2]), (row[3], row[4])):
                if best and whole(best):
                    break
                bottom = min([s for s in stops if top < s < bottom] + [bottom])
                band = [w for w in words if top - 1 <= w[1] < bottom - 1]
                lead = [w for w in band if w[4] == first and w[0] > width * 0.45]      # where the note's column begins
                if not lead:
                    continue
                left = min(w[0] for w in lead) - 2
                first_top = min(w[1] for w in lead if w[0] - 2 <= left + 1)
                take = [w for w in band if w[0] >= left and w[1] >= first_top - 2]
                # a row split across pages: the note runs on at the top of the next page, above its first row
                if i + 1 == len(rows) and bottom > doc[n].rect.height * 0.8 and n + 1 < len(pages):
                    w2, r2, s2 = pages[n + 1]
                    limit = min([min(r2[0][1], r2[0][3]) if r2 else doc[n + 1].rect.height * 0.5] + [x for x in s2])
                    more = [w for w in w2 if w[0] >= left and 55 < w[1] < limit - 1]
                    if more and len(more) < 220 and not any(CODE.match(w[4]) for w in more):
                        take += [(w[0], w[1] + 10000, w[2], w[3] + 10000, w[4]) for w in more]
                text = ' '.join(' '.join(w[4] for w in ws) for _, ws in lines_of(take))
                text = re.sub(r'\s*\d+\s*\|\s*P\s*a\s*g\s*e\s*', ' ', text).strip()
                if not squash(text).startswith(squash(start)[:45]):
                    continue
                if (whole(text), len(text)) > (whole(best), len(best)):
                    best = text
            if best:
                found[code] = best
    return found


def main():
    done = json.load(open(OUT)) if os.path.exists(OUT) else {}
    seen_reports = {k.split('|')[0] for k in done} | set(done.get('_reports_read', []))
    csv.field_size_limit(10 ** 9)
    have = collections.defaultdict(dict)
    with open(os.path.join(DATA, 'outbreaks_raw.csv')) as fh:
        for r in csv.DictReader(fh):
            if r['uid'] and int(r['year']) >= 2016 and len(r['comment'].strip()) >= 25:
                have[r['source']][r['uid'].replace(' ', '')] = r['comment'].strip()[:60]
    read = list(done.get('_reports_read', []))
    for source in sorted(have):
        if source in seen_reports:
            continue
        path = os.path.join(PDFS, source)
        if not os.path.exists(path):
            continue
        try:
            for code, note in notes_in(path, have[source]).items():
                done[source + '|' + code] = note
        except Exception as err:
            print('could not read', source, err, file=sys.stderr)
        read.append(source)
        if len(read) % 40 == 0:
            done['_reports_read'] = read
            json.dump(done, open(OUT, 'w'))
            print(len(read), 'reports,', len(done) - 1, 'notes recovered', flush=True)
    done['_reports_read'] = read
    json.dump(done, open(OUT, 'w'))
    print('finished:', len(read), 'reports,', len(done) - 1, 'notes recovered')


if __name__ == '__main__':
    main()
