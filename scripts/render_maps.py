"""Render final publication maps: March NDVI, June NDVI, June-minus-March difference.

Writes outputs/maps/ndvi_2025-03-27.png, ndvi_2025-06-08.png, ndvi_difference.png
Each map: title, diverging/sequential colormap, colorbar with units, CRS note,
district boundary, data attribution. Interpretive note states categories are
not crop-validated and change is not yield.
"""
import os
import numpy as np
import rasterio
from rasterio.plot import show
from rasterio.warp import transform_geom
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

# Project root resolved from this script's location (portable; no hardcoded user paths).
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAST = f"{BASE}/outputs/rasters"
MAPS = f"{BASE}/outputs/maps"
NODATA = -9999.0

ATTR = "Sentinel-2 L2A (Copernicus) | District boundary: GADM 4.1 L3"

boundary = gpd.read_file(f"{BASE}/data/sahiwal_boundary.geojson").to_crs("EPSG:32643")


def make_map(raster_path, title, cmap, vmin, vmax, cbar_label, note, out_path,
             bad_color="#d9d9d9"):
    with rasterio.open(raster_path) as src:
        a = src.read(1).astype(np.float32)
        # downsample x4 for display (10 m -> 40 m, keeps detail, fast render)
        a_ds = a[::4, ::4]
        bounds = (src.bounds.left, src.bounds.bottom,
                  src.bounds.right, src.bounds.top)
    masked = np.ma.masked_equal(a_ds, NODATA)
    cmap = plt.get_cmap(cmap).copy()
    cmap.set_bad(bad_color)

    fig, ax = plt.subplots(figsize=(10, 8))
    im = ax.imshow(masked, cmap=cmap, vmin=vmin, vmax=vmax,
                   extent=bounds, interpolation="nearest")
    boundary.plot(ax=ax, facecolor="none", edgecolor="black", linewidth=0.8)
    ax.set_title(title, fontsize=14, fontweight="bold", pad=10)
    ax.set_xlabel("Easting (m, EPSG:32643)")
    ax.set_ylabel("Northing (m, EPSG:32643)")
    cbar = fig.colorbar(im, ax=ax, shrink=0.75)
    cbar.set_label(cbar_label)
    fig.text(0.02, 0.02, note, fontsize=8, color="#333333", va="bottom",
             ha="left", wrap=True)
    fig.text(0.98, 0.045, ATTR, fontsize=7, color="#555555", va="bottom",
             ha="right")
    fig.subplots_adjust(bottom=0.14)
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("wrote", out_path)


make_map(
    f"{RAST}/ndvi_2025-03-27_sahiwal.tif",
    "NDVI — Sahiwal District, 27 March 2025 (Sentinel-2)",
    "YlGn", -1.0, 1.0, "NDVI (unitless)",
    "Classes: <0.20 bare/very low, 0.20-0.40 low, 0.40-0.60 moderate, "
    "0.60-0.80 high, >=0.80 very high. Categories are transparent interpretive "
    "classes, not crop-validated thresholds. Masked: clouds/shadows/invalid SCL.",
    f"{MAPS}/ndvi_2025-03-27.png",
)

make_map(
    f"{RAST}/ndvi_2025-06-08_sahiwal.tif",
    "NDVI — Sahiwal District, 8 June 2025 (Sentinel-2)",
    "YlGn", -1.0, 1.0, "NDVI (unitless)",
    "Classes: <0.20 bare/very low, 0.20-0.40 low, 0.40-0.60 moderate, "
    "0.60-0.80 high, >=0.80 very high. Categories are transparent interpretive "
    "classes, not crop-validated thresholds. Masked: clouds/shadows/invalid SCL.",
    f"{MAPS}/ndvi_2025-06-08.png",
)

make_map(
    f"{RAST}/ndvi_diff_2025-06-08_minus_2025-03-27.tif",
    "NDVI change — Sahiwal District, June 2025 minus March 2025",
    "RdYlGn", -1.0, 1.0, "ΔNDVI (unitless)",
    "Positive = NDVI increased, negative = NDVI decreased. NDVI change is not "
    "yield or productivity change. Pixels valid on both dates only; masked "
    "pixels excluded.",
    f"{MAPS}/ndvi_difference.png",
)
