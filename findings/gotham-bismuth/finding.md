---
{
  "title": "Gotham’s bismuth spike: four records, two field splits, one metre",
  "claim": "Six one-metre intervals at Unca Creek averaged at least 500 ppm bismuth. Five averaged 17,075–29,800 ppm copper. Gotham at 45–46 m averaged just 47 ppm copper and 1,042.5 ppm bismuth. Four records in the public compilation trace to two samples of that metre, not four independent tests.",
  "author": "lheitman0",
  "category": "Geochemistry",
  "kind": "Archive comparison",
  "resource": "Bismuth and copper",
  "region": "Unca Creek, Northern Territory, Australia",
  "sensitive": false,
  "pythonVersion": "3.13",
  "figureCaption": "Mean bismuth and copper per downhole metre in 20 holes. Copper uses a logarithmic scale. Original comparison from NRE’s CR2013-1225 drill-chip file; points can overlap. Below-limit results plotted at their limits.",
  "sources": [
    "https://geoscience.nt.gov.au/web/handle/1/90497",
    "https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/90f956f8-0136-434e-9af1-ce6ef5fae2d5/content",
    "https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/7c16b137-962b-49da-a090-a43cad5825ed/content",
    "https://geoscience.nt.gov.au/web/handle/1/94622",
    "https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/b7d91e78-71d8-440d-8c6e-54a66d85d4f2/content"
  ]
}
---

## Evidence

The two highest bismuth averages in the 2013 Unca Creek drilling are almost identical. **Yo Ho Ho** at 40–41 m returned 1,052.5 parts per million (ppm) bismuth. **Gotham** at 45–46 m returned 1,042.5 ppm. But the corresponding copper averages are **29,800 and 47 ppm**.

I went back to the [original drill-chip results](https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/90f956f8-0136-434e-9af1-ce6ef5fae2d5/content). The contrast holds for both splits of the Gotham metre, not just their average.

| Downhole interval | Sample ID | Laboratory job | Bismuth (ppm) | Copper (ppm) |
| --- | --- | --- | ---: | ---: |
| 44–45 m | 5080724 | AS13049172 | 59 | 321 |
| 44–45 m | 5080724d | AS13096536 | 55 | 243 |
| 45–46 m | 5080725 | AS13049172 | 1,080 | 55 |
| 45–46 m | 5080725d | AS13096536 | 1,005 | 39 |
| 46–47 m | 5080726 | AS13049172 | 335 | 610 |
| 46–47 m | 5080726d | AS13096536 | 371 | 912 |

Of 2,674 chip samples, 15 reached 500 ppm bismuth before averaging. The 13 outside the Gotham metre all had at least **14,500 ppm copper**. Restricting the comparison to the 449 metres with exactly two samples, a numeric ID and its `d` counterpart under different jobs, leaves five metres where both splits reached 500 ppm bismuth. Only Gotham had less than 1,000 ppm copper in both.

## Why four records are not four tests

The August 2026 Northern Territory Geological Survey [DIP001 compilation](https://geoscience.nt.gov.au/web/handle/1/94622) lists both `5080725` and `5080725d` under **each** of `JOBCR2013-1225B` and `JOBCR2013-1225F`. The original file instead ties each ID to one laboratory job, as shown above.

This happens across the report. In the raw export, all 93,590 combinations of sample ID and analyte occur twice. The two rows in every pair agree in every field except `Job_No`. The southern sample table also contains two rows per ID, again differing only in `Job_No`: **5,348 rows for 2,674 chip IDs**. Both exports preserve the original copper and bismuth values.

Counting compiled rows as independent assays would double the apparent evidence. Simply keeping one result per depth would lose the real field duplicates. For this report, I kept one result per filed sample ID and element, then grouped the different IDs by hole and interval.

## Method

1. In `EL28082_NRE_2013_DownholeGeoChem.txt`, use the `H1000` headings on line 32. Keep all rows with `Sample Type` equal to `Drill chip`, excluding 53 standards. Do not stop at `EOF`: it appears on a populated row at line 105. Most subsequent rows have a blank first field. Lines 931–936 give the table above. Count lines from 1, including headers.
2. Group by literal hole name and both depth bounds. The 20 holes give 2,142 distinct one-metre intervals: 1,652 with one result, 468 with two, three with three, 18 with four and one with five. Average all filed chip results per interval with equal weight, following the operator’s reporting approach. Table 2 of the technical report counts 2,143 intervals. I used the delivered depths without inventing a missing metre.
3. I used 500 ppm bismuth and 1,000 ppm copper as comparison thresholds, not economic cutoffs. Using either zero or the reporting limit for `−2` bismuth and `−1` copper leaves the six high-bismuth intervals unchanged. Of 1,908 intervals below the copper cutoff, the next highest bismuth average after the peak is 353 ppm, in the following metre of Gotham.
4. In the [DIP001 ZIP](https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/b7d91e78-71d8-440d-8c6e-54a66d85d4f2/content), use `02_CSV_Files/DrillholesRawGC/CR2013-1225/CR2013-1225_DrillSampsRawGC.csv`. Pair on `SampleRef` and `Lab_Element`. Compare all columns and match copper and bismuth to the filing by ID, hole and depths. Separately filter `02_CSV_Files/NT_DrillholeSamples_Sth.csv` to `Report_No = CR2013-1225`. Compare the rows for each `SampleID`, including `DS_ID`, `Bi_ppm` and `Cu_ppm`.

## What was in the chips?

The lithology file, line 168, describes 45–47 m as epidotised quartz / pegmatite. It does not identify a bismuth mineral. The two highest rubidium readings in the depth-labelled portable X-ray fluorescence file are at those same metres: 2,313 and 1,632 ppm (`pxrf.txt`, lines 151–152). These are 255 selected readings at 247 distinct hole-and-depth combinations, not a complete survey. The file has no sample IDs. The operator reported instrument overheating and difficulty keeping the sensor flush against the sample. I found no laboratory rubidium result in the chip file.

## Prior work

Natural Resources Exploration’s [Unca Creek report, CR2013-1225](https://geoscience.nt.gov.au/web/handle/1/90497), supplies the drilling and assays. In the [appendices](https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/7c16b137-962b-49da-a090-a43cad5825ed/content), see the July 2013 drilling report, PDF pages 13–15, §§6.5–6.8, and the Gotham log on page 6 of the drill logs. The operator **already noted bismuth without much copper** around 175 m in Gotham (§7.6, PDF pages 19–20). My comparison concerns a different, shallower interval and how the two splits are represented in the compilation.

DIP001 is published by the Northern Territory of Australia (Northern Territory Geological Survey) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The comparison and figure are my own. The exploration reports retain their source terms.

## Limitations

The operator describes collecting one split at the drill rig and splitting the remaining bag material again for a duplicate. The later submission was unsupervised, and the report notes labelling problems with some standards and samples from another hole. Two jobs do not rule out a shared sampling or depth error. The peak starts at a logged contact in reverse-circulation chips; mixing across that contact is possible. The next metre does not repeat the peak.

This is a retrospective observation, not a discovery of a deposit or proof that pegmatite hosts the bismuth. The export comparison does not establish why the job labels differ. DIP001 includes real repeats; I would not apply this counting rule to other reports without checking their source files.

The decisive records would be the two original laboratory certificates and the bag-to-depth register. A different ID assignment or amended result would change the comparison. If material survives, independently testing both splits and the adjacent metres for bismuth and rubidium would help distinguish a repeatable chemical association from a single mixed bag.

## Reproduce

Run `python3.13 reproduce.py` with internet access. No packages, manual preparation or random choices are needed for the main check. It downloads the operator ZIP and just the raw CSV’s byte range from DIP001, verifies their SHA-256 hashes and prints the interval comparisons and paired-key count. Expect 2,674 chip IDs, 2,142 intervals, six high-bismuth means and 93,590 paired raw keys.

For the additional standardized-table check, extract `NT_DrillholeSamples_Sth.csv` unchanged beside the script and run it again. Expect 5,348 records and 2,674 IDs. The script checks the uncompressed file’s SHA-256 before use. Inputs checked 21 December 2026; the report and log interpretations are manual checks.
