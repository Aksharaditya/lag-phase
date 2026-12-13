#!/usr/bin/env python3
"""Write slides/lag-phase.pptx: the short deck for the submission. Every number is read from site/data/.

    python3 tools/make_deck.py
"""
import json
import os

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'site', 'data')
OUT = os.path.join(HERE, '..', 'slides', 'lag-phase.pptx')
load = lambda name: json.load(open(os.path.join(DATA, name)))
n = lambda x: '{:,}'.format(int(round(x)))
BLACK, RED, WHITE, GREY = RGBColor(0, 0, 0), RGBColor(0xC1, 0x27, 0x2D), RGBColor(0xEC, 0xE6, 0xDC), RGBColor(0x8A, 0x83, 0x7D)
SERIF, SANS, MONO = 'Georgia', 'Arial', 'Courier New'


def main():
    s, t, f = load('summary.json'), load('two_records.json'), load('fix_list.json')
    a, w, d, k = s['all'], t['who_had_it_first'], t['deaths'], f['counts']
    rounds = s['receipts']['check_rounds']
    links = t['source_links']
    indore = next(o for o in t['outbreaks'] if o['district'] == 'Indore' and o.get('sources_read_again'))
    row = indore['record_rows'][0]
    odisha = next(x for x in f['states'] if x['state'] == 'Odisha')

    deck = Presentation()
    deck.slide_width, deck.slide_height = Inches(13.333), Inches(7.5)

    def slide(label=None):
        sl = deck.slides.add_slide(deck.slide_layouts[6])
        sl.background.fill.solid()
        sl.background.fill.fore_color.rgb = BLACK
        if label:
            text(sl, label.upper(), 0.8, 0.55, 11.7, 0.4, 13, RED, SANS, bold=True)
        return sl

    def text(sl, words, x, y, wd, ht, size, colour=WHITE, font=SANS, bold=False, italic=False, align=PP_ALIGN.LEFT):
        box = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(wd), Inches(ht))
        tf = box.text_frame
        tf.word_wrap = True
        for i, line in enumerate(words if isinstance(words, list) else [words]):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = align
            p.space_after = Pt(size * 0.45)
            r = p.add_run()
            r.text = line
            r.font.size, r.font.name, r.font.bold, r.font.italic = Pt(size), font, bold, italic
            r.font.color.rgb = colour
        return box

    def stat(sl, x, y, big, small, colour=WHITE, wd=3.6):
        text(sl, big, x, y, wd, 1.3, 66, colour, SANS, bold=True)
        text(sl, small, x, y + 1.35, wd, 1.4, 16, GREY, SANS)

    # 1. Title
    sl = slide()
    text(sl, 'LAG PHASE', 0.8, 1.2, 11.7, 1.4, 80, WHITE, SANS, bold=True)
    text(sl, 'Every outbreak map shows where the disease is. This one shows how long the public record took to say so.',
         0.8, 3.0, 10.5, 2.0, 34, WHITE, SERIF, italic=True)
    text(sl, 'An AI auditor for India\'s public outbreak record  ·  HackOdisha 6.0  ·  solo entry', 0.8, 6.3, 11.7, 0.5, 16, GREY)

    # 2. The problem
    sl = slide('The problem')
    text(sl, 'India has one outbreak record the public can read. It runs late, and nobody checks it.', 0.8, 1.1, 11.5, 1.6, 34, WHITE, SERIF, italic=True)
    stat(sl, 0.8, 3.1, '%s%%' % a['late_share_pct'], 'of %s outbreaks since 2009 are listed as "reported late", with no reporting date' % n(a['outbreaks']))
    stat(sl, 4.9, 3.1, '%s days' % n(a['late_median_at_least_days']), 'at least: how long half of those late outbreaks took to be reported')
    stat(sl, 9.0, 3.1, '%s%%' % a['over_7_days_at_least_pct'], 'at least: share of all outbreaks that took more than 7 days to be reported', RED)
    text(sl, 'A 2025 paper in The Lancet Regional Health - Southeast Asia studied these reports and wrote that the missing dates '
             '"prevented us from calculating the median reporting delay".', 0.8, 6.2, 11.7, 0.9, 15, GREY)

    # 3. The machine
    sl = slide('What we built')
    text(sl, 'An auditor that reads both records and holds them side by side.', 0.8, 1.1, 11.5, 1.0, 34, WHITE, SERIF, italic=True)
    steps = [('1  Read the government', '%s weekly PDF reports, 2009 to 2026. %s rows. Every row keeps the page it came from.' % (n(s['reports_read']), n(s['rows_read']))),
             ('2  Read the news', 'Six AI readers, %d languages, told not to open the government reports. %s outbreaks, each with its link. %s come from news not in English.'
              % (len([x for x in t['source_languages'] if x != 'not stated']), n(t['press_record_outbreaks']), n(t['from_sources_not_in_english']))),
             ('3  Match them with plain code', 'Same State, district and kind of illness, and the place named. Spellings are compared by sound: "Poonia Devli" in the news is "Puniya Devari" in the report.')]
    for i, (head, body) in enumerate(steps):
        x = 0.8 + i * 4.1
        text(sl, head, x, 2.7, 3.7, 0.6, 20, RED, SANS, bold=True)
        text(sl, body, x, 3.4, 3.7, 3.0, 17, WHITE, SANS)
    text(sl, 'No AI writes any number. Anyone can re-run the code and get the same figures.', 0.8, 6.4, 11.7, 0.5, 15, GREY)

    # 4. What it found
    sl = slide('What it found, 2026')
    stat(sl, 0.8, 1.2, n(t['not_in_the_record']), 'of %s news outbreaks from weeks the record covers are not in the public weekly record (%s are)'
         % (n(t['could_be_judged']), n(t['in_the_record'])), RED, 2.8)
    stat(sl, 3.9, 1.2, '%s days' % n(w['press_ahead_of_the_report_days_median']), 'at least: how far the news was ahead of the government\'s report, for half of the outbreaks in both records', WHITE, 2.9)
    stat(sl, 7.1, 1.2, '%s / %s' % (n(d['press']), n(d['record'])), 'deaths in the news (%s by officials\' own count) against deaths in the government\'s rows, same %s outbreaks'
         % (n(d['press_counting_only_what_officials_confirmed']), n(d['outbreaks_with_press_deaths'])), RED, 3.0)
    stat(sl, 10.4, 1.2, n(t['after_the_record_ends']), 'outbreaks in the news since the public record ends on 11 October: %s people reported ill' % n(t['cases_reported_after_the_record_ends']), WHITE, 2.6)
    text(sl, 'The fair part: the district had told the programme before the news in %s outbreaks, the same day in %s, after it in %s. '
             'The system mostly knew. What comes late is the public record.'
         % (n(w['reported_to_the_programme_before_the_press']), n(w['same_day']), n(w['press_before_the_reporting_date'])), 0.8, 5.3, 11.7, 1.4, 22, WHITE, SERIF, italic=True)

    # 5. One case
    sl = slide('One case: Indore, Madhya Pradesh')
    text(sl, 'The news', 0.8, 1.2, 5.6, 0.5, 18, RED, SANS, bold=True)
    text(sl, indore['sources_read_again']['what_the_sources_say'], 0.8, 1.8, 5.6, 4.6, 18, WHITE, SERIF)
    text(sl, 'The government\'s row', 7.0, 1.2, 5.6, 0.5, 18, RED, SANS, bold=True)
    text(sl, row['uid'], 7.0, 1.8, 5.6, 0.6, 22, WHITE, MONO)
    text(sl, '%s cases' % n(indore.get('record_cases') or 0), 7.0, 2.6, 5.6, 0.9, 40, WHITE, SANS, bold=True)
    text(sl, '%s deaths' % n(indore.get('record_deaths') or 0), 7.0, 3.6, 5.6, 1.4, 80, RED, SANS, bold=True)
    text(sl, 'Listed as %s. The record prints deaths as known the week the outbreak was listed and is rarely updated.' % ', '.join(indore.get('record_calls_it') or []),
         7.0, 5.4, 5.6, 1.2, 15, GREY)

    # 6. What it fixes
    sl = slide('What it fixes')
    text(sl, 'A to-do list for every State surveillance unit.', 0.8, 1.1, 11.5, 1.0, 34, WHITE, SERIF, italic=True)
    stat(sl, 0.8, 2.5, n(f['items_in_all']), 'items in %s States, each with its news page and its government page' % n(len(f['states'])), RED, 3.0)
    lines = ['%s  outbreaks in the news to check and add' % n(k['add']),
             '%s  rows where the news reported more deaths than the row prints' % n(k['deaths']),
             '%s  listed as another disease' % n(k['name']),
             '%s  reported since the public record ends' % n(k['since']),
             'Odisha: %s items' % n(odisha['add'] + odisha['deaths'] + odisha['name'] + odisha['since'])]
    text(sl, lines, 4.6, 2.6, 8.0, 3.2, 22, WHITE, SANS)
    text(sl, 'Each item is something to check, not a finding. "Not in the record" means the public weekly record: a State\'s own files may hold it.', 0.8, 6.3, 11.7, 0.8, 15, GREY)

    # 7. Where the AI is, and how it was checked
    sl = slide('Where the AI is, and how it was checked')
    early = rounds[:-1]
    checks = ['AI reads the news. No script can read a story in Odia or Marathi and work out which village and how many ill.',
              'A second model re-read %s government rows from pictures of the pages. The first rounds caught %s slips; the reader was fixed; the last round matched %s of %s.'
              % (n(sum(r['checked'] for r in rounds)), n(sum(r['checked'] - r['rows_all_ok'] for r in early)), n(rounds[-1]['rows_all_ok']), n(rounds[-1]['checked'])),
              'Plain code opened the news pages again: %s of %s links opened. Entries it could not confirm were read one by one, and two counts were corrected.' % (n(links['opened']), n(links['tried'])),
              'Sixteen AI reviewers were told to break the eight headline findings. All eight kept their numbers; the wording changed on every one.',
              'The comparing is plain code. %s automatic tests pass.' % n(s['receipts']['tests']['run'])]
    text(sl, checks, 0.8, 1.3, 11.7, 5.4, 20, WHITE, SANS)

    # 8. Limits and links
    sl = slide('What it is not, and where to find it')
    limits = ['It is not an early-warning system. The reports come out about two months after the events.',
              'The press record is what the readers found, not every story printed. A press count can be wrong.',
              'Late rows print no reporting date, so their delay is always "at least".',
              'The code was written with an AI model (Claude) inside the hackathon window; the README says so.']
    text(sl, limits, 0.8, 1.3, 11.7, 3.2, 20, WHITE, SANS)
    text(sl, ['Code and data:  github.com/Aksharaditya/lag-phase', 'The site:  aksharaditya.github.io/lag-phase'], 0.8, 5.0, 11.7, 1.4, 22, RED, MONO)
    text(sl, 'It shows where the public record is late or thin, so it can be fixed.', 0.8, 6.4, 11.7, 0.6, 20, WHITE, SERIF, italic=True)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    deck.save(OUT)
    print('written', os.path.relpath(OUT), len(deck.slides), 'slides')


if __name__ == '__main__':
    main()
