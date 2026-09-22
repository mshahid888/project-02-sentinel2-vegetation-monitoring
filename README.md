# Sentinel-2 Based Agricultural Vegetation Monitoring — Sahiwal District, Pakistan

Vegetation greenness (NDVI) monitoring over Sahiwal District, Punjab, Pakistan,
at two dates bracketing the 2025 Rabi harvest window: **27 March 2025**
(peak-season canopy, Sentinel-2A) and **8 June 2025** (post-harvest, Sentinel-2B).

This project measures vegetation condition and its change between the two
dates. It is **not** crop identification (no crop masks or ground truth were
used) and **not** a yield or productivity analysis. See `limitations.md`
before citing any number.

## Results (from real data, `outputs/statistics/summary.json`)

| Metric | 27 March 2025 | 8 June 2025 |
|--------|---------------|-------------|
| Mean NDVI | 0.5139 | 0.3099 |
| Median NDVI | 0.5575 | 0.2750 |
| Std NDVI | 0.2453 | 0.1740 |
| Valid pixels | 33,398,938 (100% of district polygon) | 33,398,934 (100%) |

NDVI change (June − March): **mean −0.204, median −0.224, std 0.30**;
68.19% of district pixels decreased (Δ < −0.05), 14.97% stable (|Δ| ≤ 0.05),
16.83% increased (Δ > 0.05). Pixels with high vegetation (NDVI ≥ 0.60) fell
from 44.08% (March) to 7.23% (June).

## Outputs

- `outputs/rasters/ndvi_2025-03-27_sahiwal.tif` — March NDVI, float32, EPSG:32643, 10 m
- `outputs/rasters/ndvi_2025-06-08_sahiwal.tif` — June NDVI, float32, EPSG:32643, 10 m
- `outputs/rasters/ndvi_diff_2025-06-08_minus_2025-03-27.tif` — June − March
- `outputs/maps/*.png` — publication maps with titles, legends, attribution
- `outputs/statistics/summary.json`, `class_distribution.json`
- `data/tiles/processing_log.json` — per-tile QA record (SCL kept %, band-NoData
  pixels dropped, per-tile NDVI stats)

## Method (short version)

1. Scene discovery via Earth Search STAC API, collection `sentinel-2-l2a`
   (`scripts/fetch_manifest.py` → `data/stac_manifest.json`). 8 scenes, 4 MGRS
   tiles (43RBP/43RBQ/43RCP/43RCQ) × 2 dates, scene cloud cover ≤ 0.012%.
2. Full download of B04, B08 (10 m) + SCL (20 m) for every scene with a
   resume-capable chunked downloader; every file fully validated
   (`scripts/chunked_download.py`, `scripts/validate_raw.py`).
3. Per-tile NDVI = (B08 − B04) / (B08 + B04) with two masks: SCL classes
   (keep 2,4,5,6,7; exclude clouds/shadows/defective/invalid) **and** the
   Sentinel-2 band NoData value (require B04 > 0 and B08 > 0, since L2A uses
   DN 0 for no data and a zero red band would yield a spurious NDVI of exactly
   1.0). The 20 m SCL is reprojected onto the exact 10 m window grid with
   nearest-neighbour resampling — never interpolated, since it is categorical
   (`scripts/process_ndvi.py`).
4. Mosaicking of the 4 tiles per date, clipping to the GADM 4.1 district
   polygon reprojected to EPSG:32643, and the June-minus-March difference
   (`scripts/mosaic_ndvi.py`).
5. Statistics and maps (`scripts/class_distribution.py`, `scripts/render_maps.py`).

Full methodology: `methodology.md`. Data provenance: `data_sources.md`.
Known limitations: `limitations.md`.

## Reproduce

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/fetch_manifest.py     # query STAC -> data/stac_manifest.json
                                     #            + data/sahiwal_boundary.geojson
python scripts/download_raw.py       # 24 band files (~3.8 GB) -> data/raw/
python scripts/validate_raw.py       # full-read validation of all 24 files
python scripts/process_ndvi.py       # per-tile NDVI -> data/tiles/
python scripts/mosaic_ndvi.py        # mosaics, clip, difference, summary.json
python scripts/class_distribution.py # class + change distributions
python scripts/render_maps.py        # the three PNG maps
```

Every step after `fetch_manifest.py` reads `data/stac_manifest.json`, so the
download and the processing always refer to the same eight scenes.

If the network drops long transfers, substitute
`python scripts/chunked_download.py` for `download_raw.py`: it reads the same
manifest but fetches each file in resumable 20 MB HTTP Range chunks, so an
interruption costs one chunk instead of the whole file. The two are
interchangeable and can finish each other's partial downloads.

Raw imagery (~3.8 GB) is not stored in git; it regenerates from the recipe
above. `data/stac_manifest.json` and `data/sahiwal_boundary.geojson` **are** in
the repository, so the pipeline's scene list and study-area polygon travel with
it. The notebook `notebooks/01_ndvi_overview.ipynb` re-derives the headline
statistics from the output rasters and asserts they match
`outputs/statistics/summary.json`.

## Stack

Python 3.12 · rasterio · geopandas · pystac-client · numpy · matplotlib.
No QGIS, no Google Earth Engine, no deep learning — none is claimed.

## Attribution

Contains modified Copernicus Sentinel data (2025), processed by the author.
District boundary: GADM 4.1 (`NAME_3 = Sahiwal`, `GID_3 = PAK.7.6.5_1`).
