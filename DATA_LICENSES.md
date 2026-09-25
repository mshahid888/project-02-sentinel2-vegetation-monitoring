# Licensing scope and third-party data

This file was split out of `LICENSE` so that `LICENSE` contains only the
standard MIT licence text. Its content is unchanged apart from headings and
references to "the MIT licence above", which now point to `LICENSE`.

## Scope of the MIT licence

The MIT licence in `LICENSE` covers ONLY the material authored in this repository:

  - the source code (scripts/, notebooks/ where present)
  - the documentation and text files written for this project
  - the figures, maps and derived statistics produced by this project's code

It does NOT cover, and the author claims no ownership of, any third-party
dataset used, redistributed, or derived from in this repository. Each such
dataset remains the property of its provider and is governed by that
provider's own licence and attribution requirements, which are recorded in
this repository's data documentation and reproduced below.

## Third-party data

This project processes Copernicus Sentinel-2 imagery and redistributes derived
NDVI rasters. The raw Sentinel-2 band files are not redistributed here (they are
git-ignored and regenerable from data/stac_manifest.json).

- Copernicus Sentinel-2 MSI Level-2A surface reflectance
  Accessed as Cloud-Optimized GeoTIFFs from the AWS Open Data "sentinel-cogs"
  archive via the Earth Search STAC API.
  Licence: Copernicus Sentinel data legal notice; free of charge, attribution
  required.
  Attribution: "Contains modified Copernicus Sentinel data (2025)."
  The NDVI rasters in outputs/rasters/ are derived products from this source
  and must carry the same attribution.

- GADM 4.1 administrative boundaries (level 3, Sahiwal District)
  REDISTRIBUTED in this repository at data/sahiwal_boundary.geojson.
  Licence: free for academic and other non-commercial use; commercial use
  requires a licence from GADM. See https://gadm.org/license.html.
  Attribution: "GADM 4.1 (https://gadm.org)."
  Note: because GADM's licence restricts commercial use, the boundary file is
  NOT covered by the MIT licence in `LICENSE` and may not be used commercially.

Users of the derived outputs in this repository must continue to satisfy the
attribution requirements of the upstream data providers listed above.
