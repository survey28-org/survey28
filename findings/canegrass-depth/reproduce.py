"""Compare fixed laboratory labels with windows on the magnetic, scan and X-MET logs."""

import csv
import hashlib
import io
from collections import defaultdict
from itertools import groupby
from statistics import correlation, fmean, median
from urllib.request import Request, urlopen
from zipfile import ZipFile

GEODOCS = 'https://geodocsget.dmirs.wa.gov.au/api/GeoDocsGet?filekey='
DRILL = GEODOCS + '66e484d3-e552-4123-a7e5-6d03d9c7e013-jn8de1uh2zp7nt1e075ts1baykyxt4pizk5g7j9y'
XMET = GEODOCS + 'f3feaf6b-e22a-40d0-acbc-3c90b9249ed6-kjk1l9n6hh09vlousxt418h3fsrw8il8lpa6bmql'
SCAN = ('https://geossdi.dmp.wa.gov.au/NVCLDataServices/downloadscalars.html?'
        'logid=17060c3a-1c04-4497-93f0-d46de630f2f&startdepth=0&enddepth=603&outputformat=csv')
HOLE = 'MNDD0003'
PREFIX = '2009_DD_Data_Files/C29-2003_WASL3_'


def fetch(url, digest):
    request = Request(url, headers={'User-Agent': 'Survey28-reproduction/1.0'})
    with urlopen(request, timeout=45) as response:
        data = response.read()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'Source has changed: {url}')
    return io.BytesIO(data)


def rows(archive, member):
    with archive.open(member) as source:
        lines = csv.reader(io.TextIOWrapper(source, encoding='cp1252'), delimiter='\t')
        names = next(row for row in lines if row and row[0] == 'H1000')
        fields = [name.lower() for name in names]
        for row in lines:
            if row and row[0] == 'D':
                yield dict(zip(fields, row))


def key(row):
    return row['hole_id'], row['sample_id'], int(row['from']), int(row['to'])


def ranks(x, y):
    return correlation(x, y, method='ranked')


# Integer decimetres prevent boundary rounding. Do not fill absent positions.
def window(log, start, offset):
    left = 10 * start + offset
    try:
        return fmean(log[i] for i in range(left, left + 20))
    except KeyError:
        return None


def profile(cuts, log, offsets, common=False):
    by_cut = []
    for start, fe in cuts.items():
        means = [window(log, start, d) for d in offsets]
        if not common or None not in means:
            by_cut.append((fe, means))
    result = {}
    for i, d in enumerate(offsets):
        x, y = zip(*((fe, m[i]) for fe, m in by_cut if m[i] is not None))
        result[d] = len(x), ranks(x, y)
    return result


def report(label, series, alternative=-30):
    best = max(series, key=lambda d: series[d][1])
    print(label, ' | '.join(f'{d/10:g} m: n={series[d][0]}, rho={series[d][1]:.6f}'
                          for d in dict.fromkeys([0, alternative, best])),
          f'| best {best/10:g} m')


def magnetic():
    assays = defaultdict(dict)
    logs = defaultdict(dict)
    with ZipFile(fetch(DRILL, 'f2329f76c759a6e74d4bc536325f276758c3bd3acbf1378860d357bde07adcc6')) as z:
        samples = [key(r) for r in rows(z, PREFIX + 'SAMPLES.TXT')]
        lab = list(rows(z, PREFIX + 'ASSAYS.TXT'))
        if len(set(samples)) != len(samples) or sorted(samples) != sorted(map(key, lab)):
            raise ValueError('Sample and assay keys do not match one to one')
        print('Matched sample keys:', len(samples))
        for r in lab:
            hole, sample, a, b = key(r)
            if b - a != 2 or a in assays[hole]:
                raise ValueError(f'Expected unique two-metre intervals: {sample}')
            assays[hole][a] = float(r['fe'])
        for r in rows(z, PREFIX + 'MAGSUS.TXT'):
            if r['unitcode'] == '10-3 SI' and r['ave_reading']:
                logs[r['hole_id']][round(10 * float(r['from']))] = float(r['ave_reading'])
        beds = [(float(r['from']), float(r['to'])) for r in rows(z, PREFIX + 'GEOLOGY.TXT')
                if r['hole_id'] == HOLE and r['lith1_code'] == 'Mmt']

    fine = range(-50, 21)
    for hole in sorted(assays):
        series = profile(assays[hole], logs[hole], fine, common=True)
        report(hole + ' fine search', series)
    cuts, log = assays[HOLE], logs[HOLE]
    wide = profile(cuts, log, range(-200, 201, 10))
    report(HOLE + ' whole metres (per-offset coverage)', wide)
    print('Whole-metre sample counts:', sorted({n for n, rho in wide.values()}))
    labels = {a: sample for h, sample, a, b in samples if h == HOLE}
    runs = []
    for a in sorted(cuts):
        if runs and runs[-1][1] == a:
            runs[-1][1] = a + 2
        else:
            runs.append([a, a + 2])
    print('Runs (m):', runs)
    for a, b in sorted(runs, key=lambda pair: pair[1] - pair[0], reverse=True)[:2]:
        part = {t: fe for t, fe in cuts.items() if a <= t < b}
        report(f'{a}-{b} m', profile(part, log, fine, common=True))
    for a, sample in labels.items():
        if sample in {'MXR011289', 'MXR011306'}:
            print(sample, a, 'm, Fe %', cuts[a], 'means (0, -3):', window(log, a, 0), window(log, a, -30))
    print('460-476 m V2O5 %:', fmean(float(r['v2o5']) for r in lab
                                      if r['hole_id'] == HOLE and 460 <= int(r['from']) < 476))
    print('Total Mmt metres:', round(sum(t - s for s, t in beds), 2))
    for d in (0, -3):
        overlap = sum(max(0, min(t, b+d) - max(s, a+d)) for s, t in beds for a, b in runs)
        print(d, 'm: Mmt overlap (m)', round(overlap, 2))
    return cuts, labels, log, runs


def height(runs):
    data = fetch(SCAN, 'c992fadfb80ea6755047d23620292c8558e3df3352064ca6eb8e5cc4628bce05')
    bins = defaultdict(list)
    # The CSV is sorted by StartDepth. Exclude every member of a repeated position.
    for depth, group in groupby(csv.DictReader(io.TextIOWrapper(data)), lambda r: float(r['StartDepth'])):
        value = float(next(group)['prof_min'])
        if depth >= 100 and value > 0 and next(group, None) is None:
            bins[int(depth * 10)].append(value)
    level = {}
    for t, values in bins.items():
        if len(values) >= 5:
            v = median(values)
            level[t] = 'L' if 15 <= v <= 33 else 'H' if 40 <= v <= 56 else '.'
    for d in (0, -3):
        inside = [v for t, v in level.items() if any(10*(a+d) <= t < 10*(b+d) for a, b in runs)]
        print(d, 'm: eligible, low, high bins:', len(inside), inside.count('L'), inside.count('H'))
    for a, b in runs:
        for edge, transition in ((a, 'HL'), (b, 'LH')):
            predicted = 10 * (edge - 3)
            steps = [t for t in range(predicted-10, predicted+11)
                     if level.get(t-1, '.') + level.get(t, '.') == transition]
            print(edge, 'm:', transition, 'steps, nearest first:',
                  [t / 10 for t in sorted(steps, key=lambda k: abs(k - predicted))])
    print('491-494 m, 0.1 m bins:', ''.join(level.get(t, '?') for t in range(4910, 4940)))


def handheld(cuts, labels, log):
    with ZipFile(fetch(XMET, 'ce65b74d27aab9f73a6bc2ed67aa93c7671ab3442764410d4f1c8f371205447d')) as z:
        calibration = {s.split('\t')[0] for s in z.read('Calibration Report CMP low.txt').decode('cp1252').splitlines()}
        points = [(float(r['depth from']), float(r['fe'])) for r in rows(z, 'XMET_WADG4_ASS2010O.txt')
                  if r['hole_id'] == HOLE and r['sample type'] == 'mining_fp' and float(r['fe']) > 0]
    eligible = {a: fe for a, fe in cuts.items() if labels[a] not in calibration}
    windows = []
    for d in (0, -3):
        covered = {}
        for a in eligible:
            values = [fe for z, fe in points if a+d <= z < a+d+2]
            if values:
                covered[a] = median(values)
        windows.append(covered)
    common = sorted(windows[0].keys() & windows[1].keys())
    for d, covered in zip((0, -3), windows):
        rho = ranks([cuts[a] for a in common], [covered[a] for a in common])
        print(d, 'm: handheld coverage', len(covered), 'paired', len(common), f'rho={rho:.6f}')
    for present in (True, False):
        subset = {a: fe for a, fe in eligible.items() if (a in windows[0]) == present}
        coarse = profile(subset, log, range(-200, 201, 20), common=True)
        report('Initial grid, nominal spot: ' + str(present), coarse, alternative=-40)


if __name__ == '__main__':
    cuts, labels, log, runs = magnetic()
    height(runs)
    handheld(cuts, labels, log)
