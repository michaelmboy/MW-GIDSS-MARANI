from pathlib import Path

import pandas as pd
import streamlit as st
import openpyxl


# =========================================================
# 1. APPLICATION CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="MW-GIDSS Marani",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]

EXCEL_FILE = (
    PROJECT_ROOT
    / "05_Excel_Analysis"
    / "MW_GIDSS_Marani_Analysis_Workbook.xlsx"
)

OUTPUT_FOLDER = PROJECT_ROOT / "08_Final_Outputs"
MAP_FOLDER = OUTPUT_FOLDER / "01_Final_Maps"

DEEP_GREEN = "#123D27"
FOREST_GREEN = "#1B6B3A"
ACCENT_GREEN = "#43A66B"
LIGHT_GREEN = "#E8F5EC"
WHITE = "#FFFFFF"
DARK_GREY = "#263238"
MUTED_GREY = "#64746A"
BACKGROUND = "#F3F7F3"

# The filenames below match the ten verified final map exports.
MAPS = {
    "Elevation": "01_Marani_Elevation_Map.png",
    "Slope": "02_Marani_Slope_Map.png",
    "Drainage and Hydrology": "03_Marani_Drainage_Hydrology_Map.png",
    "Mean Annual Rainfall": "04_Marani_Mean_Annual_Rainfall_Map.png",
    "Land Cover": "05_Marani_Land_Cover_Map.png",
    "Historical Surface Water": "06_Marani_Historical_Surface_Water_Map.png",
    "Flood Susceptibility": "07_Marani_Flood_Susceptibility_Map.png",
    "Settlement Distribution": "08_Marani_Settlement_Distribution_Map.png",
    "Road Accessibility": "09_Marani_Road_Accessibility_Map.png",
    "WASH Planning Priority": "10_Marani_WASH_Planning_Priority_Map.png",
}


# =========================================================
# 2. GLOBAL VISUAL DESIGN
# =========================================================

st.markdown(
    f"""
    <style>
    .stApp {{
        background: {BACKGROUND};
        color: {DARK_GREY};
    }}

    .block-container {{
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1500px;
    }}

    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, {DEEP_GREEN}, #0D3020);
        border-right: 1px solid #315C42;
    }}

    [data-testid="stSidebar"] > div:first-child {{
        padding-top: 1.5rem;
    }}

    [data-testid="stSidebar"] * {{
        color: {WHITE};
    }}

    [data-testid="stSidebar"] [role="radiogroup"] {{
        gap: 7px;
    }}

    [data-testid="stSidebar"] [role="radiogroup"] label {{
        background: rgba(255,255,255,0.045);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 9px;
        padding: 9px 12px;
        transition: all 0.2s ease;
    }}

    [data-testid="stSidebar"] [role="radiogroup"] label:hover {{
        background: rgba(255,255,255,0.13);
        border-color: #7BCB96;
    }}

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{
        background: {LIGHT_GREEN};
        border-left: 4px solid {ACCENT_GREEN};
    }}

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {{
        color: {DEEP_GREEN} !important;
        font-weight: 700;
    }}

    [data-testid="stSidebar"] [role="radiogroup"] label p {{
        font-size: 13px;
    }}

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {{
        color: #E4F0E7;
    }}

    .main-header {{
        background: linear-gradient(110deg, {DEEP_GREEN}, {FOREST_GREEN});
        padding: 32px 35px;
        border-radius: 16px;
        margin-bottom: 28px;
        color: {WHITE};
        box-shadow: 0 5px 18px rgba(18,61,39,0.12);
    }}

    .header-eyebrow {{
        color: #B9E6C6;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 2px;
        margin-bottom: 10px;
    }}

    .main-header h1 {{
        color: {WHITE};
        font-size: 34px;
        font-weight: 800;
        margin: 0 0 7px 0;
        letter-spacing: 0.5px;
    }}

    .main-header p {{
        color: #E4F3E8;
        font-size: 14px;
        margin: 4px 0;
    }}

    .section-heading {{
        color: {DEEP_GREEN};
        font-size: 21px;
        font-weight: 750;
        margin-top: 25px;
        margin-bottom: 5px;
    }}

    .section-description {{
        color: {MUTED_GREY};
        font-size: 13px;
        margin-bottom: 17px;
    }}

    .indicator-card {{
        background: {WHITE};
        border: 1px solid #E0EAE1;
        border-radius: 13px;
        padding: 19px 18px;
        min-height: 142px;
        margin-bottom: 13px;
        box-shadow: 0 3px 12px rgba(26,70,42,0.045);
        position: relative;
        overflow: hidden;
    }}

    .indicator-card:before {{
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        width: 5px;
        height: 100%;
        background: {FOREST_GREEN};
    }}

    .indicator-label {{
        color: {MUTED_GREY};
        font-size: 12px;
        font-weight: 650;
        margin-bottom: 12px;
        letter-spacing: 0.2px;
    }}

    .indicator-value {{
        color: {DEEP_GREEN};
        font-size: 25px;
        font-weight: 800;
        margin-bottom: 8px;
        line-height: 1.2;
    }}

    .indicator-description {{
        color: #64746A;
        font-size: 11px;
    }}

    .component-card {{
        background: {WHITE};
        border: 1px solid #E0EAE1;
        border-radius: 11px;
        padding: 15px 17px;
        margin-bottom: 11px;
        border-left: 4px solid {ACCENT_GREEN};
        min-height: 65px;
        box-shadow: 0 2px 8px rgba(26,70,42,0.035);
        color: {DARK_GREY};
        font-size: 13px;
        font-weight: 600;
    }}

    .project-footer {{
        background: {DEEP_GREEN};
        color: {WHITE};
        text-align: center;
        padding: 17px;
        border-radius: 10px;
        margin-top: 42px;
        font-size: 13px;
        letter-spacing: 0.3px;
    }}

    div[data-testid="stDataFrame"] {{
        border: 1px solid #DCE8DE;
        border-radius: 10px;
        overflow: hidden;
    }}

    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# 3. WORKBOOK CONNECTION AND DATA HELPERS
# =========================================================

@st.cache_data(show_spinner=False)
def load_workbook_data(file_path, modified_time):
    """
    Load the workbook with data_only=True so formulas display their
    last calculated Excel values rather than formula text.
    """
    workbook = openpyxl.load_workbook(
        file_path,
        data_only=True,
        read_only=True,
    )

    data = {}
    for worksheet in workbook.worksheets:
        rows = list(worksheet.iter_rows(values_only=True))
        data[worksheet.title] = rows

    workbook.close()
    return data


workbook_data = None
workbook_error = None

if EXCEL_FILE.exists():
    try:
        workbook_data = load_workbook_data(
            str(EXCEL_FILE),
            EXCEL_FILE.stat().st_mtime,
        )
    except Exception as exc:
        workbook_error = str(exc)
else:
    workbook_error = f"Workbook not found: {EXCEL_FILE}"


def cell(sheet_name, row, column, default=None):
    """Read a one-based Excel cell from the loaded workbook."""
    if workbook_data is None:
        return default

    try:
        value = workbook_data[sheet_name][row - 1][column - 1]
        return default if value is None else value
    except (KeyError, IndexError, TypeError):
        return default


def table_from_rows(sheet_name, start_row, end_row, start_col=1, end_col=4):
    """Build a clean dataframe from a known worksheet range."""
    if workbook_data is None:
        return pd.DataFrame()

    rows = workbook_data.get(sheet_name, [])
    selected = []

    for row_number in range(start_row, min(end_row, len(rows)) + 1):
        row = rows[row_number - 1]
        values = list(row[start_col - 1:end_col])

        if any(value is not None for value in values):
            selected.append(values)

    if not selected:
        return pd.DataFrame()

    headers = [str(value) if value is not None else "" for value in selected[0]]
    body = selected[1:]

    # Remove entirely empty rows.
    body = [row for row in body if any(value is not None for value in row)]
    return pd.DataFrame(body, columns=headers)


def show_table(sheet_name, start_row, end_row, start_col=1, end_col=4):
    frame = table_from_rows(
        sheet_name,
        start_row,
        end_row,
        start_col,
        end_col,
    )

    if frame.empty:
        st.caption("No table values are available in this workbook section.")
    else:
        st.dataframe(
            frame,
            use_container_width=True,
            hide_index=True,
        )


def number(value, decimals=2):
    try:
        return f"{float(value):,.{decimals}f}"
    except (TypeError, ValueError):
        return "Not available"


def percentage(value, decimals=1):
    try:
        numeric = float(value)
        # Workbook percentage cells are stored as proportions (0 to 1).
        if abs(numeric) <= 1:
            numeric *= 100
        return f"{numeric:.{decimals}f}%"
    except (TypeError, ValueError):
        return "Not available"


def indicator_card(label, value, description):
    st.html(
        f"""
        <div class="indicator-card">
            <div class="indicator-label">{label}</div>
            <div class="indicator-value">{value}</div>
            <div class="indicator-description">{description}</div>
        </div>
        """
    )


def section_heading(title, description):
    st.html(
        f"""
        <div class="section-heading">{title}</div>
        <div class="section-description">{description}</div>
        """
    )


def show_map(map_key, caption=None):
    filename = MAPS[map_key]
    map_path = MAP_FOLDER / filename

    if map_path.exists():
        st.image(
            str(map_path),
            caption=caption or f"MW-GIDSS Marani: {map_key}",
            use_container_width=True,
        )
    else:
        st.error(
            f"Map file not found: {map_path}. "
            "Check the filename and the 01_Final_Maps folder."
        )


def show_metric_row(items):
    columns = st.columns(len(items))
    for column, item in zip(columns, items):
        label, value, description = item
        with column:
            indicator_card(label, value, description)


def show_workbook_warning():
    if workbook_error:
        st.error(
            "The Excel workbook could not be loaded. "
            "Check that it exists at the project path shown below."
        )
        st.code(str(EXCEL_FILE))
        st.caption(f"Technical detail: {workbook_error}")


# =========================================================
# 4. SIDEBAR BRANDING AND NAVIGATION
# =========================================================

with st.sidebar:
    st.html(
        f"""
        <div style="text-align:center;padding:8px 5px 20px 5px;">
            <div style="
                background:{LIGHT_GREEN};
                color:{DEEP_GREEN};
                width:57px;height:57px;border-radius:15px;
                display:flex;align-items:center;justify-content:center;
                margin:auto;font-size:27px;font-weight:800;
            ">M</div>
            <h2 style="
                color:white;margin:13px 0 2px 0;
                font-size:23px;letter-spacing:1px;
            ">MW-GIDSS</h2>
            <p style="
                color:#B9E6C6;font-size:12px;letter-spacing:3px;
                font-weight:700;margin:0;
            ">MARANI</p>
            <div style="
                height:1px;background:rgba(255,255,255,0.18);
                margin-top:17px;
            "></div>
        </div>
        """
    )

    st.html(
        """
        <p style="
            font-size:10px;font-weight:800;letter-spacing:1.8px;
            color:#A9DAB8;margin-bottom:12px;
        ">PROJECT NAVIGATION</p>
        """
    )

    page = st.radio(
        "Select a module",
        [
            "Project Overview",
            "Terrain Intelligence",
            "Hydrology & Rainfall",
            "Land Cover & Settlement",
            "Surface Water",
            "Flood Susceptibility",
            "Road Accessibility",
            "WASH Planning Priority",
            "Data & Methodology",
        ],
        label_visibility="collapsed",
    )

    st.html(
        """
        <div style="
            margin-top:30px;padding:13px;border-radius:10px;
            background:rgba(255,255,255,0.07);
            border:1px solid rgba(255,255,255,0.12);
        ">
            <p style="
                color:#B9E6C6;font-size:10px;font-weight:700;
                letter-spacing:1px;margin-bottom:7px;
            ">STUDY AREA</p>
            <p style="
                color:white;font-size:13px;font-weight:650;margin:0;
            ">Marani Ward</p>
            <p style="
                color:#D5E8DA;font-size:11px;margin:4px 0 0 0;
            ">Kisii County, Kenya</p>
        </div>
        <p style="
            color:#A9CBB2;font-size:10px;text-align:center;
            margin-top:22px;
        ">GEOSPATIAL DECISION SUPPORT</p>
        """
    )


# =========================================================
# 5. MAIN HEADER
# =========================================================

st.html(
    """
    <div class="main-header">
        <div class="header-eyebrow">
            GEOSPATIAL INTELLIGENCE & DECISION SUPPORT
        </div>
        <h1>MW-GIDSS MARANI</h1>
        <p>
            Marani Ward Geospatial Intelligence and
            Decision Support System
        </p>
        <p>
            Environmental Assessment · Spatial Planning · WASH Intelligence
        </p>
    </div>
    """
)


# =========================================================
# 6. PROJECT OVERVIEW
# =========================================================

if page == "Project Overview":
    section_heading(
        "Project Overview",
        "Key geographical, environmental and infrastructure indicators "
        "describing the Marani Ward study area. Values are read from the "
        "Dashboard_Data worksheet.",
    )

    show_workbook_warning()

    if workbook_data is not None:
        show_metric_row([
            (
                "STUDY AREA",
                f"{number(cell('Dashboard_Data', 6, 2), 3)} km²",
                "Total geographical coverage",
            ),
            (
                "MEAN ELEVATION",
                f"{number(cell('Dashboard_Data', 7, 2), 2)} m",
                "Average terrain elevation",
            ),
            (
                "MEAN SLOPE",
                f"{number(cell('Dashboard_Data', 8, 2), 2)}°",
                "Average terrain gradient",
            ),
            (
                "ANNUAL RAINFALL",
                f"{number(cell('Dashboard_Data', 9, 2), 2)} mm",
                "Mean annual rainfall, 2016–2025",
            ),
        ])

        show_metric_row([
            (
                "MAPPED ROAD LENGTH",
                f"{number(cell('Dashboard_Data', 10, 2), 2)} km",
                "Total mapped road network",
            ),
            (
                "BUILT-UP AREA",
                f"{number(cell('Dashboard_Data', 11, 2), 2)} km²",
                "Mapped built-up land cover",
            ),
            (
                "VEGETATION AREA",
                f"{number(cell('Dashboard_Data', 12, 2), 2)} km²",
                "Mapped vegetation coverage",
            ),
            (
                "MEAN WASH INDEX",
                number(cell('Dashboard_Data', 35, 2), 2),
                "Weighted planning priority index",
            ),
        ])

        section_heading(
            "WASH Planning Priority Overview",
            "Spatial screening output identifying relative planning-priority "
            "classes. It is not a confirmed engineering site assessment.",
        )
        show_map("WASH Planning Priority")

        priority_col1, priority_col2, priority_col3 = st.columns(3)
        with priority_col1:
            indicator_card(
                "HIGH PRIORITY AREA",
                f"{number(cell('Dashboard_Data', 33, 2), 2)} km²",
                "Area classified as high WASH planning priority",
            )
        with priority_col2:
            indicator_card(
                "HIGH PRIORITY SHARE",
                percentage(cell('Dashboard_Data', 34, 2)),
                "Share of the classified study area",
            )
        with priority_col3:
            indicator_card(
                "VERY HIGH PRIORITY AREA",
                f"{number(cell('Dashboard_Data', 38, 2), 2)} km²",
                "No area reached the very-high threshold",
            )

        section_heading(
            "Spatial Intelligence Components",
            "Ten analytical components supporting environmental intelligence "
            "and infrastructure planning.",
        )

        components = [
            "Elevation and Terrain Analysis",
            "Slope Assessment",
            "Drainage and Hydrological Analysis",
            "Rainfall Distribution",
            "Land Use and Land Cover",
            "Historical Surface Water",
            "Flood Susceptibility",
            "Settlement Distribution",
            "Road Accessibility",
            "WASH Infrastructure Planning Priority",
        ]

        left, right = st.columns(2)
        for index, component in enumerate(components):
            target = left if index % 2 == 0 else right
            with target:
                st.html(
                    f'<div class="component-card">{component}</div>'
                )

        section_heading(
            "Data Register Status",
            "Workbook summary of the registered geospatial datasets.",
        )
        show_metric_row([
            (
                "REGISTERED DATASETS",
                str(cell("Dashboard_Data", 46, 2, "N/A")),
                "Datasets recorded in the project register",
            ),
            (
                "COMPLETED / VERIFIED",
                str(cell("Dashboard_Data", 47, 2, "N/A")),
                "Marked complete or verified",
            ),
            (
                "PRELIMINARY",
                str(cell("Dashboard_Data", 48, 2, "N/A")),
                "Require further assessment",
            ),
            (
                "REGISTER COMPLETENESS",
                percentage(cell("Dashboard_Data", 50, 2)),
                "Validation status recorded in the workbook",
            ),
        ])


# =========================================================
# 7. TERRAIN INTELLIGENCE
# =========================================================

elif page == "Terrain Intelligence":
    section_heading(
        "Terrain Intelligence",
        "Elevation and slope characteristics derived from the "
        "Copernicus DEM GLO-30 elevation dataset.",
    )

    show_map("Elevation")
    show_metric_row([
        ("MINIMUM ELEVATION", f"{number(cell('Terrain_Analysis', 6, 2), 2)} m",
         "Lowest recorded elevation"),
        ("MEAN ELEVATION", f"{number(cell('Terrain_Analysis', 7, 2), 2)} m",
         "Average elevation"),
        ("MAXIMUM ELEVATION", f"{number(cell('Terrain_Analysis', 8, 2), 2)} m",
         "Highest recorded elevation"),
    ])

    st.divider()
    show_map("Slope")
    show_metric_row([
        ("MINIMUM SLOPE", f"{number(cell('Terrain_Analysis', 19, 2), 2)}°",
         "Lowest recorded slope"),
        ("MEAN SLOPE", f"{number(cell('Terrain_Analysis', 20, 2), 2)}°",
         "Average terrain gradient"),
        ("MAXIMUM SLOPE", f"{number(cell('Terrain_Analysis', 21, 2), 2)}°",
         "Highest recorded slope"),
    ])

    section_heading(
        "Terrain Statistics",
        "Elevation and slope summary values from the Terrain_Analysis sheet.",
    )
    show_table("Terrain_Analysis", 31, 35)


# =========================================================
# 8. HYDROLOGY AND RAINFALL
# =========================================================

elif page == "Hydrology & Rainfall":
    section_heading(
        "Hydrology & Rainfall",
        "Rainfall estimates from CHIRPS for 2016–2025 and drainage "
        "characteristics derived from MERIT Hydro.",
    )

    show_map("Drainage and Hydrology")
    show_metric_row([
        ("MEAN UPSTREAM AREA", f"{number(cell('Hydrology_Rainfall', 20, 2), 3)} km²",
         "Mean upstream contributing area"),
        ("MAXIMUM UPSTREAM AREA", f"{number(cell('Hydrology_Rainfall', 21, 2), 2)} km²",
         "Maximum upstream contributing area"),
        ("DRAINAGE NETWORK AREA", f"{number(cell('Hydrology_Rainfall', 34, 2), 3)} km²",
         "Area represented by mapped drainage network"),
    ])

    st.divider()
    show_map("Mean Annual Rainfall")
    show_metric_row([
        ("MINIMUM RAINFALL", f"{number(cell('Hydrology_Rainfall', 6, 2), 2)} mm/year",
         "Minimum mean annual estimate"),
        ("MEAN RAINFALL", f"{number(cell('Hydrology_Rainfall', 7, 2), 2)} mm/year",
         "Mean annual estimate, 2016–2025"),
        ("MAXIMUM RAINFALL", f"{number(cell('Hydrology_Rainfall', 8, 2), 2)} mm/year",
         "Maximum mean annual estimate"),
    ])

    st.info(
        "CHIRPS rainfall has an approximate source resolution of 5.5 km. "
        "The rainfall map should therefore be interpreted as a broad "
        "spatial estimate, not as detailed 30 m local rainfall variation."
    )

    section_heading(
        "Hydrology and Rainfall Statistics",
        "Values recorded in the Hydrology_Rainfall worksheet.",
    )
    show_table("Hydrology_Rainfall", 5, 12)
    show_table("Hydrology_Rainfall", 18, 25)


# =========================================================
# 9. LAND COVER AND SETTLEMENT
# =========================================================

elif page == "Land Cover & Settlement":
    section_heading(
        "Land Cover and Settlement",
        "Land-cover classification and built-up occurrence patterns "
        "across Marani Ward.",
    )

    show_map("Land Cover")
    section_heading(
        "Land Cover Area",
        "Class areas and proportions recorded in the Land_Cover worksheet.",
    )
    show_table("Land_Cover", 18, 23)

    st.bar_chart(
        table_from_rows("Land_Cover", 18, 23).set_index(
            "Land Cover Class"
        )[["Area (km²)"]]
    )

    st.divider()
    show_map("Settlement Distribution")
    section_heading(
        "Settlement Distribution Classes",
        "The settlement map represents built-up occurrence frequency, "
        "not population counts or household density.",
    )
    show_table("Settlement_Analysis", 18, 23)

    show_metric_row([
        ("PERSISTENT BUILT-UP AREA",
         f"{number(cell('Settlement_Analysis', 33, 2), 2)} km²",
         "Built-up occurrence of 50% or higher"),
        ("PERSISTENT BUILT-UP SHARE",
         percentage(cell('Settlement_Analysis', 34, 2)),
         "Share of classified area"),
        ("VERY HIGH SETTLEMENT AREA",
         f"{number(cell('Settlement_Analysis', 35, 2), 2)} km²",
         "Built-up occurrence of 80–100%"),
    ])

    st.bar_chart(
        table_from_rows("Settlement_Analysis", 18, 23).set_index(
            "Settlement Class"
        )[["Area (km²)"]]
    )


# =========================================================
# 10. HISTORICAL SURFACE WATER
# =========================================================

elif page == "Surface Water":
    section_heading(
        "Historical Surface Water",
        "Historical surface-water occurrence extracted from JRC Global "
        "Surface Water v1.4 for the 1984–2021 observation period.",
    )

    show_map("Historical Surface Water")

    st.warning(
        "The workbook reports no detectable historical surface water "
        "within the study area for this dataset and period. This does not "
        "prove that rivers, springs, wells or seasonal water sources are "
        "absent. Field and community water-source mapping remain necessary."
    )

    show_metric_row([
        ("HISTORICAL WATER AREA",
         f"{number(cell('Surface_Water', 19, 2), 2)} km²",
         "Area detected by the JRC analysis"),
        ("FREQUENT WATER AREA",
         f"{number(cell('Surface_Water', 20, 2), 2)} km²",
         "Area meeting the occurrence threshold"),
        ("OBSERVATION PERIOD",
         str(cell('Surface_Water', 22, 2, "1984–2021")),
         "JRC historical record"),
    ])

    section_heading(
        "Surface Water Statistics",
        "Historical occurrence and water-extent indicators from the workbook.",
    )
    show_table("Surface_Water", 5, 9)
    show_table("Surface_Water", 18, 23)


# =========================================================
# 11. FLOOD SUSCEPTIBILITY
# =========================================================

elif page == "Flood Susceptibility":
    section_heading(
        "Flood Susceptibility",
        "Preliminary modelled susceptibility classes intended to support "
        "screening and guide further assessment.",
    )

    show_map("Flood Susceptibility")

    show_metric_row([
        ("MODERATE CLASS AREA",
         f"{number(cell('Flood_Analysis', 21, 2), 2)} km²",
         "Largest mapped susceptibility class"),
        ("HIGH CLASS AREA",
         f"{number(cell('Flood_Analysis', 22, 2), 2)} km²",
         "Requires closer assessment"),
        ("VERY HIGH CLASS AREA",
         f"{number(cell('Flood_Analysis', 23, 2), 4)} km²",
         "Very limited mapped area"),
    ])

    section_heading(
        "Flood Susceptibility Class Areas",
        "Area and percentage values recorded in the Flood_Analysis worksheet.",
    )
    flood_frame = table_from_rows("Flood_Analysis", 18, 23)
    if not flood_frame.empty:
        st.dataframe(flood_frame, use_container_width=True, hide_index=True)
        st.bar_chart(
            flood_frame.set_index("Class")[["Area (km²)"]]
        )

    st.warning(
        "This is a preliminary expert-weighted susceptibility model, not "
        "a verified flood-risk map. Results require comparison with flood "
        "records, field observations and local drainage evidence."
    )

    section_heading(
        "Model Interpretation and Validation",
        "Planning implications and model limitations recorded in the workbook.",
    )
    show_table("Flood_Analysis", 45, 50)


# =========================================================
# 12. ROAD ACCESSIBILITY
# =========================================================

elif page == "Road Accessibility":
    section_heading(
        "Road Accessibility",
        "Mapped road network characteristics and proximity-based "
        "accessibility analysis.",
    )

    show_map("Road Accessibility")

    show_metric_row([
        ("MAPPED ROAD FEATURES",
         str(cell('Road_Accessibility', 6, 2, "N/A")),
         "Number of mapped road segments"),
        ("TOTAL ROAD LENGTH",
         f"{number(cell('Road_Accessibility', 7, 2), 2)} km",
         "Combined mapped road length"),
        ("ROAD DENSITY",
         f"{number(cell('Road_Accessibility', 34, 2), 2)} km/km²",
         "Mapped road length per unit area"),
    ])

    section_heading(
        "Road Network Characteristics",
        "Summary statistics from the Road_Accessibility worksheet.",
    )
    show_table("Road_Accessibility", 5, 11)
    show_table("Road_Accessibility", 18, 23)

    st.info(
        "Road information is based on mapped OpenStreetMap/HOT data. "
        "Completeness, connectivity and physical road condition have not "
        "been confirmed through field verification."
    )


# =========================================================
# 13. WASH PLANNING PRIORITY
# =========================================================

elif page == "WASH Planning Priority":
    section_heading(
        "WASH Infrastructure Planning Priority",
        "Weighted multi-criteria decision analysis combining settlement, "
        "flood conditions, slope, road accessibility, drainage and "
        "land-use compatibility.",
    )

    show_map("WASH Planning Priority")

    show_metric_row([
        ("MEAN PRIORITY INDEX",
         number(cell('WASH_Priority', 35, 2), 2),
         "Mean weighted index value"),
        ("HIGH PRIORITY AREA",
         f"{number(cell('WASH_Priority', 33, 2), 2)} km²",
         "Area in the high-priority class"),
        ("HIGH PRIORITY SHARE",
         percentage(cell('WASH_Priority', 34, 2)),
         "Share of classified study area"),
        ("VERY HIGH PRIORITY AREA",
         f"{number(cell('WASH_Priority', 23, 3), 2)} km²",
         "Area in the very-high class"),
    ])

    section_heading(
        "WASH Priority Class Distribution",
        "Area and percentage by priority class.",
    )
    wash_frame = table_from_rows("WASH_Priority", 18, 23)
    if not wash_frame.empty:
        st.dataframe(wash_frame, use_container_width=True, hide_index=True)
        st.bar_chart(
            wash_frame.set_index("Priority Class")[["Area (km²)"]]
        )

    section_heading(
        "MCDA Criteria and Weights",
        "Weights used in the workbook's multi-criteria decision analysis.",
    )
    show_table("WASH_Priority", 5, 12)

    st.warning(
        "The WASH priority index is a preliminary spatial screening tool. "
        "It does not confirm water quality, source reliability, sanitation "
        "coverage, land ownership, engineering suitability or a final "
        "infrastructure location. Field surveys and technical assessments "
        "are required before implementation."
    )

    section_heading(
        "Planning Interpretation",
        "Interpretations and recommended actions recorded in the workbook.",
    )
    show_table("WASH_Priority", 45, 51)


# =========================================================
# 14. DATA AND METHODOLOGY
# =========================================================

elif page == "Data & Methodology":
    section_heading(
        "Data and Methodology",
        "Project data register, analysis workflow, modelling framework "
        "and validation requirements.",
    )

    if workbook_data is not None:
        tabs = st.tabs([
            "Project Profile",
            "Data Register",
            "Analysis Workflow",
            "Model Weights",
            "Data Limitations",
        ])

        with tabs[0]:
            section_heading(
                "Project Profile",
                "Project identification and study-area information.",
            )
            profile_rows = workbook_data.get("Project_Profile", [])
            profile_records = []
            for row in profile_rows[2:22]:
                if len(row) >= 2 and row[0] is not None:
                    profile_records.append({
                        "Project field": row[0],
                        "Recorded value": row[1],
                    })
            if profile_records:
                st.dataframe(
                    pd.DataFrame(profile_records),
                    use_container_width=True,
                    hide_index=True,
                )

        with tabs[1]:
            section_heading(
                "Geospatial Data Register",
                "Datasets and sources documented in the workbook.",
            )
            show_table("Data_Sources", 5, 17)
            section_heading(
                "Data Quality and Validation",
                "Registered dataset status and completeness.",
            )
            show_table("Data_Sources", 22, 27)

        with tabs[2]:
            section_heading(
                "Geospatial Analysis Workflow",
                "The ten analytical components and their processing methods.",
            )
            show_table("Methodology", 18, 28)
            section_heading(
                "Data Acquisition and Preparation",
                "Input datasets, platforms and expected outputs.",
            )
            show_table("Methodology", 5, 10)

        with tabs[3]:
            section_heading(
                "WASH Model Criteria and Weights",
                "The six criteria and assigned percentage weights.",
            )
            show_table("WASH_Priority", 5, 12)
            section_heading(
                "Model Interpretation",
                "Purpose and interpretation of the weighted criteria.",
            )
            show_table("Methodology", 31, 38)

        with tabs[4]:
            section_heading(
                "Data Limitations and Reliability",
                "Known dataset and model limitations with recommended "
                "verification actions.",
            )
            show_table("Data_Sources", 31, 40)
            section_heading(
                "Validation Requirements",
                "Project-level validation actions documented in the methodology.",
            )
            show_table("Methodology", 45, 51)

    else:
        show_workbook_warning()


# =========================================================
# 15. FOOTER
# =========================================================

st.html(
    """
    <div class="project-footer">
        Powered By MikeAjanja #AjanjaLabs
    </div>
    """
)
