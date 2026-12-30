
from pathlib import Path
import warnings

import numpy as np
import rasterio
from rasterio.mask import mask
from rasterio.transform import array_bounds

import geopandas as gpd
import matplotlib.pyplot as plt

from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.patches import Patch
from matplotlib.colors import LinearSegmentedColormap


# ============================================================
# 1. PROJECT PATHS
# ============================================================

ROOT = Path(__file__).resolve().parents[2]

RASTER_DIR = ROOT / "04_GEE_Remote_Sensing" / "03_Exported_Rasters"

BOUNDARY_FILE = (
    ROOT
    / "03_GIS_QGIS"
    / "01_Study_Area_Boundary"
    / "Marani_Ward_Boundary.shp"
)

OUTPUT_DIR = ROOT / "08_Final_Outputs" / "01_Final_Maps"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# 2. BRAND AND CARTOGRAPHIC COLOURS
# ============================================================

NAVY = "#173B70"
BLUE = "#0878C9"
CYAN = "#77D7E8"
AMBER = "#F2A900"
ORANGE = "#E97832"
RED = "#E34B36"
PURPLE = "#7541A6"
CHARCOAL = "#263238"

MAP_BACKGROUND = "#F5F7FA"
BOUNDARY_COLOUR = "#17212B"

elevation_cmap = LinearSegmentedColormap.from_list(
    "elevation",
    [NAVY, BLUE, CYAN, AMBER, RED]
)

slope_cmap = LinearSegmentedColormap.from_list(
    "slope",
    ["#0878C9", "#77D7E8", "#F2A900", "#E34B36", "#7C1F2A"]
)

rainfall_cmap = LinearSegmentedColormap.from_list(
    "rainfall",
    ["#173B70", "#0878C9", "#77D7E8", "#F2A900"]
)

drainage_cmap = LinearSegmentedColormap.from_list(
    "drainage",
    ["#E8F5FC", "#0878C9", "#173B70"]
)


# ============================================================
# 3. LOAD AND VALIDATE STUDY AREA
# ============================================================

print("\nMW-GIDSS MARANI | MASTER MAP GENERATION")
print("=" * 65)

if not BOUNDARY_FILE.exists():
    raise FileNotFoundError(
        f"Boundary file not found: {BOUNDARY_FILE}"
    )

boundary = gpd.read_file(BOUNDARY_FILE)

if boundary.empty:
    raise ValueError("The Marani Ward boundary is empty.")

if boundary.crs is None:
    raise ValueError("The boundary has no coordinate reference system.")

boundary = boundary.to_crs("EPSG:32736")

if not boundary.geometry.is_valid.all():
    boundary.geometry = boundary.geometry.make_valid()

print("Boundary loaded successfully.")
print("CRS:", boundary.crs)
print("Features:", len(boundary))


# ============================================================
# 4. RASTER READING AND CLIPPING
# ============================================================

def raster_path(filename):

    path = RASTER_DIR / filename

    if not path.exists():
        raise FileNotFoundError(
            f"Required raster not found: {path}"
        )

    return path


def read_band(filename, band=1):

    path = raster_path(filename)

    with rasterio.open(path) as src:

        if band > src.count:
            raise ValueError(
                f"{filename} does not contain band {band}."
            )

        projected_boundary = boundary.to_crs(src.crs)

        clipped, transform = mask(
            src,
            projected_boundary.geometry,
            crop=True,
            filled=False
        )

        data = np.ma.masked_invalid(
            np.ma.asarray(clipped[band - 1], dtype="float64")
        )

        # rasterio.array_bounds returns (left, bottom, right, top).
        # Matplotlib imshow expects (left, right, bottom, top).
        bounds = array_bounds(
            data.shape[0],
            data.shape[1],
            transform
        )
        extent = (bounds[0], bounds[2], bounds[1], bounds[3])

        return data, extent, src.res, src.crs


# ============================================================
# 5. COMMON MAP LAYOUT
# ============================================================

def add_map_elements(ax):

    minx, miny, maxx, maxy = boundary.total_bounds

    width = maxx - minx
    height = maxy - miny

    margin_x = width * 0.055
    margin_y = height * 0.055

    ax.set_xlim(minx - margin_x, maxx + margin_x)
    ax.set_ylim(miny - margin_y, maxy + margin_y)

    boundary.plot(
        ax=ax,
        facecolor="none",
        edgecolor=BOUNDARY_COLOUR,
        linewidth=2.0,
        zorder=10
    )

    ax.set_facecolor(MAP_BACKGROUND)

    ax.set_xlabel(
        "Easting (m)",
        fontsize=10,
        fontweight="bold",
        color=CHARCOAL
    )

    ax.set_ylabel(
        "Northing (m)",
        fontsize=10,
        fontweight="bold",
        color=CHARCOAL
    )

    ax.tick_params(
        axis="both",
        labelsize=8,
        colors=CHARCOAL
    )

    ax.grid(
        True,
        linestyle=":",
        linewidth=0.5,
        alpha=0.35
    )

    # North arrow
    ax.annotate(
        "N",
        xy=(0.94, 0.94),
        xytext=(0.94, 0.84),
        xycoords="axes fraction",
        textcoords="axes fraction",
        ha="center",
        va="center",
        fontsize=13,
        fontweight="bold",
        color=CHARCOAL,
        arrowprops=dict(
            facecolor=CHARCOAL,
            edgecolor=CHARCOAL,
            width=3,
            headwidth=10
        ),
        zorder=20
    )

    # Scale bar: 1 km
    scale_x = minx + width * 0.08
    scale_y = miny + height * 0.075

    ax.plot(
        [scale_x, scale_x + 1000],
        [scale_y, scale_y],
        color=CHARCOAL,
        linewidth=4,
        solid_capstyle="butt",
        zorder=20
    )

    ax.plot(
        [scale_x, scale_x],
        [scale_y - height * 0.009, scale_y + height * 0.009],
        color=CHARCOAL,
        linewidth=1.5,
        zorder=20
    )

    ax.plot(
        [scale_x + 1000, scale_x + 1000],
        [scale_y - height * 0.009, scale_y + height * 0.009],
        color=CHARCOAL,
        linewidth=1.5,
        zorder=20
    )

    ax.text(
        scale_x + 500,
        scale_y + height * 0.025,
        "1 km",
        ha="center",
        fontsize=9,
        fontweight="bold",
        color=CHARCOAL,
        zorder=20
    )

    ax.set_aspect("equal", adjustable="box")


def create_figure(title, subtitle, source, filename):

    fig, ax = plt.subplots(figsize=(12, 10))

    fig.patch.set_facecolor("white")

    fig.text(
        0.5,
        0.965,
        "MW-GIDSS | MARANI WARD",
        ha="center",
        fontsize=11,
        fontweight="bold",
        color=BLUE
    )

    fig.text(
        0.5,
        0.925,
        title,
        ha="center",
        fontsize=19,
        fontweight="bold",
        color=NAVY
    )

    fig.text(
        0.5,
        0.895,
        subtitle,
        ha="center",
        fontsize=10,
        color=CHARCOAL
    )

    fig.text(
        0.5,
        0.035,
        source + " | CRS: EPSG:32736",
        ha="center",
        fontsize=8,
        color=CHARCOAL
    )

    fig.text(
        0.5,
        0.014,
        "MW-GIDSS MARANI | Environmental and WASH Spatial Intelligence",
        ha="center",
        fontsize=8,
        fontweight="bold",
        color=NAVY
    )

    return fig, ax


def save_figure(fig, filename):

    destination = OUTPUT_DIR / filename

    fig.savefig(
        destination,
        dpi=300,
        bbox_inches="tight",
        facecolor="white"
    )

    plt.close(fig)

    print("SAVED:", destination.name)


# ============================================================
# 6. CONTINUOUS RASTER MAP
# ============================================================

def continuous_map(
    raster,
    band,
    title,
    subtitle,
    source,
    filename,
    cmap,
    legend_label,
    note=None
):

    data, extent, resolution, crs = read_band(raster, band)

    values = data.compressed()

    fig, ax = create_figure(
        title,
        subtitle,
        source,
        filename
    )

    if values.size == 0:

        ax.text(
            0.5,
            0.5,
            "No valid raster measurements available",
            transform=ax.transAxes,
            ha="center",
            va="center",
            fontsize=14,
            fontweight="bold"
        )

    else:

        image = ax.imshow(
            data,
            extent=extent,
            origin="upper",
            cmap=cmap,
            interpolation="nearest",
            vmin=float(np.min(values)),
            vmax=float(np.max(values)),
            zorder=1
        )

        colourbar = fig.colorbar(
            image,
            ax=ax,
            fraction=0.035,
            pad=0.025
        )

        colourbar.set_label(
            legend_label,
            fontsize=10,
            fontweight="bold"
        )

        colourbar.ax.tick_params(labelsize=8)

    add_map_elements(ax)

    if note:

        ax.text(
            0.02,
            0.025,
            note,
            transform=ax.transAxes,
            fontsize=8,
            fontweight="bold",
            color=CHARCOAL,
            bbox=dict(
                facecolor="white",
                edgecolor="#AAB7C4",
                alpha=0.95,
                boxstyle="round,pad=0.5"
            ),
            zorder=20
        )

    save_figure(fig, filename)


# ============================================================
# 7. CATEGORICAL RASTER MAP
# ============================================================

def categorical_map(
    raster,
    band,
    title,
    subtitle,
    source,
    filename,
    class_values,
    class_colours,
    class_labels,
    note=None
):

    data, extent, resolution, crs = read_band(raster, band)

    colours = ListedColormap(class_colours)

    boundaries = np.arange(
        min(class_values) - 0.5,
        max(class_values) + 1.5,
        1
    )

    norm = BoundaryNorm(
        boundaries,
        colours.N
    )

    fig, ax = create_figure(
        title,
        subtitle,
        source,
        filename
    )

    image = ax.imshow(
        data,
        extent=extent,
        origin="upper",
        cmap=colours,
        norm=norm,
        interpolation="nearest",
        zorder=1
    )

    add_map_elements(ax)

    legend_items = [
        Patch(
            facecolor=colour,
            edgecolor=CHARCOAL,
            label=label
        )
        for colour, label in zip(
            class_colours,
            class_labels
        )
    ]

    ax.legend(
        handles=legend_items,
        loc="lower left",
        fontsize=8,
        frameon=True,
        framealpha=0.97,
        title="MAP CLASSES",
        title_fontsize=9
    )

    if note:

        ax.text(
            0.98,
            0.025,
            note,
            transform=ax.transAxes,
            ha="right",
            fontsize=8,
            fontweight="bold",
            color=CHARCOAL,
            bbox=dict(
                facecolor="white",
                edgecolor="#AAB7C4",
                alpha=0.95,
                boxstyle="round,pad=0.5"
            ),
            zorder=20
        )

    save_figure(fig, filename)


# ============================================================
# 8. MAP 1: ELEVATION
# ============================================================

continuous_map(
    "Marani_Copernicus_DEM_30m.tif",
    1,
    "MARANI WARD ELEVATION MAP",
    "Copernicus Digital Elevation Model | 30 m resolution",
    "Source: Copernicus DEM GLO-30",
    "01_Marani_Elevation_Map.png",
    elevation_cmap,
    "Elevation (metres)"
)


# ============================================================
# 9. MAP 2: SLOPE
# ============================================================

continuous_map(
    "Marani_Slope_30m.tif",
    1,
    "MARANI WARD SLOPE MAP",
    "Terrain gradient and slope distribution",
    "Source: Copernicus DEM-derived slope",
    "02_Marani_Slope_Map.png",
    slope_cmap,
    "Slope (degrees)"
)


# ============================================================
# 10. MAP 3: DRAINAGE AND HYDROLOGY
# ============================================================

drainage, extent, resolution, crs = read_band(
    "Marani_Drainage_Hydrology_90m.tif",
    2
)

network, network_extent, _, _ = read_band(
    "Marani_Drainage_Hydrology_90m.tif",
    5
)

fig, ax = create_figure(
    "MARANI WARD DRAINAGE AND HYDROLOGY MAP",
    "Upstream contributing area and extracted drainage network | 90 m",
    "Source: MERIT Hydro-derived drainage analysis",
    "03_Marani_Drainage_Hydrology_Map.png"
)

values = drainage.compressed()

if values.size:

    image = ax.imshow(
        drainage,
        extent=extent,
        origin="upper",
        cmap=drainage_cmap,
        interpolation="nearest",
        vmin=0,
        vmax=float(np.max(values)),
        zorder=1
    )

    colourbar = fig.colorbar(
        image,
        ax=ax,
        fraction=0.035,
        pad=0.025
    )

    colourbar.set_label(
        "Upstream contributing area (km²)",
        fontsize=9,
        fontweight="bold"
    )

# Overlay extracted drainage network
network_values = network.compressed()

if network_values.size and np.any(network_values == 1):

    network_array = np.ma.masked_where(
        np.ma.getmaskarray(network) | (network.filled(0) != 1),
        np.ones(network.shape)
    )

    ax.imshow(
        network_array,
        extent=network_extent,
        origin="upper",
        cmap=ListedColormap([RED]),
        vmin=0,
        vmax=1,
        interpolation="nearest",
        alpha=0.95,
        zorder=5
    )

add_map_elements(ax)

ax.legend(
    handles=[
        Patch(
            facecolor=RED,
            label="Extracted drainage network"
        )
    ],
    loc="lower left",
    fontsize=8
)

ax.text(
    0.98,
    0.025,
    "Channel width unavailable in source raster",
    transform=ax.transAxes,
    ha="right",
    fontsize=8,
    fontweight="bold",
    bbox=dict(facecolor="white", alpha=0.95)
)

save_figure(
    fig,
    "03_Marani_Drainage_Hydrology_Map.png"
)


# ============================================================
# 11. MAP 4: RAINFALL
# ============================================================

continuous_map(
    "Marani_Mean_Annual_Rainfall_2016_2025.tif",
    1,
    "MARANI WARD MEAN ANNUAL RAINFALL MAP",
    "Mean annual rainfall distribution | 2016–2025",
    "Source: CHIRPS rainfall dataset",
    "04_Marani_Mean_Annual_Rainfall_Map.png",
    rainfall_cmap,
    "Mean annual rainfall (mm/year)",
    note="5 km source resolution: spatial detail is limited"
)


# ============================================================
# 12. MAP 5: LAND USE AND LAND COVER
# ============================================================

categorical_map(
    "Marani_LULC_2021_2025.tif",
    1,
    "MARANI WARD LAND USE AND LAND COVER MAP",
    "Land-cover classification | 2021–2025",
    "Source: Dynamic World / Sentinel-2",
    "05_Marani_Land_Cover_Map.png",
    [0, 1, 2, 3],
    [
        BLUE,
        PURPLE,
        AMBER,
        RED
    ],
    [
        "Class 0",
        "Class 1",
        "Class 2",
        "Class 3"
    ],
    note="Class labels require confirmation against the original GEE remapping"
)


# ============================================================
# 13. MAP 6: HISTORICAL SURFACE WATER
# ============================================================

water, extent, resolution, crs = read_band(
    "Marani_Surface_Water_1984_2021.tif",
    1
)

water_values = water.compressed()

fig, ax = create_figure(
    "MARANI WARD HISTORICAL SURFACE WATER MAP",
    "JRC Global Surface Water occurrence | 1984–2021",
    "Source: JRC Global Surface Water v1.4",
    "06_Marani_Historical_Surface_Water_Map.png"
)

add_map_elements(ax)

if water_values.size and np.any(water_values > 0):

    image = ax.imshow(
        water,
        extent=extent,
        origin="upper",
        cmap="Blues",
        vmin=0,
        vmax=float(np.max(water_values)),
        zorder=1
    )

    fig.colorbar(
        image,
        ax=ax,
        fraction=0.035,
        pad=0.025,
        label="Water occurrence (%)"
    )

else:

    ax.text(
        0.5,
        0.52,
        "NO HISTORICAL SURFACE WATER DETECTED",
        transform=ax.transAxes,
        ha="center",
        va="center",
        fontsize=14,
        fontweight="bold",
        color=NAVY,
        bbox=dict(
            facecolor="white",
            edgecolor=BLUE,
            linewidth=1.5,
            boxstyle="round,pad=0.8"
        )
    )

    ax.text(
        0.5,
        0.43,
        "All valid pixels have 0% water occurrence.",
        transform=ax.transAxes,
        ha="center",
        fontsize=10,
        color=CHARCOAL
    )

save_figure(
    fig,
    "06_Marani_Historical_Surface_Water_Map.png"
)


# ============================================================
# 14. MAP 7: FLOOD SUSCEPTIBILITY
# ============================================================

categorical_map(
    "Marani_Flood_Susceptibility.tif",
    2,
    "MARANI WARD FLOOD SUSCEPTIBILITY MAP",
    "Preliminary terrain-based susceptibility classification",
    "Source: MW-GIDSS expert-weighted susceptibility model",
    "07_Marani_Flood_Susceptibility_Map.png",
    [1, 2, 3, 4, 5],
    [
        "#FFF0A6",
        AMBER,
        ORANGE,
        RED,
        "#7C1F2A"
    ],
    [
        "Very Low",
        "Low",
        "Moderate",
        "High",
        "Very High"
    ],
    note="Modelled susceptibility, not verified flood risk"
)


# ============================================================
# 15. MAP 8: SETTLEMENT DISTRIBUTION
# ============================================================

categorical_map(
    "Marani_Settlement_Distribution_2021_2025.tif",
    3,
    "MARANI WARD SETTLEMENT DISTRIBUTION MAP",
    "Built-up persistence classification | 2021–2025",
    "Source: Dynamic World / Sentinel-2",
    "08_Marani_Settlement_Distribution_Map.png",
    [0, 1, 2, 3, 4],
    [
        "#E8DDF5",
        "#C7A6E5",
        "#A174CE",
        "#7541A6",
        "#42166B"
    ],
    [
        "Below 10%",
        "10–29%",
        "30–49%",
        "50–79%",
        "80–100%"
    ],
    note="Built-up persistence; not population density"
)


# ============================================================
# 16. MAP 9: ROAD ACCESSIBILITY
# ============================================================

categorical_map(
    "Marani_Road_Accessibility_Analysis.tif",
    2,
    "MARANI WARD ROAD ACCESSIBILITY MAP",
    "Distance-based road accessibility classification",
    "Source: OpenStreetMap / HOT road network analysis",
    "09_Marani_Road_Accessibility_Map.png",
    [1, 2, 3],
    [
        "#B9DDF3",
        BLUE,
        NAVY
    ],
    [
        "Very High: 0–250 m",
        "High: 250–500 m",
        "Moderate: 500–1,000 m"
    ],
    note="Three classes occur in the exported raster"
)


# ============================================================
# 17. MAP 10: WASH PLANNING PRIORITY
# ============================================================

categorical_map(
    "Marani_WASH_Infrastructure_Planning_Priority.tif",
    2,
    "MARANI WARD WASH PLANNING PRIORITY MAP",
    "Multi-criteria infrastructure planning priority classification",
    "Source: MW-GIDSS weighted MCDA model",
    "10_Marani_WASH_Planning_Priority_Map.png",
    [1, 2, 3, 4],
    [
        "#DCEAF5",
        AMBER,
        ORANGE,
        RED
    ],
    [
        "Very Low",
        "Low",
        "Moderate",
        "High"
    ],
    note="Screening priority; requires field and engineering verification"
)


# ============================================================
# 18. GENERATION REPORT
# ============================================================

print("\n" + "=" * 65)
print("MAP GENERATION COMPLETE")
print("=" * 65)

files = sorted(OUTPUT_DIR.glob("*.png"))

print("TOTAL MAPS GENERATED:", len(files))

for file in files:

    print(
        f"{file.name} | "
        f"{file.stat().st_size / 1024:.1f} KB"
    )

print("\nOUTPUT DIRECTORY:")
print(OUTPUT_DIR)

print("\nMW-GIDSS MARANI | END OF PROCESS")

