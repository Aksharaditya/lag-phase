"""Read every outbreak row out of the IDSP weekly outbreak reports.

Usage: python3 tools/parse_reports.py <cache_dir> <out_csv>
Reports are read one at a time and saved after each one; re-running resumes where it stopped.

Each report is a PDF holding ruled tables. PyMuPDF finds the tables and returns each
row as a list of cells. A report has up to three sections:
  main      outbreaks reported in that week: has a start date AND a reporting date
  late      "disease outbreaks of previous weeks reported late": start date only
  followup  follow-up of earlier outbreaks: skipped (those outbreaks were already counted)

For a main row, delay = reporting date - start date.
For a late row the report gives no reporting date. The outbreak entered the record in
that report's week, so the delay is at least (first day of that week - start date).

Nothing is guessed silently: every row keeps flags for anything that had to be repaired
or that looks wrong, and flagged rows can be left out of the statistics.
"""
import csv
import datetime as dt
import json
import os
import re
import sys
import pymupdf

STATES = {
    'andhrapradesh': 'Andhra Pradesh', 'arunachalpradesh': 'Arunachal Pradesh', 'assam': 'Assam', 'bihar': 'Bihar',
    'chhattisgarh': 'Chhattisgarh', 'chattisgarh': 'Chhattisgarh', 'chhatisgarh': 'Chhattisgarh', 'goa': 'Goa',
    'gujarat': 'Gujarat', 'haryana': 'Haryana', 'himachalpradesh': 'Himachal Pradesh', 'jharkhand': 'Jharkhand',
    'karnataka': 'Karnataka', 'kerala': 'Kerala', 'madhyapradesh': 'Madhya Pradesh', 'maharashtra': 'Maharashtra',
    'manipur': 'Manipur', 'meghalaya': 'Meghalaya', 'mizoram': 'Mizoram', 'nagaland': 'Nagaland',
    'odisha': 'Odisha', 'orissa': 'Odisha', 'punjab': 'Punjab', 'rajasthan': 'Rajasthan', 'sikkim': 'Sikkim',
    'tamilnadu': 'Tamil Nadu', 'telangana': 'Telangana', 'tripura': 'Tripura', 'uttarpradesh': 'Uttar Pradesh',
    'uttarakhand': 'Uttarakhand', 'uttaranchal': 'Uttarakhand', 'uttrakhand': 'Uttarakhand', 'westbengal': 'West Bengal',
    'delhi': 'Delhi', 'newdelhi': 'Delhi', 'nctofdelhi': 'Delhi', 'jammuandkashmir': 'Jammu and Kashmir',
    'jammukashmir': 'Jammu and Kashmir', 'jammu&kashmir': 'Jammu and Kashmir', 'j&k': 'Jammu and Kashmir',
    'ladakh': 'Ladakh', 'puducherry': 'Puducherry', 'pondicherry': 'Puducherry', 'chandigarh': 'Chandigarh',
    'andamanandnicobarislands': 'Andaman and Nicobar Islands', 'andaman&nicobarislands': 'Andaman and Nicobar Islands',
    'andamanandnicobar': 'Andaman and Nicobar Islands', 'a&nislands': 'Andaman and Nicobar Islands',
    'andaman&nicobar': 'Andaman and Nicobar Islands', 'lakshadweep': 'Lakshadweep',
    'dadraandnagarhaveli': 'Dadra and Nagar Haveli and Daman and Diu', 'dadra&nagarhaveli': 'Dadra and Nagar Haveli and Daman and Diu',
    'damananddiu': 'Dadra and Nagar Haveli and Daman and Diu', 'daman&diu': 'Dadra and Nagar Haveli and Daman and Diu',
    'dadraandnagarhavelianddamananddiu': 'Dadra and Nagar Haveli and Daman and Diu',
}
UID = re.compile(r'^[A-Z]{2}\s*/\s*[A-Z0-9]{2,5}\s*/\s*\d{4}\s*/\s*\d{1,2}\s*/\s*[\d\s]+$')
DATE = re.compile(r'^(\d{1,2})[./-](\d{1,2})[./-](\d{2,4})$')
ROMAN = re.compile(r'^(?=[ivxlc]+[.\s])([ivxlc]+)[.\s]+', re.I)
NUM = re.compile(r'^\d+\s*[#*]?$')
PAIR = re.compile(r'^(\d+)\s*[#*]?\s*/\s*(\d+)\s*[#*]?$')


def clean(cell):
    return ' '.join((cell or '').split())


def squash(s):
    return re.sub(r'[\s.*#]', '', s).lower()               # also drops footnote marks: "Maharashtra*"


def week_bounds(year, week):
    """Monday and Sunday of the report week (ISO numbering, which the reports follow)."""
    try:
        start = dt.date.fromisocalendar(year, week, 1)
    except ValueError:
        start = dt.date.fromisocalendar(year, 52, 1) + dt.timedelta(days=7 * (week - 52))
    return start, start + dt.timedelta(days=6)


def parse_date(text, week_end, flags):
    """Return a date, repairing the known faults in these reports and flagging each repair."""
    t = re.sub(r'\s', '', text)
    lo, hi = week_end - dt.timedelta(days=800), week_end + dt.timedelta(days=21)
    if re.fullmatch(r'[34]\d{4}', t):                       # spreadsheet serial number (2026 files)
        d = dt.date(1899, 12, 30) + dt.timedelta(days=int(t))
        flags.add('serial_date')
        # These files stored many dates with day and month swapped (2 Oct became 10 Feb).
        # When both readings are valid dates, keep the one nearer the report week.
        if d.day <= 12 and d.day != d.month:
            swapped = dt.date(d.year, d.day, d.month)
            near = lambda x: abs((week_end - x).days) if x <= hi else 10 ** 6
            if near(swapped) < near(d):
                flags.add('day_month_swapped')
                return swapped
        return d
    m = DATE.match(t)
    if not m:
        return None
    a, b, y = int(m[1]), int(m[2]), int(m[3])
    if y < 100:
        y += 2000
    cands = []
    for day, month, tag in ((a, b, None), (b, a, 'day_month_swapped')):
        try:
            cands.append((dt.date(y, month, day), tag))
        except ValueError:
            pass
    for d, tag in cands:
        if lo <= d <= hi:
            if tag:
                flags.add(tag)
            return d
    if cands:                                               # readable but outside any plausible window
        flags.add('date_out_of_range')
        return cands[0][0]
    return None


MONTH_ONLY = re.compile(r'^(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*[.,\-/]*(19|20)?\d{2}$', re.I)


def is_date(text):
    t = re.sub(r'\s', '', text)
    return bool(DATE.match(t) or re.fullmatch(r'[34]\d{4}', t) or MONTH_ONLY.match(t))


PARTIAL = re.compile(r'^(\d{1,2}\s*[-/.]\s*\d{1,2}\s*[-/.]|[A-Z]{2}/[A-Z]{2,4}/\d{4}/)')


def refill(page, table):
    """Return the rows of a table, giving back the lines that cells have lost.

    When a disease name wraps onto two or three lines, the table finder often keeps only the first
    line in the cell ("Acute") and puts the rest in rows of their own, or drops them. So for every
    row that holds a date (an outbreak row), each cell is read again from its own top down to the
    top of the next outbreak row or heading, inside its own column.
    """
    raw = [list(r) for r in table.extract()]
    tops, kind = [], []
    for r, trow in zip(raw, table.rows):
        boxes = [b for b in trow.cells if b]
        tops.append(min(b[1] for b in boxes) if boxes else None)
        text = ' '.join(clean(c) for c in r if c)
        if any(is_date(clean(c)) or PARTIAL.match(clean(c)) for c in r if c):
            kind.append('data')                             # includes "19-09-" whose year wrapped below
        elif 'OUTBREAK' in text.upper() or text.upper().startswith('SL'):
            kind.append('head')
        else:
            kind.append('')
    for i, trow in enumerate(table.rows):
        if kind[i] != 'data':
            continue
        bottom = next((tops[k] for k in range(i + 1, len(raw)) if kind[k] and tops[k] is not None),
                      table.bbox[3])
        for j, b in enumerate(trow.cells):
            if b and j < len(raw[i]) and raw[i][j] and b[3] < bottom - 3 and b[1] < bottom:
                raw[i][j] = page.get_text('text', clip=pymupdf.Rect(b[0], b[1], b[2], bottom))
    # In some reports (many from 2019 on) the table finder returns a cell twice: once as the tall merged
    # cell and once as a smaller box inside it. Two cells of one row never share the same stretch of the
    # page from left to right, so the second copy is dropped (the longer text is kept). Left in, the copies
    # made the reader take the second copy of the start date for the reporting date.
    for i, trow in enumerate(table.rows):
        kept = []
        for j, b in enumerate(trow.cells):
            if not b or j >= len(raw[i]) or not clean(raw[i][j]):
                continue
            for x0, x1, k in kept:
                overlap = min(b[2], x1) - max(b[0], x0)
                if overlap > 0.7 * min(b[2] - b[0], x1 - x0):
                    if len(clean(raw[i][j])) > len(clean(raw[i][k])):
                        raw[i][k] = raw[i][j]
                    raw[i][j] = ''
                    break
            else:
                kept.append((b[0], b[2], j))
    # Some text is in no cell at all. A name that wraps onto three lines can be taller than its row, so its
    # first line pokes above the row's top edge and the table finder gives the row no cell in that column.
    # For every outbreak row, the words that lie in the row's height (moved up a little, to catch the line
    # that pokes out) but under no cell that already holds text are gathered, grouped by column, and put
    # back into the row in their place from left to right. Words a cell already holds are never added twice.
    data_rows = [i for i in range(len(raw)) if kind[i] == 'data' and tops[i] is not None]
    for n, i in enumerate(data_rows):
        below = [tops[k] for k in range(i + 1, len(raw)) if kind[k] and tops[k] is not None]
        top, bottom = tops[i] - 9, (below[0] if below else table.bbox[3]) - 9
        if n == 0 or bottom - top < 6:
            top = tops[i] - 3                               # first outbreak row: do not reach up into the heading
            bottom = max(bottom, tops[i] + 6)
        cells = [(b[0], b[2], clean(raw[i][j])) for j, b in enumerate(table.rows[i].cells)
                 if b and j < len(raw[i]) and clean(raw[i][j])]
        if not cells:
            continue
        loose = []
        for w in page.get_text('words', clip=pymupdf.Rect(table.bbox[0], top, table.bbox[2], bottom)):
            cx, cy = (w[0] + w[2]) / 2, (w[1] + w[3]) / 2
            if top <= cy < bottom and not any(x0 - 1 <= cx <= x1 + 1 for x0, x1, _ in cells):
                loose.append(w)
        if not loose:
            continue
        groups = []                                         # words that share a stretch from left to right: one column
        for w in sorted(loose, key=lambda w: w[0]):
            if groups and w[0] <= groups[-1][1] + 4:
                groups[-1][1] = max(groups[-1][1], w[2])
                groups[-1][2].append(w)
            else:
                groups.append([w[0], w[2], [w]])
        for x0, x1, ws in groups:
            text = ' '.join(w[4] for w in sorted(ws, key=lambda w: (round(w[1] / 3), w[0])))
            cells.append((x0, x1, text))
        raw[i] = [t for _, _, t in sorted(cells, key=lambda c: (c[0] + c[1]) / 2)]
    return raw


def parse_file(args):
    path, year, week = args
    week_start, week_end = week_bounds(year, week)
    rows, section, state, district = [], 'main', '', ''
    try:
        doc = pymupdf.open(path)
    except Exception as e:                                  # unreadable file: report it, do not stop the run
        return rows, {'file': os.path.basename(path), 'error': repr(e)[:120]}
    for pno, page in enumerate(doc, 1):
        try:
            tables = page.find_tables().tables
        except Exception:
            continue
        for table in tables:
            for raw in refill(page, table):
                cells = [clean(c) for c in raw]
                joined = ' '.join(c for c in cells if c)
                up = joined.upper()
                if 'REPORTED LATE' in up and len(joined) < 150:   # the section heading, not a comment
                    section, state, district = 'late', '', ''
                    continue
                if 'FOLLOW' in up and 'OUTBREAK' in up and len(joined) < 120:
                    section = 'followup'
                    continue
                if section == 'followup':
                    continue
                full = [c for c in cells if c]
                date_idx = [i for i, c in enumerate(full) if is_date(c)]
                if not date_idx:
                    continue
                flags = set()
                before, after = full[:date_idx[0]], full[date_idx[-1] + 1:]
                uid = ''
                if before and UID.match(before[0]):
                    uid = re.sub(r'\s', '', before.pop(0))
                elif before and re.fullmatch(r'\d{1,3}\.?', before[0]):
                    before.pop(0)                           # serial number of the state block
                # numbers just before the first date are cases and deaths
                nums = []
                while before and (NUM.match(before[-1]) or PAIR.match(before[-1])):
                    nums.insert(0, before.pop())
                cases = deaths = ''
                if nums:
                    p = PAIR.match(nums[0])
                    if p:
                        cases, deaths = p[1], p[2]
                    else:
                        cases = re.sub(r'\D', '', nums[0])
                        deaths = re.sub(r'\D', '', nums[1]) if len(nums) > 1 else ''
                else:
                    flags.add('no_case_count')
                text = [c for c in before if c]
                if text and squash(text[0]) in STATES:
                    state = STATES[squash(text.pop(0))]
                    district = ''
                # A roman numeral standing in a cell of its own ("ii" then "Acute Diarrhoeal Disease") belongs
                # to the disease after it. The district cell of such a row was not found, so it is left blank
                # (not carried down from the row above, which would be a different district).
                for k in range(len(text) - 1):
                    if re.fullmatch(r'[ivxlc]{1,7}\.?', text[k], re.I) and not ROMAN.match(text[k + 1]):
                        text[k:k + 2] = [text[k].rstrip('.') + '. ' + text[k + 1]]
                        if len(text) == 1:
                            flags.add('district_not_found')
                        break
                numbered = next((k for k in range(1, len(text)) if ROMAN.match(text[k])), None)
                if numbered and numbered > 1 and re.fullmatch(r'[ivxlc]{1,6}', text[numbered - 1], re.I):
                    text[numbered - 1:numbered + 1] = [text[numbered - 1] + text[numbered]]   # "x" + "xvi. Acute"
                    numbered -= 1
                if numbered and numbered > 1:               # a cell the state list does not know sits first
                    district, disease = text[numbered - 1], ' '.join(text[numbered:])
                    flags.add('extra_cells')
                    lead = squash(' '.join(text[:numbered - 1]))
                    if lead in STATES:
                        state = STATES[lead]
                    else:
                        flags.add('unknown_first_cell:' + ' '.join(text[:numbered - 1])[:30])
                elif len(text) >= 3 and not numbered:
                    district, disease = text[-2], text[-1]
                    flags.add('extra_cells')
                    lead = squash(' '.join(text[:-2]))
                    if lead in STATES:
                        state = STATES[lead]
                elif len(text) >= 2:
                    district, disease = text[0], ' '.join(text[1:])
                elif len(text) == 1 and 'district_not_found' in flags:
                    district, disease = '', text[0]
                elif len(text) == 1:
                    disease = text[0]                       # district cell is merged with the row above
                    flags.add('district_carried')
                else:
                    disease = ''
                    flags.add('no_disease')
                disease = re.sub(r'^[ivxlc\s]{1,12}\.\s*', '', ROMAN.sub('', disease), flags=re.I).strip(' .')
                if not state:
                    flags.add('no_state')
                if any(MONTH_ONLY.match(re.sub(r'\s', '', full[i])) for i in date_idx):
                    flags.add('start_month_only')           # "January 2011": no day given, no lag possible
                dates = [parse_date(full[i], week_end, flags) for i in date_idx]
                start = dates[0]
                report = dates[1] if section == 'main' and len(dates) > 1 else None
                if section == 'main' and report is None:
                    flags.add('no_report_date')
                lag = lag_min = ''
                if start and report:
                    lag = (report - start).days
                    if lag < 0:
                        flags.add('report_before_start')
                    elif lag > 365:
                        flags.add('lag_over_a_year')
                if start and section == 'late':
                    lag_min = (week_start - start).days
                    if lag_min < 0:
                        lag_min = 0
                        flags.add('late_row_started_in_report_week')
                    elif lag_min > 730:
                        flags.add('lag_over_two_years')
                status = next((c for c in after if len(c) < 40 and ('under' in c.lower() or 'control' in c.lower())), '')
                comment = max((c for c in after if c != status), key=len, default='')   # "Comments / action taken"
                if len(comment) < 25:
                    comment = ''
                rows.append({
                    'year': year, 'week': week, 'section': section, 'uid': uid, 'state': state,
                    'district': district, 'disease': disease, 'cases': cases, 'deaths': deaths,
                    'start_date': start.isoformat() if start else '',
                    'report_date': report.isoformat() if report else '',
                    'week_start': week_start.isoformat(), 'week_end': week_end.isoformat(),
                    'lag_days': lag, 'lag_min_days': lag_min, 'status': status,
                    'flags': ';'.join(sorted(flags)), 'source': os.path.basename(path), 'page': pno,
                    'comment': comment,
                })
    meta = doc.metadata or {}                               # when the PDF itself says it was made and last saved
    return rows, {'file': os.path.basename(path), 'pages': len(doc), 'rows': len(rows),
                  'created': meta.get('creationDate') or '', 'modified': meta.get('modDate') or ''}


FIELDS = ['year', 'week', 'section', 'uid', 'state', 'district', 'disease', 'cases', 'deaths', 'start_date',
          'report_date', 'week_start', 'week_end', 'lag_days', 'lag_min_days', 'status', 'flags', 'source', 'page',
          'comment']
COOL_ABOVE_C = 68          # this laptop has no working fan: pause when the CPU gets warm
RESUME_BELOW_C = 60
COOL_SECONDS = 3


def cpu_temp():
    """Hottest CPU core in C, read from the kernel's coretemp sensor (0 if it cannot be read)."""
    best = 0.0
    base = '/sys/class/hwmon'
    try:
        for hw in os.listdir(base):
            try:
                if open(os.path.join(base, hw, 'name')).read().strip() != 'coretemp':
                    continue
                for f in os.listdir(os.path.join(base, hw)):
                    if f.startswith('temp') and f.endswith('_input'):
                        best = max(best, int(open(os.path.join(base, hw, f)).read()) / 1000)
            except (OSError, ValueError):
                pass
    except OSError:
        pass
    return best


def main(cache, out_csv):
    """Read reports one at a time and save after every report, so a power cut loses nothing."""
    import time
    manifest = json.load(open(os.path.join(cache, 'manifest.json')))
    jobs = [(os.path.join(cache, r['file']), r['year'], r['week']) for r in manifest if r.get('file')]
    jobs.sort(key=lambda j: (j[1], j[2]))
    done_path = out_csv[:-4] + '_files.jsonl'
    done = set()
    if os.path.exists(done_path) and os.path.exists(out_csv):
        done = {json.loads(line)['file'] for line in open(done_path) if line.strip()}
    os.makedirs(os.path.dirname(os.path.abspath(out_csv)), exist_ok=True)
    if not done:
        with open(out_csv, 'w', newline='') as f:
            csv.DictWriter(f, fieldnames=FIELDS).writeheader()
        open(done_path, 'w').close()
    total = 0
    for n, job in enumerate(jobs, 1):
        if os.path.basename(job[0]) in done:
            continue
        if cpu_temp() > COOL_ABOVE_C:                       # rest only as long as the CPU needs to cool
            waited = 0
            while cpu_temp() > RESUME_BELOW_C and waited < 90:
                time.sleep(COOL_SECONDS)
                waited += COOL_SECONDS
        rows, stat = parse_file(job)
        with open(out_csv, 'a', newline='') as f:
            csv.DictWriter(f, fieldnames=FIELDS).writerows(rows)
        with open(done_path, 'a') as f:
            f.write(json.dumps(stat) + '\n')
        total += len(rows)
        time.sleep(0.3)                       # leave the CPU idle time between reports
        if n % 50 == 0:
            print(f'{n}/{len(jobs)} reports read, {total} new rows, cpu {cpu_temp():.0f} C', flush=True)
    stats = [json.loads(line) for line in open(done_path) if line.strip()]
    empty = [s['file'] for s in stats if not s.get('rows')]
    print(f'finished: {sum(s.get("rows", 0) for s in stats)} rows from {len(stats)} reports; '
          f'{len(empty)} reports gave no rows', flush=True)
    if empty:
        print('no rows from:', ', '.join(empty[:60]), flush=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
