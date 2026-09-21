# Methodology — Sentinel-2 Based Agricultural Vegetation Monitoring, Sahiwal District

## 1. Objective
Quantify and map vegetation condition across Sahiwal District (Punjab, Pakistan)
at two phenologically meaningful dates — peak Rabi season (27 March 2025) and
post-harvest (8 June 2025) — using Sentinel-2 NDVI, and map the spatial pattern
of NDVI change between them.

## 2. Study area
- Sahiwal District, Punjab, Pakistan.
- Boundary: GADM 4.1, level 3, `NAME_3='Sahiwal'` (under old `NAME_2='Multan'`
  division), `GID_3=PAK.7.6.5_1`, EPSG:4326.
- Note: GADM 4.1 Pakistan level-2 still uses the pre-2008 division structure
  (8 units, no Sahiwal), so level 3 was required to obtain the district polygon.
- Bounding box: 72.3991–73.3544°E, 30.1688–30.927°N; computed polygon area 3,339.9 km².

## 3. Satellite data
- Source: Copernicus Sentinel-2 MSI, Level-2A (atmospherically corrected surface
  reflectance via Sen2Cor), accessed as Cloud-Optimized GeoTIFFs from the AWS
  Open Data `sentinel-cogs` archive through the Earth Search STAC API
  (`https://earth-search.aws.element84.com/v1`, collection `sentinel-2-l2a`).
- Date 1 (peak Rabi): **2025-03-27**, Sentinel-2A. Items:
  `S2A_43RBP_20250327_0_L2A`, `S2A_43RBQ_20250327_0_L2A`,
  `S2A_43RCP_20250327_1_L2A`, `S2A_43RCQ_20250327_1_L2A`. Cloud cover 0.00–0.01%.
- Date 2 (post-harvest): **2025-06-08**, Sentinel-2B. Items:
  `S2B_43RBP_20250608_0_L2A`, `S2B_43RBQ_20250608_0_L2A`,
  `S2B_43RCP_20250608_0_L2A`, `S2B_43RCQ_20250608_0_L2A`. Cloud cover 0.00–0.01%.
- The four MGRS tiles (43RBP, 43RBQ, 43RCP, 43RCQ) jointly cover the district.
- CRS of delivered products: EPSG:32643 (UTM zone 43N). All analysis kept in
  this native CRS; no reprojection was performed.

## 4. Bands used
| Band | Description | Native resolution |
|------|-------------|-------------------|
| B04 | Red (~665 nm) | 10 m |
| B08 | Near-infrared (~842 nm) | 10 m |
| SCL | Scene Classification Layer | 20 m |

No other bands were downloaded or processed.

## 5. Data retrieval (implementation note)
All 24 band files (8 scenes × B04, B08, SCL) were downloaded in full as
local working copies into `data/raw/`. Direct windowed reads of the remote
COGs through the sandbox egress proxy proved unreliable (truncated
responses), so a custom chunked downloader (`scripts/chunked_download.py`)
fetches each file with HTTP range requests and automatic resume. A corruption
bug in the first downloader version was fixed during this project: when a
server ignored a nonzero Range request and returned HTTP 200, the full
response was appended to the partial file instead of restarting it. The
fixed version restarts in write mode when this happens and verifies the
full-response body length against the known remote size. All downloads were
then validated independently by `scripts/validate_raw.py`, which reads every
2048-row strip of every TIFF (byte-size match alone is not sufficient — two
files passed size checks with corrupted tiles during development). The raw
downloads are excluded from git but fully regenerable from
`data/raw/download_list.tsv` plus the chunked downloader. See
`data/README.md`.

## 6. SCL masking
SCL classes kept: **2** (dark-area pixels), **4** (vegetation), **5** (bare soil),
**6** (water), **7** (unclassified).
SCL classes excluded: **0** (no data), **1** (saturated/defective), **3** (cloud
shadow), **8** (cloud, medium probability), **9** (cloud, high probability),
**10** (cirrus), **11** (snow).
Rationale: both scenes are essentially cloud-free (≤0.01% scene cloud cover),
but masking was still applied so that any residual cloud shadow, haze or
defective pixels cannot contaminate NDVI. Class 2 was kept because the study
area is flat agricultural plain where topographic shadow is negligible, and
overmasking would needlessly discard valid pixels.

## 7. SCL-to-10 m alignment
SCL is delivered at 20 m while B04/B08 are 10 m. Before processing, the
affine transforms of every file were checked: the 20 m SCL grid is an exact
2× coarser, origin-aligned subset of the 10 m grid (checked per file,
`aligned` flag in `data/tiles/processing_log.json`). Alignment was done by
reprojecting the native 20 m SCL onto the exact 10 m B04/B08 window grid
with `rasterio.warp.reproject` using `Resampling.nearest`, where the
destination shape, transform, and CRS were taken from the B04/B08 window
itself — so no off-by-one shift is possible regardless of where the window
starts. Nearest-neighbour resampling was used because SCL is categorical
data: interpolating class labels would be methodologically wrong.

## 8. NDVI calculation
Per tile and per date, on the AOI-clipped window:

```
NDVI = (B08 − B04) / (B08 + B04)
```

- Computed in float32 from the L2A uint16 reflectances (scale factor cancels
  in the ratio, so no rescaling was needed).
- Pixels with B08+B04 = 0 → NoData; SCL-masked pixels → NoData (-9999).
- Valid NDVI range asserted to lie within [-1, 1] for every tile.

## 9. Mosaicking and district clip
- The four per-tile NDVI rasters of each date were mosaicked with
  `rasterio.merge` (identical CRS/grid, so a direct merge; tiny inter-tile
  overlaps resolved by the merge default).
- The mosaic was then clipped to the exact Sahiwal district polygon
  (`rasterio.mask`, crop=True).
- Final rasters: `outputs/rasters/ndvi_2025-03-27_sahiwal.tif`,
  `outputs/rasters/ndvi_2025-06-08_sahiwal.tif` (float32, EPSG:32643, 10 m).

## 10. Temporal difference
```
NDVI change = NDVI(June 2025) − NDVI(March 2025)
```
computed only over mutually valid pixels (valid in both dates). Positive =
NDVI increased; negative = NDVI decreased; near zero = little change.
Output: `outputs/rasters/ndvi_diff_2025-06-08_minus_2025-03-27.tif`.
This is a vegetation-index difference, not a yield or productivity map.

## 11. NDVI classification
(Thresholds set after inspecting the actual NDVI distributions — see
`outputs/statistics/summary.json`. The classes are interpretive vegetation-
condition categories, not validated crop-specific thresholds.)

| Class | NDVI range | Interpretation |
|-------|-----------|----------------|
| Bare / very low vegetation | < 0.20 | bare soil, fallow, built-up, water |
| Low vegetation | 0.20 – 0.40 | sparse vegetation |
| Moderate vegetation | 0.40 – 0.60 | moderate canopy |
| High vegetation | 0.60 – 0.80 | dense canopy |
| Very high vegetation | ≥ 0.80 | very dense canopy |

## 12. Statistics
Per date and for the difference: n valid pixels, valid-pixel %, min, max,
mean, median, standard deviation, and class distribution. Computed over the
district polygon with SCL-masked pixels excluded (documented per table).

## 13. Software
Python 3.12, rasterio 1.5.1, geopandas 1.1.4, pystac-client 0.9.0, numpy,
matplotlib — see `requirements.txt`. No QGIS, no Google Earth Engine, no deep
learning was used in this project.
