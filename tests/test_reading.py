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


if __name__ == '__main__':
    unittest.main()
