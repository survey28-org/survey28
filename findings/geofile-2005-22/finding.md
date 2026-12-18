---
{
  "title": "A row mismatch affects 1,812 stream sediment records in BC GeoFile 2005-22",
  "claim": "In the April 2022 workbook, 1,812 of 1,997 sample IDs are paired with assays from other samples. Matching copper assays to their archived IDs changes every location in the top 1%: the two sets of 20 sites have no overlap.",
  "author": "lheitman0",
  "category": "Geochemistry",
  "kind": "Data quality",
  "resource": "Copper in stream sediment",
  "region": "Toodoggone River and McConnell Creek, British Columbia, Canada",
  "sensitive": false,
  "pythonVersion": "3.12",
  "imageCaption": "Maximum copper concentration per 10 km grid cell, as distributed and matched by sample ID. Three cells overlap at the top 1%, but no individual sites do. Sources: BC Geological Survey GeoFile 2005-22 and Geoscience BC Report 2011-02.",
  "figureCaption": "Lines connect matching sample IDs across the first break in the April workbook. The strips show all 35 herringbone drainage records. Sources: BC Geological Survey GeoFile 2005-22 and Geoscience BC Report 2011-02.",
  "sources": [
    "https://cmscontent.nrs.gov.bc.ca/geoscience/PublicationCatalogue/GeoFile/BCGS_GF2005-22.zip",
    "https://cmscontent.nrs.gov.bc.ca/geoscience/publicationcatalogue/GeoFile/BCGS_GF2005-22.pdf",
    "https://cdn.geosciencebc.com/project_data/GBC_Report2011-2/GBC_REPORT_2011-02.zip",
    "https://cdn.geosciencebc.com/project_data/GBC_Report2011-2/GBC_Report_2011-02.pdf"
  ]
}
---

## Evidence

The first mismatch is at Excel row 187 of `datafile_update_April 2022.xls`, on the `2005-22 data` sheet. The sample ID is `94D961209`, but the row's assays match `94D961208` in the historical compilation. The field record for `94D961208` appears at row 1,964.

The first 185 sample IDs agree with the historical order. All 1,812 that follow differ, including 46 that cross the boundary between map sheets 94D and 94E. The coordinates still agree with the displayed IDs in all 1,997 rows.

The distribution of copper concentrations is unchanged. What changes is where those values appear on a map.

| Copper screen | Samples | Sites as distributed | Sites matched by ID | Sites in both |
| --- | ---: | ---: | ---: | ---: |
| Top 5% (≥131 ppm) | 102 | 100 | 99 | 10 |
| Top 1% (≥287.52 ppm) | 20 | 20 | 20 | 0 |

## Method

I compared the April worksheet with Appendix B in the same GeoFile archive and the stream sediment compilation in Geoscience BC Report 2011-02. All three contain the same set of unique sample IDs after removing the compilation's `STRM0` prefix. Appendix B and the compilation agree on their order.

I compared the assays with the compilation in two ways: by row position in the historical order and by displayed sample ID. All 14 atomic absorption fields and 27 neutron activation fields checked agree by position. Only 185 complete rows in each group agree by displayed ID. In a separate check, all 28 sodium acetate fields agree with Appendix B by position.

Grouping the historical field records by drainage pattern, keeping their order within each group, reproduces every displayed ID. The 1,962 dendritic records come first, followed by the 35 herringbone records. The assays retain the earlier order. Sorting the entire worksheet would leave the incorrect pairings intact.

For the copper comparison, I used the historical atomic absorption measurements, not the newer ICP-MS reanalysis. I calculated the 95th and 99th percentiles by linear interpolation across all samples, included ties, then counted distinct NAD83 UTM positions. The maps show the maximum value in each 10 km cell, not individual locations.

## Prior work

Ray Lett's [GeoFile 2005-22](https://cmscontent.nrs.gov.bc.ca/geoscience/publicationcatalogue/GeoFile/BCGS_GF2005-22.pdf) describes the 1996 collection of 1,997 samples at 1,885 sites and the subsequent selective extractions. The [Northern BC Sample Reanalysis Project](https://cdn.geosciencebc.com/project_data/GBC_Report2011-2/GBC_Report_2011-02.pdf) preserved the historical results alongside newer analyses. This comparison concerns the April 2022 spreadsheet distributed with the GeoFile.

## Limitations

The row pattern does not establish how or when the mismatch arose. The archives share underlying survey data; agreement across files is not an independent laboratory test. I did not verify the hydroxylamine extraction results sample by sample. An original laboratory register showing different sample assignments would warrant revisiting the reconstruction.

The copper thresholds illustrate how the mismatch affects a shortlist. They are not economic cutoffs or evidence of a deposit.

## Reproduce

Run from a clean copy of this folder with Python 3.12 and uv:

```sh
uv run --no-project --isolated --python 3.12 --with-requirements requirements.txt python reproduce.py
```

The script downloads the two ZIP archives listed above and verifies their SHA-256 checksums. No manual preparation or random sampling is required. Expect 1,812 differing IDs, the first at Excel row 187, and zero shared top-1% sites. It rebuilds `measurements.csv`, `image.webp` and `figure.webp`.
