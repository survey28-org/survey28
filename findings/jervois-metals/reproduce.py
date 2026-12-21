"""Compare the 2014 filing, two DIP001 exports and the January 2015 assay view.

See finding.md for input names and Access export instructions. No network use.
"""
import csv
from collections import Counter, defaultdict
from math import isclose
from statistics import median


# Restricted to the three pairs checked against both collar tables.
RENAMED = {'KJC004': 'KJCD004', 'KJC032': 'KJCD032', 'KJC036': 'KJCD036'}


def key(hole, sample, start, end):
    return hole, sample, round(float(start) * 1000), round(float(end) * 1000)


def read_csv(name):
    with open(name, encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f)


def dip_rows(name, field):
    result = {}
    for row in read_csv(name):
        if field == 'Lab_Result':
            if row['Lab_Element'] != 'Mg':
                continue
            if float(row[field]) > 0 and row['Lab_Units'] != 'PPM':
                raise ValueError('Unexpected raw units')
        elif row['Report_No'] != 'CR2014-0015':
            continue
        k = key(row['HoleName'], row['SampleID'], row['Depth_From'], row['Depth_To'])
        if k in result:
            raise ValueError(f'Duplicate DIP001 key: {k}')
        result[k] = float(row[field])
    return result


def filed_rows():
    result = {}
    with open('filed.txt', encoding='cp1252', newline='') as f:
        for row in csv.reader(f, delimiter='\t'):
            if not row:
                continue
            if row[0] == 'H1000':
                col = row.index('Mg')
            elif row[0] == 'H1001' and row[col] != '%':
                raise ValueError('Unexpected filing units')
            elif row[0] == 'D':
                k = key(*row[1:5])
                if k in result:
                    raise ValueError(f'Duplicate filing key: {k}')
                result[k] = row[col]
    return result


def close(a, b):
    return isclose(a, b, rel_tol=1e-6, abs_tol=1e-7)


def main():
    filed = filed_rows()
    raw = dip_rows('raw.csv', 'Lab_Result')
    south = dip_rows('sth.csv', 'Mg_pct')
    if raw.keys() != south.keys() or not raw.keys() <= filed.keys():
        raise ValueError('Input releases or sample keys differ')
    active = defaultdict(list)
    for row in read_csv('operator.csv'):
        k = key(row['Hole_ID'], row['SampleID'], row['mFrom'], row['mTo'])
        active[k].append(row)

    counts = Counter()
    paired = []
    peaks = defaultdict(list)
    incomplete = set()
    for k, value in raw.items():
        hole, sample, start, end = k
        lookup = RENAMED.get(hole, hole), sample, start, end
        matches = active.get(lookup, [])
        if value <= 0:
            counts['nonpositive'] += 1
        elif not (close(float(filed[k]), value) and close(value / 10000, south[k])):
            raise ValueError(f'Unexpected scale change: {k}')
        elif len(matches) != 1:
            counts['no unique active row'] += 1
        elif not close(float(matches[0]['Mn_ppm'] or 0), value):
            counts['Mn disagreement'] += 1
        else:
            counts['literal' if k == lookup else 'renamed'] += 1
            mg = float(matches[0]['Mg_pct'] or 0)
            if mg > 0:
                paired.append((south[k], mg))
                peaks[hole].append((south[k], mg))
                continue
            counts['no positive operator Mg'] += 1
        incomplete.add(hole)

    print('Filed, compiled, positive:', len(filed), len(raw), len(raw) - counts['nonpositive'])
    print(dict(counts))
    print('Paired, unequal:', len(paired), sum(not close(a, b) for a, b in paired))
    print('Medians (%):', *(round(median(v), 3) for v in zip(*paired)))
    print('More than tenfold:', sum(max(a/b, b/a) > 10.00001 for a, b in paired))
    print('Change sides at 0.5%:', sum((a <= .5) != (b <= .5) for a, b in paired))
    complete = peaks.keys() - incomplete
    print('Complete holes:', len(complete))
    for i, source in enumerate(('DIP001', 'January 2015')):
        maxima = {h: max(v[i] for v in peaks[h]) for h in complete}
        cutoff = sorted(maxima.values(), reverse=True)[4]
        print(source, [(h, round(maxima[h], 4)) for h in sorted(complete, key=maxima.get, reverse=True)
                       if maxima[h] >= cutoff])


if __name__ == '__main__':
    main()
