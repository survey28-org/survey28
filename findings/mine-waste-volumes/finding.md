---
{
  "title": "A tailings pile mostly removed by 2001 still counts as 25 million m³ in the USGS mine waste inventory",
  "claim": "The USGS National Mine Waste Inventory calculates 25.1 million m³ for Miami No. 2 in Arizona, where the owner reported 0.4 million m³ left in 2019. The formula cannot tell waste from terrain. Moved onto neighbouring ground, the outlines of 1,277 waste features typically gave 1.24 times the volume calculated at the feature itself.",
  "author": "heitman-io",
  "category": "Recovery",
  "kind": "Data audit",
  "resource": "Mine tailings and waste rock",
  "region": "United States",
  "sensitive": true,
  "pythonVersion": "3.10",
  "figureCaption": "Calculated against reported volume for 124 mine waste features, both axes logarithmic. Orange marks the four mismatches traced in the text. Original chart from the USGS National Mine Waste Inventory, version 2.0.",
  "sources": [
    "https://doi.org/10.5066/P148EEUA",
    "https://doi.org/10.5066/P14KS2PC",
    "https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer",
    "https://www.bhp.com/-/media/documents/environment/2019/190607_coe.pdf",
    "https://data.azgs.arizona.edu/api/v1/collections/AGCR-1675724176940-393/cr-22-bglobe-miami-p108.pdf",
    "https://pubs.usgs.gov/ds/513/pdf/DS513.pdf",
    "https://www.highlandcopper.com/wp-content/uploads/2024/01/Preliminary-Economic-Assessment-White-Pine.pdf",
    "https://s24.q4cdn.com/382246808/files/document_library/CoEDiscloureDecember-Update_Newmont-Goldcorp.pdf",
    "https://s24.q4cdn.com/382246808/files/doc_downloads/2026/04/newmont-tailings-inventory_20260401_reformat.xlsx",
    "https://geoapps.geosociety.org/abstracts/paper/404186",
    "https://ugspub.nr.utah.gov/publications/data_series/ds-8/ds-8.pdf"
  ]
}
---

## Evidence

Miami No. 2 (`AZ000002-001`) has two volumes in the same row of the inventory: **400,000 m³ reported** and **25,089,774 m³ calculated**. The reported figure matches [BHP's June 2019 disclosure](https://www.bhp.com/-/media/documents/environment/2019/190607_coe.pdf#page=10). The [Arizona Geological Survey](https://data.azgs.arizona.edu/api/v1/collections/AGCR-1675724176940-393/cr-22-bglobe-miami-p108.pdf#page=197) says about 38 million tons were washed out of the impoundment and reprocessed between April 1989 and July 2001. What remained was regraded and capped.

The calculated volume uses an outline and the highest and lowest ground inside it. It has no term for the ground beneath the waste, so a slope or a hollow also produces a volume.

To see how much that matters, each outline was moved onto the ground around it, away from any inventoried waste, and the same formula was applied. Across 1,277 features at 343 sites:

| Neighbouring ground used | Typical volume, relative to the feature itself | 95% interval | Equal or larger |
| --- | ---: | ---: | ---: |
| Median of 3 to 8 positions | 1.24 | 1.15 to 1.36 | 65% |
| Lowest position | 0.73 | 0.67 to 0.79 | 30% |

Even so, calculated volumes agree fairly well with reported ones at large sites. There are 124 features with both:

| Reported volume | Features | Median calculated ÷ reported | 95% interval | More than double |
| --- | ---: | ---: | ---: | ---: |
| Under 100,000 m³ | 25 | 2.50 | 1.22 to 4.49 | 13 |
| 0.1 to 1 million m³ | 11 | 2.06 | 1.28 to 13.99 | 6 |
| 1 to 10 million m³ | 30 | 1.70 | 1.07 to 1.85 | 10 |
| Over 10 million m³ | 58 | 1.03 | 0.90 to 1.18 | 4 |

The gap at small sites may be regional. Seventeen of the 25 smallest are in Idaho, with a median of 2.87. The other eight have a median of 1.22, and five of those are at one New Mexico site.

Three other large mismatches have different explanations:

- **Manning Canyon, Utah** (`UT000001-003`): 27.0 million m³ calculated. [USGS Data Series 513](https://pubs.usgs.gov/ds/513/pdf/DS513.pdf#page=5) gives 720,200 cubic yards, or 0.55 million m³. The ground inside the outline spans about 159 m of elevation.
- **White Pine, Michigan** (`MI000016-001`): the 18 million m³ in the reported field appears to be unused storage space. The [2023 mine study, section 18.16.1](https://www.highlandcopper.com/wp-content/uploads/2024/01/Preliminary-Economic-Assessment-White-Pine.pdf#page=255) describes it as storage available before the dams are raised.
- **San Luis, Colorado** (`CO000003-001`): Newmont's [December 2019 table](https://s24.q4cdn.com/382246808/files/document_library/CoEDiscloureDecember-Update_Newmont-Goldcorp.pdf#page=6) gives 0.92 million m³, the value in the inventory. Its [April 2026 table](https://s24.q4cdn.com/382246808/files/doc_downloads/2026/04/newmont-tailings-inventory_20260401_reformat.xlsx) gives 9.2 million m³. The calculated volume is 12.9 million m³.

## Method

The comparison uses `Calc_Vol` and `Rep_Vol_SI` from `Waste_Resources.csv` in [version 2.0 of the inventory](https://doi.org/10.5066/P148EEUA), October 2026, with one row per feature. The inventory marks values shared between several records with a minus sign. Those reported volumes were excluded, leaving 124 features at 52 sites.

The formula comes from USGS's [published volume tool](https://doi.org/10.5066/P14KS2PC), file `USMIN_calc_volume.py`. That code was read, not run:

volume = area × (highest − lowest ground) × (mean distance to edge ÷ largest distance to edge)

It was rebuilt with [USGS 3DEP elevation](https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer) resampled to 10 m, retrieved on 22 December 2026. For 1,495 features, the median ratio of rebuilt to published volume is 1.005; 68% agree within 10% and 85% within 25%.

For the neighbouring-ground test, each outline was moved one width or height, plus about 30 m, in eight directions. Positions touching any inventoried waste or missing elevation were dropped, and at least three had to remain. Intervals are bootstrap intervals that resample whole sites.

The median-neighbour test was written down before the elevation data were run, but after the volume ratios had been seen. The size bands and the lowest-neighbour check were added later and are exploratory.

**A planned check found no support.** Features whose neighbours scored high were not the ones with the largest mismatches: Spearman correlation 0.07 (−0.15 to 0.26) for 105 features.

## Prior work

USGS and state geological surveys compiled the inventory. Its metadata calls the volumes a "first order approximation" and warns that they may not compare well with reported volumes where features have changed.

[Smith and others (2024)](https://geoapps.geosociety.org/abstracts/paper/404186) compared five ways of calculating volume on 150 features and found this one the most consistent and accurate. This record does not test the other four. Utah's inventory, [Data Series 8](https://ugspub.nr.utah.gov/publications/data_series/ds-8/ds-8.pdf#page=4), uses the same USGS tool. No earlier Survey 28 record covers either inventory.

## Limitations

Reported volumes come from different years and definitions. They are not ground truth, as White Pine and San Luis show.

Neighbouring ground can contain pits, unmapped waste or valley walls steeper than the ground beneath the waste. The test shows that ordinary relief can produce volumes this large. It does not measure the error at any one feature.

The elevation service supplies its current data, which can differ in date from the elevation USGS used. The inventory cites a 2019 White Pine study that could not be retrieved, so the 2023 study was used.

Six features in the comparison are at two sites where uranium is a listed commodity in the inventory's primary source. They count in the totals above but are left out of `measurements.csv`. Nothing here concerns grade, recoverable metal or site access.

Ground elevation from before the waste was placed, or drilled thickness, at a sample of hillside features would be the strongest next test. Agreement there would weaken the concern raised here.

## Reproduce

```sh
uv run --no-project --isolated --python 3.10 --with-requirements requirements.txt python reproduce.py
```

The script downloads the inventory, checks its SHA-256, then downloads about 650 MB of elevation tiles into `dem`. Allow about an hour for the first run. It prints every figure in both tables and rebuilds `measurements.csv`. The random seed is 28. Expect 124 pairs, 1,277 features with usable neighbours and medians of 1.24 and 0.73. Elevation results may shift slightly if USGS updates the service.

In `measurements.csv`, volumes are in cubic metres, `rebuilt_m3` is this record's recalculation, and a blank `median_neighbour_m3` means fewer than three usable positions.
