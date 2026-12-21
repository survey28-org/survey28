---
{
  "title": "Canegrass MNDD0003 iron assays match magnetic readings about 3 m shallower",
  "claim": "For the same 82 two-metre samples in MNDD0003, the rank correlation between laboratory iron and mean magnetic susceptibility rises from 0.156 at the labelled depths to 0.962 when the magnetic log is read 3 m shallower. This is a relative offset between records. It does not tell us which depths are right.",
  "author": "lheitman0",
  "category": "Core",
  "kind": "Depth comparison",
  "resource": "Vanadium-bearing magnetite",
  "region": "Canegrass, Western Australia",
  "sensitive": false,
  "pythonVersion": "3.14",
  "figureCaption": "The same 82 assays against two sets of magnetic readings. Orange marks MXR011306. The curve shows all 71 offsets in the fine search. Original comparison from Maximus Resources / Flinders Mines, WAMEX A84548.",
  "sources": [
    "https://wamex.dmp.wa.gov.au/Wamex/Search/ReportDetails?ANumber=84548",
    "https://geodocsget.dmirs.wa.gov.au/api/GeoDocsGet?filekey=66e484d3-e552-4123-a7e5-6d03d9c7e013-jn8de1uh2zp7nt1e075ts1baykyxt4pizk5g7j9y",
    "https://geossdi.dmp.wa.gov.au/NVCLDataServices/downloadscalars.html?logid=17060c3a-1c04-4497-93f0-d46de630f2f&startdepth=0&enddepth=603&outputformat=csv",
    "https://wamex.dmp.wa.gov.au/Wamex/Search/ReportDetails?ANumber=119779",
    "https://geodocsget.dmirs.wa.gov.au/api/GeoDocsGet?filekey=f3feaf6b-e22a-40d0-acbc-3c90b9249ed6-kjk1l9n6hh09vlousxt418h3fsrw8il8lpa6bmql",
    "https://announcements.asx.com.au/asxpdf/20221130/pdf/45j7tqd1z5wvw7.pdf#page=24"
  ]
}
---

## Evidence

Take the last sample in the 428–494 m run. Both the sample register and the assay table put **MXR011306 at 492–494 m**. It returned 9.07% iron. At those depths the magnetic log has its highest two-metre mean among the 82 labelled intervals: 1,206.545 in units of 0.001 SI. Three metres shallower, at 489–491 m, the mean is only 39.4515.

The opposite happens for a high-iron sample. MXR011289 (35.35% iron, labelled 460–462 m) goes from 507.0795 at the labelled depths to 1,098.754 at 457–459 m. **Only the window on the magnetic log changes.**

The same comparison works across both long runs. These are Spearman rank correlations of laboratory iron with mean magnetic susceptibility. Within each row the sample IDs are identical in both columns.

| Hole or part of hole | Samples | As labelled | Log 3 m shallower |
| --- | ---: | ---: | ---: |
| MNDD0003, all four runs | 82 | 0.156 | 0.962 |
| MNDD0003, 230–314 m | 42 | −0.001 | 0.965 |
| MNDD0003, 428–494 m | 33 | 0.265 | 0.971 |
| MNDD0001 | 77 | 0.880 | −0.132 |
| MNDD0002 | 39 | 0.352 | 0.023 |
| MNDD0004 | 41 | 0.915 | 0.202 |

The remaining MNDD0003 runs contain just five samples at 352–362 m and two at 528–532 m. The result for the hole cannot settle each label. Nor is −3 m a rule for the other holes.

## Method

I used the [A84548 drilling ZIP](https://geodocsget.dmirs.wa.gov.au/api/GeoDocsGet?filekey=66e484d3-e552-4123-a7e5-6d03d9c7e013-jn8de1uh2zp7nt1e075ts1baykyxt4pizk5g7j9y), folder `2009_DD_Data_Files`, files beginning `C29-2003_WASL3_`. Read the tab-separated `D` rows using the `H1000` column names. All 239 quarter-core `ASSAYS` rows match `SAMPLES` by hole, sample ID, From and To. The laboratory field is Spectrolab pressed-powder XRF `Fe` in percent.

For a label from a to b metres and offset d, average `MAGSUS` `Ave_Reading` where `a + d ≤ From < b + d`. Require all 20 positions at 0.1 m spacing, keep signed readings in `10-3 SI` and omit blanks. Rank those means and the iron results separately, averaging tied ranks, then correlate the ranks. For MXR011306 the two sets of `MAGSUS` lines are 14550–14569 and 14520–14539, counting from 1 including headers.

**How I chose the offset.** MNDD0003 stood out during a check for sample mix-ups. I first searched −20 to +20 m in 2 m steps, requiring complete readings at every step. After excluding the two IDs listed in the handheld calibration report, 35 labels with a handheld reading at their nominal depths favoured −4 m. On 41 other labels without one, −4 m improved the correlation from 0.320 to 0.637, but −2 m did better. These samples are interleaved and reuse magnetic readings.

After seeing both groups, I tried whole metres from −20 to +20 (81 or 82 complete labels per offset) and tenths from −5 to +2 (the same 82 throughout). The peak was −3.0 m overall and −3.0 and −2.9 m in the two long runs respectively. At −2.9 m the overall correlation was already 0.961. The search was exploratory. It does not resolve depths to a tenth of a metre.

## Checks against the core

After finding the offset, I checked whether the surface of the core changed height near the eight **shifted** run boundaries in the [2015 HyLogger profile](https://geossdi.dmp.wa.gov.au/NVCLDataServices/downloadscalars.html?logid=17060c3a-1c04-4497-93f0-d46de630f2f&startdepth=0&enddepth=603&outputformat=csv). From 100 m down, discard repeated `StartDepth` positions entirely. In each 0.1 m bin take the median of at least five positive `prof_min` readings. Call 15–33 low and 40–56 high in the scanner’s own units.

Of 1,639 eligible bins within the four runs, 1,518 were low and 97 high at nominal depths. Reading the scan 3 m shallower gave 1,616 low and two high. Most bins overlap. More tellingly, the nearest high-to-low step at each predicted start and low-to-high step at each predicted end, looking within 1 m, gave **227–311, 349–359, 425–491 and 524.8–528.9 m**. These are changes between adjacent bins, not identified saw cuts. Breaks, orientation and later handling can change the profile.

**Two checks point the other way.** All 82 `SAMPLES` comments flag magnetite-rich material. Sum the lengths where the four runs overlap the 8.66 m coded `Mmt` in `GEOLOGY`. The nominal windows cover 8.29 m, compared with only 6.76 m at −3 m. The labelled depths fit the logged selection better even though the individual iron results line up worse.

Handheld iron also fails to confirm the offset. In the [A119779 data ZIP](https://geodocsget.dmirs.wa.gov.au/api/GeoDocsGet?filekey=f3feaf6b-e22a-40d0-acbc-3c90b9249ed6-kjk1l9n6hh09vlousxt418h3fsrw8il8lpa6bmql), take the median positive `mining_fp` iron per window from `XMET_WADG4_ASS2010O.txt`. Exclude MXR011275 and MXR011289, listed in `Calibration Report CMP low.txt`. There are 38 covered labels at zero and 35 at −3 m, but only **16 in common**. On those 16 the correlation with laboratory iron falls from 0.274 to 0.187. A selected spot is not a two-metre sample.

## Prior work

Maximus Resources’ [2009 Narndee report, A84548](https://wamex.dmp.wa.gov.au/Wamex/Search/ReportDetails?ANumber=84548) contains the Canegrass files naming Flinders Mines. [A119779](https://wamex.dmp.wa.gov.au/Wamex/Search/ReportDetails?ANumber=119779) preserves the X-MET work. Credit to the State of Western Australia, Geological Survey of Western Australia, WAMEX and the AuScope National Virtual Core Library. The sources retain their own terms.

[Viking Mines, 30 November 2022, Appendix 1](https://announcements.asx.com.au/asxpdf/20221130/pdf/45j7tqd1z5wvw7.pdf#page=24) reports 16 m from 460 m at 0.55% vanadium pentoxide. The eight original assays at 460–476 m average 0.548125%, which rounds to that figure. Agreement does not independently verify the grade or depths.

## Limitations

The practical question is which sample, if any, represents the `Mmt` layer logged at 491.75–493.07 m (`GEOLOGY` line 1011). It overlaps MXR011305 and MXR011306 on paper but lies beyond the 491 m end in the alternative comparison. The scan drops low again at 491.6–492.2 and 492.4–493.2 m. The X-MET file records two instrument modes at one 493 m spot (lines 655–656), not two separate samples. None of this establishes that the layer went unsampled or tells us its bulk grade.

The decisive check would tie original depth blocks and dated cutting records to bag IDs and dispatch sheets, especially MXR011305–306. A documented reset or a secure match at the nominal depths would change the physical interpretation. A separately documented sample could resolve the layer question even if the relative offset persists. I would not move a published interval on this evidence.

## Reproduce

Run `python3.14 reproduce.py` with network access. No packages, manual preparation or random choices are needed. It checks SHA-256 for the two GeoDocs ZIPs (documents 258540 and 468999, version 1) and the scan CSV retrieved 21 December 2026, about 16 MB total. Expect 239 matched labels, 82 MNDD0003 pairs at both depths, a peak near −3 m, the scan counts above and 16 paired handheld comparisons.
