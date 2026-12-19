---
{
  "title": "832 copper exploration applications and what happened after funding",
  "claim": "Of 73 applications listed as Contract Granted, the files indicate that 56 projects reached funded work and 12 were recorded as nonstarts. Five remain unclear. This dataset separates funding decisions from fieldwork and links five campaigns to 459 drill-hole records.",
  "author": "lheitman0",
  "category": "Methods",
  "kind": "Dataset",
  "resource": "Copper and associated minerals",
  "region": "United States",
  "sensitive": true,
  "pythonVersion": "3.13",
  "figureCaption": "All 73 applications with the catalog status Contract Granted. The 36 marked started have evidence of work but not of completion. Source: project files in Frank (2016), USGS Data Series 1004.",
  "sources": [
    "https://doi.org/10.3133/ds1004",
    "https://pubs.usgs.gov/ds/1004/ds1004_dockets.xls",
    "https://pubs.usgs.gov/ds/1004/ds1004_alldockets.htm",
    "https://pubs.usgs.gov/ds/1004/ds1004_docinfo.htm",
    "https://pubs.usgs.gov/ds/1004/scans/nm/dma/0015_DMA.pdf",
    "https://pubs.usgs.gov/ds/1004/scans/az/dmea/2463_DMEA.pdf",
    "https://pubs.usgs.gov/ds/1004/scans/mo/dma/1371_DMA.pdf",
    "https://pubs.usgs.gov/gp/0079/plate-1.pdf",
    "https://pubs.usgs.gov/gp/0080/plate-1.pdf",
    "https://gis.mo.gov/arcgis/rest/services/MDA/PLSS/FeatureServer/0"
  ]
}
---

## Evidence

In [docket 0015](https://pubs.usgs.gov/ds/1004/scans/nm/dma/0015_DMA.pdf), the federal index says **Contract Granted**. A memo in `11002.pdf`, page 17, says no equipment was purchased and no work was done under that contract. The two records are compatible. Neither tells us whether the ground contained copper.

The attached `measurements.csv` connects the original index to evidence of what happened next. Use it to find historical work worth reopening, check how a training label was assigned or test a targeting rule against earlier maps.

| Record | Count | Coverage |
| --- | ---: | --- |
| Application | 832 | All rows mentioning copper, including 251 listing only copper and 581 listing other commodities too |
| Hole | 459 | Five selected campaigns, including 13 lost holes |
| Map sheet | 17 | Source references and alignment errors for the Fredericktown study |

**Funding.** The 73 records whose exact catalog status is `Contract Granted` are not all projects ever funded. Other statuses include later stages such as certification. Of these 73, I coded 20 as completed, 36 as started without confirmed completion, 12 as administrative nonstarts, three as showing only other work and two as unknown. These are interpretations of the records, not an estimate of the national failure rate.

**Drilling.** The reports record some mineralization in 341 holes, including traces. Another 101 have a blank or barren entry. The 13 lost holes and four others without interpretable results have no outcome. The five campaigns did not all target copper or report results the same way.

| Docket | Campaign | Holes | Recorded length, ft |
| --- | --- | ---: | ---: |
| 1371 | Fredericktown, amended program | 113 | 131,996 |
| 4581 | Czar Knob | 138 | 107,740 |
| 4582 | Courtois, indexed as Coutrois | 181 | 119,087 |
| 5044 | Ore Knob | 12 | 16,971 |
| 6078 | Balaklala | 15 | 7,118 |

## Using the data

Run the script below to get separate tables. Keep `docket` as **text**: `0015` and `6904A` are valid IDs. Join holes using both `docket` and `hole_id`. An empty field means missing or inapplicable, never zero. A docket groups documents, not necessarily one independent property.

- `applications.csv`: original `funding_status` alongside interpreted `event`, `reason` and `work`. Use `workbook_row` in the [Dockets worksheet](https://pubs.usgs.gov/ds/1004/ds1004_dockets.xls). For each `*_ref`, open the [portfolio for that docket](https://pubs.usgs.gov/ds/1004/ds1004_alldockets.htm) and read `filename#page`, counting from 1 inside the attachment. `portfolio_sha256` identifies the downloaded portfolio, not the attachment.
- `holes.csv`: `depth_ft` is recorded hole length in feet, not vertical depth. `source_ref` is the main table or report, `check_ref` an additional reading where supplied. `monthly_class` retains operator categories separately from `observation`. `reported` includes traces; `blank` is not an assayed zero. Dates describe activity, not public availability.
- `sheets.csv`: `GP` identifies a USGS plate. `early` and `late` refer to pages in the 1953 and final reports in docket 1371. `controls` counts reference points. `rms_fit_m` measures fit in metres; `loo_*_m` summarizes errors when leaving each point out. These are not field accuracy estimates.
- `features.csv` and `labels.csv`: two map distances and separate outcomes for 64 comparable holes in docket 1371. Use the ID only to join. `benchmark.csv` reports two fixed rankings, not trained predictions. No coordinates, source imagery or per-site access information are included.

## Method

I selected every `Dockets` row where `AllCommodities` contains the word copper, ignoring case, in the 2016 USGS workbook retrieved December 18, 2026. The three programs are DMA, DMEA and OME. I kept the original status even when later records tell a different story. Seven rows have no listed scan. Text extraction and selective OCR covered portions of the other 825 portfolios, not every word of every file.

Two AI passes proposed labels from selected passages and checked supporting text. The screen did not receive the catalog outcome. `case_review` means an individual AI-assisted review of relevant pages (185 applications, including all 73 listed grants). `ocr_candidate` means an automated lead with matching source text (332), not a verified label. `screen_only` means no retained label (308); `no_scan` means no listed scan (7). The 963 field references let a reader check the retained interpretations. Prioritize direct review over agreement between automated passes.

`event` records one supported action, not a timeline. Certification takes precedence over closeout. Termination can mean routine completion. Withdrawal includes closure after nonresponse. A recommendation alone is not a decision. `reason` is the documented basis, such as finance, geology or eligibility; `unclear` means no reliable basis identified. `work` describes performance under the contract separately from any other exploration. `audit_flags` preserves conflicts, ambiguous identities and text issues even after review.

For application-level splits, `block_id` groups known links and conservative same-county property-name matches. `county_fold` groups state and county into five buckets. Exclude empty folds and investigate identity flags first. Splits reduce overlap; they do not establish when a field became available. Never train on IDs, fold numbers, outcomes, later correspondence or review metadata.

## Historical benchmark

For the amended Fredericktown program I compared proximity to 26 magnetic highs on the 1951 USGS plates with proximity to 16 interpreted sandstone contact segments from `11785.pdf`, pages 44, 45, 48, 54 and 55. I aligned sheets using printed grids and Missouri section corners. Final reports locate the drilled holes and supply results, not the contact used for ranking.

`high_m` and `contact_m` measure distance in metres from the centre of a 100 m grid cell. Both are required. I excluded lost holes and low-confidence positions. `outside_controls` flags extrapolation beyond the control points. `company_map_code` preserves the historical symbols where available. The binary `ore_symbol` also includes three explicit text classifications on pages 30–32 of `Untitled Object`; it is not a modern economic assessment.

Of 64 eligible holes, 51 recorded mineralization. The ten closest to a magnetic high contained four such holes; the ten closest to the contact contained six. Ten drawn at random would average 7.97. A second comparison uses only 15 eligible holes on new tracts from January 1, 1957. Fourteen were mineralized. With only one blank, that subset cannot support a reliable estimate of general performance.

The script assigns `train` to holes completed before the cutoff and `test` to later starts on previously unseen tracts. Earlier lost holes and uncertain starts also mark a tract as seen. Other partitions identify exclusions. Ranks favor smaller distances, ties split credit at the cutoff, and AUC counts correctly ordered positive–negative pairs with half credit for ties. This tests rankings among drilled sites only. Undrilled ground is not a negative.

## Prior work

David G. Frank’s [USGS Data Series 1004](https://doi.org/10.3133/ds1004) preserves the original applications, reports and national index. The [USGS guide](https://pubs.usgs.gov/ds/1004/ds1004_docinfo.htm) explains how field evaluations differ from decisions and operator reports. The operators and agencies made the original observations. This contribution links the catalog to page-level evidence, transcribes selected drill campaigns and supplies a small historical comparison.

## Limitations

- Nonstart is administrative. In [2463](https://pubs.usgs.gov/ds/1004/scans/az/dmea/2463_DMEA.pdf), `12746.pdf#119` describes a drilled but unblasted round despite default for failure to start. In 6244, the same memo discusses two applications. Six of the 12 nonstarts carry caution flags. Check the cited pages before treating any as definitive.
- At Czar Knob the physical report (`152188.pdf#21`) and accepted program (`152187.pdf#111`, 136 holes, 105,958 ft) differ. Some depth readings use interim reports, partly to reconcile totals. At Courtois, the accepted total (`143389.pdf#224`) is 32 ft below the ledger. Hole 57VC155 is marked blank but the following page reports copper traces. At Ore Knob the hole sum is one foot below a separate summary. These differences are not allocated to invented holes.
- Catalog years can mislead. Docket 6078 lists 1961 but `152327.pdf#11` dates the contract to June 1960. I retained both the year and the conflict flag and excluded this row from folds. The older certification on overlapping claims was not assigned to this project.
- This is a selected federal archive, not a random sample of prospects. The 459 holes do not represent 459 independent copper tests. Selected maps omit some features. The two early map sources predate the amended drilling, but availability to every operator is unknown.
- Some mixed-commodity files require sensitive-location review. The release omits property names, coordinates, access notes, original scans and OCR passages. Original Survey 28 work is offered under CC BY 4.0 and code under MIT. The [archive’s rights notice](https://pubs.usgs.gov/ds/1004/) applies to third-party material.

## Reproduce

In a disposable copy containing `measurements.csv`, `reproduce.py` and `requirements.txt`, run:

```sh
uv run --no-project --isolated --python 3.13 --with-requirements requirements.txt python reproduce.py
```

Expect six CSVs and `figure.webp`. The program downloads the USGS workbook, selects the cohort from the original commodity field and checks each row against the archived readings before joining the fieldwork evidence. For offline use, add `--workbook ds1004_dockets.xls` after `reproduce.py` using the linked workbook. Its SHA-256 is `81433c2fe408edfb422d2a4c96db291e63a25a2058f72089f3a743b5f6dc5f24`.

The program recomputes the 73-application comparison, the tract split and the rankings from the source index and frozen measurements. It does not rerun OCR, infer labels or retrace maps.

For a direct audit, filter the applications to `funding_status = Contract Granted`, then inspect `work_ref` for the 12 nonstarts. A later report proving funded work under the same contract would change that label. For the map comparison, match `1371` to `Untitled Object#141` and check a sample of reported, lost and blank entries before scoring any rule.
