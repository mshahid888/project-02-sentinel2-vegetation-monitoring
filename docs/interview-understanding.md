# Interview Understanding — Sentinel-2 Vegetation Monitoring, Sahiwal

A question/answer brief for talking about this project honestly and confidently.

## What is this project?

I monitored vegetation greenness (NDVI) across Sahiwal District, Punjab,
Pakistan, at two Sentinel-2 dates in 2025: 27 March (peak Rabi season canopy)
and 8 June (post-harvest). I produced per-date NDVI mosaics, a change map,
statistics, and publication maps — all in Python, from real open data.

## Why these two dates?

They bracket the Rabi harvest window in Punjab. Late March is peak canopy for
winter crops; early June is post-harvest. The point is to map the spatial
pattern of greenness change between a vegetated season and a largely
non-vegetated one — not to identify crops or estimate yield.

## What data did you use, and why?

- **Sentinel-2 Level-2A** (atmospherically corrected surface reflectance):
  red (B04) and NIR (B08) at 10 m for NDVI, plus the Scene Classification
  Layer (SCL) at 20 m for masking.
- Source: AWS Open Data `sentinel-s2-l2a-cogs` archive, discovered through
  the Earth Search STAC API (`sentinel-2-l2a` collection).
- 4 MGRS tiles × 2 dates = 8 scenes. All had essentially zero cloud cover
  (≤0.012%), so residual masking still applied but little was excluded.

## Why not Google Earth Engine or QGIS?

This project was deliberately Python-only: rasterio, geopandas, numpy,
matplotlib. GEE would have hidden the processing chain behind its API; I
wanted full control and reproducibility of every step (alignment, masking,
merging, clipping). Don't claim QGIS/GEE on the CV — they were not used.

## How did you handle the 20 m SCL vs 10 m bands?

SCL is categorical (class labels), so it must never be interpolated. I
verified per file that the 20 m grid is an exact 2× origin-aligned subset of
the 10 m grid, then used `rasterio.warp.reproject` with nearest-neighbour
resampling, with the destination shape/transform/CRS taken from the exact
B04/B08 window — so no off-by-one pixel shift is possible.

## What masking did you apply, and why?

Kept SCL classes 2 (dark area), 4 (vegetation), 5 (bare soil), 6 (water),
7 (unclassified); excluded 0 (no data), 1 (saturated/defective), 3 (cloud
shadow), 8/9 (clouds), 10 (cirrus), 11 (snow). Even though scenes were
cloud-free, masking guarantees no cloud shadow or defective pixel contaminates
NDVI.

## How did you download 24 large files reliably?

A custom chunked downloader with HTTP range requests and resume. I found and
fixed a real bug in it: when a server ignores a nonzero Range request and
returns HTTP 200, the full response was appended to the partial file,
producing a file with correct byte size but corrupted internal tiles. Byte-size
checks pass on such files — so I wrote a validator that reads every 2048-row
strip of every TIFF (`validate_raw.py`), which caught two corrupt files that
were then re-downloaded.

## What did you find?

- March mean NDVI 0.514; June mean 0.310; mean change −0.204.
- 68.19% of district pixels decreased (Δ < −0.05), 14.97% stable, 16.83%
  increased.
- High-vegetation pixels (NDVI ≥ 0.60) fell from 44.08% to 7.23%.

## What do these numbers mean — and what do they NOT mean?

They measure greenness change between two dates. A large-scale drop is
consistent with the normal Rabi harvest cycle in Punjab, but the data alone
cannot prove harvest caused it, and NDVI change is not yield change. High-NDVI
pixels are vegetated pixels — without crop masks or ground truth, I cannot
say they are wheat, rice, or anything else. Say this explicitly; interviewers
in this field will test exactly this boundary.

## What were the hardest technical decisions?

1. **Trusting size checks.** Two files passed byte-size validation with
   corrupt tiles inside — full raster reads are the only real integrity check.
2. **SCL alignment.** The naive approach (2× pixel replication by hand) risks
   off-by-one shifts on odd windows; exact-grid reprojection eliminates the
   risk regardless of window origin.
3. **Boundary handling.** The district polygon had to be reprojected from
   EPSG:4326 to EPSG:32643 before masking — masking with raw-degree geometry
   against a UTM raster silently clips the wrong area. (GADM 4.1 Pakistan
   level-2 still uses the old division structure, so level 3 was required to
   get the district polygon at all.)

## What would you do next if you had more time?

Add a denser time series (monthly composites through the Rabi and Kharif
seasons), bring in a crop mask or ground-truth points for crop-specific
analysis, and validate NDVI statistics against district-level statistics.
Each of those is a separate, explicit scope — not something this project
claims.
