# Limitations — read this before citing any number from this project

## What this project is
Vegetation **greenness monitoring** (NDVI) over Sahiwal district at two dates.
Nothing more.

## What it is NOT
1. **Not crop identification.** High NDVI pixels are *vegetated* pixels, not
   wheat pixels. No crop mask or ground-truth data was used, so no statement
   anywhere in this project identifies a crop type.
2. **Not a yield or productivity analysis.** The June-minus-March NDVI
   difference measures change in observed greenness between two dates. It does
   not measure yield change, biomass change, or farm performance. Seasonal
   harvest, irrigation timing, fallow fields and non-crop vegetation all move
   NDVI.
3. **Not causal.** A drop in NDVI after March is consistent with the normal
   Rabi harvest cycle in Punjab, but the data alone cannot attribute change to
   harvest vs. any other cause.
4. **Not management advice.** No fertilizer, irrigation or sowing
   recommendation follows from these maps.

## Methodological limits
- **The two dates are from different satellites (cross-sensor comparison).**
  27 March 2025 is Sentinel-2**A**; 8 June 2025 is Sentinel-2**B**. The two
  MSI instruments are near-identical by design but not identical: their
  spectral response functions differ slightly in the red and NIR bands, which
  introduces a small systematic offset between S2A- and S2B-derived NDVI
  (generally well under 0.01 in published inter-comparisons — small relative to
  the −0.204 mean change measured here, but not zero). No cross-sensor
  harmonisation was applied. Part of the measured difference is therefore
  instrument-related rather than surface-related, and a like-for-like
  comparison would use two dates from the same satellite.
- **Water is kept in the statistics.** SCL class 6 (water) is retained, so
  canals, ponds and flooded fields contribute their strongly negative NDVI to
  the district statistics and inflate the "bare / very low vegetation" class.
  This is a deliberate choice — the alternative removes real surface area from
  a district-wide summary — but it means the class percentages are for *all
  land and water inside the district*, not for vegetated surfaces only.
- **Cloud masking was barely exercised.** Scene cloud cover is 0.001–0.012%, so
  the SCL mask removes almost nothing: the March and June valid sets differ by
  4 pixels out of 33.4 million. The masking code is correct and applied, but
  these particular scenes did not test it.
- **Two dates only.** A full seasonal curve would need a denser time series;
  two snapshots cannot separate phenology from inter-annual or within-season
  variability.
- **SCL masking is conservative.** Keeping only SCL classes {2,4,5,6,7}
  discards cloud shadows, saturated and defective pixels. Residual haze or
  misclassified pixels can still leak through; scene-level cloud cover was
  ~0.01% but masking was applied regardless. The Sentinel-2 band NoData value
  (DN 0) is masked separately, because a 20 m SCL class cannot reliably exclude
  a 10 m pixel with zero reflectance.
- **Reflectance scaling depends on the archive used.** NDVI is computed from the
  stored digital numbers, which is correct *because* the AWS `sentinel-cogs`
  archive publishes BOA-offset-applied reflectance
  (`earthsearch:boa_offset_applied = true`). For baseline ≥ 04.00 products from
  sources that have *not* applied it, the −1000 additive offset must be removed
  before the ratio — an additive offset does not cancel in a normalised
  difference. See `methodology.md` §8.
- **10 m pixels mix land covers.** Field boundaries, roads, trees and
  buildings inside a pixel all contribute to its NDVI (mixed-pixel effect).
- **No atmospheric uncertainty propagation.** L2A surface reflectance is used
  as provided; no per-pixel uncertainty is carried into the statistics.
- **NDVI saturates** in dense canopies (~0.8+); differences among highly
  vegetated pixels are compressed.
- **Boundary vintage.** GADM 4.1 district geometry; administrative boundaries
  can change.

## Reproducibility notes
- Raw imagery (~3.8 GB) is intentionally excluded from version control;
  see `data_sources.md` for the exact retrieval recipe.
- The 20 m SCL band is resampled with nearest-neighbour only
  (`rasterio.warp.reproject`), because it is categorical — any interpolation
  would invent class labels.
- All processing is local Python (rasterio/geopandas/numpy). No QGIS or
  Google Earth Engine was used in this project, and neither is claimed.
- The three output NDVI rasters are ~120 MB each and are stored with Git LFS.
  A clone without `git lfs pull` gets 134-byte pointer files, and the notebook
  will fail until the real files are fetched.
