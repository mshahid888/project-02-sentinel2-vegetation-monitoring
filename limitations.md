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
- **Two dates only.** A full seasonal curve would need a denser time series;
  two snapshots cannot separate phenology from inter-annual or within-season
  variability.
- **SCL masking is conservative.** Keeping only SCL classes {2,4,5,6,7}
  discards cloud shadows, saturated and defective pixels. Residual haze or
  misclassified pixels can still leak through; scene-level cloud cover was
  ~0.01% but masking was applied regardless.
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
