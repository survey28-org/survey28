---
{
  "title": "Gold rose again at the bottom of a Waldron’s Hill drill hole",
  "claim": "The last three samples in RB0055 returned 868, 258 and 199 ppb gold. In the other 82 holes in the 2008 EL23883 file, no three consecutive samples at any depth all reached 199 ppb. The drilling method leaves open whether the gold came from that depth.",
  "author": "lheitman0",
  "category": "Geochemistry",
  "kind": "Historical comparison",
  "resource": "Gold",
  "region": "Waldron’s Hill, Northern Territory, Australia",
  "sensitive": false,
  "pythonVersion": "3.13",
  "figureCaption": "Gold down RB0055 and the lowest of the final three assays in each of 80 holes sampled to recorded depth. Original comparison from Newmont Tanami, CR2008-0620, EL23883. Depth is downhole, not true width.",
  "sources": [
    "https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/5078097f-e753-4cca-ba47-6f7eaad3fc24/content",
    "https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/905f34fc-2866-426d-9086-034246b8279d/content",
    "https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/19b6dad6-0f0d-43fc-9bff-67a7e5f79cc5/content"
  ]
}
---

## Evidence

The largest gold assay in NEWT16RB0055 was near the surface: 9,570 parts per billion (ppb) from 4 to 8 m. From 16 to 36 m, five consecutive samples fell in a narrow range of 61–90 ppb. Then gold rose again. The hole ended at 50 m.

| Sample | Downhole interval | Gold (ppb) |
| --- | --- | ---: |
| T25459 | 36–40 m | 161 |
| T25460 | 40–44 m | 868 |
| T25461 | 44–48 m | 258 |
| T25462 | 48–50 m | 199 |

Was the 868 ppb result just one high reading? I took the **lowest** of the last three assays in each hole. A single high value cannot lift that minimum. Of 80 holes sampled to their recorded depth, RB0055 had the highest minimum at 199 ppb. RB0050 and RB0054 tied for second at 29 ppb.

I then let every other hole compete with its best three consecutive samples **anywhere** in the hole. Across 901 overlapping runs, the highest minimum was 116 ppb: RB0044 returned 526, 116 and 133 ppb from 4 to 16 m. This comparison includes three holes missing their final metres. It excludes all of RB0055, including its shallow peak.

## Method

I used Newmont Tanami’s [2008 data archive](https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/5078097f-e753-4cca-ba47-6f7eaad3fc24/content), only the `EL23883` files. I joined `A_01` collar depths to `A_05` sample intervals by hole ID. I kept `Preferred_Interval = Y`, sorted by depth and checked that adjacent intervals met without gaps or overlaps. This gave 1,078 samples in 83 holes. I checked gold against `A_03` by sample ID, hole and interval, converting ppm to ppb. The two tables describe the same samples, not independent assays. A value of −0.001 ppm denotes less than 1 ppb, not negative gold.

RB0075, RB0079 and RB0080 lacked the last 1, 1 and 9 m respectively, so I excluded them from the bottom comparison. The last three composites in the other holes covered 9–12 m. Taking every composite overlapping the final 10 m instead gave the same top two values, 199 and 29 ppb. Neither comparison averages grades or assumes uniform gold within a sample.

## Prior work

Newmont drilled the holes and reported the assays. Its [2008 report, §6.1](https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/905f34fc-2866-426d-9086-034246b8279d/content#page=9) describes collecting composite samples from ground piles after rotary air blast drilling. The [2009 report, Table 2](https://geoscience.nt.gov.au/gemis/server/api/core/bitstreams/19b6dad6-0f0d-43fc-9bff-67a7e5f79cc5/content#page=11) lists a 1 m resample at 39–40 m. That metre belongs to the preceding composite, not the 868 ppb sample. The comparison here uses the original composites throughout.

## Limitations

I chose the hole and the three-sample comparison after seeing the profile. The runs overlap and are not independent trials. This is a description of one campaign, not a test of how well the method predicts gold elsewhere.

Gold-bearing material from higher in the hole could have mixed with deeper chips. Agreement between tables cannot resolve that. The most useful check would be an independently sampled nearby hole with reliable depth control. The results do not establish a second mineralized body, its width or continuity below 50 m.

## Reproduce

Run `python3.13 reproduce.py` with network access. The script downloads the NT Geological Survey’s CR2008-0620 ZIP and checks its SHA-256 against the copy retrieved on 21 December 2026. No packages or manual preparation are needed. Expect 83 holes, 1,078 samples, 80 complete endings and 901 comparison runs. The original reports and data remain subject to their source terms.
