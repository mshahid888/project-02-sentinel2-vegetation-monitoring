# Speaker Notes — Sentinel-2 Vegetation Monitoring (SpaceGeoAI interview)

Simple notes for a 5-slide, ~4-minute presentation. Say it in your own words —
these are prompts, not a script to memorise. All numbers are from
`outputs/statistics/summary.json` and `outputs/statistics/class_distribution.json`.

## Slide 1 — Title

**Say:** "Good morning. I am Muhammad Shahid Nawaz, a Master's student in
Sustainable International Agriculture at Göttingen and Kassel. Today I will show
you my Sentinel-2 vegetation monitoring project from Sahiwal district in
Pakistan — how greenness changed between March and June 2025, and what I learned
from building it."

**If asked why this project:** "I wanted hands-on experience with real satellite
data — from finding the scenes to producing maps and numbers I can defend. It is
the project closest to what SpaceGeoAI does: turning Earth observation into
something decision-makers can use."

## Slide 2 — Data and method

**Say:** "The data is Sentinel-2 Level-2A — that means atmospherically corrected
surface reflectance, so the numbers are comparable. I used the red band, B04,
and the near-infrared band, B08, at 10 metre pixels. Two dates: 27 March 2025
from Sentinel-2A, and 8 June 2025 from Sentinel-2B. Eight scenes in total —
four map tiles times two dates. I found them through the STAC API and downloaded
them from the AWS open-data archive. Cloud cover was almost zero."

**NDVI in one sentence:** "Healthy green plants reflect a lot of near-infrared
light and absorb red light. NDVI is (NIR minus Red) divided by (NIR plus Red).
It runs from −1 to +1. High means dense green vegetation, low means bare soil
or weak vegetation."

**Masking (say this — it shows care):** "Before calculating anything I masked
clouds, cloud shadows and defective pixels using the Scene Classification Layer.
And I added a second mask: both bands must be above zero, because Sentinel-2
uses zero for no-data, and a zero red band would give a fake NDVI of exactly
1.0 — missing data pretending to be maximum vegetation."

**Pipeline in four steps:** "Find scenes with STAC, download and validate the
bands, calculate NDVI per tile with masking, then mosaic the tiles, clip to the
district boundary and compute the change. Everything in Python — rasterio,
geopandas, NumPy, matplotlib. No QGIS, no Google Earth Engine."

## Slide 3 — March map (27 March 2025)

**Say:** "This is Sahiwal district on 27 March, at the peak of the winter crop
season. Dark green means dense, healthy vegetation. Almost the whole district is
green. Mean NDVI is 0.51, and 44% of the district is high vegetation — NDVI
above 0.60."

**Point at:** the dark green covering most of the district; the colour bar
(−1 pale yellow to +1 dark green); the black district outline.

**Numbers:** mean 0.5139, median 0.5575, high vegetation 44.08%
(32.34% high + 11.74% very high). Valid pixels: 33,398,938.

## Slide 4 — June map (8 June 2025)

**Say:** "Same place, 8 June, after the harvest window. Same colour scale, so
you can compare directly. The district is much paler — far less dark green.
Mean NDVI fell from 0.51 to 0.31, and high vegetation fell from 44% to 7%."

**Numbers:** mean 0.3099, median 0.2750, high vegetation 7.23%
(7.23% high + 0.0% very high). Valid pixels: 33,398,934.
Class shift: bare/very low rose 16.22% → 35.14%; low rose 16.41% → 33.86%;
moderate stayed about the same, 23.29% → 23.76%.

## Slide 5 — Change map (June minus March) + findings

**Say:** "This is the change map — June minus March for every pixel. Red means
greenness dropped, green means it rose, pale yellow means almost no change.
You can see the drop is district-wide, not one field. 68% of pixels decreased,
15% stayed stable, 17% increased. Mean change is −0.20."

**What it means:** "A district-wide greenness drop after the harvest window is
what you expect when winter crops are harvested — fields go from green canopy
to bare soil or stubble. So the maps show the seasonal pattern clearly. For
agriculture, this kind of monitoring shows where vegetation is and how it
changes, without visiting every field. That is the same idea behind insurance
work: satellite data shows what changed on the ground, over a large area,
quickly."

**Limitations — say these before being asked:**
- "This is greenness monitoring only. I cannot say which crop is where — I had
  no crop mask and no ground truth."
- "NDVI change is not yield change. And the data alone cannot prove harvest
  caused the drop — it is consistent with the normal harvest cycle, not proof."
- "The two dates come from two different satellites, Sentinel-2A and
  Sentinel-2B. Their sensors differ slightly, so a tiny part of the change —
  well under 0.01 — could be the instrument, not the ground. I applied no
  cross-sensor harmonisation."
- "Only two dates, so no full seasonal curve. And water pixels stay in the
  statistics, which inflates the bare-soil class a little."

**What I learned:** "Check your data instead of trusting it. Two downloads passed
the file-size check but had corrupt tiles inside — I wrote a validator that reads
every row, and it caught them. And a zero red band fakes NDVI = 1.0, so I added
the NoData mask for that."

## Key statistics — all in one place

- Mean NDVI: 0.5139 → 0.3099 (change −0.204); median 0.5575 → 0.2750
- High vegetation (NDVI ≥ 0.60): 44.08% → 7.23%
- Change: 68.19% decreased (Δ < −0.05), 14.97% stable, 16.83% increased
- Valid pixels: ~33.4 million per date (10 m, EPSG:32643, district polygon GADM 4.1)
- Scenes: 8 (4 MGRS tiles 43RBP/43RBQ/43RCP/43RCQ × 2 dates), cloud ≤ 0.012%
- NDVI classes: <0.20 bare/very low, 0.20–0.40 low, 0.40–0.60 moderate,
  0.60–0.80 high, ≥0.80 very high

## Likely interview questions — honest beginner answers

**"Why Sentinel-2 and not another satellite?"**
"Sentinel-2 is free, open, 10 metre resolution, and revisits every 5 days.
That is enough to see fields. Commercial very-high-resolution data would be
sharper but costs money, and for a district-wide seasonal comparison 10 metres
is the right scale."

**"Why only two dates?"**
"These two dates bracket the Rabi harvest window — peak canopy in late March,
post-harvest in early June. Two dates answer the question I asked: how much did
greenness change across that window. A full seasonal curve would need a denser
time series, and that is the first thing I would add with more time."

**"Is this wheat monitoring?"**
"No. High NDVI means vegetated, not wheat. Without a crop mask or ground truth
I cannot identify any crop. I say this in the project itself — it is vegetation
monitoring, not crop identification."

**"Can you say the harvest caused the drop?"**
"No. The drop is consistent with the normal Rabi harvest cycle, but the data
alone cannot prove the cause. Irrigation timing, fallow fields and other
vegetation also move NDVI. I report the change; I do not claim the cause."

**"March is Sentinel-2A and June is Sentinel-2B — does that matter?"**
"Yes, a little, and I flag it. The two instruments are near-identical by
design, but their red and near-infrared responses differ slightly. Published
comparisons put the effect well under 0.01 in NDVI — small against a change of
−0.20 — but it is not zero, and a like-for-like version would use two dates
from the same satellite."

**"Did you write all the code yourself?"**
"I designed the pipeline and the processing steps, and I verified the results
against the data myself. I used AI tools to write code faster. My independent
coding depth is limited — I am still learning. I can explain every step and
every decision, and I can show you the code."

**"What was the hardest part?"**
"Trusting the downloads. Two files passed the byte-size check but had corrupt
tiles inside. I wrote a validator that reads every strip of every file, and it
caught them. The second hard part was aligning the 20 metre classification
layer to the 10 metre grid without shifting pixels — I used exact-grid
reprojection with nearest-neighbour resampling, never interpolation, because
the layer holds class labels."

**"How does this relate to SIGMA and insurance?"**
"My project is optical change detection between two dates — the same basic idea
as post-event claim checks: compare before and after, and flag where things
changed. For insurance I would add Sentinel-1 radar, because radar sees
through clouds and at night, which matters after floods and storms. And I would
add a map of insured assets, so change is measured per asset, not per district.
That is a proposal, not something I have built — I want to be clear about that."

**"What would you do next?"**
"Three things: a denser time series through the season, a crop mask or
ground-truth points so I can talk about crops honestly, and validation against
district-level statistics. Each is a separate, explicit step — not something
this project claims."

**"Why no Google Earth Engine or QGIS?"**
"I wanted full control of every step — alignment, masking, merging, clipping.
Earth Engine would have hidden the processing chain behind its API. Python
only: rasterio, geopandas, NumPy, matplotlib."
