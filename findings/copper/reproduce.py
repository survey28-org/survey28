"""Rebuild the cohort from the USGS index and join the frozen Survey 28 readings.

For offline use, supply the original DS 1004 spreadsheet with --workbook.
Do not infer geologic negatives from administrative labels or missing values.
"""
import argparse
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import re
from urllib.request import Request, urlopen

import xlrd
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
WORKBOOK = '81433c2fe408edfb422d2a4c96db291e63a25a2058f72089f3a743b5f6dc5f24'
CUTOFF = '1957-01-01'
WORK = {
    'completed_contract': 'Completed',
    'started_contract': 'Only start confirmed',
    'not_started_contract': 'Recorded as not started',
    'other_work': 'Other work only',
    'unknown': 'Unknown',
}


def load():
    tables = {'application': [], 'hole': [], 'sheet': []}
    with (ROOT / 'measurements.csv').open(encoding='utf-8', newline='') as f:
        for row in csv.DictReader(f):
            tables[row.pop('record')].append(row)
    apps, holes, sheets = tables.values()
    keys = {r['docket'] for r in apps}
    assert len(keys) == len(apps)
    assert len({(r['docket'], r['hole_id']) for r in holes}) == len(holes)
    assert all(r['docket'] in keys and r['source_ref'] for r in holes)
    assert all(r['observation'] == 'unknown' for r in holes if r['work_status'] == 'lost')
    assert len({r['sheet'] for r in sheets}) == len(sheets)
    groups = defaultdict(set)
    for r in apps:
        assert r['work'] in WORK
        assert bool(r['portfolio_sha256']) == (r['review_tier'] != 'no_scan')
        for field, empty in [('event', 'unresolved'), ('work', 'unknown'), ('reason', 'unclear')]:
            assert bool(r[field + '_ref']) == (r[field] != empty)
        if r['county_fold']:
            groups[r['block_id']].add(r['county_fold'])
    assert all(len(folds) == 1 for folds in groups.values())
    return apps, holes, sheets


def select_cohort(path, apps):
    if path is None:
        request = Request('https://pubs.usgs.gov/ds/1004/ds1004_dockets.xls',
                          headers={'User-Agent': 'Survey28/1.0 (historical archive research; https://survey28.org)'})
        with urlopen(request, timeout=60) as response:
            raw = response.read()
    else:
        raw = path.read_bytes()
    if sha256(raw).hexdigest() != WORKBOOK:
        raise ValueError('Expected the 2016 DS 1004 dockets workbook identified in finding.md')
    table = xlrd.open_workbook(file_contents=raw).sheet_by_name('Dockets')
    by_id = {r['docket']: r for r in apps}
    cohort = []
    for i in range(1, table.nrows):
        d, agency, _, _, _, state, commodities, year, status, *_ = table.row_values(i)
        if not re.search(r'\bcopper\b', commodities, re.I):
            continue
        r = by_id.pop(d)
        scope = 'copper_only' if re.fullmatch(r'copper\.?', commodities.strip(), re.I) else 'mixed'
        primary = dict(workbook_row=str(i + 1), program=agency, state=state,
                       application_year=str(int(year)) if year else '',
                       funding_status=status, copper_scope=scope)
        if any(r[k] != v for k, v in primary.items()):
            raise ValueError(f'Catalog mismatch for docket {d}')
        cohort.append(r | primary)
    if by_id:
        raise ValueError(f'Unexpected readings outside the copper cohort: {sorted(by_id)}')
    return sorted(cohort, key=lambda r: r['docket'])


def split(campaign):
    # A lost hole or an unknown start also prevents claiming a tract is new.
    seen = {h['tract'] for h in campaign if not h['start_date'] or h['start_date'] < CUTOFF}
    for h in campaign:
        if h['work_status'] == 'lost':
            part = 'lost'
        elif h['date_issue']:
            part = 'date_issue'
        elif h['end_date'] < CUTOFF:
            part = 'train'
        elif h['start_date'] < CUTOFF:
            part = 'crosses_cutoff'
        elif h['tract'] in seen:
            part = 'seen_tract'
        else:
            part = 'test'
        h['partition'] = part
    assert not seen.intersection(h['tract'] for h in campaign if h['partition'] == 'test')


def replay(cohort, endpoint, feature):
    # Treat a tie spanning the budget as a uniform draw among the tied holes.
    y = [int(r['observation'] == 'reported') if endpoint == 'reported' else int(r['ore_symbol'])
         for r in cohort]
    distance = [float(r[feature]) for r in cohort]
    k = min(10, len(cohort))
    edge = sorted(distance)[k - 1]
    fraction = (k - sum(d < edge for d in distance)) / distance.count(edge)
    hits = sum(a * (fraction if d == edge else int(d < edge)) for d, a in zip(distance, y))
    yes = [d for d, a in zip(distance, y) if a]
    no = [d for d, a in zip(distance, y) if not a]
    auc = (sum((a < b) + 0.5 * (a == b) for a in yes for b in no) / (len(yes) * len(no))
           if yes and no else None)
    return dict(endpoint=endpoint, feature=feature, holes=len(y), positives=sum(y), budget=k,
                hits=hits, expected=round(k * sum(y) / len(y), 3), auc=round(auc, 4) if auc is not None else '')


def save(name, rows, fields=None):
    # Sparse archival CSV in; one clean table per unit of analysis out.
    if fields is None:
        fields = [k for k in rows[0] if any(r.get(k, '') != '' for r in rows)]
    with (ROOT / (name + '.csv')).open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore', lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def figure(counts):
    paper, ink, muted, oxide = '#fbfaf7', '#232321', '#595853', '#aa3b1e'
    canvas = Image.new('RGB', (1620, 1080), paper)
    pen = ImageDraw.Draw(canvas)

    def text(x, y, message, size, color=ink, anchor='lt'):
        pen.text((x, y), message, fill=color, font=ImageFont.load_default(size=size), anchor=anchor)

    total = counts.total()
    text(72, 60, 'U.S. EXPLORATION ASSISTANCE     /     1950-1974', 25, oxide)
    text(1548, 60, 'SURVEY 28', 25, oxide, 'rt')
    text(68, 124, 'What happened after a contract was granted?', 59)
    text(72, 222, f'{total} copper-related applications listed as Contract Granted. Each square is one application.', 31, muted)
    step = min(32, 1030 // max(counts.values()))
    for i, (key, label) in enumerate(WORK.items()):
        y = 316 + 111 * i
        color = oxide if key == 'not_started_contract' else ink if i < 2 else muted
        pen.line((72, y, 1548, y), fill='#d6d2c9', width=2)
        text(72, y + 40, label, 30, color)
        text(495, y + 37, str(counts[key]), 36, color, 'rt')
        for j in range(counts[key]):
            x = 530 + j * step
            pen.rectangle((x, y + 43, x + step - 6, y + 43 + step - 6),
                          fill=color if i < 3 else paper, outline=color, width=2)
    pen.line((72, 871, 1548, 871), fill='#d6d2c9', width=2)
    text(72, 916, 'A contract records a funding decision. It does not tell us whether the ground was tested.', 32)
    text(72, 1003, 'Source: USGS Data Series 1004. Work categories from project records, including administrative nonstarts.', 24, muted)
    canvas.save(ROOT / 'figure.webp', lossless=True, method=6)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workbook', type=Path, help='Optional local ds1004_dockets.xls, original 2016 edition')
    args = parser.parse_args()
    readings, holes, sheets = load()
    apps = select_cohort(args.workbook, readings)
    awards = [a for a in apps if a['funding_status'] == 'Contract Granted']
    assert all(a['review_tier'] == 'case_review' for a in awards)
    counts = Counter(a['work'] for a in awards)
    print(len(apps), 'applications;', len(awards), 'listed grants;', len(sheets), 'map sheets')
    print('Review:', dict(Counter(a['review_tier'] for a in apps)))
    print('Work among grants:', dict(counts))
    print('Nonstarts:', ', '.join(a['docket'] for a in awards if a['work'] == 'not_started_contract'))
    print('Undetermined catalog status:', dict(Counter(a['event'] for a in apps if a['funding_status'] == 'Unknown')))
    print('Scope:', dict(Counter(a['copper_scope'] for a in apps)))
    print('Holes:', len(holes), dict(Counter(h['observation'] for h in holes)))
    for d in sorted({h['docket'] for h in holes}):
        group = [h for h in holes if h['docket'] == d]
        print(d, len(group), 'holes;', sum(int(h['depth_ft']) for h in group), 'ft')
    campaign = [h for h in holes if h['docket'] == '1371']
    split(campaign)
    print('1957 split:', dict(Counter(h['partition'] for h in campaign)))
    paired = [h for h in campaign if h['confidence'] in ('high', 'medium') and
              h['observation'] != 'unknown' and h['high_m'] and h['contact_m']]
    metrics = []
    for name, cohort in [('all_paired', paired), ('new_tracts_1957', [r for r in paired if r['partition'] == 'test'])]:
        for endpoint in ('reported', 'ore_symbol'):
            for feature in ('high_m', 'contact_m'):
                metrics.append(dict(cohort=name, **replay(cohort, endpoint, feature)))
                print(metrics[-1])
    save('applications', apps)
    save('holes', holes)
    save('sheets', sheets)
    save('features', paired, ['hole_id', 'high_m', 'contact_m'])
    save('labels', paired, ['hole_id', 'tract', 'partition', 'observation', 'ore_symbol'])
    save('benchmark', metrics)
    figure(counts)


if __name__ == '__main__':
    main()
