---
{
  "title": "At Jervois, 6,066 results labelled magnesium match manganese",
  "claim": "In the August 2026 DIP001 compilation, 6,066 of 6,070 positive magnesium values from one Jervois report match the operator’s manganese after unit conversion. The operator lists magnesium separately. Ranking the same 35 fully comparable holes by peak magnesium gives two top fives with no holes in common.",
  "author": "lheitman0",
  "category": "Geochemistry",
  "kind": "Data audit",
  "resource": "Magnesium and manganese",
  "region": "Jervois, Northern Territory, Australia",
  "sensitive": false,
  "pythonVersion": "3.13",
  "figureCaption": "Highest values in the two Mg fields, restricted to identical sample lists in 35 holes. Original comparison of Northern Territory Geological Survey DIP001 and the January 2015 Jervois database. Hole names follow the 2014 filing.",
  "sources": [
    "https://geoscience.nt.gov.au/web/handle/1/90553",
    "https://geoscience.nt.gov.au/web/handle/1/91278",
    "https://geoscience.nt.gov.au/web/handle/1/94622",
    "https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/2d524712-da44-4f64-86ce-77566f8ca040/content",
    "https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/5db968ac-3390-44e3-a47e-075fd571f82a/content",
    "https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/b7d91e78-71d8-440d-8c6e-54a66d85d4f2/content"
  ]
}
---

## Evidence

The highest apparent magnesium result in the comparison is **14.8%**. Follow sample **76842**, hole KJC006, 19–20 m downhole, through the three releases:

| Record | Field | Value |
| --- | --- | ---: |
| 2014 assay file, line 790 | Mg, column headed % | 148000 |
| DIP001 raw results, line 3528 | Mg, ppm | 148000 |
| DIP001 southern samples, line 1020830 | Mg_pct | 14.8 |
| January 2015 operator database | Mn_ppm | 148000 |
| Same database, same sample | Mg_pct | 0.70 |

Dividing 148,000 parts per million by 10,000 gives 14.8%. The arithmetic works. **The element name is the problem.** The suspicious label is already present in the 2014 filing.

The same comparison works for 6,066 samples across 43 holes. For 5,234 of those samples the operator also lists a positive magnesium value. None of those 5,234 magnesium values agrees with the compiled magnesium value to the tolerance below. The medians are 1.42% in the operator’s magnesium field and 0.151% in DIP001. In 2,411 pairs the larger number exceeds ten times the smaller.

For example, filtering for magnesium at or below 0.5% would put **4,518 of 5,234 samples** on different sides of the cutoff depending on the file. This is an illustration, not a recommended exploration threshold. Even ranking by just the maximum in each hole gives entirely different shortlists.

## Method

1. Read the 6,184 `D` rows in the [2014 Appendix 1](https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/2d524712-da44-4f64-86ce-77566f8ca040/content) assay file. Lines 34–35 give the names and units. Match by hole, sample ID and both depths rounded to the nearest millimetre. Count file lines from 1, including headers.
2. In [DIP001, 31 August 2026](https://geoscience.nt.gov.au/web/handle/1/94622), select raw `Lab_Element = Mg` for CR2014-0015 and the same report in the southern sample file. The two exports cover the same 6,074 keys. The other 110 filing rows have no exact match. Exclude four nonpositive results. All 6,070 remaining raw results equal the original numbers, carry ppm units and reproduce `Mg_pct` after division by 10,000.
3. Compare with the [January 2015 database](https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/5db968ac-3390-44e3-a47e-075fd571f82a/content). Require one active assay row and compare the original number with `Mn_ppm`. There are 5,754 matches on literal hole names. Another 312 match after changing KJC004, KJC032 and KJC036 to KJCD004, KJCD032 and KJCD036 respectively. For these three only, I checked the grid, easting, northing and elevation against `JRV_NTSL4_COLL2014A.txt` and `dbo_tblDHColl` to within 0.0005 m for each coordinate. All sample IDs and depth pairs match across the renamed segments.
4. Set aside 76945 and 77164 (superseded) and 79142 and 79144 (active manganese differs). Of the 6,066 matches, leave 832 without a positive operator magnesium result unfilled. Compare positive values with relative tolerance 0.000001 or absolute tolerance 0.0000001, whichever is larger. For the tenfold comparison require a ratio above 10.00001 to allow for floating-point storage.
5. For the figure, retain only the 35 holes where **every compiled sample in this report** passes the comparison and has positive operator magnesium. Rank each field separately by the highest value on that identical sample list. Do not add later drilling or use a different subset for either ranking.

## Prior work

R. Lennartz’s Jervois annual reports [CR2014-0015](https://geoscience.nt.gov.au/web/handle/1/90553) and [CR2015-0082](https://geoscience.nt.gov.au/web/handle/1/91278) supply the filed assays and operator database. The Northern Territory of Australia (Northern Territory Geological Survey) publishes DIP001 under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The joins, comparisons and figure are my own. The reports retain their source terms.

## Limitations

These are related records, not independent laboratory measurements. The comparison points to a field identity problem in one report, not its cause, the validity of other reports or an effect on any resource estimate. It does not justify globally renaming a column or filling missing magnesium with manganese. I would exclude this report’s compiled magnesium from a magnesium screen until the original laboratory certificates or a documented correction establish the element and unit for each sample. A different sample crosswalk or amended assay record could change the counts.

## Reproduce

Place four files beside `reproduce.py`. Use the linked versions, accessed 21 December 2026. SHA-256 values below refer to the uncompressed source files, **before** export or renaming.

- `filed.txt`: `Appendix1/JRV_NTDG4_ASS2014A.txt` in the 2014 ZIP. `276187155f2f1e83717172ec85f84121f83223e2cf7210e360e9f98c26d1ea11`
- `operator.csv`: from `Appendix1/KGL_JRV_Jan15.accdb` in the 2015 ZIP (`ce2586188abc8596f23e113a3193cb052bfa9cb0195eaff47690af5c327a5e3d`), export the query below as comma-separated UTF-8 with headers, decimal points, blank nulls and no formatting or rounding. I read the database with mdb-reader 3.2.2. Expect 69,455 rows.
- `raw.csv`: in the [DIP001 ZIP](https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/b7d91e78-71d8-440d-8c6e-54a66d85d4f2/content), under `02_CSV_Files/DrillholesRawGC/CR2014-0015/`, use `CR2014-0015_DrillSampsRawGC.csv`. `7219d273e1f5e92ce991c28cdf9458ee4ab068189b3081aa37e768a580c0f7dc`
- `sth.csv`: `02_CSV_Files/NT_DrillholeSamples_Sth.csv` from the same ZIP. `0ddd5e0281ecc3d2d65af0505f4fea82448287b1284d11eff6ec615c947d91ea`

```sql
SELECT Hole_ID, SampleID, mFrom, mTo, Mn_ppm, Mg_pct
FROM dbo_tblVWDHAssays WHERE Superseded = False;
```

Run `python3.13 reproduce.py`. No packages, network or random choices are needed after preparation. Expect 5,754 literal and 312 renamed matches, 5,234 paired values and two disjoint top-five lists. The three collar checks and the status of the two superseded records are manual checks, not inferred by the script.
