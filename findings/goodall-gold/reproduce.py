"""Compare a manual transcription of Western Mining Table 2 with DIP001, 31 Aug 2026."""

import csv
import hashlib
import io
import struct
import zlib
from collections import Counter, defaultdict
from decimal import Decimal
from urllib.request import Request, urlopen


# CR1990-0370_DrillSampsRawGC.csv, including the local ZIP header and descriptor.
ZIP = "https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/b7d91e78-71d8-440d-8c6e-54a66d85d4f2/content"
START, END = 5037259, 5124994
RANGE_SHA256 = "063b6ba4fe9b3fb3cd08dabdd2fa13aed130fd72d9df50a10d71420fccbaee0c"


def assays():
    request = Request(ZIP, headers={"Range": f"bytes={START}-{END}"})
    with urlopen(request, timeout=30) as response:
        if response.status != 206:
            raise ValueError("Server did not return the requested ZIP range")
        part = response.read(END - START + 1)
    if hashlib.sha256(part).hexdigest() != RANGE_SHA256:
        raise ValueError("ZIP range differs from the August 2026 edition")
    # Skip the fixed header, filename and extra field to reach the DEFLATE stream.
    name, extra = struct.unpack_from("<HH", part, 26)
    data = zlib.decompress(memoryview(part)[30 + name + extra:], -15)
    with io.TextIOWrapper(io.BytesIO(data), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def repeated_runs(values):
    starts = defaultdict(list)
    for second in range(len(values) - 9):
        key = tuple(values[second:second + 10])
        for first in starts[key]:
            if first and values[first - 1] == values[second - 1]:
                continue  # Already considered from an earlier pair of starts.
            length = 10
            while second + length < len(values) and values[first + length] == values[second + length]:
                length += 1
            if first + length <= second and len(set(values[first:first + length])) >= 5:
                yield first, second, length
        starts[key].append(second)


def main():
    with open("table2.csv", encoding="utf-8-sig", newline="") as source:
        table = [(r["hole"], int(r["start"]), int(r["end"]), Decimal(r["Au_g_t"]))
                 for r in csv.DictReader(source)]
    if len(table) != 35 or sum(b - a for _, a, b, _ in table) != 49:
        raise ValueError("Check Table 2 transcription: 35 intervals spanning 49 m")

    rows = assays()
    values = [r["Lab_Result"] for r in rows]
    repeated = set()
    print("First line, second line, rows (header = line 1)")
    for first, second, length in repeated_runs(values):
        print(first + 2, second + 2, length)
        repeated.update(range(first, first + length))
        repeated.update(range(second, second + length))

    index = defaultdict(list)
    for i, row in enumerate(rows):
        key = row["HoleName"], Decimal(row["Depth_From"]), Decimal(row["Depth_To"])
        index[key].append(i)

    counts = Counter()
    print("Hole, from (m), to (m), Table 2 (g/t), DIP001 (g/t), comparison, sample refs")
    for hole, start, end, grade in table:
        metres = [index[hole, m, m + 1] for m in range(start, end)]
        if any(len(group) != 1 for group in metres):
            counts["incomplete"] += 1
            print(hole, start, end, grade, "- incomplete")
            continue
        indices = [group[0] for group in metres]
        if any(rows[i]["Lab_Result_Text"].startswith("<") for i in indices):
            raise ValueError(f"Censored result inside {hole} {start}-{end}")
        inside = sum(i in repeated for i in indices)
        location = "outside" if not inside else "inside" if inside == len(indices) else "mixed"
        mean = round(sum(Decimal(values[i]) for i in indices) / len(indices), 3)
        status = location + (" match" if mean == grade else " mismatch")
        counts[status] += 1
        print(hole, start, end, grade, mean, status, *(rows[i]["SampleRef"] for i in indices))
    print(dict(counts))


if __name__ == "__main__":
    main()
