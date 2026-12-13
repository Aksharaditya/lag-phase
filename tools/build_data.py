"""Clean the raw outbreak rows and work out every number the site shows.

Input:   data/outbreaks_raw.csv   (from tools/parse_reports.py)
         data/districts.csv, data/states.csv   (from tools/make_geo.py)
Output:  data/outbreaks.csv        every row, cleaned, with a reason when it is left out of the sums
         data/summary.json         every headline number, each with the count it was worked out from
         data/unmatched_districts.csv   district names we could not place on the map
         site/data/outbreaks.json  a compact copy for the map

Two kinds of outbreak row exist in the reports, and they are never mixed without saying so:
    on time   both dates are printed: delay = date of reporting - date of start
    late      listed under "reported late", start date only: the delay is AT LEAST
              (Monday of the report's week - date of start). It is a floor, not a measurement.

Usage:  python3 tools/build_data.py
"""
import collections
import csv
import datetime as dt
import difflib
import json
import os
import re
import statistics as st

import read_notes

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data')
EPOCH = dt.date(2009, 1, 1)

# First match wins, so the order matters (scrub typhus before typhoid, dengue before fever).
DISEASES = [
    ('Cholera', r'cholera'),
    ('Acute diarrhoeal disease', r'diar|dairr|gastroent|dysent|shigell|loosemotion|^add$|^acutege$'),
    ('Food poisoning', r'foodpois|foodpos|foodborne'),
    ('Measles', r'measles'),
    ('Rubella', r'rubella'),
    ('Chickenpox', r'chickenpox|varicella'),
    ('Dengue', r'dengue'),
    ('Chikungunya', r'chikun|chickun'),
    ('Malaria', r'malaria'),
    ('Hepatitis A or E, jaundice', r'hepatitis|jaundice'),
    ('Scrub typhus', r'typhus'),
    ('Typhoid', r'typhoid|entericfever'),
    ('Leptospirosis', r'leptosp'),
    ('Japanese encephalitis', r'japanese|^je$'),
    ('Acute encephalitis syndrome', r'encephal|^aes'),
    ('Acute flaccid paralysis', r'flaccid|^afp$'),
    ('Acute respiratory illness', r'respirat'),
    ('Meningitis', r'meningi'),
    ('Epidemic dropsy', r'dropsy'),
    ('Mumps', r'mumps'),
    ('Diphtheria', r'dipht'),
    ('Whooping cough', r'pertussis|whooping'),
    ('Anthrax', r'anthrax'),
    ('Kala-azar', r'kalaa?zar|leishman'),
    ('Kyasanur forest disease', r'kyasanur|^kfd$'),
    ('Influenza', r'influenza|h1n1|h3n2|swineflu'),
    ('COVID-19', r'covid'),
    ('Rabies', r'rabies'),
    ('Nipah', r'nipah'),
    ('Zika', r'zika'),
    ('Crimean-Congo fever', r'cchf|crimean'),
    ('Hand, foot and mouth disease', r'handfoot|hfmd'),
    ('Fever with rash', r'feverwithrash'),
    ('Fever, cause not established', r'fever|pyrexia|^puo$'),
    ('Poisoning, other', r'poison'),
]
DISEASES = [(name, re.compile(rx)) for name, rx in DISEASES]

# Names the reports use that differ from the 2021 boundary file. Left side: letters only, lower case.
DISTRICT_ALIASES = {
    # West Bengal
    'burdwan': 'barddhaman', 'bardhaman': 'barddhaman', 'purbabardhaman': 'barddhaman',
    'paschimbardhaman': 'paschimbarddhaman', 'hooghly': 'hugli', 'howrah': 'haora',
    'north24parganas': 'northtwentyfourparganas', 'north24paraganas': 'northtwentyfourparganas',
    '24paraganasnorth': 'northtwentyfourparganas', '24parganasnorth': 'northtwentyfourparganas',
    'south24parganas': 'southtwentyfourparganas', 'south24paraganas': 'southtwentyfourparganas',
    '24paraganassouth': 'southtwentyfourparganas', '24parganassouth': 'southtwentyfourparganas',
    'westmedinipur': 'paschimmedinipur', 'westmidnapore': 'paschimmedinipur', 'eastmedinipur': 'purbamedinipur',
    'eastmidnapore': 'purbamedinipur', 'coochbehar': 'kochbihar', 'coochbihar': 'kochbihar',
    # Maharashtra, Gujarat, Goa
    'beed': 'bid', 'raigad': 'raigarh', 'kutch': 'kachchh', 'mehsana': 'mahesana', 'dahod': 'dohad',
    'dang': 'thedangs', 'dangs': 'thedangs', 'botad': 'batod', 'mumbaicity': 'mumbai',
    # Jharkhand, Bihar, Odisha, Chhattisgarh
    'westsinghbhum': 'pashchimisinghbhum', 'eastsinghbhum': 'purbisinghbhum', 'eastsinghbum': 'purbisinghbhum',
    'westsinghbum': 'pashchimisinghbhum', 'seraikela': 'saraikelakharsawan', 'saraikela': 'saraikelakharsawan',
    'seraikelakharsawan': 'saraikelakharsawan', 'koderma': 'kodarma',
    'westchamparan': 'pashchimchamparan', 'eastchamparan': 'purbachamparan', 'kaimur': 'kaimurbhabua',
    'balasore': 'baleshwar', 'boudh': 'baudh', 'sonepur': 'subarnapur', 'deogarh': 'debagarh',
    'phulbani': 'kandhamal', 'keonjhar': 'kendujhar', 'khurda': 'khordha',
    'janjgir': 'janjgirchampa', 'kanker': 'uttarbastarkanker', 'dantewada': 'dakshinbastardantewada',
    'kawardha': 'kabeerdham', 'kabirdham': 'kabeerdham', 'korea': 'koriya', 'balodabazar': 'balodabazar',
    # Madhya Pradesh, Rajasthan, Uttar Pradesh, Uttarakhand
    'khandwa': 'khandwaeastnimar', 'eastnimar': 'khandwaeastnimar', 'khargone': 'khargonewestnimar',
    'khargon': 'khargonewestnimar', 'westnimar': 'khargonewestnimar', 'dholpur': 'dhaulpur',
    'lakhimpurkheri': 'kheri', 'raebareilly': 'raebareli', 'raebarely': 'raebareli', 'prayagraj': 'allahabad',
    'ayodhya': 'faizabad', 'hathras': 'mahamayanagar', 'amroha': 'jyotibaphulenagar', 'jpnagar': 'jyotibaphulenagar',
    'kasganj': 'kanshiramnagar', 'bhadohi': 'santravidasnagarbhadohi', 'santravidasnagar': 'santravidasnagarbhadohi',
    'shamli': 'samli', 'shahjahanpur': 'shahjahanpur', 'sahajanpur': 'shahjahanpur', 'gbnagar': 'gautambuddhanagar',
    'tehri': 'tehrigarhwal', 'pauri': 'garhwal', 'paurigarhwal': 'garhwal', 'usnagar': 'udhamsinghnagar',
    # South
    'kadapa': 'kadapaysr', 'cuddapah': 'kadapaysr', 'ysr': 'kadapaysr', 'ysrkadapa': 'kadapaysr',
    'nellore': 'sripottisriramulunellore', 'spsrnellore': 'sripottisriramulunellore',
    'warangal': 'warangalu', 'warrangal': 'warangalu', 'mahbubnagar': 'mahabubnagar', 'hyderabad': 'hydrabad',
    'trivandrum': 'thiruvananthapuram', 'trichy': 'tiruchirappalli', 'tuticorin': 'thoothukkudi',
    'kanchipuram': 'kancheepuram', 'nilgiris': 'thenilgiris', 'tirupur': 'tiruppur', 'pondicherry': 'puducherry',
    'bangaloreurban': 'bangalore', 'bengaluruurban': 'bangalore', 'bengaluru': 'bangalore', 'bbmp': 'bangalore',
    'bengalururural': 'bangalorerural', 'mangalore': 'dakshinakannada', 'belagavi': 'belgaum', 'ballari': 'bellary',
    'vijayapura': 'bijapur', 'kalaburagi': 'gulbarga', 'mysuru': 'mysore', 'shivamogga': 'shimoga',
    'tumakuru': 'tumkur', 'chikkamagaluru': 'chikmagalur', 'bagalkote': 'bagalkot',
    # North and north-east
    'sasnagar': 'sahibzadaajitsinghnagar', 'mohali': 'sahibzadaajitsinghnagar',
    'sbsnagar': 'shahidbhagatsinghnagar', 'nawanshahr': 'shahidbhagatsinghnagar', 'ropar': 'rupnagar',
    'srimuktsarsahib': 'muktsar', 'gurugram': 'gurgaon', 'nuh': 'mewat',
    'shopian': 'shupiyan', 'poonch': 'punch', 'rajauri': 'rajouri', 'leh': 'lehladakh',
    'kamrupm': 'kamrupmetropolitan', 'kamrupmetro': 'kamrupmetropolitan', 'kamrupr': 'kamrup',
    'kamruprural': 'kamrup', 'northcacharhills': 'dimahasao', 'nchills': 'dimahasao', 'nowgong': 'nagaon',
    'karbianglong': 'karbianglongeast', 'sepahijala': 'sipahijula', 'jaintiahills': 'westjaintiahills',
    'eastsikkim': 'eastdistrict', 'westsikkim': 'westdistrict', 'northsikkim': 'northdistrict',
    'southsikkim': 'southdistrict', 'gangtok': 'eastdistrict',
    'eastdelhi': 'east', 'westdelhi': 'west', 'northdelhi': 'north', 'southdelhi': 'south',
    'centraldelhi': 'central', 'northeastdelhi': 'northeast', 'northwestdelhi': 'northwest',
    'southwestdelhi': 'southwest', 'southeastdelhi': 'southeast', 'southwestdistrict': 'southwest',
    # Old spellings and town names used for their district
    'sibsagar': 'sivasagar', 'badaun': 'budaun', 'badayun': 'budaun', 'budgam': 'badgam',
    'darjeeling': 'darjiling', 'bhubaneshwar': 'khordha', 'bhubaneswar': 'khordha', 'badmer': 'barmer',
    'narsinghpur': 'narsimhapur', 'narsingpur': 'narsimhapur', 'roopnagar': 'rupnagar',
    'paurigharwal': 'garhwal', 'northcachar': 'dimahasao', 'chapra': 'saran', 'ramnad': 'ramanathapuram',
    'westsingbhum': 'pashchimisinghbhum', 'eastsingbhum': 'purbisinghbhum', 'shrimuktsarsahib': 'muktsar',
    'narnaul': 'mahendragarh', 'dharamshala': 'kangra', '24northparganas': 'northtwentyfourparganas',
    '24southparganas': 'southtwentyfourparganas', 'westsikim': 'westdistrict', 'kobra': 'korba',
    'baswada': 'banswara', 'lakimpurkheri': 'kheri', 'orraiya': 'auraiya', 'hoogly': 'hugli',
    'khargaon': 'khargonewestnimar', 'nimach': 'neemuch', 'vijayapur': 'bijapur', 'kalburgi': 'gulbarga',
    'purulia': 'puruliya', 'malda': 'maldah', 'haridwar': 'hardwar', 'angul': 'anugul',
    # Districts created or renamed after the 2021 boundary file: placed at the district they were carved from
    'dharashiv': 'osmanabad', 'chhatrapatisambhajinagar': 'aurangabad', 'srisathyasai': 'anantapur',
    'ananthapuramu': 'anantapur', 'nandyal': 'kurnool', 'tirupati': 'chittoor', 'allurisitharamaraju': 'visakhapatnam',
    'anakapalli': 'visakhapatnam', 'kakinada': 'eastgodavari', 'konaseema': 'eastgodavari', 'palnadu': 'guntur',
    'bapatla': 'guntur', 'eluru': 'westgodavari', 'ntr': 'krishna', 'parvathipurammanyam': 'vizianagaram',
    'vijayanagar': 'bellary', 'vijayanagara': 'bellary', 'bajali': 'barpeta', 'tamulpur': 'baksa',
    'sribhumi': 'karimganj', 'easternwestkhasihills': 'westkhasihills', 'sarangarhbilaigarh': 'raigarh',
    'sakti': 'janjgirchampa', 'mohlamanpurambagarhchouki': 'rajnandgaon', 'khairgarhchhuikhadangandai': 'rajnandgaon',
    'kumurambheemasifabad': 'adilabad', 'kothagudem': 'bhadradri', 'jogulambagadwal': 'mahabubnagar',
    'warangalurban': 'warangalu', 'gyalshing': 'westdistrict', 'soreng': 'westdistrict', 'pakyong': 'eastdistrict',
    'noklak': 'tuensang', 'panchsheelnagar': 'hapur', 'agarmalwa': 'agar',
    # More spellings found in the full read
    'baster': 'bastar', 'bhabhua': 'kaimurbhabua', 'bhabua': 'kaimurbhabua', 'medinipurwest': 'paschimmedinipur',
    'medinipureast': 'purbamedinipur', 'westmidnapur': 'paschimmedinipur', 'midnaporeeast': 'purbamedinipur',
    'aizwal': 'aizawl', 'aizwalwest': 'aizawl', 'aizwaleast': 'aizawl', 'aizawlwest': 'aizawl', 'aizawleast': 'aizawl',
    'ferozepur': 'firozpur', 'singhrouli': 'singrauli', 'sheopurkalan': 'sheopur', 'kalaburgi': 'gulbarga',
    'raibareilly': 'raebareli', 'kanpur': 'kanpurnagar', 'burdhaman': 'barddhaman',
    'north24pargana': 'northtwentyfourparganas', 'north24pargans': 'northtwentyfourparganas',
    'south24paragana': 'southtwentyfourparganas', 'southparganas': 'southtwentyfourparganas',
    'diamondharbour': 'southtwentyfourparganas', 'basirhat': 'northtwentyfourparganas',
    'eastimphal': 'imphaleast', 'westimphal': 'imphalwest', 'nawapara': 'nuapada', 'wchamparan': 'pashchimchamparan',
    'dinajpurdakshin': 'dakshindinajpur', 'balurghat': 'dakshindinajpur', 'jantiahills': 'westjaintiahills',
    'jangir': 'janjgirchampa', 'purnea': 'purnia', 'davengere': 'davanagere', 'mehasana': 'mahesana',
    'cuddapha': 'kadapaysr', 'jahanbad': 'jehanabad', 'nagerkoil': 'kanniyakumari', 'pudukottai': 'pudukkottai',
    'villupuram': 'viluppuram', 'peramballur': 'perambalur', 'wyanad': 'wayanad', 'sindudurng': 'sindhudurg',
    'karbianglog': 'karbianglongeast', 'dadraandnagarhaveli': 'dadranagarhaveli', 'dadarnagarhaveli': 'dadranagarhaveli',
    'dnhaveli': 'dadranagarhaveli',
}
GENERIC = {'east', 'west', 'north', 'south', 'central', 'eastdistrict', 'westdistrict', 'northdistrict',
           'southdistrict', 'northeast', 'northwest', 'southeast', 'southwest'}
# A state that was carved out of another: a district found only in the newer one is not a misread.
SPLITS = {('Andhra Pradesh', 'Telangana'), ('Jammu and Kashmir', 'Ladakh'),
          ('Dadra and Nagar Haveli and Daman and Diu', 'Gujarat')}


# "All districts", "Multiple districts": a season's running total for a whole state (for example the 2015
# influenza tallies). It has no single start, so no delay is worked out and its deaths are not added to any sum.
MANY_DISTRICTS = re.compile(r'\b(all|multiple|many|several|various)\s+(the\s+)?districts?\b|whole\s+state|state\s*wide', re.I)


def key(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())


def pdf_date(text):
    """'D:20151005123000+05'30'' -> date, or None."""
    m = re.match(r'(?:D:)?(\d{4})(\d{2})(\d{2})', text or '')
    try:
        return dt.date(int(m[1]), int(m[2]), int(m[3])) if m else None
    except ValueError:
        return None


def disease_group(raw):
    k = key(re.sub(r'suspected|suspect|\?', '', raw, flags=re.I))
    if not k:
        return 'Not stated'
    for name, rx in DISEASES:
        if rx.search(k):
            return name
    return 'Other'


def to_int(s):
    s = re.sub(r'\D', '', s or '')
    return int(s) if s else None


class Places:
    """Match a district name from the reports to a centre point."""

    def __init__(self):
        self.by_state = collections.defaultdict(dict)
        self.by_name = collections.defaultdict(list)
        with open(os.path.join(DATA, 'districts.csv')) as fh:
            for r in csv.DictReader(fh):
                rec = (r['district'], r['state'], float(r['lat']), float(r['lon']))
                self.by_state[r['state']][key(r['district'])] = rec
                self.by_name[key(r['district'])].append(rec)
        with open(os.path.join(DATA, 'states.csv')) as fh:
            self.states = {r['state']: (float(r['lat']), float(r['lon'])) for r in csv.DictReader(fh)}
        self.cache = {}

    def find(self, state, district):
        """Return (matched name, lat, lon, how). how: exact, other_state, close, state_centre, none."""
        ck = (state, district)
        if ck not in self.cache:
            self.cache[ck] = self._find(state, district)
        return self.cache[ck]

    def _find(self, state, district):
        # "Tapi (Surat)", "Alwar, Sikar, Jaipur": try the whole name, then its first part, then the bracket.
        tries = [district, re.split(r'[(,&/]|\s*[-–]\s+', district)[0]]
        inner = re.search(r'\(([^)]+)\)', district)
        if inner:
            tries.append(inner[1])
        words = district.split()
        if len(words) > 1 and len(words[0]) >= 5:           # "Amravati Amravati Amravati": merged cells repeated
            tries.append(words[0])
        here = self.by_state.get(state, {})
        for name in tries:
            k = key(name)
            k = DISTRICT_ALIASES.get(k, k)
            if not k:
                continue
            if k in here:
                return here[k][0], here[k][2], here[k][3], 'exact'
            if len(self.by_name.get(k, [])) == 1 and len(k) >= 5 and k not in GENERIC:
                r = self.by_name[k][0]                      # found in one other state only
                return r[0], r[2], r[3], 'other_state:' + r[1]
        k = key(district)
        near = difflib.get_close_matches(k, list(here), n=1, cutoff=0.85) if k else []
        if near:
            r = here[near[0]]
            return r[0], r[2], r[3], 'close'
        # Not in this state under any spelling. If exactly one district in the whole country is a close match
        # and its name is long enough to be unmistakable, the state cell was misread, not the district.
        if len(k) >= 7:
            once = [n for n, recs in self.by_name.items() if len(recs) == 1 and n not in GENERIC]
            far = difflib.get_close_matches(k, once, n=2, cutoff=0.9)
            if len(far) == 1:
                r = self.by_name[far[0]][0]
                return r[0], r[2], r[3], 'other_state:' + r[1]
        if state in self.states:
            return '', self.states[state][0], self.states[state][1], 'state_centre'
        return '', None, None, 'none'


def pct(part, whole):
    return round(100 * part / whole, 1) if whole else None


def quantile(values, q):
    if not values:
        return None
    v = sorted(values)
    return v[min(len(v) - 1, int(q * len(v)))]


def describe(rows):
    """The same set of numbers for any group of outbreaks."""
    on = [r['delay_days'] for r in rows if r['kind'] == 'on_time']
    late = [r['delay_min_days'] for r in rows if r['kind'] == 'late']
    n = len(on) + len(late)
    over7 = sum(d > 7 for d in on) + sum(d > 7 for d in late)
    over30 = sum(d > 30 for d in on) + sum(d > 30 for d in late)
    return {
        'outbreaks': n,
        'on_time': len(on),
        'late': len(late),
        'late_share_pct': pct(len(late), n),
        'on_time_median_days': st.median(on) if on else None,
        'on_time_same_day_pct': pct(sum(d == 0 for d in on), len(on)),
        'on_time_within_7_days_pct': pct(sum(d <= 7 for d in on), len(on)),
        'late_median_at_least_days': st.median(late) if late else None,
        'late_p90_at_least_days': quantile(late, 0.9),
        'over_7_days_at_least_pct': pct(over7, n),
        'over_30_days_at_least_pct': pct(over30, n),
        'cases': sum(r['cases'] or 0 for r in rows if r['kind'] in ('on_time', 'late')),
        'deaths': sum(r['deaths'] or 0 for r in rows if r['kind'] in ('on_time', 'late')),
        'deaths_in_late': sum(r['deaths'] or 0 for r in rows if r['kind'] == 'late'),
    }


def from_the_notes(used):
    """Outbreaks grouped by what the government's note says about where it happened and what the source
    was. Floors: a note that names nothing may simply have been cut short by the reader."""
    def table(field, split=False):
        groups = collections.defaultdict(list)
        for r in used:
            for name in (r[field].split(' + ') if split else [r[field]]):
                groups[name].append(r)
        return sorted(({'name': k, **describe(v)} for k, v in groups.items()), key=lambda g: -g['outbreaks'])
    return {'about': 'Read by fixed rules from the free-text note printed with each outbreak. Counts are floors: '
                     'a note that names no setting or source is "not named", and the rules miss anything said in other words.',
            'by_setting': table('setting'), 'by_source_named': table('source_named', split=True), 'by_lab': table('lab')}


def reporting_status(files):
    """How many States and UTs sent in a weekly outbreak report, and how many of those said "NIL",
    as printed on the first page of each report (tools/read_reporting_status.py)."""
    path = os.path.join(DATA, 'reporting_status.json')
    if not os.path.exists(path):
        return None
    printed = json.load(open(path))
    week_no = {e['file']: (int(e['year']), int(e['week'])) for e in json.load(open(os.path.join(DATA, 'reports.json'))) if e.get('file')}
    weeks = sorted((week_no[f][0], week_no[f][1], v['reported'], v['nil']) for f, v in printed.items() if f in week_no)
    by_year = []
    for year in sorted({w[0] for w in weeks}):
        rep = [w[2] for w in weeks if w[0] == year and w[2] is not None]
        both = [(w[2], w[3]) for w in weeks if w[0] == year and w[2] is not None and w[3] is not None]
        by_year.append({'year': year, 'reports': sum(w[0] == year for w in weeks), 'reports_with_the_figure': len(rep),
                        'median_reported': st.median(rep) if rep else None,
                        'fewest_reported': min(rep) if rep else None,
                        'median_nil': st.median([n for _, n in both]) if both else None,
                        'median_with_an_outbreak': st.median([r - n for r, n in both]) if both else None})
    with open(os.path.join(ROOT, 'site', 'data', 'reporting_status.json'), 'w') as fh:
        json.dump({'about': 'States and Union Territories that sent in a weekly outbreak report, and how many of those were '
                            '"NIL" reports, as printed on the first page of each weekly report. null: not printed as text.',
                   'weeks': [{'year': y, 'week': w, 'reported': r, 'nil': n} for y, w, r, n in weeks]}, fh, separators=(',', ':'))
    return {'about': 'Printed on the first page of each weekly report. "Reported" includes NIL reports.',
            'reports_with_the_figure': sum(w[2] is not None for w in weeks), 'by_year': by_year}


def dates_on_the_final_table(rows):
    """The dates the second reader wrote down in every check round, compared again with the table as it
    stands now. The rounds were run on earlier readings; this shows what holds for the final one.
    A checked row is looked up by its report and outbreak code, or by report, page, district and disease."""
    import score_check
    by_code, by_page = collections.defaultdict(list), collections.defaultdict(list)
    for r in rows:
        if r['uid']:
            by_code[(r['source'], r['uid'])].append(r)
        by_page[(r['source'], str(r['page']))].append(r)
    out = collections.Counter()
    for name in ('check_sample.csv', 'check_sample_round2.csv', 'check_sample_round3.csv'):
        path = os.path.join(DATA, name)
        if not os.path.exists(path):
            continue
        with open(path) as fh:
            for s in csv.DictReader(fh):
                if not (s['seen_start'] or s['seen_report']):
                    continue
                out['rows_checked_by_eye'] += 1
                found = by_code.get((s['source'], s['uid'])) if s['uid'] else None
                if not found:
                    page = by_page.get((s['source'], s['page']), [])
                    found = ([r for r in page if key(r['district']) == key(s['district']) and key(r['disease'])[:8] == key(s['disease'])[:8]]
                             or [r for r in page if key(r['district']) == key(s['district'])])
                if len(found) != 1:
                    found = [r for r in found if str(r['cases'] if r['cases'] is not None else '') == s['cases'].lstrip('0')] or found
                if len(found) != 1:
                    continue
                r = found[0]
                out['rows_found_again'] += 1
                start, report = score_check.norm_date(s['seen_start']), score_check.norm_date(s['seen_report'])
                if len(start) == 10:
                    out['start_dates_compared'] += 1
                    out['start_dates_agree'] += (r['start_date'] or '') == start
                if report == '' or len(report) == 10:
                    out['reporting_dates_compared'] += 1
                    out['reporting_dates_agree'] += (r['report_date'] or '') == report
    return dict(out) if out else None


def main():
    places = Places()
    raw_path = os.environ.get('LAG_PHASE_RAW', os.path.join(DATA, 'outbreaks_raw.csv'))   # another reading, for comparing
    with open(raw_path) as fh:
        raw = list(csv.DictReader(fh))
    # Report order (a stable sort keeps the order of rows inside each report). Reports recovered later
    # are at the end of the raw file, and the repeat-listing rule below needs the earliest report first.
    raw.sort(key=lambda r: (int(r['year']), int(r['week'])))
    files = [json.loads(line) for line in open(raw_path[:-4] + '_files.jsonl')]

    # One link on the government list opens another week's report (2018 week 15 opens the 2016 week 15 file).
    # A file reached through a link already used for an earlier week is not that week's report: its rows are
    # kept in the table but left out of every sum.
    wrong_link, first_use = {}, {}
    for e in sorted(json.load(open(os.path.join(DATA, 'reports.json'))), key=lambda e: (e['year'], e['week'])):
        if e['url'] in first_use and e.get('file'):
            wrong_link[e['file']] = first_use[e['url']]
        else:
            first_use[e['url']] = f"{e['year']} week {e['week']}"

    # From 2016 on, each outbreak carries a code such as JH/ESI/2020/01/0015. Its first two letters are the
    # state. Which letters mean which state is learned from the rows themselves (the state most rows with
    # that code carry), and is then used to catch a row whose state cell was misspelt on the page
    # ("Kerela"), which the reader cannot recognise and so leaves at the state of the row above.
    code_votes = collections.defaultdict(collections.Counter)
    for r in raw:
        if r['uid'] and r['state'] and 'extra_cells' not in r['flags']:
            code_votes[r['uid'][:2]][r['state']] += 1
    code_state = {c: v.most_common(1)[0][0] for c, v in code_votes.items()
                  if sum(v.values()) >= 20 and v.most_common(1)[0][1] >= 0.9 * sum(v.values())}

    # The week number on the government list is not always the calendar week the report covers: every 2010
    # report is numbered one week ahead ("37th week (ending 12th September) 2010"). The week printed at the
    # top of each report is its own statement, so it wins (tools/read_week_headers.py reads it). This matters
    # for late outbreaks, whose floor is counted to the report week.
    from read_week_headers import listed_week_end
    printed = json.load(open(os.path.join(DATA, 'report_weeks.json'))) if os.path.exists(os.path.join(DATA, 'report_weeks.json')) else {}
    week_no = {e['file']: (int(e['year']), int(e['week'])) for e in json.load(open(os.path.join(DATA, 'reports.json'))) if e.get('file')}
    file_shift = {f: (dt.date.fromisoformat(end) - listed_week_end(*week_no[f])).days // 7
                  for f, end in printed.items() if end and f in week_no}

    def shift_of(source):
        """Weeks to move this report's week by, from the week printed in its heading."""
        return file_shift.get(source, 0)

    # The district each "state/district" code stands for, learned from the rows themselves (used below
    # to name the district of a row whose district cell the reader lost).
    district_votes = collections.defaultdict(collections.Counter)
    for r in raw:
        if r['uid'].count('/') >= 2 and r['district'] and 'extra_cells' not in r['flags']:
            district_votes[r['uid'][:r['uid'].index('/', 3)]][r['district'].strip()] += 1
    code_district = {c: v.most_common(1)[0][0] for c, v in district_votes.items()
                     if sum(v.values()) >= 3 and v.most_common(1)[0][1] >= 0.6 * sum(v.values())}

    # Full notes for 2016 onward, recovered from the page words (tools/read_full_notes.py). The reader kept
    # only the first line or two of many notes; a recovered note begins with the same words and is longer.
    notes_path = os.path.join(DATA, 'notes_full.json')
    full_notes = json.load(open(notes_path)) if os.path.exists(notes_path) else {}

    rows, seen, seen_code = [], {}, {}
    for r in raw:
        flags = set(f for f in r['flags'].split(';') if f)
        whole_note = full_notes.get(r['source'] + '|' + r['uid'].replace(' ', '')) if r['uid'] else None
        if whole_note and len(whole_note) > len(r.get('comment', '')):
            r = dict(r, comment=whole_note)
            flags.add('note_recovered')
        moved = shift_of(r['source'])
        if moved:
            r = dict(r, week_start=(dt.date.fromisoformat(r['week_start']) + dt.timedelta(days=7 * moved)).isoformat(),
                     week_end=(dt.date.fromisoformat(r['week_end']) + dt.timedelta(days=7 * moved)).isoformat())
            flags.add('report_week_moved:%+d' % moved)
        by_code = code_state.get(r['uid'][:2]) if r['uid'] else None
        if by_code and by_code != r['state']:
            here = places.find(r['state'], r['district'])[3] if r['state'] else 'none'
            there = places.find(by_code, r['district'])[3]
            # Trust the code unless the district plainly belongs to the state that is printed
            # (then the slip is in the code, as in MH/NAB/... for Nabarangpur, Odisha).
            if there in ('exact', 'close') or here not in ('exact', 'close'):
                flags.add('state_corrected_from_code:' + (r['state'] or 'none'))
                flags.discard('no_state')
                r = dict(r, state=by_code)
        week_start = dt.date.fromisoformat(r['week_start'])
        week_end = dt.date.fromisoformat(r['week_end'])

        # 0. The district cell was lost and every cell after it moved one place left: the district cell
        #    holds the disease, the disease cell holds the case count ("575 4" is 5754 on two lines) and
        #    the cases cell holds the deaths. Found when a press report was checked against the record
        #    (Firozabad dengue, 2021 week 35). The district is named from the outbreak's own code.
        if 'extra_cells' in flags and disease_group(r['district']) not in ('Other', 'Not stated'):
            count = re.match(r'^\s*(\d[\d ]*?)\s*(?:\(.*)?$', r['disease'])
            code = r['uid'][:r['uid'].index('/', 3)] if r['uid'].count('/') >= 2 else ''
            if count:
                r = dict(r, disease=r['district'], cases=count[1].replace(' ', ''), deaths=r['cases'],
                         district=code_district.get(code, ''))
                flags.add('district_cell_was_lost')

        # Repairs for slips the check against the original pages found in the reader. Each is flagged.
        # 1. "Acute Diarrhoeal Disease 36/ 0 27..07.09": a mistyped date or a starred count ("*17 / 15")
        #    was not recognised, so the count (and the date) stayed stuck to the disease name.
        if not r['cases']:
            m = re.match(r'^(.*?[A-Za-z)?])\s*[*#]?\s*(\d+)\s*[#*]?\s*/\s*(\d+)\s*[#*]?\s*(.*)$', r['disease'])
            if m:
                tail = re.sub(r'\D', '', m[4])
                r = dict(r, disease=m[1].strip(), cases=m[2], deaths=m[3])
                flags.add('count_was_in_disease_cell')
                flags.discard('no_case_count')
                if len(tail) == 6 and r['section'] == 'main' and r['start_date'] and not r['report_date']:
                    try:                                    # the stuck date is the start; the date read as start is the report
                        stuck = dt.date(2000 + int(tail[4:]), int(tail[2:4]), int(tail[:2]))
                    except ValueError:
                        stuck = None
                    if stuck and 0 <= (dt.date.fromisoformat(r['start_date']) - stuck).days <= 365:
                        r = dict(r, report_date=r['start_date'], start_date=stuck.isoformat())
                        flags.add('start_date_was_in_disease_cell')
                        flags.discard('no_report_date')
        # 2. A row with one name where two were expected: the reader took it for the disease and carried the
        #    district down from the row above. If that name is a district of the state, it is the district.
        if 'district_carried' in flags and r['disease'].strip() and disease_group(r['disease']) == 'Other' \
                and places.find(r['state'], r['disease'])[3] in ('exact', 'close'):
            r = dict(r, district=r['disease'], disease='')
            flags.add('district_was_in_disease_cell')
        # 3. A disease name cut off after its first line ("Acute", "Food"): completed from the comment if it is clear.
        short = key(r['disease'])
        if short == 'food':
            r = dict(r, disease='Food Poisoning')
            flags.add('disease_name_completed')
        elif short == 'acute':
            c = r.get('comment', '').lower()
            full = ('Acute Diarrhoeal Disease' if re.search(r'loose|diarr|stool|vomit|gastro', c) else
                    'Acute Encephalitis Syndrome' if re.search(r'enceph|sensorium|convuls', c) else
                    'Acute Respiratory Illness' if re.search(r'respirat|cough|breath', c) else '')
            if full:
                r = dict(r, disease=full)
                flags.add('disease_name_completed')

        start = dt.date.fromisoformat(r['start_date']) if r['start_date'] else None
        report = dt.date.fromisoformat(r['report_date']) if r['report_date'] else None
        cases, deaths = to_int(r['cases']), to_int(r['deaths'])
        group = disease_group(r['disease'])
        name, lat, lon, how = places.find(r['state'], r['district'])
        state = r['state']
        if how.startswith('other_state:'):
            found = how.split(':', 1)[1]
            how = 'other_state'
            if (state, found) not in SPLITS and (found, state) not in SPLITS:
                # The district exists only in another state, so the state cell above it was misread.
                flags.add('state_corrected_from_district:' + state)
                state = found
        r = dict(r, state=state)

        kind, why, delay, delay_min = 'left_out', '', None, None
        if r['source'] in wrong_link:
            why = 'the government link for this week opens another week\'s report'
        elif not r['district'].strip() and group == 'Not stated':
            why = 'row could not be read cleanly'           # no district and no disease: not an outbreak row
        elif group == 'Other' and (len(r['disease']) > 60 or re.search(r'\d\d[./]\d\d|under contro', r['disease'], re.I)):
            why = 'row could not be read cleanly'           # pieces of other cells ended up in the disease cell
        elif not r['state']:
            why = 'no state'
        elif MANY_DISTRICTS.search(r['district']) or len(re.split(r',|/|&| and ', r['district'])) >= 3:
            why = 'covers many districts: a running tally, not one outbreak'
        elif 'start_month_only' in flags:
            why = 'start given as a month only'
        elif start is None:
            why = 'no start date'
        elif 'date_out_of_range' in flags:
            why = 'date not plausible'
        elif r['section'] == 'main':
            if report is None:
                why = 'no reporting date'
            else:
                delay = (report - start).days
                if delay < 0:
                    why = 'reported before it started'
                elif delay > 365:
                    why = 'gap over a year, likely a misprint'
                elif abs((report - week_end).days) > 45:
                    why = 'reporting date far from the report week'
                else:
                    kind = 'on_time'
        else:
            listed_from = week_start
            m = re.match(r'^[A-Z]{2}/[A-Z0-9]{2,5}/(\d{4})/(\d{1,2})/', r['uid'] or '')
            if m:
                # The code holds the week the outbreak was registered. When that week is earlier than this
                # report's week (and not before the outbreak began), the outbreak was in the system by then,
                # so the floor is counted to the earlier week. This can only make a floor shorter.
                try:
                    coded = dt.date.fromisocalendar(int(m[1]), int(m[2]), 1)
                except ValueError:
                    coded = None
                if coded and start - dt.timedelta(days=6) <= coded < week_start:
                    listed_from = coded
                    flags.add('floor_counted_to_code_week')
            delay_min = (listed_from - start).days
            if delay_min < 0:
                delay_min = 0                               # started inside the report week itself
            if delay_min > 365:
                why = 'gap over a year, likely a misprint'   # nearly always the right day and month with the wrong year
            else:
                kind = 'late'
        if kind != 'left_out':
            # The same outbreak is sometimes printed again in a later report: in the same list, or first
            # on the on-time list and weeks later on the late list, often with an updated case count.
            # Same state, district, disease group and start date in a later report is counted once,
            # as it was first listed. (Rows are in report order, so the first listing is the one kept.)
            dup = (r['state'], key(r['district']), group, r['start_date'])
            if r['uid'] and seen_code.get(r['uid'], r['source']) != r['source']:
                kind, why = 'left_out', 'same outbreak listed in an earlier report'   # the same outbreak code again
                flags.add('also_in:' + seen_code[r['uid']])
            elif dup in seen and seen[dup] != r['source']:
                kind, why = 'left_out', 'same outbreak listed in an earlier report'
                flags.add('also_in:' + seen[dup])
            else:
                seen[dup] = r['source']
                if r['uid']:
                    seen_code.setdefault(r['uid'], r['source'])
        if deaths is not None and cases is not None and deaths > cases and deaths > 20:
            flags.add('deaths_exceed_cases')
            deaths = None

        rows.append({
            'year': int(r['year']), 'week': int(r['week']), 'uid': r['uid'], 'state': r['state'],
            'district': r['district'], 'district_matched': name, 'match': how, 'lat': lat, 'lon': lon,
            'disease': r['disease'], 'disease_group': group,
            'suspected': int('?' in r['disease'] or 'suspect' in r['disease'].lower()),
            'cases': cases, 'deaths': deaths, 'start_date': r['start_date'], 'report_date': r['report_date'],
            'week_start': r['week_start'], 'kind': kind,
            'delay_days': delay if kind == 'on_time' else None,
            'delay_min_days': delay_min if kind == 'late' else None,
            'left_out_because': why, 'flags': ';'.join(sorted(flags)), 'source': r['source'], 'page': r['page'],
            'setting': read_notes.setting(r.get('comment', '')), 'source_named': read_notes.source(r.get('comment', '')),
            'lab': read_notes.lab(r.get('comment', '')),
            'comment': r.get('comment', ''),
        })

    fields = list(rows[0])
    with open(os.path.join(DATA, 'outbreaks.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    with open(os.path.join(ROOT, 'site', 'data', 'lag-phase-outbreaks.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=fields)           # the same table, where the site can offer it for download
        w.writeheader()
        w.writerows(rows)

    used = [r for r in rows if r['kind'] != 'left_out']

    def table(field, least):
        groups = collections.defaultdict(list)
        for r in used:
            groups[r[field]].append(r)
        out = [dict(describe(g), name=k) for k, g in groups.items() if k != '' and len(g) >= least]
        return sorted(out, key=lambda d: -d['outbreaks'])

    by_district = collections.defaultdict(list)
    for r in used:
        if r['match'] in ('exact', 'other_state', 'close'):
            by_district[(r['state'], r['district_matched'])].append(r)
    # Every placed district, so that any district can be looked up. Rankings should use only districts
    # with at least `district_rank_min` outbreaks: a district with three outbreaks has no stable share.
    districts = [dict(describe(g), name=k[1], state=k[0], lat=g[0]['lat'], lon=g[0]['lon'],
                      first_year=min(r['year'] for r in g), last_year=max(r['year'] for r in g))
                 for k, g in by_district.items()]

    def case_file(r):
        return {k: r[k] for k in ('uid', 'state', 'district', 'disease', 'cases', 'deaths', 'start_date',
                                  'report_date', 'week_start', 'year', 'week', 'kind', 'delay_days',
                                  'delay_min_days', 'source', 'page')}

    longest_late = sorted((r for r in used if r['kind'] == 'late'), key=lambda r: -r['delay_min_days'])[:60]
    longest_on = sorted((r for r in used if r['kind'] == 'on_time'), key=lambda r: -r['delay_days'])[:40]
    deadliest_late = sorted((r for r in used if r['kind'] == 'late' and r['deaths']),
                            key=lambda r: -r['deaths'])[:60]

    # Examples for the story page: a short list kept by hand, each checked by eye against its page.
    featured = []
    feat_path = os.path.join(DATA, 'featured_cases.json')
    if os.path.exists(feat_path):
        for want in json.load(open(feat_path))['cases']:
            hit = [r for r in used if r['source'] == want['source'] and int(r['page']) == want['page']
                   and r['district'] == want['district'] and r['start_date'] == want['start_date']]
            if len(hit) == 1:
                featured.append(case_file(hit[0]))

    # Before and after the digital reporting system (the Integrated Health Information Platform, from 2021).
    change_year = 2021
    before_change = describe([r for r in used if r['year'] < change_year])
    since_change = describe([r for r in used if r['year'] >= change_year])

    # Does a longer delay go with more deaths? Outbreaks with a case count, grouped by how long they took
    # (late-listed outbreaks by their floor). This shows what goes together; it cannot show what caused what.
    steps = [('within 1 day', 0, 1), ('2 to 3 days', 2, 3), ('4 to 7 days', 4, 7), ('8 to 14 days', 8, 14),
             ('15 to 30 days', 15, 30), ('31 to 60 days', 31, 60), ('over 60 days', 61, 10 ** 6)]
    took = lambda r: r['delay_days'] if r['kind'] == 'on_time' else r['delay_min_days']

    def toll(part, label):
        n = len(part)
        dead = sum(1 for r in part if (r['deaths'] or 0) > 0)
        return {'delay': label, 'outbreaks': n, 'with_a_death': dead, 'with_a_death_pct': pct(dead, n),
                'deaths': sum(r['deaths'] or 0 for r in part),
                'deaths_per_100_outbreaks': round(100.0 * sum(r['deaths'] or 0 for r in part) / n, 1) if n else None,
                'median_cases': st.median([r['cases'] for r in part]) if n else None,
                'listed_late_pct': pct(sum(r['kind'] == 'late' for r in part), n)}

    counted = [r for r in used if r['cases']]
    by_delay = [toll([r for r in counted if lo <= took(r) <= hi], label) for label, lo, hi in steps]
    both_dates = [toll([r for r in counted if r['kind'] == 'on_time' and lo <= took(r) <= hi], label)
                  for label, lo, hi in steps[:5]]
    wide = [('within 1 day', 0, 1), ('2 to 7 days', 2, 7), ('8 to 14 days', 8, 14), ('15 to 30 days', 15, 30),
            ('over 30 days', 31, 10 ** 6)]
    by_disease_delay = []
    for d in table('disease_group', 1000):
        part = [r for r in counted if r['disease_group'] == d['name']]
        cells = [toll([r for r in part if lo <= took(r) <= hi], label) for label, lo, hi in wide]
        if d['name'] not in ('Other', 'Not stated') and all(c['outbreaks'] >= 80 for c in cells):
            by_disease_delay.append({'name': d['name'], 'steps': cells})

    # Asked for by the adversarial review of the findings (two skeptics and a judge per claim):
    # (a) deaths on the late list, compared like with like. Late listing was commoner in earlier years and
    #     for deadlier diseases, so the plain share overstates the gap. Expected deaths = what the late
    #     outbreaks would have recorded at the on-time rate of their own year and disease.
    rate = collections.defaultdict(lambda: [0, 0])
    for r in used:
        if r['kind'] == 'on_time':
            rate[(r['year'], r['disease_group'])][0] += r['deaths'] or 0
            rate[(r['year'], r['disease_group'])][1] += 1
    late_seen = late_expected = 0.0
    for r in used:
        d, n = rate.get((r['year'], r['disease_group']), (0, 0))
        if r['kind'] == 'late' and n >= 5:
            late_seen += r['deaths'] or 0
            late_expected += d / n
    like_with_like = {'late_deaths': int(late_seen), 'expected_at_the_on_time_rate_of_the_same_year_and_disease': round(late_expected),
                      'times': round(late_seen / late_expected, 2) if late_expected else None}
    # (b) the over-60-day step without the two encephalitis groups, which have a death in nearly every outbreak
    enceph = ('Japanese encephalitis', 'Acute encephalitis syndrome')
    by_delay_no_enceph = [toll([r for r in counted if r['disease_group'] not in enceph and lo <= took(r) <= hi], label)
                          for label, lo, hi in steps]
    # (c) the same-day share quarter by quarter, to show when it changed
    quarter = collections.defaultdict(lambda: [0, 0])
    for r in used:
        if r['kind'] == 'on_time':
            ws = dt.date.fromisoformat(r['week_start'])
            q = quarter[(ws.year, (ws.month - 1) // 3 + 1)]
            q[0] += r['delay_days'] == 0
            q[1] += 1
    same_day_quarters = [{'quarter': '%d Q%d' % k, 'on_time': n, 'same_day': z, 'same_day_pct': pct(z, n)}
                         for k, (z, n) in sorted(quarter.items()) if k[0] >= 2021 and n >= 30]
    late_floors = [r['delay_min_days'] for r in used if r['kind'] == 'late']

    match = collections.Counter(r['match'] for r in used)
    # data/reports.json is the list of every weekly report on the government listing page, with its link.
    listed = json.load(open(os.path.join(DATA, 'reports.json')))
    have = {f['file'] for f in files}
    missing = sorted((e['year'], e['week']) for e in listed if not e.get('file') or e['file'] not in have)
    # The third clock: how long after the week ended was the report itself made? Each PDF carries the date
    # it was created. A report cannot be published before it is made, so this is a floor on publication.
    week_of = {e['file']: (e['year'], e['week']) for e in listed if e.get('file')}
    made = collections.defaultdict(list)
    halves = collections.defaultdict(list)
    for f in files:
        created = pdf_date(f.get('created', ''))
        if not created or f['file'] not in week_of:
            continue
        y, w = week_of[f['file']]
        try:
            monday = dt.date.fromisocalendar(y, w, 1)
        except ValueError:
            monday = dt.date.fromisocalendar(y, 52, 1) + dt.timedelta(days=7 * (w - 52))
        monday += dt.timedelta(days=7 * shift_of(f['file']))  # the week the report really covers (see above)
        gap = (created - (monday + dt.timedelta(days=6))).days
        halves[(y, 1 if w <= 26 else 2)].append(gap) if 0 <= gap <= 730 else None
        if 0 <= gap <= 730:                                 # made before its own week ended, or years later: not usable
            made[y].append(gap)
    all_gaps = [g for v in made.values() for g in v]
    publication = {
        'about': ('Days from the end of a report week to the creation date stored inside that report\'s PDF. '
                  'A floor on when the report could have been published.'),
        'reports_with_a_usable_date': len(all_gaps),
        'median_days_at_least': st.median(all_gaps) if all_gaps else None,
        'by_year': [{'name': y, 'reports': len(v), 'median_days_at_least': st.median(v)} for y, v in sorted(made.items())],
        # the newest year is not complete, and its later weeks came out slower: shown in two halves
        'newest_year': {'year': max(made) if made else None,
                        'weeks_1_to_26': {'reports': len(halves[(max(made), 1)]),
                                          'median_days_at_least': st.median(halves[(max(made), 1)]) if halves[(max(made), 1)] else None},
                        'weeks_27_on': {'reports': len(halves[(max(made), 2)]),
                                        'median_days_at_least': st.median(halves[(max(made), 2)]) if halves[(max(made), 2)] else None}} if made else None,
    }

    # Same-day rows, split by how fast the disease shows itself. A food poisoning is noticed within hours.
    # Measles, dengue or hepatitis build up over days, so "started and reported on the same day" is harder to explain.
    def same_day(rows_):
        on = [r for r in rows_ if r['kind'] == 'on_time']
        return {'on_time': len(on), 'same_day': sum(r['delay_days'] == 0 for r in on),
                'same_day_pct': pct(sum(r['delay_days'] == 0 for r in on), len(on))}
    slow_onset = {'Measles', 'Dengue', 'Chickenpox', 'Hepatitis A or E, jaundice', 'Malaria', 'Mumps', 'Chikungunya',
                  'Scrub typhus', 'Typhoid', 'Leptospirosis', 'Rubella', 'Japanese encephalitis'}
    same_day_table = []
    for label, lo, hi in (('2009 to 2014', 2009, 2014), ('2015 to 2020', 2015, 2020), ('2021 to 2023', 2021, 2023),
                          ('2024 onwards', 2024, 9999)):
        part = [r for r in used if lo <= r['year'] <= hi]
        same_day_table.append({'years': label,
                               'food_poisoning': same_day([r for r in part if r['disease_group'] == 'Food poisoning']),
                               'slow_onset_diseases': same_day([r for r in part if r['disease_group'] in slow_onset]),
                               'all': same_day(part)})

    # Receipts: the checks a visitor can hold the numbers against.
    import unittest
    try:
        with open(os.devnull, 'w') as null:
            res = unittest.TextTestRunner(stream=null).run(unittest.defaultTestLoader.discover(os.path.join(ROOT, 'tests')))
        tests = {'run': res.testsRun, 'failed': len(res.failures) + len(res.errors)}
    except Exception:
        tests = None
    # The check against the original pages. Round 1 was run on the table as first built; it found slips, which
    # were repaired; round 2 then checked fresh rows of the repaired table; round 3 checked fresh rows again
    # after the reader itself was improved and every report was read once more. The headline is the latest round.
    rounds = []
    for name in ('check_result.json', 'check_result_round2.json', 'check_result_round3.json'):
        path = os.path.join(DATA, name)
        if os.path.exists(path):
            rounds.append(json.load(open(path)))
    check = dict(rounds[-1], round=len(rounds)) if rounds else None
    dates_again = dates_on_the_final_table(rows)
    ours = sum(1 for r in used if 2018 <= r['year'] <= 2023)
    receipts = {
        'tests': tests,
        'check_against_original_pages': check,
        'check_rounds': rounds,
        'outside_count': {
            'what': 'All outbreaks in the weekly reports of 2018 to 2023, as counted by an independent published study',
            'source': 'Kaviprawin M. et al., The Lancet Regional Health - Southeast Asia, 2025',
            'url': 'https://doi.org/10.1016/j.lansea.2025.100601',
            'their_count': 6948, 'our_count': ours,
            'difference_pct': round(100.0 * (ours - 6948) / 6948, 1),
        },
    }

    summary = {
        'made_on': dt.date.today().isoformat(),
        'receipts': receipts,
        'reports_listed': len(listed),
        'reports_read': len(files),
        'reports_missing_at_source': [f'{y} week {w}' for y, w in missing],
        # links that are dead on the government site; these were read from the Internet Archive's saved copy
        'reports_from_web_archive': [f"{e['year']} week {e['week']}" for e in
                                     sorted(listed, key=lambda e: (e['year'], e['week']))
                                     if e.get('archive_url') and e.get('file') in have],
        'reports_with_no_outbreak_rows': sum(1 for f in files if not f.get('rows')),
        'reports_with_a_wrong_link': [f"{week_of[f][0]} week {week_of[f][1]} (the link opens {v})"
                                      for f, v in sorted(wrong_link.items()) if f in week_of],
        'reports_unreadable': [f['file'] for f in files if f.get('error')],
        'rows_read': len(rows),
        'rows_used': len(used),
        'rows_left_out': collections.Counter(r['left_out_because'] for r in rows if r['kind'] == 'left_out'),
        'first_week': min((r['year'], r['week']) for r in rows),
        'last_week': max((r['year'], r['week']) for r in rows),
        'district_placing': dict(match),
        'all': describe(used),
        'by_year': sorted(table('year', 1), key=lambda d: d['name']),
        'by_state': table('state', 30),
        'by_disease': table('disease_group', 30),
        'district_rank_min': 15,
        'state_rank_min': 300,                              # a state with a few dozen outbreaks has no stable share
        'featured_cases': featured,
        'deaths_by_delay': {
            'about': ('Outbreaks with a case count, grouped by days from start to report. Late-listed outbreaks are '
                      'placed by their floor, so some belong further right. Association, not cause.'),
            'all': by_delay,
            'all_without_encephalitis': by_delay_no_enceph,
            'only_outbreaks_with_both_dates_printed': both_dates,
            'within_one_disease': by_disease_delay,
        },
        'default_place': {'state': 'Odisha', 'name': 'Sundargarh',
                          'why': 'the district of NIT Rourkela, where HackOdisha is held'},
        'reporting_system_change_year': change_year,
        'before_change': before_change,
        'since_change': since_change,
        'deaths_checked': {'deaths': describe(used)['deaths'], 'deaths_in_late': describe(used)['deaths_in_late'],
                           'late_share_of_deaths_pct': pct(describe(used)['deaths_in_late'], describe(used)['deaths'])},
        'check': ({'rows_checked': check['checked'], 'rows_matched': check['rows_all_ok'],
                   'match_pct': round(100.0 * check['rows_all_ok'] / check['checked'], 1),
                   'start_dates_checked': sum(c['fields']['start date']['checked'] for c in rounds),
                   'start_dates_matched': sum(c['fields']['start date']['match'] for c in rounds),
                   'rounds': len(rounds), 'checked_by': check.get('checked_by', ''),
                   'dates_compared_again_with_the_final_table': dates_again} if check else None),
        'by_district': sorted(districts, key=lambda d: -d['outbreaks']),
        'publication': publication,
        'from_the_notes': from_the_notes(used),
        'reporting_status': reporting_status(files),
        'same_day': {'slow_onset_diseases': sorted(slow_onset), 'by_period': same_day_table,
                     'by_quarter_since_2021': same_day_quarters},
        'late_deaths_like_with_like': like_with_like,
        'late_floor_14_days_or_more_pct': pct(sum(d >= 14 for d in late_floors), len(late_floors)),
        'report_weeks_moved': dict(collections.Counter(shift_of(f['file']) for f in files if shift_of(f['file']))),
        'two_readings': {
            'rows_with_a_cell_from_the_earlier_reading': sum('from_earlier_reading' in r['flags'] for r in rows),
            'rows_whose_district_cell_was_lost_and_named_from_the_code': sum('district_cell_was_lost' in r['flags'] for r in rows)},
        'notes': {'outbreaks_with_a_note': sum(len(r['comment']) >= 25 for r in used),
                  'notes_recovered_in_full_from_the_page': sum('note_recovered' in r['flags'] for r in used),
                  'median_length_in_characters': int(st.median([len(r['comment']) for r in used if len(r['comment']) >= 25] or [0])),
                  'notes_ending_in_a_full_stop_pct': pct(sum(r['comment'].rstrip().endswith(('.', ')')) for r in used if len(r['comment']) >= 25),
                                                         sum(len(r['comment']) >= 25 for r in used))},
        'longest_late': [case_file(r) for r in longest_late],
        'longest_on_time': [case_file(r) for r in longest_on],
        'deadliest_late': [case_file(r) for r in deadliest_late],
    }
    with open(os.path.join(DATA, 'summary.json'), 'w') as fh:
        json.dump(summary, fh, indent=1)
    os.makedirs(os.path.join(ROOT, 'site', 'data'), exist_ok=True)
    with open(os.path.join(ROOT, 'site', 'data', 'summary.json'), 'w') as fh:
        json.dump(summary, fh, separators=(',', ':'))     # the copy the pages read

    missing = collections.Counter((r['state'], r['district']) for r in used if r['match'] in ('state_centre', 'none'))
    with open(os.path.join(DATA, 'unmatched_districts.csv'), 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['state', 'district', 'outbreaks'])
        for (s, d), n in missing.most_common():
            w.writerow([s, d, n])

    # Compact copy for the map: one short list per outbreak, names replaced by positions in lookup lists.
    states = sorted({r['state'] for r in used})
    groups = sorted({r['disease_group'] for r in used})
    si, gi = {s: i for i, s in enumerate(states)}, {g: i for i, g in enumerate(groups)}
    report_files = sorted({r['source'] for r in used})
    ri = {f: i for i, f in enumerate(report_files)}
    placed = sorted({(r['state'], r['district_matched']) for r in used if r['match'] in ('exact', 'other_state', 'close')})
    pi = {k: i for i, k in enumerate(placed)}
    points = []
    for r in sorted(used, key=lambda r: r['start_date']):
        if r['lat'] is None:
            continue
        day = (dt.date.fromisoformat(r['start_date']) - EPOCH).days
        late = r['kind'] == 'late'
        points.append([day, r['delay_min_days'] if late else r['delay_days'], int(late),
                       round(r['lat'], 2), round(r['lon'], 2), si[r['state']], gi[r['disease_group']],
                       r['cases'] or 0, r['deaths'] or 0, int(r['match'] == 'state_centre'),
                       r['district'], r['uid'] or r['source'].replace('.pdf', '') + ' p' + str(r['page']),
                       ri[r['source']], int(r['page']), pi.get((r['state'], r['district_matched']), -1)])
    os.makedirs(os.path.join(ROOT, 'site', 'data'), exist_ok=True)
    with open(os.path.join(ROOT, 'site', 'data', 'outbreaks.json'), 'w') as fh:
        json.dump({
            'about': 'One list per outbreak. delay is in days; when late is 1 it is a floor (at least).',
            'columns': ['start_day', 'delay', 'late', 'lat', 'lon', 'state', 'disease', 'cases', 'deaths',
                        'placed_at_state_centre', 'district', 'ref', 'report', 'page', 'place'],
            'day_zero': EPOCH.isoformat(), 'states': states, 'diseases': groups, 'reports': report_files,
            'places': [{'state': s_, 'name': d_} for s_, d_ in placed],
            'points': points,
        }, fh, separators=(',', ':'))

    with open(os.path.join(ROOT, 'site', 'data', 'reports.json'), 'w') as fh:    # link to each original report
        json.dump({e['file']: e.get('archive_url') or e['url'] for e in listed if e.get('file')},
                  fh, separators=(',', ':'))

    a = summary['all']
    print(f"{summary['reports_read']} reports, {len(rows)} rows read, {len(used)} used")
    print('left out:', dict(summary['rows_left_out']))
    print('placing:', dict(match))
    print(json.dumps(a))


if __name__ == '__main__':
    main()
