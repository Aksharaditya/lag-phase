"""Tests for the parts of the reader and the counting that are easy to get wrong.

Run from the repo folder:   python3 -m unittest discover tests -v
They need nothing but the repo itself (and PyMuPDF, which tools/parse_reports.py imports).
"""
import datetime as dt
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import build_data as bd          # noqa: E402
import parse_reports as pr       # noqa: E402

D = dt.date
SERIAL_ZERO = D(1899, 12, 30)


def serial(date):
    return str((date - SERIAL_ZERO).days)


class WeekBounds(unittest.TestCase):
    def test_week_is_monday_to_sunday(self):
        start, end = pr.week_bounds(2015, 20)
        self.assertEqual((start, end), (D(2015, 5, 11), D(2015, 5, 17)))
        self.assertEqual(start.weekday(), 0)

    def test_first_week_can_start_in_the_year_before(self):
        self.assertEqual(pr.week_bounds(2020, 1)[0], D(2019, 12, 30))

    def test_week_53_in_a_year_that_has_one(self):
        self.assertEqual(pr.week_bounds(2020, 53)[0], D(2020, 12, 28))

    def test_week_53_in_a_year_that_has_none_follows_week_52(self):
        self.assertEqual(pr.week_bounds(2019, 53)[0], pr.week_bounds(2019, 52)[0] + dt.timedelta(days=7))


class Dates(unittest.TestCase):
    def setUp(self):
        self.week_end = D(2015, 5, 17)

    def read(self, text, week_end=None):
        flags = set()
        return pr.parse_date(text, week_end or self.week_end, flags), flags

    def test_dots_slashes_dashes_and_two_digit_years(self):
        for text in ('01.05.15', '01/05/15', '01-05-2015', '1-5-15', '01 - 05 - 15'):
            self.assertEqual(self.read(text), (D(2015, 5, 1), set()), text)

    def test_day_first_is_kept_when_it_fits(self):
        # 03-05-15 is 3 May, not 5 March, and needs no repair
        self.assertEqual(self.read('03-05-15'), (D(2015, 5, 3), set()))

    def test_month_first_is_repaired_and_flagged(self):
        # 05-13-15 cannot be day 5 of month 13
        self.assertEqual(self.read('05-13-15'), (D(2015, 5, 13), {'day_month_swapped'}))

    def test_a_date_far_from_the_report_week_is_flagged_not_dropped(self):
        date, flags = self.read('01-05-05')
        self.assertEqual(date, D(2005, 5, 1))
        self.assertIn('date_out_of_range', flags)

    def test_a_date_after_the_report_week_is_flagged(self):
        date, flags = self.read('25-09-15')
        self.assertIn('date_out_of_range', flags)

    def test_a_date_after_the_report_week_is_read_month_first_if_that_fits(self):
        # 01-09-15 in a report for mid-May 2015 cannot be 1 September; 9 January fits, and the repair is flagged
        self.assertEqual(self.read('01-09-15'), (D(2015, 1, 9), {'day_month_swapped'}))

    def test_words_are_not_dates(self):
        self.assertEqual(self.read('Under Control'), (None, set()))
        self.assertFalse(pr.is_date('Under Control'))
        self.assertFalse(pr.is_date('15'))

    def test_impossible_dates_are_not_invented(self):
        self.assertEqual(self.read('31-02-15')[0], None)

    def test_spreadsheet_serial_number(self):
        week_end = D(2026, 10, 4)
        date, flags = self.read(serial(D(2026, 9, 29)), week_end)
        self.assertEqual(date, D(2026, 9, 29))
        self.assertEqual(flags, {'serial_date'})

    def test_spreadsheet_serial_with_day_and_month_swapped(self):
        # 2 October saved as 10 February: the reading nearer the report week is kept
        week_end = D(2026, 10, 4)
        date, flags = self.read(serial(D(2026, 2, 10)), week_end)
        self.assertEqual(date, D(2026, 10, 2))
        self.assertEqual(flags, {'serial_date', 'day_month_swapped'})

    def test_spreadsheet_serial_is_not_swapped_into_the_future(self):
        # 5 March must not become 3 May when the report week is in March
        week_end = D(2026, 3, 8)
        date, flags = self.read(serial(D(2026, 3, 5)), week_end)
        self.assertEqual(date, D(2026, 3, 5))
        self.assertNotIn('day_month_swapped', flags)

    def test_month_only_start_is_recognised(self):
        self.assertTrue(pr.is_date('January 2011'))
        self.assertTrue(pr.MONTH_ONLY.match('Jan-11'))
        self.assertEqual(self.read('January 2011')[0], None)      # no day, so no date and no delay


class Cells(unittest.TestCase):
    def test_outbreak_code(self):
        self.assertTrue(pr.UID.match('JH/ESI/2020/01/0015'))
        self.assertTrue(pr.UID.match('JH / SBG / 2022 / 13 / 104'))
        self.assertFalse(pr.UID.match('Jharkhand'))

    def test_cases_and_deaths_in_one_cell(self):
        m = pr.PAIR.match('26 / 0')
        self.assertEqual((m[1], m[2]), ('26', '0'))
        self.assertTrue(pr.NUM.match('43*'))
        self.assertFalse(pr.NUM.match('43 cases'))

    def test_state_names_with_footnote_marks_and_old_names(self):
        self.assertEqual(pr.STATES[pr.squash('Maharashtra*')], 'Maharashtra')
        self.assertEqual(pr.STATES[pr.squash('Orissa')], 'Odisha')
        self.assertEqual(pr.STATES[pr.squash('Uttaranchal')], 'Uttarakhand')
        self.assertEqual(pr.STATES[pr.squash('Jammu & Kashmir')], 'Jammu and Kashmir')


class Diseases(unittest.TestCase):
    def test_spellings_fall_under_one_name(self):
        for text in ('Acute Diarrhoeal Disease', 'Acute Diarrheal Disease', 'ADD', 'Acute Gastroenteritis', 'Loose motion'):
            self.assertEqual(bd.disease_group(text), 'Acute diarrhoeal disease', text)

    def test_order_matters(self):
        self.assertEqual(bd.disease_group('Scrub Typhus'), 'Scrub typhus')
        self.assertEqual(bd.disease_group('Typhoid'), 'Typhoid')
        self.assertEqual(bd.disease_group('Dengue Fever'), 'Dengue')
        self.assertEqual(bd.disease_group('Fever with Rash'), 'Fever with rash')
        self.assertEqual(bd.disease_group('Fever'), 'Fever, cause not established')
        self.assertEqual(bd.disease_group('Food Poisoning'), 'Food poisoning')
        self.assertEqual(bd.disease_group('Japanese Encephalitis'), 'Japanese encephalitis')
        self.assertEqual(bd.disease_group('Acute Encephalitis Syndrome'), 'Acute encephalitis syndrome')

    def test_suspected_and_question_marks_do_not_change_the_group(self):
        self.assertEqual(bd.disease_group('Suspected Measles'), 'Measles')
        self.assertEqual(bd.disease_group('?Cholera'), 'Cholera')

    def test_blank_and_unknown(self):
        self.assertEqual(bd.disease_group(''), 'Not stated')
        self.assertEqual(bd.disease_group('Snake bite'), 'Other')


class Districts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.places = bd.Places()

    def how(self, state, district):
        return self.places.find(state, district)[3]

    def test_exact_name(self):
        name, lat, lon, how = self.places.find('Assam', 'Bongaigaon')
        self.assertEqual(how, 'exact')
        self.assertTrue(25 < lat < 28 and 89 < lon < 92)

    def test_old_spelling(self):
        self.assertEqual(self.how('Odisha', 'Balasore'), 'exact')
        self.assertEqual(self.how('Jharkhand', 'East Singhbhum'), 'exact')
        self.assertEqual(self.how('West Bengal', 'North 24 Parganas'), 'exact')

    def test_two_districts_in_one_cell_uses_the_first(self):
        self.assertEqual(self.how('Assam', 'Bongaigaon, Kamrup'), 'exact')

    def test_unknown_place_goes_to_the_state_centre_and_is_marked(self):
        name, lat, lon, how = self.places.find('Assam', 'Xyzzy Nowhere')
        self.assertEqual((name, how), ('', 'state_centre'))
        self.assertIsNotNone(lat)

    def test_unknown_state_is_not_placed(self):
        self.assertEqual(self.places.find('', 'Xyzzy Nowhere')[1:], (None, None, 'none'))

    def test_a_bare_compass_word_is_not_matched_to_another_state(self):
        self.assertNotEqual(self.how('Kerala', 'East'), 'other_state')


class Sums(unittest.TestCase):
    def rows(self):
        on = [{'kind': 'on_time', 'delay_days': d, 'delay_min_days': None, 'cases': 10, 'deaths': 0} for d in (0, 1, 2, 3, 9)]
        late = [{'kind': 'late', 'delay_days': None, 'delay_min_days': d, 'cases': 5, 'deaths': 1} for d in (10, 40)]
        out = [{'kind': 'left_out', 'delay_days': None, 'delay_min_days': None, 'cases': 99, 'deaths': 9}]
        return on + late + out

    def test_on_time_and_late_are_never_averaged_together(self):
        d = bd.describe(self.rows())
        self.assertEqual(d['on_time_median_days'], 2)
        self.assertEqual(d['late_median_at_least_days'], 25)
        self.assertEqual((d['on_time'], d['late'], d['outbreaks']), (5, 2, 7))

    def test_shares(self):
        d = bd.describe(self.rows())
        self.assertEqual(d['late_share_pct'], 28.6)
        self.assertEqual(d['on_time_same_day_pct'], 20.0)
        self.assertEqual(d['over_7_days_at_least_pct'], 42.9)       # 9, 10 and 40 days, of 7 outbreaks
        self.assertEqual(d['over_30_days_at_least_pct'], 14.3)

    def test_left_out_rows_add_nothing(self):
        d = bd.describe(self.rows())
        self.assertEqual((d['cases'], d['deaths'], d['deaths_in_late']), (60, 2, 2))

    def test_numbers_with_marks(self):
        self.assertEqual(bd.to_int('43*'), 43)
        self.assertEqual(bd.to_int('00'), 0)
        self.assertIsNone(bd.to_int(''))




class Counting(unittest.TestCase):
    def test_a_whole_state_tally_is_not_one_outbreak(self):
        for text in ('All districts', 'All Districts', 'Multiple districts', 'Whole state'):
            self.assertTrue(bd.MANY_DISTRICTS.search(text), text)
        for text in ('Allahabad', 'Bongaigaon', 'East Singhbhum'):
            self.assertFalse(bd.MANY_DISTRICTS.search(text), text)

    def test_the_date_stored_inside_a_report(self):
        self.assertEqual(bd.pdf_date("D:20151005123000+05'30'"), D(2015, 10, 5))
        self.assertEqual(bd.pdf_date('20110506172704'), D(2011, 5, 6))
        self.assertIsNone(bd.pdf_date(''))
        self.assertIsNone(bd.pdf_date('D:20151345'))

    def test_shares_and_tenths(self):
        self.assertEqual(bd.pct(1, 3), 33.3)
        self.assertIsNone(bd.pct(1, 0))
        self.assertEqual(bd.quantile([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 0.9), 10)
        self.assertIsNone(bd.quantile([], 0.9))


class SecondReading(unittest.TestCase):
    """The tools that compare the reader with the blind second reading."""

    @classmethod
    def setUpClass(cls):
        import blind_check
        import score_check
        cls.bc, cls.sc = blind_check, score_check

    def test_states_are_the_same_under_old_names(self):
        self.assertTrue(self.bc.same_state('Orissa', 'Odisha'))
        self.assertTrue(self.bc.same_state('Jammu &amp; Kashmir', 'Jammu and Kashmir'))
        self.assertTrue(self.bc.same_state('Dadra and Nagar Haveli', 'Dadra and Nagar Haveli and Daman and Diu'))
        self.assertFalse(self.bc.same_state('Tamil Nadu', 'Rajasthan'))
        self.assertFalse(self.bc.same_state('', 'Rajasthan'))

    def test_a_serial_number_on_the_page_is_a_date(self):
        week_date = D(2026, 10, 2)
        printed = str((D(2026, 2, 10) - SERIAL_ZERO).days)      # 2 October saved as 10 February
        self.assertEqual(self.bc.as_date(printed, week_date.isoformat()), '2026-10-02')
        self.assertEqual(self.bc.as_date(printed, '2026-02-10'), '2026-02-10')
        self.assertEqual(self.bc.as_date('none', ''), 'none')
        self.assertEqual(self.bc.as_date('2015-05-01', '2015-05-01'), '2015-05-01')

    def test_counts_compare_as_numbers(self):
        self.assertEqual(self.bc.num('00'), '0')
        self.assertEqual(self.bc.num('*17'), '17')
        self.assertEqual(self.bc.num(''), '')

    def test_dates_written_several_ways_compare_equal(self):
        for text in ('2015-05-01', '01-05-2015', '1/5/15', '01.05.15'):
            self.assertEqual(self.sc.norm_date(text), '2015-05-01', text)
        self.assertEqual(self.sc.norm_date('none'), '')
        self.assertEqual(self.sc.norm_date(''), '')


class BlindSpot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import blindspot
        cls.bs = blindspot

    def test_what_counts_as_slow(self):
        self.assertEqual(self.bs.outcome({'kind': 'on_time', 'delay_days': '8'}), 1)
        self.assertEqual(self.bs.outcome({'kind': 'on_time', 'delay_days': '7'}), 0)
        self.assertEqual(self.bs.outcome({'kind': 'late', 'delay_min_days': '20'}), 1)
        self.assertIsNone(self.bs.outcome({'kind': 'late', 'delay_min_days': '5'}))      # could be either: left out
        self.assertIsNone(self.bs.outcome({'kind': 'left_out'}))

    def test_ranking_score(self):
        self.assertEqual(self.bs.auc([(0.9, 1), (0.8, 1), (0.2, 0), (0.1, 0)]), 1.0)
        self.assertEqual(self.bs.auc([(0.1, 1), (0.2, 1), (0.8, 0), (0.9, 0)]), 0.0)
        self.assertEqual(self.bs.auc([(0.5, 1), (0.5, 0)]), 0.5)
        self.assertIsNone(self.bs.auc([(0.5, 1), (0.6, 1)]))

    def test_disease_moves_the_chance_the_right_way(self):
        base = self.bs.combine(0.2, 0.1, 0.1)
        self.assertAlmostEqual(base, 0.2, places=6)                 # a disease at the country's share changes nothing
        self.assertGreater(self.bs.combine(0.2, 0.3, 0.1), 0.2)
        self.assertLess(self.bs.combine(0.2, 0.05, 0.1), 0.2)

    def test_a_district_with_two_slow_outbreaks_is_not_called_certain(self):
        rows = [{'year': 2020, 'state': 'A', 'district': 'x', 'group': 'g', 'slow': 1}] * 2 + \
               [{'year': 2020, 'state': 'A', 'district': 'y', 'group': 'g', 'slow': 0}] * 60
        p_nat, p_state, score, p_group = self.bs.fit(rows, 2020)
        self.assertLess(score[('A', 'x')][0], 0.5)
        self.assertGreater(score[('A', 'x')][0], score[('A', 'y')][0])


class PrintedWeek(unittest.TestCase):
    """The week a report covers comes from the line printed at its top."""
    def setUp(self):
        import read_week_headers
        self.h = read_week_headers

    def test_2010_reports_are_numbered_a_week_ahead(self):
        end = self.h.printed_week_end('37th week (ending 12th September) 2010', 2010, 37)
        self.assertEqual(end, dt.date(2010, 9, 12))
        self.assertEqual((end - self.h.listed_week_end(2010, 37)).days, -7)

    def test_a_range_gives_its_last_day(self):
        self.assertEqual(self.h.printed_week_end('(26th July 2021 to 1st August 2021) 30th Week', 2021, 30), dt.date(2021, 8, 1))
        self.assertEqual(self.h.printed_week_end('51st week ( 16th -22nd December ) 2013', 2013, 51), dt.date(2013, 12, 22))

    def test_week_one_can_end_in_the_year_before_or_after(self):
        self.assertEqual(self.h.printed_week_end('52nd week (ending 2nd January) 2011', 2010, 53), dt.date(2011, 1, 2))

    def test_a_misprint_is_ignored(self):
        self.assertIsNone(self.h.printed_week_end('37th week (ending 14th September) 2010', 2010, 37))   # a Tuesday
        self.assertIsNone(self.h.printed_week_end('37th week (ending 12th March) 2010', 2010, 37))


class DarkCount(unittest.TestCase):
    """The estimate of outbreaks that have begun and are not in the record yet."""
    def setUp(self):
        import nowcast
        self.n = nowcast
        # A steady world: 10 outbreaks begin every week; half are listed the same week, half 2 weeks later.
        self.rows = []
        week = dt.date(2015, 1, 5)
        while week < dt.date(2020, 1, 6):
            self.rows += [(week, week, 'A')] * 5 + [(week, week + 2 * self.n.WEEK, 'A')] * 5
            week += self.n.WEEK

    def test_listing_curve_rises_to_one(self):
        curve = self.n.listing_curve([r for r in self.rows if r[1] <= dt.date(2019, 1, 7)], dt.date(2019, 1, 7))
        self.assertAlmostEqual(curve[0], 0.5)
        self.assertAlmostEqual(curve[2], 1.0)
        self.assertTrue(all(a <= b for a, b in zip(curve, curve[1:])))

    def test_estimate_matches_what_is_revealed_in_a_steady_world(self):
        cut = dt.date(2019, 1, 7)
        est = self.n.estimate(self.rows, cut, 4)
        truth = self.n.revealed(self.rows, cut, 4)
        self.assertEqual(truth, 4 * 10 + 5 + 5)           # four unseen weeks, plus the late half of the last two
        self.assertAlmostEqual(est['estimate'], truth, delta=1)

    def test_nothing_after_the_cut_off_is_used(self):
        cut = dt.date(2019, 1, 7)
        future = [(cut + self.n.WEEK, cut + self.n.WEEK, 'A')] * 500
        self.assertAlmostEqual(self.n.estimate(self.rows, cut, 4)['estimate'],
                               self.n.estimate(self.rows + future, cut, 4)['estimate'])


class TwoReadings(unittest.TestCase):
    """Where two readings of a report disagree, the value that can be checked wins."""
    def setUp(self):
        import merge_readings
        self.m = merge_readings
        self.places = bd.Places()
        self.base = {'uid': '', 'state': 'Odisha', 'district': 'Koraput', 'disease': 'Cholera', 'cases': '12', 'deaths': '0',
                     'start_date': '2015-06-01', 'report_date': '2015-06-03', 'flags': ''}

    def test_a_real_district_beats_stray_words(self):
        row, took = self.m.settle(self.base, dict(self.base, district='investigate D th was village'), self.places)
        self.assertEqual(row['district'], 'Koraput')
        self.assertIn('from_earlier_reading:district', row['flags'])

    def test_the_later_reading_fills_a_blank(self):
        row, took = self.m.settle(dict(self.base, district='', disease=''), self.base, self.places)
        self.assertEqual((row['district'], row['disease'], took), ('Koraput', 'Cholera', []))

    def test_a_district_the_later_reader_could_not_find_stays_blank(self):
        row, took = self.m.settle(self.base, dict(self.base, district='', flags='district_not_found'), self.places)
        self.assertEqual(row['district'], '')

    def test_a_real_date_beats_an_impossible_one(self):
        row, took = self.m.settle(self.base, dict(self.base, start_date='1111-08-04'), self.places)
        self.assertEqual(row['start_date'], '2015-06-01')


class PressAgainstRecord(unittest.TestCase):
    """Outbreaks the press reported with deaths, looked up in the record."""
    def setUp(self):
        import press_check
        self.p = press_check
        self.places = bd.Places()
        self.item = {'state': 'Odisha', 'district': 'Jajpur', 'district_other_names': ['Jajapur'], 'disease': 'Cholera',
                     'disease_family': 'cholera_diarrhoea', 'began': '2025-06-09', 'first_press_date': '2025-06-14', 'deaths_reported': 13}

    def row(self, **kw):
        r = {'uid': 'OR/JAJ/2025/24/1042', 'year': '2025', 'week': '24', 'state': 'Odisha', 'district': 'Jajapur',
             'district_matched': 'Jajapur', 'match': 'exact', 'disease': 'Food Poisoning', 'disease_group': 'Food poisoning',
             'cases': '41', 'deaths': '0', 'start_date': '2025-06-11', 'report_date': '2025-06-11', 'week_start': '2025-06-09',
             'kind': 'on_time', 'delay_days': '0', 'delay_min_days': '', 'source': '2025_24.pdf', 'page': '20',
             'left_out_because': '', 'comment': ''}
        r.update(kw)
        r['district_matched'] = self.places.find(r['state'], r['district'])[0]
        return r

    def check(self, rows):
        return self.p.check(self.item, rows, self.places, {})

    def test_diarrhoea_filed_as_food_poisoning_is_under_another_name(self):
        out = self.check([self.row()])
        self.assertEqual(out['verdict'], 'under another name')
        self.assertEqual(out['deaths_on_record_vs_reported'], [0, 13])

    def test_the_same_kind_of_disease_is_found(self):
        out = self.check([self.row(disease='Cholera', disease_group='Cholera', deaths='5')])
        self.assertEqual(out['verdict'], 'found')
        self.assertEqual(out['deaths_on_record_vs_reported'], [5, 13])

    def test_another_district_or_another_season_does_not_count(self):
        elsewhere = self.row(district='Cuttack', disease='Cholera', disease_group='Cholera')
        last_year = self.row(disease='Cholera', disease_group='Cholera', start_date='2024-06-11', week_start='2024-06-10')
        self.assertEqual(self.p.in_span(last_year, dt.date(2025, 6, 14)), False)
        out = self.p.check(dict(self.item), [elsewhere, last_year], self.places, {})
        self.assertEqual(out['verdict'], 'not found')

    def test_an_unrelated_disease_is_not_another_name(self):
        out = self.check([self.row(disease='Chickenpox', disease_group='Chickenpox')])
        self.assertEqual(out['verdict'], 'not found')


class FrontPageAndNotes(unittest.TestCase):
    """How many States reported, from page 1; and the setting and source named in a note."""
    def test_states_that_reported(self):
        import read_reporting_status as rs
        text = 'Reporting Status of States/UT\u2019s No. of States/UT\u2019s Submitted outbreak report ( including NIL report) 27 No. of States/UT\u2019s Submitted \u2018NIL\u2019 outbreak report 07 INTEGRATED'
        self.assertEqual(rs.status(text), (27, 7))

    def test_a_figure_that_is_not_printed_stays_blank(self):
        import read_reporting_status as rs
        self.assertEqual(rs.status('Submitted outbreak report ( including NIL report) No. of States/UT\u2019s Submitted \u2018NIL\u2019 outbreak report INTEGRATED'), (None, None))
        self.assertEqual(rs.status('Submitted outbreak report (including NIL report) 12 No. of States Submitted "NIL" outbreak report 22 Sham Nath Marg'), (12, None))

    def test_setting_and_source_from_a_note(self):
        import read_notes as rn
        note = 'Cases reported from Girls Hostel, Village X. All cases had consumed food at a marriage function. 2 water samples found non-potable.'
        self.assertEqual(rn.setting(note), 'school or hostel')
        self.assertEqual(rn.source(note), 'food + water')
        self.assertEqual(rn.source('House index was 12. Aedes larvae found in containers.'), 'mosquitoes')

    def test_a_note_that_names_nothing(self):
        import read_notes as rn
        note = 'Cases reported from Village Y. District RRT investigated the outbreak. Water samples collected from tube well, result awaited.'
        self.assertEqual((rn.setting(note), rn.source(note)), ('not named', 'not named'))


class FullNotes(unittest.TestCase):
    """The lab result named in a note, and the pieces that recover a full note from the page."""
    def test_lab_result(self):
        import read_notes as rn
        self.assertEqual(rn.lab('5 serum samples sent to NIV; 3 tested positive for Measles (IgM ELISA).'), 'positive result')
        self.assertEqual(rn.lab('Food samples tested at RIMS, shown growth of Staphylococcus aureus.'), 'positive result')
        self.assertEqual(rn.lab('2 stool samples sent to DPHL; result awaited.'), 'result awaited')
        self.assertEqual(rn.lab('Stool samples did not show growth of any pathogenic organism.'), 'no positive result')
        self.assertEqual(rn.lab('District RRT investigated the outbreak. Health education given.'), 'no samples mentioned')

    def test_outbreak_codes_are_recognised(self):
        import read_full_notes as rf
        for code in ('OR/JAJ/2025/24/1042', 'UP/SLT/2016/4/0133', 'DD/DMN//2017/8/0236'):
            self.assertTrue(rf.CODE.match(code), code)
        self.assertFalse(rf.CODE.match('Cases/reported/2019'))

    def test_words_are_put_back_into_printed_lines(self):
        import read_full_notes as rf
        words = [(50, 20, 80, 30, 'from'), (10, 20, 40, 30, 'Cases'), (10, 34, 40, 44, 'Village'), (50, 35, 80, 45, 'X.')]
        self.assertEqual([' '.join(w[4] for w in ws) for _, ws in rf.lines_of(words)], ['Cases from', 'Village X.'])


class TwoRecords(unittest.TestCase):
    """A press outbreak held against the government record: the same place, or the same kind in the same days."""
    def setUp(self):
        import two_records
        self.t = two_records
        two_records.SEARCH_PAGES = False
        self.places = bd.Places()
        self.item = {'state': 'Rajasthan', 'district': 'Kota', 'district_other_names': [], 'place': 'Poonia Devli village government upper primary school',
                     'disease': 'suspected food poisoning', 'disease_family': 'food_poisoning', 'began': '2026-08-24',
                     'first_press_date': '2026-08-25', 'cases_reported': 27, 'deaths_reported': 0}

    def row(self, **kw):
        r = {'uid': 'RJ/KOT/2026/35/1', 'year': '2026', 'week': '35', 'state': 'Rajasthan', 'district': 'Kota', 'match': 'exact',
             'disease': 'Suspected Food Poisoning', 'disease_group': 'Food poisoning', 'cases': '35', 'deaths': '0',
             'start_date': '2026-08-24', 'report_date': '2026-08-25', 'week_start': '2026-08-24', 'kind': 'on_time',
             'delay_days': '1', 'delay_min_days': '', 'source': '2026_35.pdf', 'page': '9', 'left_out_because': '',
             'comment': 'Cases of vomiting were reported from Government Primary School, Puniya Devari, Ranpur, District Kota. '
                        'District RRT investigated the outbreak. Samples sent to Medical College Jaipur.'}
        r.update(kw)
        r['district_matched'] = self.places.find(r['state'], r['district'])[0]
        return r

    def compare(self, rows, item=None, made=None):
        return self.t.compare(item or self.item, rows, self.places, {}, made or {}, frozenset({'school', 'cases', 'from'}))

    def test_two_spellings_of_one_village_are_one_place(self):
        c = self.compare([self.row()])
        self.assertEqual((c['verdict'], c['matched_by'], c['record_cases']), ('in both', 'the place named', 35))

    def test_the_place_wins_over_a_start_date_typed_wrong(self):
        c = self.compare([self.row(start_date='2026-03-24', report_date='', kind='late')])
        self.assertEqual((c['verdict'], c['matched_by']), ('in both', 'the place named'))

    def test_another_village_weeks_earlier_is_another_outbreak(self):
        other = 'Cases were reported from Village Sangod, District Kota. District RRT investigated the outbreak.'
        self.assertEqual(self.compare([self.row(start_date='2026-07-02', comment=other)])['verdict'], 'not in the record')
        c = self.compare([self.row(comment=other)])          # the same days, no place in common: a weaker match, and said so
        self.assertEqual((c['verdict'], c['matched_by']), ('in both', 'district, kind and dates'))

    def test_a_laboratory_town_in_the_note_is_not_the_place(self):
        item = dict(self.item, place='Jaipur road hostel', began='2026-06-01', first_press_date='2026-06-02')
        self.assertEqual(self.compare([self.row()], item)['verdict'], 'not in the record')

    def test_gastroenteritis_is_the_same_kind_as_food_poisoning_but_cholera_is_not(self):
        gut = self.row(disease='Acute Gastroenteritis', disease_group='Acute diarrhoeal disease')
        self.assertEqual(self.compare([gut])['verdict'], 'in both')
        cholera = dict(self.item, disease='Cholera', disease_family='cholera_diarrhoea')
        self.assertEqual(self.compare([gut], cholera)['verdict'], 'under another name')

    def test_a_disease_named_in_both_records_is_the_same_kind(self):
        item = dict(self.item, disease='Suspected Chandipura virus encephalitis', disease_family='encephalitis', place='Civil Hospital',
                    began='2026-07-01', first_press_date='2026-07-09')
        row = self.row(disease='Chandipur a Virus', disease_group='Other', start_date='2026-07-13', week_start='2026-07-13')
        self.assertEqual(self.compare([row], item)['verdict'], 'in both')
        self.assertFalse(self.t.named_alike('Dengue', 'Chandipura Virus'))

    def test_who_had_it_first(self):
        c = self.compare([self.row(report_date='2026-08-24')], made={'2026_35.pdf': D(2026, 10, 20)})
        self.assertEqual((c['press_minus_reporting_date_days'], c['press_ahead_of_the_report_days']), (1, 56))

    def test_two_schools_in_one_district_are_not_merged(self):
        a, b = dict(self.item), dict(self.item, place='Kasturba hostel, Ramganj Mandi')
        self.assertFalse(self.t.same_place(a, b))
        self.assertTrue(self.t.same_place(a, dict(self.item, place='Puniya Devari school')))
        self.assertTrue(self.t.same_place(dict(a, place='Chakulibharia village'), dict(a, place='Sukulibhariya ME School')))
        self.assertFalse(self.t.same_place(a, dict(a, place=''), if_unnamed=False))

    def test_a_seasons_count_for_a_district_is_not_an_outbreak(self):
        season = dict(self.item, first_press_url='https://example.org/a', disease='Dengue surge', place='Kota city',
                      note='Municipal figures showed 756 cases in September and 2,105 for the year.')
        self.assertIsNone(self.t.tidy(season, 'north')[0])
        one = dict(self.item, first_press_url='https://example.org/a', note='The first death of the season in one village.')
        self.assertIsNotNone(self.t.tidy(one, 'north')[0])

    def test_an_entry_without_a_dated_source_is_left_out(self):
        self.assertIsNone(self.t.tidy(dict(self.item, first_press_url='', first_press_date='2026-08-25'), 'north')[0])
        self.assertIsNone(self.t.tidy(dict(self.item, first_press_url='https://example.org/a', first_press_date='2026-08'), 'north')[0])
        self.assertIsNotNone(self.t.tidy(dict(self.item, first_press_url='https://example.org/a'), 'north')[0])


if __name__ == '__main__':
    unittest.main()
