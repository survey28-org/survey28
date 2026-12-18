"""Reproduce the GeoFile 2005-22 April 2022 row-order comparison.

Python 3.12, in the folder containing this script and requirements.txt:
uv run --no-project --isolated --python 3.12 --with-requirements requirements.txt python reproduce.py

Two public ZIPs are downloaded in memory. To run offline, put the same ZIPs
under inputs/ using the filenames in SOURCES. No manual edits or random draws.
Expected: 1,812 of 1,997 IDs differ; no shared top-1% Cu positions. Rebuilds
measurements.csv and both illustrations. Does not output a corrected workbook.
"""
import csv
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle
import numpy as np
from PIL import Image
import xlrd

ROOT = Path(__file__).resolve().parent
SOURCES = {
    'BCGS_GF2005-22.zip': (
        'https://cmscontent.nrs.gov.bc.ca/geoscience/PublicationCatalogue/GeoFile/',
        'de2ce71911ace35eb0546565ef86735692542903d72a4d62649a6fcaca40d76a'),
    'GBC_REPORT_2011-02.zip': (
        'https://cdn.geosciencebc.com/project_data/GBC_Report2011-2/',
        'f1f59b2b48a2cb2b369a07cc069a23d19080bfedbdf33042f61cc254b52854c3'),
}


def archive(name):
    base, digest = SOURCES[name]
    cache = ROOT / 'inputs' / name
    if cache.is_file():
        data = cache.read_bytes()
    else:
        with urlopen(base + name, timeout=90) as response:
            data = response.read()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f'{name} has changed. Check the release before interpreting results.')
    return ZipFile(BytesIO(data))


def indexed(sheet, header, first=1, north=False):
    """Return unique IDs and their physical row indices, preserving source order."""
    col = sheet.row_values(0).index(header)
    rows = {}
    for i in range(first, sheet.nrows):
        key = sheet.cell_value(i, col)
        if north:
            if not key.startswith(('STRM094D96', 'STRM094E96')):
                continue
            key = key.removeprefix('STRM0')
        if not key or key in rows:
            raise ValueError(f'Blank or duplicate identifier in {sheet.name}, row {i+1}')
        rows[key] = i
    return rows


def values(sheet, rows, names):
    header = sheet.row_values(0)
    cols = [header.index(name) for name in names]
    return np.array([[sheet.cell_value(i, j) for j in cols] for i in rows], dtype=float)


def require(check, message):
    if not check:
        raise ValueError(message)


def audit():
    with archive('BCGS_GF2005-22.zip') as z:
        main = xlrd.open_workbook(file_contents=z.read('datafile_update_April 2022.xls')).sheet_by_name('2005-22 data')
        appendix = xlrd.open_workbook(file_contents=z.read('GF2005-22-Appendix_B.xls')).sheet_by_name('Sheet1')
    shown = indexed(main, 'MASTER_ID')
    original = indexed(appendix, 'MASTER_ID', first=2)  # second row contains units
    require(shown.keys() == original.keys(), 'Workbook and Appendix B have different sample sets')
    keys = list(shown)
    original_ids = list(original)
    # No chemistry is used to pair samples. The archived IDs determine the permutation.
    archive_index = {key: i for i, key in enumerate(original_ids)}
    order = np.array([archive_index[key] for key in keys])
    moved = order != np.arange(len(order))
    cross = sum(a[:3] != b[:3] for a, b in zip(keys, original_ids, strict=True))
    print(f'ID mismatch: {moved.sum():,}/{len(order):,} ({moved.mean():.1%}); cross-sheet: {cross}')
    print('First differing Excel row:', int(np.flatnonzero(moved)[0]) + 2)

    # Appendix B lists units on its own row. Compare the recorded acetate
    # values, including reporting codes, without conversion.
    metals = 'Mo Cu Pb Zn Ag Ni Co Mn Fe As U Au Th Sr Cd Sb Bi V Ca P La Cr Mg Ba Ti B Al K'.split()
    ac = [m + (' pct AC' if m in ('Fe','Ca','P','Mg','Ti','Al','K') else ' ppm AC') for m in metals]
    assay = values(main, shown.values(), ac)
    reference = values(appendix, original.values(), [m + '_AC' for m in metals])
    require(np.allclose(assay, reference, rtol=0, atol=1e-4), 'Appendix B acetate values differ by position')
    print(f'Acetate: {assay.size:,} cells agree in physical row order')

    with archive('GBC_REPORT_2011-02.zip') as z:
        book = xlrd.open_workbook(file_contents=z.read('GBC_Report_2011-02-NBC_STRM_Compilation.xls'), on_demand=True)
    field = book.sheet_by_name('FIELD DATA')
    field_rows = indexed(field, 'MASTERID', north=True)
    require(list(field_rows) == original_ids, 'Field sheet does not corroborate Appendix B order')
    location = values(main, shown.values(), ['UTMZ', 'UTME_83', 'UTMN_83'])
    old = values(field, field_rows.values(), ['UTMZ', 'UTME83', 'UTMN83', 'DRAN'])
    require(np.all(location[:, 0] == 9) and np.array_equal(location, old[order, :3]), 'Location mismatch by ID')
    # Stable grouping: sort only by historical drainage code, preserving ties.
    # This explains the permutation but cannot establish what an editor did.
    grouping = np.argsort(old[:, 3], kind='stable')
    names = {1: 'Dendritic', 2: 'Herringbone'}
    require([names[v] for v in old[order, 3]] == main.col_values(main.row_values(0).index('DRN'), 1),
            'Drainage names differ from the historical codes')
    require(np.array_equal(grouping, order), 'Drainage grouping does not reproduce displayed IDs')
    late = old[:, 3] == 2
    print(f'Drainage order: {len(order):,} IDs reproduced; {late.sum()} Herringbone records grouped last')
    book.unload_sheet('FIELD DATA')

    aas = 'Zn Cu Pb Ni Co Ag Mn Fe Mo Hg As Sb Cd V'.split()
    inaa = 'Au Au2 Sb As Ba Br Ce Cs Cr Co Hf Fe La Lu Mo Ni Rb Sm Sc Na Ta Tb Th W U Yb'.split()
    aas_names = [m + {'Fe':' pct AAS', 'Hg':' ppb AAS-F'}.get(m,' ppm AAS') for m in aas]
    ina_names = [('BA' if m == 'Ba' else m) + (' ppb' if m.startswith('Au') else ' pct' if m in ('Na','Fe') else ' ppm') + ' INAA' for m in inaa]
    # Archived sentinel values are compared as recorded, not treated as concentrations.
    for tab, current, historic in [
        ('AAS', aas_names, [m.upper() + '_AAS_' + {'Fe':'PCT','Hg':'PPB'}.get(m,'PPM') for m in aas]),
        ('INAA', ina_names + ['WT gr INAA'],
         [('AU1' if m == 'Au' else m.upper()) + '_INA_' + ('PPB' if m.startswith('Au') else 'PCT' if m in ('Na','Fe') else 'PPM') for m in inaa] + ['WT_INA_GRV'])
    ]:
        sheet = book.sheet_by_name(tab)
        rows = indexed(sheet, 'MASTERID', north=True)
        require(list(rows) == original_ids, f'{tab} ID order differs from Appendix B')
        actual = values(main, shown.values(), current)
        historical = values(sheet, rows.values(), historic)
        require(np.allclose(actual, historical, atol=1e-6, rtol=0), f'{tab} positional comparison failed')
        same = np.isclose(actual, historical[order], atol=1e-6, rtol=0).all(axis=1)
        print(f'{tab}: {actual.size:,} cells match by row; {same.sum():,}/{len(order):,} complete rows match displayed ID')
        if tab == 'AAS':
            distributed = actual[:, current.index('Cu ppm AAS')]
            matched = historical[order, historic.index('CU_AAS_PPM')]
        book.unload_sheet(tab)
    book.release_resources()
    require(np.all(distributed > 0) and np.array_equal(np.sort(distributed), np.sort(matched)),
            'Expected positive copper assays with the same distribution')
    return location[:, 1:], distributed, matched, keys, original_ids, late


def compare(xy, shown, matched):
    # Selection is by assay record (linear quantile, all ties included). Count
    # unique NAD83 UTM positions only AFTER selecting, so repeats count once.
    grid = (xy // 10_000).astype(int)
    results = []
    for q in (0.95, 0.99):
        cut = np.quantile(shown, q, method='linear')
        for label, coords in [('recorded position', xy), ('10 km cell', grid)]:
            a, b = [set(map(tuple, coords[v >= cut])) for v in (shown, matched)]
            row = dict(percentile=int(100*q), cu_cutoff_ppm=round(float(cut), 4),
                       total_records=len(shown), selected_records=int(sum(shown >= cut)),
                       spatial_unit=label, distributed=len(a), by_id=len(b), shared=len(a & b))
            print(*row.values())
            results.append(row)
    with (ROOT / 'measurements.csv').open('w', newline='', encoding='utf8') as f:
        writer = csv.DictWriter(f, fieldnames=results[0])
        writer.writeheader()
        writer.writerows(results)
    return grid, results


INK, DIM, RULE, PAPER = '#22201e', '#585651', '#d2cec5', '#fcfbf8'
RED, BLUE, MONO, SERIF = '#a2381c', '#245875', 'DejaVu Sans Mono', 'DejaVu Serif'


class Plate:
    """1200 × 800 logical units, saved at twice that resolution with no metadata."""
    def __init__(self, title, subtitle):
        self.fig = Figure(figsize=(12, 8), dpi=200, facecolor=PAPER)
        FigureCanvasAgg(self.fig)
        self.ax = self.fig.add_axes([0, 0, 1, 1], xlim=(0,1200), ylim=(800,0))
        self.ax.set_axis_off()
        self.text(48, 54, title, 40, font=SERIF)
        self.text(50, 104, subtitle, 20, DIM)
        self.line(50, 134, 1150, 134)
        self.line(50, 735, 1150, 735)
        self.text(50, 765, 'BC Geological Survey  ·  GeoFile 2005-22, April 2022 update     /     Geoscience BC  ·  Report 2011-02', 16, DIM)

    def text(self, x, y, value, size, color=INK, font='DejaVu Sans', align='left', bold=False):
        self.ax.text(x, y, value, fontsize=size*.72, color=color, family=font, ha=align,
                     va='center', weight='bold' if bold else 'normal', linespacing=1.4)

    def line(self, x, y, xx, yy, color=RULE, width=1):
        self.ax.plot([x,xx], [y,yy], color=color, linewidth=width*.72, solid_capstyle='butt', zorder=1)

    def box(self, x, y, w, h, color):
        self.ax.add_patch(Rectangle((x,y), w,h, facecolor=color, edgecolor='none'))

    def save(self, name):
        self.fig.canvas.draw()
        image = Image.fromarray(np.asarray(self.fig.canvas.buffer_rgba())).convert('RGB')
        image.save(ROOT / name, lossless=True, method=6)


def copper_map(grid, shown, matched, results):
    top, coarse = results[-2:]
    minimum = grid.min(axis=0)
    nx, ny = grid.max(axis=0) - minimum + 1
    side = min(310/nx, 468/ny)
    peak = int(np.min(shown[shown >= top['cu_cutoff_ppm']]))
    breaks = [25, 50, 100, 200, peak]
    colors = ['#e0e9ec','#9abacb','#497e9c','#f3c27f','#db773a','#912810']
    page = Plate('The same copper assays, two different maps',
                 'Stream sediment in Toodoggone River and McConnell Creek, northern British Columbia')
    for left, vals, heading in [(50, shown, 'As distributed'), (406, matched, 'Matched by sample ID')]:
        page.text(left, 174, heading, 25, font=SERIF)
        maxima = np.zeros((nx,ny))
        np.maximum.at(maxima, tuple((grid - minimum).T), vals)
        for i, j in np.argwhere(maxima > 0):
            shade = colors[np.searchsorted(breaks, maxima[i,j], side='right')]
            page.box(left+i*side, 208+(ny-1-j)*side, side-.9, side-.9, shade)
        page.line(left, 700, left+5*side, 700, INK, 2)
        for off in (0,5):
            page.line(left+off*side, 694, left+off*side, 706, INK, 2)
        page.text(left+5*side+12, 700, '50 km', 16, DIM)
        page.text(left+nx*side, 700, 'N ↑', 18, INK, MONO, 'right')
    x = 768
    page.text(x, 174, 'Peak copper per 10 km cell', 23, font=SERIF)
    labels = ['Below 25 ppm', '25–49 ppm', '50–99 ppm', '100–199 ppm', f'200–{peak-1} ppm', f'{peak} ppm and above']
    for i in range(len(colors)):
        y = 224 + i*35
        page.box(x, y-12, 38, 24, colors[i])
        page.text(x+54, y, labels[i], 18, INK, MONO)
    page.text(x, 440, 'Blank cells have no samples.', 17, DIM)
    page.line(x, 468, 1150, 468)
    page.text(x, 509, 'Highest 1% of copper assays', 23, font=SERIF)
    page.text(x, 560, f"{top['shared']} of {top['distributed']} sites overlap", 26, RED, bold=True)
    page.text(x, 627, f"Only {coarse['shared']} cells are dark red on both\nmaps. Within those cells, different\nsites yielded the highest values.", 19, DIM)
    page.save('image.webp')


def alignment(keys, old, late):
    different = np.array(keys) != np.array(old)
    first = int(np.flatnonzero(different)[0])
    dendritic = int(len(old) - late.sum())
    require(first == int(np.flatnonzero(late)[0]) and different[first:].all(), 'Unexpected mismatch pattern')
    page = Plate('Where the sample IDs and assays diverge',
                 f'{different.sum():,} of {len(keys):,} rows disagree with the historical record. The first mismatch is Excel row {first+2}.')
    page.text(50, 173, 'Sample ID in the April 2022 workbook', 23, font=SERIF)
    cells = list(range(first-2,first+4))
    w = 164
    x0 = 152
    page.text(50, 218, 'ROW', 16, DIM, MONO)
    for j, i in enumerate(cells):
        cx = x0 + (j+.5)*w
        page.text(cx, 218, str(i+2), 17, RED if i==first else DIM, MONO, 'center')
        for y, key in [(266,keys[i]),(397,old[i])]:
            color = '#ebe9e3' if not different[i] else ('#f4e1d8' if y==266 else '#dce8ed')
            page.box(cx-w/2, y-26, w-3, 52, color)
            page.text(cx-1, y, key, 21, INK, MONO, 'center')
        if keys[i] in old[first-2:first+4]:
            pos = old.index(keys[i]) - first + 2
            page.line(cx, 292, x0+(pos+.5)*w, 371, BLUE if different[i] else '#888680', 2)
    page.text(50, 266, 'FIELD', 16, RED, MONO)
    page.text(50, 397, 'ASSAY', 16, BLUE, MONO)
    page.text(50, 459, 'Sample ID assigned to each assay by the 2011 archive', 23, font=SERIF)
    page.text(50, 508, f'The field record for {old[first]} appears at row {keys.index(old[first])+2:,}. Its assays remain at row {first+2}.', 20, DIM)
    page.line(50, 547, 1150, 547)
    page.text(50, 587, 'Two ways to order the same samples', 25, font=SERIF)
    for y, label, flags in [(633, '2011 archive', late), (672, '2022 field rows', np.sort(late))]:
        page.text(50, y, label, 17, INK, MONO)
        page.box(252, y-11, 898, 22, '#dedbd3')
        for i in np.flatnonzero(flags):
            page.box(252+i*898/len(flags), y-11, 898/len(flags)+.15, 22, RED)
    page.text(50, 710, f'{late.sum()} herringbone drainage records (red) follow all {dendritic:,} dendritic records (grey) in the 2022 field rows.', 17, DIM)
    page.save('figure.webp')


if __name__ == '__main__':
    xy, shown, matched, keys, original, late = audit()
    grid, results = compare(xy, shown, matched)
    copper_map(grid, shown, matched, results)
    alignment(keys, original, late)
