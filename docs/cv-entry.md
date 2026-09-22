# Factual CV entry — Project 2

**Sentinel-2 Based Agricultural Vegetation Monitoring, Sahiwal District (Pakistan)** — 2026

- Built a Python pipeline (rasterio, geopandas, NumPy, Matplotlib; no QGIS/GEE) that
  downloads, validates, and processes Sentinel-2 Level-2A imagery over Sahiwal district.
- Processed 8 scenes (4 MGRS tiles × 27 March and 8 June 2025, Sentinel-2A/B),
  computing per-tile NDVI with SCL masking (clouds, shadows, defective pixels excluded),
  nearest-neighbour SCL-to-10 m grid alignment, and explicit Sentinel-2 band-NoData
  masking (DN 0 in either band) — which the 20 m SCL layer cannot catch on its own and
  which otherwise yields spurious NDVI values of exactly ±1.
- Verified the reflectance convention against the data rather than assuming it: the AWS
  `sentinel-cogs` archive publishes BOA-offset-applied reflectance, so the DN ratio is
  valid here, while the same code against a non-harmonised baseline-04.00+ source would
  need the −1000 offset removed first (an additive offset does not cancel in a
  normalised difference).
- Produced district-clipped NDVI mosaics (EPSG:32643, 10 m, 3,340 km², 33.4M valid
  pixels per date), a June-minus-March change map, class distributions, and
  publication maps: mean NDVI fell from 0.514 (March) to 0.310 (June), with 68.2%
  of pixels decreasing (Δ < −0.05).
- Wrote a full-read raw-data validator that caught two truncated downloads byte-size
  checks missed; fixed a resume-corruption bug in the chunked HTTP downloader.
- Full provenance: scene IDs, STAC queries, and reproduction recipe documented;
  limitations stated explicitly (vegetation monitoring only — no crop identification
  or yield claims).
