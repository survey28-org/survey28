---
{
  "title": "Nine Goodall gold intervals fall below the reporting grade in DIP001",
  "claim": "For nine intervals in repeated sequences of gold results, Western Mining’s 1990 Table 2 gives 3.020–7.820 g/t. The August 2026 DIP001 data give 0.02–0.38 g/t at the same depths. All 25 other testable intervals match the table to rounding. One interval is missing from the data.",
  "author": "lheitman0",
  "category": "Geochemistry",
  "kind": "Archive comparison",
  "resource": "Gold",
  "region": "Ios prospect, Northern Territory, Australia",
  "sensitive": false,
  "pythonVersion": "3.14",
  "figureCaption": "Gold grades for the nine intervals inside repeated sequences. Each line joins two values for the same downhole interval. Original comparison of Western Mining’s Table 2 and Northern Territory Geological Survey DIP001, August 2026.",
  "sources": [
    "https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/4538828a-08f6-484d-8a58-883df7633612/content",
    "https://geoscience.nt.gov.au/web/handle/1/94622",
    "https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/b7d91e78-71d8-440d-8c6e-54a66d85d4f2/content",
    "https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/a6497289-6b17-4a52-9668-0b09a7a17f42/content",
    "https://announcements.asx.com.au/asxpdf/20250703/pdf/06ldzkpbbnrrb8.pdf",
    "https://announcements.asx.com.au/asxpdf/20250806/pdf/06mlm33zhds6s1.pdf"
  ]
}
---

## Evidence

Five consecutive samples in hole MPQC113 all read **0.02 g/t gold** in the Northern Territory’s DIP001 compilation. For the same sample numbers and depths, [Western Mining’s sample list](https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/4538828a-08f6-484d-8a58-883df7633612/content#page=146) reads 2.71, 7.82, 0.47, 2.45 and 2.62 g/t. Their mean, **3.214 g/t**, is exactly what the company reported for 50–55 m.

Those five rows sit inside a run of 282 gold values that appears twice in the digital file, under different holes and sample numbers. I checked every interval in [Table 2, 6200N prospect](https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/4538828a-08f6-484d-8a58-883df7633612/content#page=11). Of 35 intervals covering 49 m, nine lie in repeated runs. **All nine** fall below the table’s 2.5 g/t reporting grade in DIP001. Averaging the 14 one-metre samples in Appendix 1 instead gives all nine printed grades.

| Hole | Downhole (m) | Appendix 1 samples | Table 2 (g/t) | DIP001 (g/t) |
| --- | ---: | --- | ---: | ---: |
| MPQC112 | 57–58 | GBB5099 | 3.060 | 0.02 |
| MPQC113 | 50–55 | GBB5162–5166 | 3.214 | 0.02 |
| MPQC138 | 50–52 | GBB5365–5366 | 3.600 | 0.02 |
| MPQC138 | 59–60 | GBB5374 | 7.820 | 0.04 |
| MPQC138 | 65–66 | GBB5380 | 4.150 | 0.26 |
| MPQC138 | 72–73 | GBB5387 | 6.490 | 0.38 |
| MPQC138 | 77–78 | GBB5393 | 3.290 | 0.14 |
| MPQC139 | 30–31 | GBB5444 | 3.020 | 0.06 |
| MPQC139 | 52–53 | GBB5466 | 4.110 | 0.08 |

Outside the runs, **25 of 25** complete intervals match Table 2 to three decimal places. DIP001 stops at 91 m in MPQC80, so I could not test 96–97 m. Table 2 says 2.590 there, while the heavy print on PDF page 162 appears to say 2.690. I did not fill the gap.

The difference can also go the other way. Outside Table 2, sample GBB5277 in MPQC115 at 25–26 m reads 0.040 g/t on PDF page 146 but 18.57 in DIP001. That same 18.57 occurs at the corresponding position in the other 282-row run, in FSDC346 at 58–59 m (GBB2108).

## Method

1. In the [31 August 2026 DIP001 edition](https://geoscience.nt.gov.au/web/handle/1/94622), open `02_CSV_Files/DrillholesRawGC/CR1990-0370/CR1990-0370_DrillSampsRawGC.csv`. Keep the original order of all 7,253 gold rows. Compare the text in `Lab_Result`, not just individual high or low values: `0.02` alone occurs 3,256 times.
2. Find identical strings of ten consecutive results at different starts. Extend each match as far as possible in both directions, even across hole boundaries. Keep non-overlapping pairs with at least five distinct values. Counting the header as line 1, the five pairs start at **769 and 2393** (282 rows), **1130 and 2675** (14), **1051 and 2689** (79), **1158 and 2783** (165) and **1323 and 3470** (56). Each pairs FSDC holes with MPQC holes. The two longest pairs alone cover the same nine intervals.
3. For every Table 2 interval, require exactly one row per metre with the same `HoleName`, `Depth_From` and `Depth_To`. Average those equal lengths and round once to 0.001 g/t. One ppm by mass equals 1 g/t. None of the file’s 24 results coded `-0.01` (less than 0.01 ppm) enters an average. Use the printed intervals, not a new search for qualifying intersections.
4. For the nine intervals, check each sample number, hole and both depths against the `AU g/t` column on PDF pages 145, 146, 148 and 149. For example, MPQC138 at 50–52 m averages 4.140 and 3.060. Separately, filter `02_CSV_Files/NT_DrillholeSamples_Nth.csv` to `Report_No` = `CR1990-0370`. All 7,253 rows match the first file by `SampleRef`, sample and drillhole IDs, hole name, depths and numeric gold value (`Au_ppm`). These are two exports of the same data.

## Prior work

S. Pevely’s [March 1990 report for Western Mining, EL 5319](https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/4538828a-08f6-484d-8a58-883df7633612/content#page=8) describes the 1989 reverse-circulation drilling. [Northern Gold, 1997, PDF page 69](https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/a6497289-6b17-4a52-9668-0b09a7a17f42/content#page=69) identifies 6200N as Ios and describes later drilling.

Far Northern Resources’ [July 2025 historical results, page 12](https://announcements.asx.com.au/asxpdf/20250703/pdf/06ldzkpbbnrrb8.pdf#page=12) list 13 of the 14 metres at the Appendix 1 grades. The 0.47 g/t metre is absent. Its headline five metres in MPQC113 start at 47 m, not 50 m. The company [reported an Inferred Mineral Resource at Ios](https://announcements.asx.com.au/asxpdf/20250806/pdf/06mlm33zhds6s1.pdf#page=2) in August 2025. This comparison concerns reuse of historical data, not a gold discovery or a revision to that estimate.

## Limitations

The table and appendix come from one report; later publication of historical values is not a new assay. Agreement on an interval mean does not certify each metre. The nine intervals share four holes and two repeated runs, so they are not nine independent tests. The 596 paired positions are leads for review, not 596 proven errors. The comparison does not identify how the sequences arose or show that anyone used them in a resource model.

Before replacing a grade, check dated laboratory certificates and any amendments against the sample numbers and depths. A documented revision could change which grade to use. A different reading of the original rows or a corrected sample match would change the counts; a later DIP001 edition needs a separate check.

## Reproduce

Transcribe the 35 data rows of Table 2 (PDF page 11, printed page 4) into `table2.csv` beside `reproduce.py`. Use header `hole,start,end,Au_g_t`, whole metres and no total row. The first line after the header is `MPQC64,6,7,11.370`. Run `python3.14 reproduce.py` with internet access. It reads only the selected member’s byte range from the [DIP001 ZIP](https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/b7d91e78-71d8-440d-8c6e-54a66d85d4f2/content), checks its SHA-256 and prints the runs, interval means and counts. Expect nine mismatches inside, 25 matches outside and one incomplete interval. The appendix, regional export and later reports are manual cross-checks.

SHA-256 fingerprints for the manual checks:

- `CR19900370.pdf`: `40ff6c69273f4b8f4f1c312fe214622b7df0d54506597e88a824ff066417e84b`
- `NT_DrillholeSamples_Nth.csv` (uncompressed): `245020d8e11650e1e53dabd120535af5715554c1775f50c43bd9dc798e2878c5`

Sources consulted 21 December 2026. DIP001: Northern Territory of Australia (Northern Territory Geological Survey), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); selection, comparisons and figure are mine. The reports retain their own terms.
