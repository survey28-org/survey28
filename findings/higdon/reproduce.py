"""Higdon, Missouri. Recompute distances from manual readings of USGS docket 1371.

No download required. Each observation below is a transcription, not a computed
rank or distance. To remeasure, extract the two PDF attachments identified in
finding.md. Use the entire sheet including margins, origin top left, y down.

Member 15 p141 (Annex I): ID, tract, and mineralization entry. 'reported'
includes traces; 'blank' means no reported mineralization, not a zero assay.
Member 15 p151 (map 341A-1000): collar centres in PDF points, our reading
confidence, and the printed company symbol. High = distinct, medium = crowded
but separable, low = only one visible point for two labels. Row order follows
Annex I, not proximity. 'lost' is never coded as a negative.

Member 12 pp45,48: upright, clockwise rotation, width 1330 px. Trace the wavy
contact, including question marks, not structure contours. Member 15 p156:
width 1000 px, north up. Trace line marked with solid teeth, not reserve
shading, magnetic contours or section lines. Parts in order: western branch,
closed loop, southwestern arm of main arch, remainder of arch. Do not bridge
gaps. All transcriptions and drawings are approximate; no field coordinates.
"""
import csv
from pathlib import Path
from statistics import median

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent

# ID, tract, horizontal and vertical page readings, confidence, ledger, symbol.
OBSERVATIONS = """
WW-1 M-204 1546 1043 high blank BL
UM-1 M-224 678 682 medium lost AB
BY-2 M-192 741 746 high reported PT
WRG-1 M-199 1450 820 high blank BL
UM-2 M-224 683 679 medium blank BL
BY-3 M-192 747 716 high reported GT
WRG-2 M-199 1502 646 medium lost AB
FS-5 M-276 1242 752 high blank BL
WRG-3 M-199 1490 637 medium reported ORE
BY-4 M-192 746 700 high reported GT
FS-8 M-276 1233 778 high blank BL
WW-2 M-205 1664 1113 medium reported ORE
WW-3 M-203 1543 1365 high blank BL
FS-9 M-276 907 637 high blank BL
FS-10 M-276 1366 682 high blank BL
FS-11 M-276 856 710 high reported PT
FS-12 M-276 1084 674 high reported PT
SF-2 M-214 1659 795 medium reported GT
FS-13 M-276 1139 561 high blank BL
WW-4 M-203 1624 1309 high reported GT
SF-3 M-214 1630 794 medium reported ORE
WW-5 M-205 1671.5 997.5 medium reported PT
FS-14 M-276 1105 643 high reported GT
FS-15 M-276 1344.5 624.5 medium reported GT
SF-1 M-214 1593 646 high reported IND
SF-4 M-214 1658 695 high lost AB
SF-5 M-214 1573 682 high reported IND
PH-1 M-339 1648 900 medium reported ORE
WA-1 M-342 578 484 high reported PT
WA-2 M-342 617 532 high reported PT
FS-16 M-276 1113 615 high reported PT
FS-17 M-338 1306 526 high reported PT
FS-18 M-276 1106 627 high reported GT
SF-6 M-214 1613 731 high lost AB
WA-3 M-342 573 428 high reported BL
FS-20 M-276 1223 631 high reported IND
WW-7 M-205 1642 1212 high blank BL
PH-2 M-339 1662 900 medium reported IND
WW-6 M-205 1640 995 medium reported GT
WW-8 M-205 1655 994 medium reported PT
FS-19 M-338 1323 568 high reported GT
SF-8 M-214 1616 799 medium reported IND
FS-21 M-338 1419 611 high reported IND
SF-7 M-214 1567 695 high reported ORE
FS-22 M-276 1280 631 high reported IND
FS-24 M-276 1251 629 low lost AB
PH-4 M-339 1803 700 low lost AB
PH-5 M-339 1820 903 high blank BL
WW-9 M-204 1642 1109 medium reported GT
WRG-4 M-199 1504 610 high reported ORE
SF-9 M-214 1635 715 high reported ORE
SF-10 M-214 1694 804 medium reported PT
PH-3 M-339 1689 900 medium reported PT
FS-25 M-276 1251 629 low reported PT
FS-23 M-338 1330 586 high reported GT
PH-7 M-339 1803 700 low reported ORE
PH-6 M-339 1670 946 high reported GT
FS-26 M-276 1338 603.5 medium reported ORE
FS-27 M-338 1431 602 high reported ORE
DES-1 M-365 1518 586 high reported PT
SF-11 M-214 1591 753 high reported PT
"""

EARLY = [
    (45, "30 393;68 401;102 414;149 422;185 426;220 449;267 488;320 524;361 545;397 570;415 595;421 631;420 650;399 710"),
    (45, "584 711;610 694;646 672;669 652;684 621;698 591;719 574;741 573;764 591;787 601;845 602;873 592;922 576;951 574;969 593;987 636;1002 707"),
    (48, "31 219;66 217;105 194;145 157;165 124;177 77;199 23"),
    (48, "224 272;231 236;254 196;298 158;334 114;361 85;409 52;450 21"),
    (48, "762 23;773 83;783 152;785 209;774 237;745 265;715 287;701 310;702 370;700 420;693 437;658 456;622 476;594 481;583 489;579 505;585 517;607 519;655 511;676 512;720 520;734 531;737 548;739 580;749 594;771 594;804 587"),
]
LATE = [
    (156, "125 214;139 204;149 198;163 198;178 206;194 218;203 230;211 247;215 265;215 294;218 302;230 301;248 293;258 289;280 279;290 278;301 283;308 290;303 301;294 310;286 323;286 345;288 360;286 381;276 405"),
    (156, "355 274;361 268;383 262;394 263;403 267;406 273;402 278;389 287;379 294;372 297;367 296;359 290;355 282;355 274"),
    (156, "300 445;316 422;339 406;354 393;369 373;384 348;387 333;391 324;401 318;424 312;439 312;460 316;464 315;465 312;459 297;446 275;439 266;439 256;448 247"),
    (156, "448 247;471 248;493 253;512 259;531 271;552 286;568 309;578 324;588 356;592 377;592 394;590 425;579 457;563 481;567 508;572 530;566 547;569 557;583 568"),
]


def affine(pixels, ticks):
    design = np.column_stack((pixels, np.ones(len(pixels))))
    return np.linalg.lstsq(design, ticks, rcond=None)[0]


def transforms():
    # Same company foot grid on all four sheets. Use a common arbitrary zero
    # at the central p151 control. One tick unit here = 1,000 ft = 304.8 m.
    # pp45,48: map frame NW, NE, SW, SE. p151: five labelled intersections.
    matrices = {
        45: affine([(29,26.5),(1302,24.5),(30,715),(1299,712.5)],
                   [(-11,8),(11,8),(-11,-4),(11,-4)]),
        48: affine([(31.5,21),(1304,25),(31.5,707),(1299,712)],
                   [(-7,-3),(15,-3),(-7,-15),(15,-15)]),
        151: affine([(397,271),(1116,636),(1830,277),(1116,1356),(1830,1358)],
                    [(-10,5),(0,0),(10,5),(0,-10),(10,-10)]),
    }
    # p156: tick readings at 3000 px wide. The north and south margins
    # constrain the horizontal axis; west and east constrain the vertical.
    east = affine([(369,139),(769,139),(1172,140),(1572,140),(1975,140),
                   (2380,140),(2780,140),(755,1998),(1156,1998),(1562,1998),
                   (1966,1998),(2370,1998),(2768,1998)],
                  [-10,-5,0,5,10,15,20,-5,0,5,10,15,20])
    north = affine([(120,384),(120,783),(120,1185),(120,1589),
                    (2885,398),(2885,800),(2885,1202),(2885,1602)],
                   [5,0,-5,-10,5,0,-5,-10])
    matrices[156] = np.diag([3,3,1]) @ np.column_stack((east, north))
    return {p: a * 304.8 for p, a in matrices.items()}


def paths(source, matrices):
    return [np.array([[*map(float, pair.split()), 1] for pair in text.split(';')])
            @ matrices[page] for page, text in source]


def distances(points, lines):
    # Shortest distance to a finite segment, including either endpoint.
    best = np.full(len(points), np.inf)
    for line in lines:
        for a, b in zip(line, line[1:]):
            v = b - a
            delta = points - a
            t = np.clip(delta @ v / (v @ v), 0, 1)
            best = np.minimum(best, np.linalg.norm(delta - t[:, None] * v, axis=1))
    return best


def contrast(d, label, include, groups=None):
    pos = np.flatnonzero(include & label)
    neg = np.flatnonzero(include & ~label)
    delta = d[pos, None] - d[neg]
    if groups is not None:
        delta = delta[groups[pos, None] == groups[neg]]
    return ((delta < 0).sum() + 0.5 * (delta == 0).sum()) / delta.size, delta.size


def ordered(d, include):
    idx = np.flatnonzero(include)
    result = idx[np.argsort(d[idx])]
    # Ranks use unrounded distances. Do not arbitrarily resolve a budget tie.
    assert d[result[9]] < d[result[10]]
    return result


def report(name, d, label, included, sensitivity, groups):
    print(name, 'positives', label[included].sum(), 'random top 10 expectation',
          f'{10 * label[included].mean():.2f}')
    for vintage, values in zip(('early', 'late'), d):
        auc, n = contrast(values, label, included)
        within, pairs = contrast(values, label, included, groups)
        omitted = [contrast(values, label, included & (groups != g))[0]
                   for g in set(groups[included])]
        top = ordered(values, included)[:10]
        print(f'  {vintage}: {label[top].sum()}/10, AUC {auc:.4f} ({n} pairs), '
              f'within tract {within:.4f} ({pairs}), omit one tract '
              f'{min(omitted):.4f} to {max(omitted):.4f}, '
              f'median distances yes/no {median(values[included & label]):.0f}/'
              f'{median(values[included & ~label]):.0f} m')
    for key, (a, b, subset) in sensitivity.items():
        print(f'  {key}: {contrast(a,label,subset)[0]:.4f} / {contrast(b,label,subset)[0]:.4f}')


def draw(order, reported, ore, ids):
    paper, ink, muted, rule = '#fbfaf7', '#232321', '#605d59', '#cdc8bf'
    oxide, blue = '#a6381d', '#245d88'
    im = Image.new('RGB', (1620,1080), paper)
    pen = ImageDraw.Draw(im)

    def text(x, y, string, size, color=ink, anchor='lt'):
        pen.text((x,y), string, font=ImageFont.load_default(size=size), fill=color, anchor=anchor)

    def mark(x, y, kind, r):
        if kind == 'ore':
            pen.rectangle((x-r,y-r,x+r,y+r), fill=blue)
        else:
            pen.ellipse((x-r,y-r,x+r,y+r), outline=muted if kind=='blank' else oxide,
                        fill=paper if kind=='blank' else oxide, width=3)

    text(68,55,'HIGDON, MISSOURI    /    53 DRILL HOLES',25,oxide)
    text(1552,55,'SURVEY 28',25,oxide,'rt')
    text(64,119,'Which holes were closest to the mapped line?',58)
    text(68,207,'Same drill holes, ranked twice. Each row shows the nearest ten, closest first.',33,muted)
    for x,kind,desc in [(84,'ore','Historical ore'),(433,'reported','Other mineralization'),(939,'blank','Blank')]:
        mark(x,302,kind,13)
        text(x+31,288,desc,29)
    for j, (title, ranking) in enumerate(zip(('1952-53    /    Before the campaign', '1958    /    After drilling'), order)):
        y = 373+j*256
        pen.line((68,y,1552,y),fill=rule,width=2)
        text(68,y+33,title,35)
        lead = ranking[:10]
        text(1550,y+35,f'{reported[lead].sum()} of 10 mineralized, {ore[lead].sum()} classed as ore',29,muted,'rt')
        pen.rectangle((68,y+98,1552,y+208),fill='#f1eee7')
        for col,i in enumerate(lead):
            x = 143+col*148
            mark(x,y+131,'ore' if ore[i] else 'reported' if reported[i] else 'blank',17)
            text(x,y+163,ids[i],23,ink,'mt')
    pen.line((68,885,1552,885),fill=rule,width=2)
    text(68,923,'At random, ten of these holes would average '
         f'{10*reported[order[0]].mean():.1f} mineralized and {10*ore[order[0]].mean():.1f} classed as ore.',31)
    text(68,1004,'Source: USGS Data Series 1004, docket 1371. The later map already shows drilling results.',24,muted)
    im.save(ROOT/'figure.webp',lossless=True,method=6)


def main():
    entries = [row.split() for row in OBSERVATIONS.strip().splitlines()]
    ids, groups, x, y, quality, entry, symbol = map(np.array, zip(*entries))
    assert len(set(ids)) == len(ids)
    completed = entry != 'lost'
    assert np.array_equal(~completed, symbol == 'AB')
    included = completed & (quality != 'low')
    reported = entry == 'reported'
    ore = symbol == 'ORE'
    assert np.all(reported[ore])
    matrices = transforms()
    xy = np.column_stack((x.astype(float),y.astype(float),np.ones(len(ids)))) @ matrices[151]
    early, late = paths(EARLY,matrices), paths(LATE,matrices)
    a, b = distances(xy,early), distances(xy,late)
    sensitivity = {
        'distinct markers only (high confidence)': (a,b,included & (quality == 'high')),
        'include overprinted pairs, completed holes only': (a,b,completed),
        'omit PH-5 for comparison with regional footprint': (a,b,included & (ids != 'PH-5')),
        'omit western late branch': (a,distances(xy,late[1:]),included),
    }
    for offset in [(150,0),(-150,0),(0,150),(0,-150)]:
        shifted = xy + offset
        sensitivity[f'shift collars {offset} m'] = (distances(shifted,early),distances(shifted,late),included)
    print(f'{included.sum()} included in {len(set(groups[included]))} tracts; '
          f'{(~completed).sum()} lost; {(completed & ~included).sum()} completed with shared markers')
    for name, label in [('Annex I mineralization',reported), ('Company ore',ore),
                        ('Company nonblank',symbol != 'BL')]:
        report(name,(a,b),label,included,sensitivity,groups)
    ranks = [ordered(d,included) for d in (a,b)]
    with (ROOT/'measurements.csv').open('w',encoding='utf-8',newline='') as file:
        writer = csv.writer(file,lineterminator='\n')
        writer.writerow(['id','tract','ledger','company_symbol','confidence','selection',
                         'early_m','late_m','early_rank','late_rank'])
        places = [{i:j for j,i in enumerate(rank,1)} for rank in ranks]
        for i, name in enumerate(ids):
            status = 'included' if included[i] else 'lost' if not completed[i] else 'shared marker'
            fields = [f'{a[i]:.1f}',f'{b[i]:.1f}',places[0][i],places[1][i]] if included[i] else ['']*4
            writer.writerow([name,groups[i],entry[i],symbol[i],quality[i],status,*fields])
    draw(ranks,reported,ore,ids)


if __name__ == '__main__':
    main()
