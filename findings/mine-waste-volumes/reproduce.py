"""Rebuild the volume comparison and neighbouring-ground test for the USGS National Mine Waste Inventory v2.

Downloads the inventory (checksum pinned) and about 650 MB of USGS 3DEP elevation tiles, cached in ./dem.
Writes measurements.csv and prints every number used in finding.md.
"""
import csv, hashlib, io, math, time, urllib.parse, urllib.request, zipfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import rasterio
import shapefile
import shapely
from pyproj import CRS, Transformer
from rasterio.features import geometry_mask
from rasterio.transform import from_origin
from shapely import affinity
from shapely.geometry import shape
from shapely.ops import transform, unary_union
from shapely.strtree import STRtree

INVENTORY = ("https://www.sciencebase.gov/catalog/file/get/686317a5d4be025653d31f09"
             "?f=__disk__3c%2F0f%2F56%2F3c0f56557b3a13cf02ae60ab2e7783b6d9b54627")
SHA256 = "6d0a726b4f81a5e335ed1dd4274aefef6704bacaa1f9ff3c75a9e0e5a46832d4"
ELEVATION = "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer/exportImage"
PX = 10.0  # metres
BANDS = [(0, 1e5), (1e5, 1e6), (1e6, 1e7), (1e7, 1e12)]
# Sites where the inventory's primary source lists uranium. Counted in every summary, left out of measurements.csv.
NOT_LISTED = {"NM000014", "UT000014"}
rng = np.random.default_rng(28)


def fetch(url):
    for attempt in range(5):
        try:
            with urllib.request.urlopen(url, timeout=180) as r:
                return r.read()
        except OSError:
            if attempt == 4:
                raise
            time.sleep(2 * (attempt + 1))


def number(text):
    return float(text) if text.strip() else math.nan


def load():
    path = Path("inventory.zip")
    if not path.exists():
        path.write_bytes(fetch(INVENTORY))
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise SystemExit("The inventory file has changed since 22 December 2026.")
    z = zipfile.ZipFile(io.BytesIO(data))
    base = "USGS_NMWI_v2_shapefiles/"
    rows = {}
    for r in csv.DictReader(io.StringIO(z.read(base + "Waste_Resources.csv").decode("utf-8-sig"))):
        rows.setdefault(r["Ftr_ID"], r)  # one row per feature
    part = lambda ext: io.BytesIO(z.read(base + "Waste_Polygons." + ext))
    reader = shapefile.Reader(shp=part("shp"), shx=part("shx"), dbf=part("dbf"), encoding="utf-8")
    shapes = [(s.record["Ftr_ID"], shape(s.shape.__geo_interface__).buffer(0)) for s in reader.shapeRecords()]
    return rows, shapes, CRS.from_wkt(z.read(base + "Waste_Polygons.prj").decode())


def elevation(fid, box, epsg, nx, ny):
    path = Path("dem") / f"{fid}.tif"
    if not path.exists():
        query = dict(bbox=",".join(map(str, box)), bboxSR=epsg, imageSR=epsg, size=f"{nx},{ny}", format="tiff",
                     pixelType="F32", interpolation="RSP_BilinearInterpolation", f="image")
        data = fetch(ELEVATION + "?" + urllib.parse.urlencode(query))
        if data[:2] not in (b"II", b"MM"):
            raise RuntimeError(f"No elevation tile for {fid}")
        path.write_bytes(data)
    with rasterio.open(path) as r:
        z = r.read(1).astype(float)
    z[(z < -500) | (z > 9000)] = np.nan
    return z


def volume(z, shape_factor, area):
    """USGS formula: area x (highest - lowest ground) x mean distance to edge / largest distance to edge."""
    return math.nan if np.isnan(z).any() else area * (z.max() - z.min()) * shape_factor


def terrain(item, shapes, tree, crs):
    fid, native = item
    lon, _ = Transformer.from_crs(crs, 4269, always_xy=True).transform(native.centroid.x, native.centroid.y)
    epsg = 26900 + int((lon + 180) // 6) + 1  # NAD83 UTM zone
    project = Transformer.from_crs(crs, epsg, always_xy=True).transform
    g = transform(project, native)
    x0, y0, x1, y1 = g.bounds
    w, h = x1 - x0 + 30, y1 - y0 + 30
    left, bottom = (math.floor(v / PX) * PX for v in (x0 - w - 60, y0 - h - 60))
    right, top = (math.ceil(v / PX) * PX for v in (x1 + w + 60, y1 + h + 60))
    nx, ny = int((right - left) / PX), int((top - bottom) / PX)
    z = elevation(fid, [left, bottom, right, top], epsg, nx, ny)
    row, col = np.nonzero(geometry_mask([g], z.shape, from_origin(left, top, PX, PX), invert=True))
    if len(row) < 4:
        return fid, math.nan, []
    centres = shapely.points(left + (col + .5) * PX, top - (row + .5) * PX)
    distance = shapely.distance(centres, g.boundary)
    factor = distance.mean() / distance.max()
    a, b, c, d = native.bounds
    near = unary_union([transform(project, shapes[i][1]) for i in tree.query(native.buffer(max(c - a, d - b) * 2.2))])
    kx, ky, moved = math.ceil(w / PX), math.ceil(h / PX), []
    for sx in (-1, 0, 1):
        for sy in (-1, 0, 1):
            if (sx or sy) and not affinity.translate(g, sx * kx * PX, sy * ky * PX).intersects(near):
                v = volume(z[row - sy * ky, col + sx * kx], factor, g.area)
                if v == v:
                    moved.append(v)
    return fid, volume(z[row, col], factor, g.area), moved


def interval(sites, values, stat=np.median, n=2000):
    """95% bootstrap interval, resampling whole sites."""
    groups = defaultdict(list)
    for i, s in enumerate(sites):
        groups[s].append(i)
    groups, values = [np.array(g) for g in groups.values()], np.asarray(values)
    draws = [stat(values[np.concatenate([groups[k] for k in rng.integers(0, len(groups), len(groups))])]) for _ in range(n)]
    return "{:.2f} to {:.2f}".format(*np.percentile(draws, [2.5, 97.5]))


def spearman(pairs):
    def ranks(v):
        _, inverse, count = np.unique(v, return_inverse=True, return_counts=True)
        return (np.cumsum(count) - (count - 1) / 2)[inverse]
    return np.corrcoef(ranks(pairs[:, 0]), ranks(pairs[:, 1]))[0, 1]


def main():
    rows, shapes, crs = load()
    calc = {f: abs(number(r["Calc_Vol"])) for f, r in rows.items()}
    # A negative value is shared between records, so it cannot be compared with one feature.
    pairs = []
    for f, r in rows.items():
        reported = number(r["Rep_Vol_SI"])
        if reported > 0 and number(r["Calc_Vol"]) > 0:
            pairs.append((f, r["Site_ID"], reported, calc[f], calc[f] / reported))
    print(f"Pairs: {len(pairs)} features, {len({p[1] for p in pairs})} sites, "
          f"median ratio {np.median([p[4] for p in pairs]):.2f} ({interval([p[1] for p in pairs], [p[4] for p in pairs])})")
    for lo, hi in BANDS:
        band = [p for p in pairs if lo < p[2] <= hi]
        ratio = np.array([p[4] for p in band])
        print(f"  {lo:.0e} to {hi:.0e} m3: {len(band)} features, median {np.median(ratio):.2f} "
              f"({interval([p[1] for p in band], ratio)}), over double {(ratio > 2).sum()}")
    for label, test in (("Idaho", lambda f: f[:2] == "ID"), ("elsewhere", lambda f: f[:2] != "ID")):
        ratio = [p[4] for p in pairs if p[2] <= 1e5 and test(p[0])]
        print(f"  smallest band, {label}: {len(ratio)}, median {np.median(ratio):.2f}")

    Path("dem").mkdir(exist_ok=True)
    tree = STRtree([g for _, g in shapes])
    with ThreadPoolExecutor(6) as pool:
        result = {f: (own, moved) for f, own, moved in pool.map(lambda s: terrain(s, shapes, tree, crs), shapes)}
    check = np.array([result[f][0] / calc[f] for f in rows if calc[f] > 0 and result[f][0] == result[f][0]])
    print(f"Rebuilt / published volume: {len(check)} features, median {np.median(check):.3f}, "
          f"within 10% {np.mean(abs(check - 1) <= .1):.0%}, within 25% {np.mean(abs(check - 1) <= .25):.0%}")
    usable = {f: (np.median(m) / own, min(m) / own) for f, (own, m) in result.items() if len(m) >= 3 and own > 0}
    sites = [rows[f]["Site_ID"] for f in usable]
    for k, label in enumerate(("Median neighbour", "Lowest neighbour")):
        ratio = np.array([v[k] for v in usable.values()])
        print(f"{label} / own volume: {len(ratio)} features, {len(set(sites))} sites, median {np.median(ratio):.2f} "
              f"({interval(sites, ratio)}), at least equal {np.mean(ratio >= 1):.0%}")
    both = [(p[4], usable[p[0]][0], p[1]) for p in pairs if p[0] in usable]
    table = np.array([b[:2] for b in both])
    print(f"Spearman, mismatch against neighbour ratio: {len(both)} features, {spearman(table):.2f} "
          f"({interval([b[2] for b in both], table, spearman)})")

    with open("measurements.csv", "w", newline="", encoding="utf-8") as out:
        w = csv.writer(out, lineterminator="\n")
        w.writerow(["feature_id", "site_name", "waste_type", "reported_m3", "usgs_calculated_m3", "calculated_over_reported",
                    "rebuilt_m3", "median_neighbour_m3", "neighbour_positions"])
        for f, site, reported, c, ratio in sorted(pairs, key=lambda p: -p[4]):
            if site not in NOT_LISTED:
                own, moved = result[f]
                w.writerow([f, rows[f]["Site_Name"], rows[f]["Mat_Type"], round(reported), round(c), round(ratio, 3), round(own),
                            round(np.median(moved)) if len(moved) >= 3 else "", len(moved)])


if __name__ == "__main__":
    main()
