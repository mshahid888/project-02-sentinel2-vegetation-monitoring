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
  Within each date all four scenes come from the same datatake (acquisition
  times span ~30 s), so there is no multi-orbit mixing inside either mosaic.
- **The two dates come from different satellites** — March from Sentinel-2A,
  June from Sentinel-2B. See `limitations.md` for what that means for the
  difference map.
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
All 24 band files (8 scenes × B04, B08, SCL) were downloaded in full as local
working copies into `data/raw/`. Two interchangeable downloaders are provided,
both driven by `data/stac_manifest.json` so they always fetch the same eight
scenes: `scripts/download_raw.py` (one `curl` per file) and
`scripts/chunked_download.py` (HTTP Range requests in 20 MB chunks with
automatic resume, for links that drop long transfers).

The chunked downloader handles one failure mode explicitly: if a server ignores
a nonzero `Range` request and replies HTTP 200 with the whole body, appending
that body to an already-partial file would corrupt it into partial + full.
It therefore restarts the file in write mode in that case and verifies the
full-response length against the known remote size.

All downloads are then validated independently by `scripts/validate_raw.py`,
which reads every 2048-row strip of every TIFF. A byte-size match alone is not
sufficient: a truncated or partially corrupt GeoTIFF opens successfully and only
fails when its tiles are actually read. The raw downloads are excluded from git
but fully regenerable — see `data/README.md`.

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

Because cloud cover is ~0.01%, the SCL mask removes almost nothing in practice:
the March and June valid-pixel sets differ by only 4 pixels out of 33.4 million.
The masking step is therefore a correctness safeguard here, not a step that
materially shaped the result — stated plainly so the numbers are not read as
evidence of heavy cloud screening.

### Band NoData (added alongside the SCL mask)
Sentinel-2 L2A uses **DN 0 as the band NoData value** (declared as
`raster:bands.nodata = 0` on the STAC assets), so a pixel is only accepted when
**both B04 > 0 and B08 > 0**. The SCL mask does not catch these on its own: SCL
is 20 m, so a 10 m pixel with zero reflectance can sit inside a 20 m SCL cell
labelled vegetation or bare soil and pass through. Such a pixel evaluates to
NDVI = exactly 1.0 (if red is 0) or −1.0 (if NIR is 0), which is an artefact of
missing data, not a measurement. `scripts/process_ndvi.py` asserts that no
value reaches those endpoints after masking, and records the number of pixels
dropped per tile in `data/tiles/processing_log.json`.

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

- Computed in float32 directly from the stored uint16 digital numbers.

  **Why that is valid for this archive specifically.** Sentinel-2 processing
  baseline 04.00 and later apply a `BOA_ADD_OFFSET` of −1000 to the stored DN,
  so in general reflectance is `DN × 0.0001 − 0.1` and NDVI must be computed
  from offset-corrected reflectance. An *additive* offset does **not** cancel in
  a normalised difference: with offset `c`, `(N−R)/(N+R+2c) ≠ (N−R)/(N+R)`. Only
  the multiplicative 0.0001 scale factor cancels.

  These scenes are baseline 05.11, but the AWS Earth Search `sentinel-cogs`
  archive publishes the imagery with the BOA offset **already applied** — its
  STAC items carry `earthsearch:boa_offset_applied = true`. The stored DN are
  therefore offset-corrected already, reflectance is `DN × 0.0001` with no
  additive term, and the scale factor alone cancels in the ratio, so the DN
  ratio is the correct NDVI.

  This was checked against the data rather than assumed. Subtracting a further
  −1000 from these DN gives negative red reflectance over SCL-vegetation pixels
  (median red DN 710 → −2.9 %), which is physically impossible; reading them
  as-is gives red 7.1 % / NIR 32.4 % over vegetation and red 15.2 % / NIR 28.7 %
  over bare soil — both textbook values.

  **The catalogue metadata declares an offset anyway.** The `raster:bands`
  metadata of these items still declares `scale 0.0001` and `offset −0.1` (for
  example on the red (B04) asset of all eight pinned items), and Earth Search's
  documentation says a non-zero `raster:bands.offset` should be applied. For
  these scenes that declaration does not match the pixel values: in an overview
  of the red band of `S2A_43RBP_20250327_0_L2A`, 41.6 % of valid pixels have
  DN < 1000, which a further −0.1 offset would turn into negative reflectance.
  The imagery therefore already has the offset removed, and
  `scripts/process_ndvi.py` correctly uses the scaled values without applying
  another −0.1 correction.

  **This is a property of this archive, not a general rule.** The same code
  pointed at raw `.SAFE` products or the Copernicus Data Space at baseline
  ≥ 04.00 would produce systematically wrong NDVI. Anyone reusing
  `scripts/process_ndvi.py` against another source must establish whether the
  offset has already been applied, and subtract it before the ratio if not.
  As shown above, the declared `raster:bands.offset` alone is not a reliable
  indicator; check the pixel values.
- Pixels with B08+B04 = 0 → NoData; pixels with B04 = 0 or B08 = 0 (band
  NoData) → NoData; SCL-masked pixels → NoData (-9999).
- Valid NDVI range asserted to lie within [-1, 1] for every tile, and asserted
  to exclude the degenerate ±1 endpoints that a zero band would produce.

## 9. Mosaicking and district clip
- The four per-tile NDVI rasters of each date were mosaicked with
  `rasterio.merge` (identical CRS and grid, so a direct merge). Adjacent
  Sentinel-2 MGRS tiles overlap by several kilometres, not trivially; in the
  overlap `rasterio.merge`'s default "first" rule keeps the first non-NoData
  value encountered. Because the overlapping tiles are from the same datatake
  and the same orbit, the competing values are near-identical, so the choice of
  rule is immaterial here.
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
