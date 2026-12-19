---
{
  "title": "A later map makes a drill test look better at Higdon",
  "claim": "Of the ten holes nearest the boundary mapped before drilling, five recorded mineralization. Using a map drawn after drilling, all ten did. Only one of those ten carried the company’s ore symbol. The later map already shows the results it appears to predict.",
  "author": "lheitman0",
  "category": "Methods",
  "kind": "Historical comparison",
  "resource": "Lead, zinc, copper, nickel and cobalt",
  "region": "Higdon, southeast Missouri, USA",
  "sensitive": false,
  "pythonVersion": "3.13",
  "figureCaption": "The nearest ten holes on each map, in order of distance. Blue squares are a subset of mineralized holes. The 1958 map postdates these results. Source: National Lead and federal records, USGS Data Series 1004, docket 1371.",
  "sources": [
    "https://pubs.usgs.gov/ds/1004/scans/mo/dma/1371_DMA.pdf",
    "https://survey28.org/copper",
    "https://doi.org/10.3133/ds1004",
    "https://gsa.confex.com/gsa/2009AM/webprogram/Paper165453.html",
    "https://eartharxiv.org/repository/object/15805/download/27374"
  ]
}
---

## Evidence

At Higdon, geologists looked for mineralization near the edge of the Lamotte sandstone, where it thins out against older rock. I ranked the same 53 drill holes twice by distance to that edge. Only the map changed.

| Map used for ranking | Any mineralization in first 10 | Company ore symbols in first 10 |
| --- | ---: | ---: |
| September 1952 and February 1953 | 5 | 0 |
| October 1958, after drilling | 10 | 1 |
| Random selection, expected | 7.9 | 1.7 |

The distinction matters. Of the 53 holes, 42 had some mineralization recorded, including traces. Only nine were marked as ore. Hole WA-3 illustrates the difference: the drilling ledger records a trace of copper at 893 feet, while the company map marks the hole blank.

The 1958 sheet shows drill results and areas the company considered reserves. A retrospective exploration test that withheld the drilling ledger but used this sheet would still be giving the model information from after the drilling.

## Method

This experiment uses the Higdon subset of the [Survey 28 copper exploration dataset](https://survey28.org/copper). In `holes.csv`, filter to docket `1371` and area `Higdon`. Join `hole_id` to `id` in this experiment. The 61 rows come from one campaign, not an independent replication. I remeasured the map distances on the company’s printed grid instead of using the regional benchmark’s 100 m cells.

The primary source is [docket 1371](https://pubs.usgs.gov/ds/1004/scans/mo/dma/1371_DMA.pdf). Page numbers below count from the start of each embedded PDF, not the printed page numbers.

- In `11785.pdf`, I traced the wavy line labelled interpreted Lamotte sandstone–porphyry contact on the Turkey Creek and Higdon sheets, pages 45 and 48. Both were in National Lead’s October 1953 report. Page 8 describes how magnetic observations and earlier drilling informed the interpretation.
- In `Untitled Object`, I matched the 61 Higdon entries in Annex I on page 141 to drill-hole symbols on page 151. I excluded six lost holes and two completed holes whose markers overlap abandoned holes: FS-25 and PH-7. The included holes were drilled in 1956–58. I kept the company’s ore symbol separate from mineralization recorded in the ledger.
- On page 156 I traced the toothed Lamotte pinch-out line, including the western branch and the separate loop near FS-12. I did not trace the edges of the shaded reserve areas. This sheet is dated October 24, 1958.

I aligned the sheets using their printed foot grids, without fitting to drill results. For each hole I measured the shortest distance to a traced line segment. The ten-hole budget is illustrative. I also compared every mineralized hole with every blank. The fraction of pairs in which the mineralized hole is closer is the area under the ROC curve (AUC), with half credit for ties. Random ordering averages 0.5.

## Checks

| Comparison | Earlier maps | Later map |
| --- | ---: | ---: |
| Any mineralization, 462 pairs | 0.348 | 0.831 |
| Only pairs within the same tract, 57 pairs | 0.456 | 0.789 |
| Company ore symbol, 396 pairs | 0.429 | 0.616 |

Dropping each of the 12 tracts in turn gave mineralization AUCs of 0.284–0.383 on the earlier maps and 0.803–0.894 on the later one. Moving all hole positions 150 metres in each of four directions gave ranges of 0.333–0.394 and 0.693–0.864. These are sensitivity checks, not confidence intervals.

The ore comparison was less stable. Under one 150-metre shift, the later map’s ore AUC fell to 0.485. Restricting the comparison to the 37 clearest markers left just four ore holes and a later-map ore AUC of 0.477.

## Prior work

National Lead documented the targeting idea and the original results. David G. Frank’s [USGS Data Series 1004](https://doi.org/10.3133/ds1004) preserves the reports. [Parra and colleagues](https://gsa.confex.com/gsa/2009AM/webprogram/Paper165453.html) describe the known Higdon deposit and its relationship to the Lamotte sandstone. A [preprint by Maheswara Reddy Vallabha Reddy](https://eartharxiv.org/repository/object/15805/download/27374) tests prospectivity models using discovery dates in Quebec. This comparison asks what happens when the drill holes stay fixed but the geological interpretation changes.

## Limitations

These were sites the company chose to drill. This does not estimate success on undrilled ground or reproduce the company’s targeting process. No model was trained. The earlier sheets already reflect some earlier exploration. The two map legends, coverage and drafting differ. The comparison cannot isolate how much of the difference arose from drilling versus other changes in interpretation.

This was an exploratory reconstruction, not a blinded test. Revisiting the scan exposed a western branch missing from my first trace. Omitting that branch lowers the later mineralization AUC to 0.727. The earlier map covers PH-5, a blank, on the printed grid. The centre of its regional grid cell falls outside the map mask. Omitting PH-5 leaves 52 holes and gives AUCs of 0.283 and 0.814 on the printed grid. Neither exclusion reverses the comparison.

A line is only as complete as the survey and the tracing. An independently dated pre-drilling map showing the later line, or an independent reading of the original sheets that changes the ranking, would warrant revisiting this result. Historical ore classifications are not current economic assessments.

## Reproduce

Run from a clean copy of this folder:

```sh
uv run --no-project --isolated --python 3.13 --with-requirements requirements.txt python reproduce.py
```

The script includes the manual readings of the original sheets and ledger. It fits the printed grids, calculates distances and rankings, runs the sensitivity checks and writes `measurements.csv` and `figure.webp`. No network access or random draws are needed after installing dependencies. Expect 53 included holes across 12 tracts, 5 versus 10 mineralized in the first ten and 0 versus 1 marked ore. A rerun checks the calculation, not the transcription.

To audit the readings, open the portfolio’s attachments. SHA-256 for `11785.pdf` is `e5f3b47f9af3a555cd0f558a06fa58ee19333fc825760b05ffd43c3ce3cdfe49`; for `Untitled Object` it is `aa31a2039a0ca3732d9ad15b65fe25c91efc13a5308484ada4fc872d9794431b`. The script documents the page orientations, scales, grid controls and symbol readings.

Each CSV row is one ledger hole. Distances are in metres, rounded to a tenth for checking the arithmetic, not survey accuracy. Rank 1 is nearest. Excluded holes have empty distances and ranks. Company codes are AB (abandoned), BL (blank), PT (poor trace), GT (good trace), IND (indicative) and ORE (ore).
