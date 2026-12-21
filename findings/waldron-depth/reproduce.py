"""Compare consecutive gold assays in the EL23883 portion of CR2008-0620."""

from collections import defaultdict
from decimal import Decimal
from hashlib import sha256
from io import BytesIO, TextIOWrapper
from urllib.request import urlopen
from zipfile import ZipFile

URL = 'https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/5078097f-e753-4cca-ba47-6f7eaad3fc24/content'
SHA256 = 'be65cf5c186e9a7d4fe65f6b8660edc6394e54979385c96412079e88706bb0c7'
TARGET = 'NEWT16RB0055'


def rows(archive, table):
    name = f'Data/EL23883_A_{table}2008A.txt'
    with TextIOWrapper(archive.open(name), encoding='cp1252') as stream:
        for line in stream:
            if line.startswith('D\t'):
                yield line.rstrip('\r\n').split('\t')


def load(archive):
    depths = {r[2]: int(r[13]) for r in rows(archive, '01_DrillCollars')}
    assays = {(r[3], r[4], r[5], r[6]): r[10] for r in rows(archive, '03_DownholeGeochem')}
    holes = defaultdict(list)
    for r in rows(archive, '05_DownholeSample'):
        if r[7] != 'Y':
            continue
        sample, hole, start, end = r[2:6]
        ppb = Decimal(r[10]) * 1000
        raw = assays[sample, hole, start, end]
        if not ((ppb == -1 and raw == '<1') or (ppb >= 0 and ppb == Decimal(raw))):
            raise ValueError(f'Inconsistent Au for {sample}')
        # Retain -1 solely as a sort key below every detection, never as a grade.
        holes[hole].append((int(start), int(end), ppb, sample))
    if holes.keys() != depths.keys():
        raise ValueError('Unmatched holes')
    for hole, samples in holes.items():
        samples.sort()
        previous = 0
        for start, end, _, _ in samples:
            if not (previous == start < end <= depths[hole]):
                raise ValueError(f'Check intervals for {hole}')
            previous = end
    return depths, holes


def minimum(samples):
    return min(s[2] for s in samples)


def main():
    with urlopen(URL, timeout=30) as response:
        data = response.read()
    if sha256(data).hexdigest() != SHA256:
        raise ValueError('Source archive changed; inspect the new release before comparing')
    with ZipFile(BytesIO(data)) as archive:
        depths, holes = load(archive)

    print(len(holes), 'holes;', sum(map(len, holes.values())), 'samples')
    print('Target: sample, from (m), to (m), gold (ppb)')
    for start, end, gold, sample in holes[TARGET]:
        print(sample, start, end, f'{gold:g}' if gold >= 0 else '<1')

    endings, final_ten, spans, runs = [], [], [], []
    for hole, samples in holes.items():
        if hole != TARGET:
            for i in range(len(samples) - 2):
                triple = samples[i:i + 3]
                runs.append((minimum(triple), hole, triple))
        depth = depths[hole]
        if samples[-1][1] != depth:
            print(hole, 'missing final metres:', depth - samples[-1][1])
            continue
        endings.append((minimum(samples[-3:]), hole))
        spans.append(depth - samples[-3][0])
        final_ten.append((minimum(s for s in samples if s[1] > depth - 10), hole))

    print(len(endings), 'complete endings; span (m):', min(spans), 'to', max(spans))
    for label, scores in [('Last three', endings), ('Last 10 m', final_ten)]:
        print(label, 'highest minima (ppb):')
        for gold, hole in sorted(scores, reverse=True)[:3]:
            print(hole, f'{gold:g}')
    score, hole, triple = max(runs)
    print(len(runs), 'runs outside target; highest minimum (ppb):', f'{score:g}', hole)
    for start, end, gold, sample in triple:
        print(sample, start, end, f'{gold:g}')


if __name__ == '__main__':
    main()
