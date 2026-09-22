# Data sources

## Study area boundary
- **GADM 4.1**, administrative level 3, `NAME_3 = Sahiwal`, `GID_3 = PAK.7.6.5_1`
  (under GADM's older `NAME_2 = Multan` division structure).
- Native CRS: EPSG:4326. Reprojected to EPSG:32643 (UTM zone 43N) for all
  raster work; clipping uses the reprojected polygon, never raw degrees.
- Stored at `data/sahiwal_boundary.geojson`.

## Satellite imagery
- **Sentinel-2 Level-2A** (atmospherically corrected surface reflectance),
  accessed as Cloud-Optimized GeoTIFFs from the **AWS Open Data
  `sentinel-s2-l2a-cogs` archive** (`sentinel-cogs.s3.us-west-2.amazonaws.com`),
  discovered via the **Earth Search STAC API**, collection `sentinel-2-l2a`.
- Scene selection (recorded in `data/stac_manifest.json`):
  - 2025-03-27 — Sentinel-2A, MGRS tiles 43RBP / 43RBQ / 43RCP / 43RCQ
    (scene cloud cover 0.0004–0.0108%)
  - 2025-06-08 — Sentinel-2B, same four tiles
    (scene cloud cover 0.0012–0.0122%)
  - Chosen to bracket the Rabi harvest window in Punjab: peak-season canopy
    (late March) vs post-harvest (early June).
- Bands used per scene: **B04** (red, 10 m), **B08** (NIR, 10 m),
  **SCL** (scene classification, 20 m, nearest-neighbour only — categorical).

## Retrieval reproducibility
Raw scenes are **not** stored in the repository (~3.8 GB). To reproduce:
1. `python scripts/fetch_manifest.py` — re-queries the STAC API and
   rewrites `data/stac_manifest.json` (asset URLs included).
2. `python scripts/download_raw.py` — downloads all 24 band files into
   `data/raw/`, driven by the manifest from step 1. On links that drop long
   transfers use `python scripts/chunked_download.py` instead: same manifest,
   but resumable 20 MB HTTP Range chunks with byte-size verification against
   the server. The two are interchangeable.
3. `python scripts/validate_raw.py` — opens every file with rasterio and
   reads it fully; any truncated/misaligned file fails loudly instead of
   silently corrupting results.

## Derived products
- Per-tile NDVI GeoTIFFs (`data/tiles/`, intermediate, git-ignored).
- `outputs/rasters/ndvi_2025-03-27_sahiwal.tif`
- `outputs/rasters/ndvi_2025-06-08_sahiwal.tif`
- `outputs/rasters/ndvi_diff_2025-06-08_minus_2025-03-27.tif` (June − March)
- `outputs/statistics/summary.json`
- PNG maps in `outputs/maps/`.

## Attribution
- Contains modified Copernicus Sentinel data (2025), processed by the author.
- Boundary: GADM (https://gadm.org), version 4.1.
