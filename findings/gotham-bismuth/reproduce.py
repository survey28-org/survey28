"""Check the original Unca Creek filing against the August 2026 DIP001 raw export.

No packages or arguments. See finding.md for the optional southern CSV check.
"""
import csv
import hashlib
import io
import struct
import zlib
from collections import Counter, defaultdict
from itertools import groupby
from operator import itemgetter
from pathlib import Path
from statistics import mean
from urllib.request import Request, urlopen
from zipfile import ZipFile

API = 'https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/'
NRE = API + '90f956f8-0136-434e-9af1-ce6ef5fae2d5/content'
DIP = API + 'b7d91e78-71d8-440d-8c6e-54a66d85d4f2/content'
REPORT = 'CR2013-1225'
SOUTH = Path('NT_DrillholeSamples_Sth.csv')


def fetch(url, digest, start, end):
    headers = {} if start == 0 else {'Range': f'bytes={start}-{end}'}
    with urlopen(Request(url, headers=headers), timeout=60) as response:
        if start and response.status != 206:
            raise ValueError('The DIP001 server did not return a ZIP range')
        data = response.read(end-start+1)
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'Input differs from the recorded release: {url}')
    return data


def filed(archive, name):
    path = 'EL28082_Data/EL28082_NRE_2013_' + name + '.txt'
    for line in archive.read(path).decode('cp1252').splitlines():
        row = line.split('\t')
        if row[0] == 'H1000':
            fields = row
        elif row[0] in ('D', 'EOF', '') and len(row) >= 5:
            # The EOF marker occurs on a populated record, not at the end of the data.
            yield dict(zip(fields, row))


def support(row):
    return row['Hole_id'], int(row['Depth From']), int(row['Depth To'])


def originals():
    data = fetch(NRE, 'bf788bd38823296ea4cc6ff1a16303508f0def9f164e04b36f699eefc4cd1869',
                 0, 297796)
    with ZipFile(io.BytesIO(data)) as archive:
        chips = [r for r in filed(archive, 'DownholeGeoChem') if r.get('Sample Type') == 'Drill chip']
        scans = [r for r in filed(archive, 'pxrf') if r.get('Sample_Type') == 'Drill chip'
                 and r['Depth From'] and r['Depth To']]
        for r in filed(archive, 'Lithology'):
            if r['Hole_id'] == 'Gotham' and int(r['From_m']) <= 45 < int(r['To_m']):
                print('Log:', r['From_m'], r['To_m'], r['Lithology'])
    samples = {r['Sample ID']: r for r in chips}
    if len(samples) != len(chips):
        raise ValueError('Non-unique chip ID')
    print('Portable rows with depths:', len(scans), 'distinct intervals:', len(set(map(support, scans))))
    print('Highest portable Rb (ppm):', [(support(r), r['Rb']) for r in
                                         sorted(scans, key=lambda r: -float(r['Rb']))[:3]])
    return samples


def compare(samples):
    intervals = defaultdict(list)
    for r in samples.values():
        hole, a, b = support(r)
        if b-a != 1:
            raise ValueError(f'Unexpected length: {hole} {a}-{b}')
        intervals[hole, a, b].append(r)
    print('Chip IDs, intervals, holes:', len(samples), len(intervals), len({k[0] for k in intervals}))
    print('Rows per interval: frequencies', dict(sorted(Counter(map(len, intervals.values())).items())))
    print('Bi >= 500 ppm, before averaging: hole, from, to, ID, job, Bi, Cu (ppm)')
    high = [r for r in samples.values() if int(r['Bi']) >= 500]
    for r in sorted(high, key=lambda r: int(r['Cu'])):
        print(*support(r), r['Sample ID'], r['Assay Job Number'], r['Bi'], r['Cu'])
    print('High rows:', len(high))
    print('Two-row, distinct-job original/d pairs with both Bi >= 500:')
    count = 0
    for k, group in intervals.items():
        if len(group) != 2:
            continue
        x, y = sorted(group, key=lambda r: r['Sample ID'])
        if (x['Sample ID'].isdigit() and y['Sample ID'] == x['Sample ID'] + 'd'
                and x['Assay Job Number'] != y['Assay Job Number']):
            count += 1
            if min(int(x['Bi']), int(y['Bi'])) >= 500:
                print(*k, 'Cu:', x['Cu'], y['Cu'])
    print('Eligible pairs:', count)
    for fraction in (0, 1):
        # Signed values are censor codes. Bound each unknown by zero and the stated limit.
        def average(group, element):
            values = (int(r[element]) for r in group)
            return mean(v if v >= 0 else -fraction*v for v in values)
        grades = [(average(g, 'Bi'), average(g, 'Cu'), k) for k, g in intervals.items()]
        low = [v for v in grades if v[1] < 1000]
        print('Censored fraction:', fraction, 'intervals below 1,000 ppm Cu:', len(low))
        print('Mean Bi >= 500 (Bi, Cu, interval):', sorted((v for v in grades if v[0] >= 500), reverse=True))
        print('Highest Bi below Cu cutoff:', sorted(low, reverse=True)[:4])


def check_key(r, samples):
    s = samples[r['SampleID']]
    k = r['HoleName'], float(r['Depth_From']), float(r['Depth_To'])
    if r['SampleRef'] != r['SampleID'] or k != support(s):
        raise ValueError(f'Check sample and interval: {k}')
    return s


def raw_export(samples):
    # Local ZIP header plus the compressed CR2013-1225_DrillSampsRawGC.csv member.
    part = fetch(DIP, 'c531d085c629b8a8d2f6be211709cc22f13c28e7e79c0ef42f6cb0619d6607ca',
                 113077384, 114113311)
    name_len, extra_len = struct.unpack_from('<HH', part, 26)
    data = zlib.decompress(memoryview(part)[30+name_len+extra_len:], -15)
    with io.TextIOWrapper(io.BytesIO(data), encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f)
        fields = next(reader)
        key = itemgetter(fields.index('SampleRef'), fields.index('Lab_Element'))
        job = fields.index('Job_No')
        # Pairs are adjacent in this release. Guard against a second group for the same key.
        seen = defaultdict(set)
        for (sid, element), rows in groupby(reader, key):
            a, b = rows
            jobs = a[job], b[job]
            if element in seen[sid] or jobs[0] == jobs[1] or a[:job] != b[:job] or a[job+1:] != b[job+1:]:
                raise ValueError(f'Not an exact pair apart from Job_No: {sid} {element}')
            seen[sid].add(element)
            if element in ('Bi', 'Cu'):
                r = dict(zip(fields, a))
                s = check_key(r, samples)
                if r['Lab_Units'] != 'PPM' or float(r['Lab_Result']) != int(s[element]):
                    raise ValueError(f'Unexpected {element} result for {sid}')
                if sid in ('5080725', '5080725d'):
                    print(sid, element, 'jobs:', sorted(jobs))
    if seen.keys() != samples.keys() or any(len(v) != 35 or not {'Bi', 'Cu'} <= v for v in seen.values()):
        raise ValueError('Unexpected sample or element coverage')
    n = sum(map(len, seen.values()))
    print('Raw rows and paired sample-element keys:', 2*n, n)


def southern_export(samples):
    with SOUTH.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != '0ddd5e0281ecc3d2d65af0505f4fea82448287b1284d11eff6ec615c947d91ea':
            raise ValueError('Different southern CSV release')
    groups = defaultdict(list)
    with SOUTH.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f)
        fields = next(reader)
        report = fields.index('Report_No')
        for row in reader:
            if row[report] != REPORT:
                continue
            r = dict(zip(fields, row))
            s = check_key(r, samples)
            if any(float(r[e + '_ppm']) != int(s[e]) for e in ('Bi', 'Cu')):
                raise ValueError('Unexpected southern assay value')
            groups[r['SampleID']].append((r.pop('Job_No'), r))
    if groups.keys() != samples.keys():
        raise ValueError('Different southern sample list')
    for sid, pair in groups.items():
        if len(pair) != 2 or pair[0][0] == pair[1][0] or pair[0][1] != pair[1][1]:
            raise ValueError(f'Check southern rows for {sid}')
    print('Southern records and distinct IDs:', sum(map(len, groups.values())), len(groups))


if __name__ == '__main__':
    samples = originals()
    compare(samples)
    raw_export(samples)
    if SOUTH.exists():
        southern_export(samples)
    else:
        print('Optional southern CSV not supplied; standardized rows not checked.')
