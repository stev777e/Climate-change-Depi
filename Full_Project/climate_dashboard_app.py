"""Interactive 3D Globe & Weather-Themed Climate Change Dashboard Generator.

Builds:
  1. Interactive_Climate_Globe_Dashboard.html — self-contained Plotly.js dashboard
     featuring a rotatable/clickable 3D Orthographic Globe, live per-country KPIs,
     correlations & 6 drilldown charts, subtle atmospheric SVG cloud backdrops,
     8 global analytical KPIs, and all 24 topic-themed charts across Tracks 1–4.
  2. Climate_Change_Static_Dashboard.png — upgraded static EDGAR dashboard with
     fixed quantitative KPIs and non-overlapping greenhouse gas labels.

Usage:
  python climate_dashboard_app.py            # Build HTML + static PNG
  python climate_dashboard_app.py --serve    # Build and serve on http://127.0.0.1:8050
"""

from __future__ import annotations

import argparse
import functools
import http.server
import json
import math
import os
import re
import socketserver
import webbrowser
from decimal import Decimal
from pathlib import Path

import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.patches import Circle, FancyBboxPatch
import numpy as np
import pandas as pd
import plotly
from scipy import stats

BASE_DIR = Path(__file__).resolve().parent

# Compact Natural Earth representative centroids (lon, lat) for 3D globe centering
FALLBACK_CENTROIDS: dict[str, list[float]] = {
    "AFG": [65.24, 34.48], "AGO": [17.54, -12.34], "ALB": [20.07, 41.11], "ARE": [54.33, 24.39],
    "ARG": [-65.17, -35.38], "ARM": [44.95, 40.29], "ATA": [24.21, -80.42], "AUS": [134.49, -25.73],
    "AUT": [14.13, 47.59], "AZE": [47.55, 40.29], "BDI": [29.89, -3.36], "BEL": [4.64, 50.64],
    "BEN": [2.34, 9.65], "BFA": [-1.75, 12.28], "BGD": [90.29, 23.84], "BGR": [25.24, 42.76],
    "BHR": [50.56, 26.07], "BHS": [-77.93, 24.69], "BIH": [17.79, 44.17], "BLR": [28.05, 53.54],
    "BLZ": [-88.72, 17.20], "BOL": [-64.67, -16.71], "BRA": [-49.71, -14.07], "BRB": [-59.54, 13.19],
    "BRN": [114.72, 4.53], "BTN": [90.43, 27.42], "BWA": [23.81, -22.19], "CAF": [20.48, 6.57],
    "CAN": [-106.35, 56.13], "CHE": [8.23, 46.80], "CHL": [-71.36, -37.73], "CHN": [98.77, 36.80],
    "CIV": [-5.56, 7.63], "CMR": [12.74, 5.69], "COD": [23.65, -2.88], "COG": [15.22, -0.84],
    "COL": [-73.08, 3.91], "CRI": [-84.19, 9.97], "CUB": [-79.02, 21.62], "CYP": [33.24, 35.05],
    "CZE": [15.34, 49.74], "DEU": [10.43, 51.43], "DJI": [42.59, 11.77], "DNK": [9.50, 56.26],
    "DOM": [-70.51, 18.89], "DZA": [2.63, 28.16], "ECU": [-78.75, -1.42], "EGY": [29.37, 26.90],
    "ERI": [38.85, 15.36], "ESH": [-13.21, 24.23], "ESP": [-3.65, 40.23], "EST": [25.54, 58.67],
    "ETH": [39.61, 8.63], "FIN": [26.27, 64.50], "FJI": [178.07, -17.71], "FRA": [2.46, 46.56],
    "GAB": [11.79, -0.59], "GBR": [-1.75, 54.22], "GEO": [43.51, 42.17], "GHA": [-1.21, 7.95],
    "GIN": [-10.94, 10.44], "GMB": [-15.39, 13.45], "GNB": [-14.95, 12.05], "GNQ": [10.34, 1.71],
    "GRC": [22.96, 39.07], "GTM": [-90.36, 15.69], "GUY": [-58.97, 4.79], "HND": [-86.62, 14.82],
    "HRV": [16.41, 45.09], "HTI": [-72.69, 18.94], "HUN": [19.40, 47.17], "IDN": [117.36, -0.97],
    "IND": [79.18, 21.87], "IRL": [-8.14, 53.18], "IRN": [54.30, 32.56], "IRQ": [43.77, 33.04],
    "ISL": [-18.61, 64.99], "ISR": [34.86, 31.44], "ITA": [12.57, 42.79], "JAM": [-77.32, 18.15],
    "JOR": [36.79, 31.25], "JPN": [138.03, 36.20], "KAZ": [67.19, 48.16], "KEN": [37.86, 0.54],
    "KGZ": [74.56, 41.46], "KHM": [104.92, 12.72], "KOR": [127.84, 36.36], "KWT": [47.59, 29.34],
    "LAO": [103.76, 18.50], "LBN": [35.89, 33.92], "LBR": [-9.32, 6.45], "LBY": [18.01, 27.04],
    "LKA": [80.70, 7.61], "LSO": [28.24, -29.58], "LTU": [23.90, 55.34], "LUX": [6.09, 49.77],
    "LVA": [24.91, 56.85], "MAR": [-6.32, 31.84], "MDA": [28.47, 47.20], "MDG": [46.70, -19.37],
    "MEX": [-102.53, 23.95], "MKD": [21.70, 41.60], "MLI": [-3.54, 17.35], "MMR": [96.49, 21.18],
    "MNE": [19.24, 42.79], "MNG": [103.07, 46.84], "MOZ": [35.53, -17.27], "MRT": [-10.33, 20.26],
    "MWI": [34.29, -13.22], "MYS": [109.70, 3.79], "NAM": [17.22, -22.13], "NER": [9.40, 17.42],
    "NGA": [8.11, 9.59], "NIC": [-85.03, 12.84], "NLD": [5.29, 52.13], "NOR": [10.75, 64.50],
    "NPL": [83.94, 28.26], "NZL": [171.78, -41.84], "OMN": [56.09, 20.60], "PAK": [69.39, 29.97],
    "PAN": [-80.12, 8.52], "PER": [-74.38, -9.16], "PHL": [122.88, 11.78], "PNG": [145.21, -6.48],
    "POL": [19.40, 52.12], "PRK": [127.19, 40.15], "PRT": [-8.50, 39.60], "PRY": [-58.40, -23.23],
    "PSE": [35.25, 31.95], "QAT": [51.19, 25.32], "ROU": [24.97, 45.84], "RUS": [96.69, 61.99],
    "RWA": [29.92, -1.99], "SAU": [44.54, 24.13], "SDN": [29.94, 15.99], "SEN": [-14.47, 14.37],
    "SGP": [103.82, 1.35], "SLB": [159.63, -8.92], "SLE": [-11.79, 8.56], "SLV": [-88.87, 13.73],
    "SOM": [45.71, 4.75], "SRB": [20.79, 44.22], "SSD": [30.25, 7.31], "SUR": [-55.91, 4.13],
    "SVK": [19.49, 48.71], "SVN": [14.83, 46.12], "SWE": [16.75, 62.78], "SWZ": [31.49, -26.56],
    "SYR": [38.50, 35.01], "TCD": [18.64, 15.33], "TGO": [0.97, 8.53], "THA": [101.00, 15.12],
    "TJK": [71.01, 38.53], "TKM": [59.37, 39.12], "TLS": [125.85, -8.82], "TTO": [-61.26, 10.46],
    "TUN": [9.55, 34.12], "TUR": [35.17, 39.06], "TWN": [120.95, 23.75], "TZA": [34.81, -6.27],
    "UGA": [32.39, 1.28], "UKR": [31.38, 49.02], "URY": [-56.01, -32.80], "USA": [-99.31, 37.24],
    "UZB": [63.14, 41.75], "VEN": [-66.18, 7.12], "VNM": [106.30, 16.65], "VUT": [167.09, -15.38],
    "YEM": [47.59, 15.91], "ZAF": [25.09, -29.00], "ZMB": [27.78, -13.45], "ZWE": [29.85, -19.00],
}

COLORS = {
    "background": "#F2F7FB",
    "navy": "#142B42",
    "teal": "#0E8A8A",
    "green": "#4BA384",
    "blue": "#3B7CA8",
    "orange": "#E6963D",
    "gold": "#D4AE52",
    "purple": "#7E70A6",
    "red": "#D96B5C",
    "gray": "#64748B",
    "white": "#FFFFFF",
}

COUNTRY_CODES_BLUE = [
    "AFG", "ALB", "DZA", "AND", "AGO", "ATG", "ARG", "ARM", "AUS", "AUT",
    "AZE", "BHS", "BHR", "BGD", "BRB", "BLR", "BEL", "BLZ", "BEN", "BTN",
    "BOL", "BIH", "BWA", "BRA", "BRN", "BGR", "BFA", "BDI", "KHM", "CMR",
    "CAN", "CPV", "CAF", "TCD", "CHL", "CHN", "COL", "COM", "COG", "COK",
    "CRI", "HRV", "CUB", "CYP", "CZE", "COD", "DNK", "DJI", "DMA", "DOM",
    "ECU", "EGY", "SLV", "GNQ", "ERI", "EST", "SWZ", "ETH", "FJI", "FIN",
    "FRA", "GAB", "GMB", "GEO", "DEU", "GHA", "GRC", "GRD", "GTM", "GIN",
    "GNB", "GUY", "HTI", "HND", "HUN", "ISL", "IND", "IDN", "IRN", "IRQ",
    "IRL", "ISR", "ITA", "CIV", "JAM", "JPN", "JOR", "KAZ", "KEN", "KIR",
    "KWT", "KGZ", "LAO", "LVA", "LBN", "LSO", "LBR", "LBY", "LIE", "LTU",
    "LUX", "MDG", "MWI", "MYS", "MDV", "MLI", "MLT", "MHL", "MRT", "MUS",
    "MEX", "FSM", "MDA", "MCO", "MNG", "MNE", "MAR", "MOZ", "MMR", "NAM",
    "NRU", "NPL", "NLD", "NZL", "NIC", "NER", "NGA", "NIU", "PRK", "MKD",
    "NOR", "OMN", "PAK", "PLW", "PSE", "PAN", "PNG", "PRY", "PER", "PHL",
    "POL", "PRT", "QAT", "ROU", "RUS", "RWA", "KNA", "LCA", "VCT", "WSM",
    "SMR", "STP", "SAU", "SEN", "SRB", "SYC", "SLE", "SGP", "SVK", "SVN",
    "SLB", "SOM", "ZAF", "KOR", "SSD", "ESP", "LKA", "SDN", "SUR", "SWE",
    "CHE", "SYR", "TJK", "THA", "TLS", "TGO", "TON", "TTO", "TUN", "TUR",
    "TKM", "TUV", "UGA", "UKR", "ARE", "GBR", "TZA", "USA", "URY", "UZB",
    "VUT", "VAT", "VEN", "VNM", "YEM", "ZMB", "ZWE",
    None, None, None, None,
]


def clean_json_val(v):
    """Recursively replace NaN/Inf/numpy scalars with JSON-safe primitives."""
    if v is None:
        return None
    if isinstance(v, (bool, np.bool_)):
        return bool(v)
    if isinstance(v, (int, np.integer)):
        return int(v)
    if isinstance(v, (float, np.floating)):
        fv = float(v)
        return None if (math.isnan(fv) or math.isinf(fv)) else round(fv, 6)
    if isinstance(v, dict):
        return {str(k): clean_json_val(val) for k, val in v.items()}
    if isinstance(v, (list, tuple, np.ndarray, pd.Series)):
        return [clean_json_val(x) for x in v]
    if pd.isna(v):
        return None
    return v


def build_track_b_panel() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load or reconstruct Track B macro panel in memory matching notebook Cells 177-189."""
    panel_csv = BASE_DIR / "track_b_country_climate_energy_panel_1970_2025.csv"
    if panel_csv.exists():
        raw_panel = pd.read_csv(panel_csv)
    else:
        # 1. BLUE LULUCF
        blue_raw = pd.read_csv(
            BASE_DIR / "CO2 EMMISIONS BLUE.csv",
            sep=None, engine="python", dtype=str, keep_default_na=False, encoding="utf-8-sig",
        )
        first = blue_raw.columns[0]
        df_blue = blue_raw.set_index(first).T
        df_blue.index.name = "Country"
        df_blue = df_blue.reset_index()
        df_blue.columns = df_blue.columns.astype(str)
        df_blue.insert(1, "Country Code", COUNTRY_CODES_BLUE)
        num_re = re.compile(r"[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?")
        yr_cols_b = list(df_blue.columns[2:])
        for c in yr_cols_b:
            df_blue[c] = pd.to_numeric(
                df_blue[c].map(lambda v: str(v).strip() if num_re.fullmatch(str(v).strip()) else None),
                errors="coerce",
            )
        df_blue = df_blue[df_blue[yr_cols_b].isna().mean(axis=1) <= 0.5].reset_index(drop=True)

        # 2. GDP
        df_gdp = pd.read_csv(BASE_DIR / "GDP PER COUNTRY.csv", dtype=str, encoding="utf-8-sig", keep_default_na=False)
        df_gdp.drop(columns=["Indicator Name", "Indicator Code"], inplace=True)
        for c in df_gdp.columns[2:]:
            df_gdp[c] = pd.to_numeric(df_gdp[c].str.strip(), errors="coerce")
        df_gdp = df_gdp.dropna(subset=df_gdp.columns[2:], how="all").reset_index(drop=True)

        # 3. Population
        df_pop = pd.read_csv(BASE_DIR / "POPULATION PER COUNTRY.csv", dtype=str, encoding="utf-8-sig")
        df_pop.drop(columns=["Indicator Name", "Indicator Code"], inplace=True)
        for c in df_pop.columns[2:]:
            df_pop[c] = pd.to_numeric(df_pop[c].astype(str).str.strip(), errors="coerce")
        df_pop = df_pop.dropna(subset=df_pop.columns[2:], how="all").reset_index(drop=True)

        # 4. Total GHG per capita
        df_cap = pd.read_csv(BASE_DIR / "TOTAL EMISSIONS PER CAPITA.csv", dtype=str, encoding="utf-8-sig", keep_default_na=False)
        for c in df_cap.columns[2:]:
            df_cap[c] = pd.to_numeric(df_cap[c].str.strip(), errors="coerce")
        df_cap = df_cap.dropna(subset=df_cap.columns[2:], how="all").reset_index(drop=True)

        # 5. Total GHG per GDP
        df_tgdp = pd.read_csv(BASE_DIR / "TOTAL EMISSIONS PER GDP.csv", dtype=str, keep_default_na=False, encoding="utf-8-sig")
        df_tgdp.rename(columns={"EDGAR Country Code": "Country Code"}, inplace=True)
        for c in [col for col in df_tgdp.columns if col not in ["Country", "Country Code"]]:
            df_tgdp[c] = pd.to_numeric(df_tgdp[c].str.strip(), errors="coerce")
        df_tgdp = df_tgdp.dropna(subset=[col for col in df_tgdp.columns if col not in ["Country", "Country Code"]], how="all").reset_index(drop=True)

        # 6. Total GHG per country
        df_tot = pd.read_csv(BASE_DIR / "TOTAL EMISSIONS PER COUNTRY.csv", dtype=str, encoding="utf-8-sig", keep_default_na=False)
        df_tot.columns = df_tot.columns.str.strip()
        df_tot.rename(columns={"EDGAR Country Code": "Country Code"}, inplace=True)
        for c in [col for col in df_tot.columns if col.isdigit()]:
            df_tot[c] = pd.to_numeric(df_tot[c].str.strip(), errors="coerce")
        df_tot = df_tot.dropna(subset=[col for col in df_tot.columns if col.isdigit()], how="all").reset_index(drop=True)

        def reshape(df_in: pd.DataFrame, val_name: str) -> pd.DataFrame:
            id_vars = [c for c in ["Country", "Country Code", "EDGAR Country Code", "Country Name"] if c in df_in.columns]
            y_vars = [c for c in df_in.columns if str(c).isdigit() or str(c).replace(".", "", 1).isdigit()]
            m = df_in.melt(id_vars=id_vars, value_vars=y_vars, var_name="year", value_name=val_name)
            for c in id_vars:
                if "Code" in c:
                    m = m.rename(columns={c: "iso_code"})
            m["iso_code"] = m["iso_code"].astype(str).str.strip().str.upper()
            m = m[~m["iso_code"].isin(["", "NAN", "NONE", "NULL"])]
            m["year"] = pd.to_numeric(m["year"], errors="coerce")
            return m[["iso_code", "year", val_name]].dropna(subset=["iso_code", "year"])

        raw_panel = reshape(df_tot, "total_ghg_emissions")
        for d_sub in [
            reshape(df_blue, "co2_blue_emissions"),
            reshape(df_gdp, "real_gdp"),
            reshape(df_pop, "population"),
            reshape(df_cap, "ghg_per_capita"),
            reshape(df_tgdp, "ghg_per_gdp"),
        ]:
            raw_panel = pd.merge(raw_panel, d_sub, on=["iso_code", "year"], how="outer")

        code_to_name = df_tot.set_index("Country Code")["Country"].to_dict()
        code_to_name.update(df_pop.set_index("Country Code")["Country Name"].to_dict())
        raw_panel["country_name"] = raw_panel["iso_code"].map(code_to_name)

    df_macro_global = pd.read_csv(BASE_DIR / "TOTAL EMISSIONS PER GDP.csv", dtype=str, encoding="utf-8-sig")
    df_cap_global = pd.read_csv(BASE_DIR / "TOTAL EMISSIONS PER CAPITA.csv", dtype=str, encoding="utf-8-sig")
    g_gdp_row = df_macro_global[df_macro_global["EDGAR Country Code"] == "GLOBAL TOTAL"].iloc[0]
    g_cap_row = df_cap_global[df_cap_global["EDGAR Country Code"] == "GLOBAL TOTAL"].iloc[0]

    panel = raw_panel[raw_panel["year"].between(1970, 2025)].copy()
    aggregates = {"AIR", "SEA", "EU27", "GLOBAL TOTAL", "ANT", "SCG", "ESH", "NAN"}
    panel = panel[panel["iso_code"].astype(str).str.fullmatch(r"[A-Z]{3}") & ~panel["iso_code"].isin(aggregates)].copy()
    panel["country_name"] = panel.groupby("iso_code")["country_name"].ffill().bfill()
    panel["country_name"] = panel["country_name"].fillna(panel["iso_code"]).astype(str)
    panel["ghg_per_capita"] = (panel["total_ghg_emissions"] * 1e6) / panel["population"]
    panel["ghg_per_gdp"] = (panel["total_ghg_emissions"] * 1e6) / panel["real_gdp"]
    panel["gdp_per_capita"] = panel["real_gdp"] / panel["population"]

    global_intensity_df = pd.DataFrame({
        "year": list(range(1990, 2026)),
        "global_ghg_per_gdp": [float(g_gdp_row[str(y)]) for y in range(1990, 2026)],
        "global_ghg_per_cap": [float(g_cap_row[str(y)]) for y in range(1990, 2026)],
        "global_ghg_per_cap_1970": float(g_cap_row["1970"]),
    })
    return panel, global_intensity_df


def load_all_data() -> dict:
    """Load and compute all metrics, charts, KPIs, and per-country payloads."""
    # --- Track A: Global Climate & Atmospheric Forcing ---
    ta = pd.read_csv(BASE_DIR / "track_a_monthly_global_climate_1979_2026.csv")
    ta["date_str"] = ta["date"].astype(str)
    ta["temp_smooth"] = ta["temp_anomaly_c"].rolling(12, min_periods=6).mean()

    base_1979 = ta[ta["year"] == 1979]
    co2_base = float(base_1979["co2_trend_ppm"].mean())
    ch4_base = float(ta["ch4_trend_ppb"].dropna().iloc[:12].mean())
    n2o_base = float(ta["n2o_trend_ppb"].dropna().iloc[:12].mean())
    cfc_base = float(base_1979["cfc12_ppt"].mean())

    ta["co2_idx"] = (ta["co2_trend_ppm"] / co2_base) * 100.0
    ta["ch4_idx"] = (ta["ch4_trend_ppb"] / ch4_base) * 100.0
    ta["n2o_idx"] = (ta["n2o_trend_ppb"] / n2o_base) * 100.0
    ta["cfc_idx"] = (ta["cfc12_ppt"] / cfc_base) * 100.0

    ta_ann = ta[ta["year"] < 2026].groupby("year")[
        ["temp_anomaly_c", "co2_trend_ppm", "ch4_trend_ppb", "n2o_trend_ppb", "cfc12_ppt"]
    ].mean().reset_index()

    # Decadal summary (1980s+)
    tmp_dec = ta.dropna(subset=["temp_anomaly_c"]).copy()
    tmp_dec["decade"] = (tmp_dec["year"] // 10) * 10
    tmp_dec = tmp_dec[tmp_dec["decade"] >= 1980]
    grp_dec = tmp_dec.groupby("decade")["temp_anomaly_c"]
    dec_labels = [f"{d}s*" if d == 2020 else f"{d}s" for d in grp_dec.groups.keys()]
    dec_means = grp_dec.mean().values
    dec_stds = grp_dec.std().values
    dec_counts = grp_dec.count().values
    dec_rates = [None] + [float(dec_means[i] - dec_means[i - 1]) for i in range(1, len(dec_means))]

    # Seasonal breathing cycle
    ta["co2_dev"] = ta["co2_ppm"] - ta["co2_trend_ppm"]
    ta["ch4_dev"] = ta["ch4_ppb"] - ta["ch4_trend_ppb"]
    cyc = ta.groupby("month")[["co2_dev", "ch4_dev"]].mean()
    month_abbr = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

    # Regressions
    def linreg_pack(df_sub: pd.DataFrame, xcol: str, ycol: str) -> dict:
        s = df_sub.dropna(subset=[xcol, ycol])
        r, p = stats.pearsonr(s[xcol], s[ycol])
        slope, intercept, _, _, _ = stats.linregress(s[xcol], s[ycol])
        return {
            "x": s[xcol].tolist(),
            "y": s[ycol].tolist(),
            "r": float(r),
            "r2": float(r ** 2),
            "p": float(p),
            "slope": float(slope),
            "intercept": float(intercept),
            "n": int(len(s)),
        }

    corr_cols = ["temp_anomaly_c", "co2_trend_ppm", "ch4_trend_ppb", "n2o_trend_ppb", "cfc12_ppt"]
    corr_full = ta[corr_cols].corr().round(3).values.tolist()
    corr_post = ta[ta["year"] >= 2001][corr_cols].corr().round(3).values.tolist()

    # --- Track 2: EDGAR Country & Macro ---
    df_edgar = pd.read_csv(BASE_DIR / "person2_edgar_clean.csv")
    df_macro = pd.read_csv(BASE_DIR / "person2_edgar_macro_benchmarks.csv")
    df_edgar["iso_code"] = df_edgar["iso_code"].astype(str).str.strip().str.upper()
    df_edgar["Country"] = df_edgar["Country"].astype(str).str.strip()
    df_edgar["year"] = pd.to_numeric(df_edgar["year"], errors="coerce")
    df_edgar["emissions_mtco2eq"] = pd.to_numeric(df_edgar["emissions_mtco2eq"], errors="coerce")

    excluded_codes = {"GLOBAL", "GLOBAL TOTAL", "EU27", "AIR", "SEA"}
    df_gt_series = df_edgar[df_edgar["iso_code"] == "GLOBAL TOTAL"].sort_values("year")
    df_country = df_edgar[
        ~df_edgar["iso_code"].isin(excluded_codes) & df_edgar["Country"].str.upper().ne("GLOBAL TOTAL")
    ].dropna(subset=["Country", "iso_code", "year", "emissions_mtco2eq"]).copy()
    df_country["year"] = df_country["year"].astype(int)

    sector_cols = [
        "Power Industry", "Transport", "Agriculture", "Industrial Combustion",
        "Processes", "Buildings", "Fuel Production", "Waste",
    ]
    gas_cols = ["CO2", "GWP_100_AR5_CH4", "GWP_100_AR5_N2O", "GWP_100_AR5_F-gases"]
    gas_labels = {"CO2": "CO2", "GWP_100_AR5_CH4": "CH4", "GWP_100_AR5_N2O": "N2O", "GWP_100_AR5_F-gases": "F-gases"}
    for col in sector_cols + gas_cols:
        df_country[col] = pd.to_numeric(df_country[col], errors="coerce")

    latest_year = int(df_country["year"].max())
    annual_national = df_country.groupby("year")["emissions_mtco2eq"].sum()
    cumulative = (
        df_country.groupby(["iso_code", "Country"])["emissions_mtco2eq"]
        .sum().reset_index().sort_values("emissions_mtco2eq", ascending=False).reset_index(drop=True)
    )
    cumulative["rank_cum"] = cumulative.index + 1

    latest_data = (
        df_country[df_country["year"] == latest_year]
        .sort_values("emissions_mtco2eq", ascending=False).reset_index(drop=True)
    )
    latest_data["rank_2025"] = latest_data.index + 1

    top15_cum = cumulative.head(15).copy()
    top15_latest = latest_data.head(15).copy()
    top10_codes = cumulative.head(10)["iso_code"].tolist()

    sector_totals = df_country[sector_cols].sum().sort_values(ascending=False)
    gas_totals = df_country[gas_cols].sum().sort_values(ascending=False)
    gas_totals.index = [gas_labels[g] for g in gas_totals.index]

    top15_codes = top15_cum["iso_code"].tolist()
    top15_names = top15_cum["Country"].tolist()
    sec_heat_abs = df_country[df_country["iso_code"].isin(top15_codes)].groupby("Country")[sector_cols].sum().reindex(top15_names).fillna(0)
    sec_heat_pct = sec_heat_abs.div(sec_heat_abs.sum(axis=1), axis=0) * 100.0
    gas_heat_abs = df_country[df_country["iso_code"].isin(top15_codes)].groupby("Country")[gas_cols].sum().reindex(top15_names).fillna(0)
    gas_heat_abs.columns = [gas_labels[g] for g in gas_heat_abs.columns]
    gas_heat_pct = gas_heat_abs.div(gas_heat_abs.sum(axis=1), axis=0) * 100.0

    # Growth index (Top 5 + AIR + SEA)
    top5_codes = cumulative.head(5)["iso_code"].tolist()
    df_top5_g = df_country[df_country["iso_code"].isin(top5_codes)][["iso_code", "Country", "year", "emissions_mtco2eq"]].copy()
    df_air_sea = df_macro[
        df_macro["iso_code"].astype(str).str.upper().isin(["AIR", "SEA"])
        & df_macro["data_type"].astype(str).str.lower().eq("total")
    ][["iso_code", "Country", "year", "emissions_mtco2eq"]].copy()
    df_growth = pd.concat([df_top5_g, df_air_sea], ignore_index=True).dropna(subset=["iso_code", "year", "emissions_mtco2eq"])
    df_growth["year"] = df_growth["year"].astype(int)
    base_1970 = df_growth[df_growth["year"] == 1970][["iso_code", "emissions_mtco2eq"]].drop_duplicates("iso_code").rename(columns={"emissions_mtco2eq": "em_1970"})
    df_growth = df_growth.merge(base_1970, on="iso_code", how="left")
    df_growth["growth_idx"] = (df_growth["emissions_mtco2eq"] / df_growth["em_1970"]) * 100.0

    # --- Track 3: Mahmoud Macro Panel, Decoupling, EKC, LULUCF ---
    panel, global_intensity_df = build_track_b_panel()
    last_2023 = panel[panel["year"] == 2023].dropna(subset=["total_ghg_emissions", "real_gdp", "population"])
    tb_corr = pd.DataFrame({
        "pearson_raw": last_2023[["total_ghg_emissions", "real_gdp", "population"]].corr().iloc[0, 1:],
        "pearson_log": np.log(last_2023[["total_ghg_emissions", "real_gdp", "population"]].clip(lower=1e-9)).corr().iloc[0, 1:],
        "spearman": last_2023[["total_ghg_emissions", "real_gdp", "population"]].corr("spearman").iloc[0, 1:],
    }).round(3)

    rank_shift_df = last_2023[["iso_code", "country_name", "total_ghg_emissions", "ghg_per_capita"]].copy()
    rank_shift_df["rank_total"] = rank_shift_df["total_ghg_emissions"].rank(ascending=False).astype(int)
    rank_shift_df["rank_per_capita"] = rank_shift_df["ghg_per_capita"].rank(ascending=False).astype(int)
    rank_shift_df["rank_shift"] = rank_shift_df["rank_total"] - rank_shift_df["rank_per_capita"]

    a_05 = panel[panel["year"] == 2005].set_index("iso_code")
    b_25 = panel[panel["year"] == 2025].set_index("iso_code")
    dec = pd.DataFrame({
        "country_name": b_25["country_name"],
        "gdp_growth_pct": (b_25["real_gdp"] / a_05["real_gdp"] - 1.0) * 100.0,
        "ghg_change_pct": (b_25["total_ghg_emissions"] / a_05["total_ghg_emissions"] - 1.0) * 100.0,
        "population": b_25["population"],
        "gdp_pc_2025": b_25["gdp_per_capita"],
    }).dropna(subset=["gdp_growth_pct", "ghg_change_pct"])
    dec["absolute_decoupling"] = (dec["gdp_growth_pct"] > 0) & (dec["ghg_change_pct"] < 0)
    bins = [0, 1_200, 4_500, 14_000, np.inf]
    dec["income_group"] = pd.cut(dec["gdp_pc_2025"], bins, labels=["Low", "Lower-middle", "Upper-middle", "High"]).astype(object).fillna("Unknown")

    ekc = panel[panel["year"] == 2025].dropna(subset=["gdp_per_capita", "ghg_per_capita", "population"]).copy()
    ekc = ekc[(ekc["gdp_per_capita"] > 0) & (ekc["ghg_per_capita"] > 0)]
    x_ekc = np.log10(ekc["gdp_per_capita"].values)
    y_ekc = np.log10(ekc["ghg_per_capita"].values)
    c2, c1, c0 = np.polyfit(x_ekc, y_ekc, 2)
    xs_ekc = np.linspace(x_ekc.min(), x_ekc.max(), 120)
    ekc_curve_x = (10 ** xs_ekc).tolist()
    ekc_curve_y = (10 ** (c2 * xs_ekc ** 2 + c1 * xs_ekc + c0)).tolist()

    last_lu_y = int(panel.loc[panel["co2_blue_emissions"].notna(), "year"].max())
    win_lu = panel[panel["year"].between(last_lu_y - 9, last_lu_y)]
    g_lu = win_lu.groupby("iso_code")
    lu = pd.DataFrame({
        "country_name": g_lu["country_name"].last(),
        "mean": g_lu["co2_blue_emissions"].mean(),
        "lo": g_lu["co2_blue_emissions"].min(),
        "hi": g_lu["co2_blue_emissions"].max(),
    }).dropna(subset=["mean"])
    lu["class"] = np.where(lu["mean"] < 0, "Net sink", "Net emitter")
    lu_top = pd.concat([lu.nsmallest(15, "mean"), lu.nlargest(15, "mean")]).sort_values("mean")

    # --- Track 4: Ahmed Energy Transition ---
    df_owid_clean = pd.read_csv(BASE_DIR / "cleaned_data.csv")
    df_owid_raw = pd.read_csv(BASE_DIR / "owid-energy-data.csv")
    df_world = df_owid_raw[(df_owid_raw["country"] == "World") & (df_owid_raw["year"].between(2000, 2023))].sort_values("year")

    df_e23 = df_owid_clean[df_owid_clean["year"] == 2023].dropna(subset=["greenhouse_gas_emissions", "carbon_intensity_elec"]).copy()
    e_corr_cols = [
        "primary_energy_consumption", "electricity_generation", "greenhouse_gas_emissions",
        "carbon_intensity_elec", "coal_share_elec", "gas_share_elec", "renewables_share_elec", "low_carbon_share_elec",
    ]
    e_corr_mat = df_e23[e_corr_cols].corr().round(2).values.tolist()
    r_clean_ci, p_clean_ci = stats.pearsonr(df_e23["low_carbon_share_elec"], df_e23["carbon_intensity_elec"])
    sl_lc, int_lc, _, _, _ = stats.linregress(df_e23["low_carbon_share_elec"], df_e23["carbon_intensity_elec"])

    p05_e = df_owid_clean[df_owid_clean["year"] == 2005].set_index("country")
    p23_e = df_owid_clean[df_owid_clean["year"] == 2023].set_index("country")
    comp_e = pd.DataFrame({
        "ci_2005": p05_e["carbon_intensity_elec"],
        "ci_2023": p23_e["carbon_intensity_elec"],
        "clean_2005": p05_e["low_carbon_share_elec"],
        "clean_2023": p23_e["low_carbon_share_elec"],
    }).dropna()
    comp_e["ci_chg"] = comp_e["ci_2023"] - comp_e["ci_2005"]
    comp_e["clean_chg"] = comp_e["clean_2023"] - comp_e["clean_2005"]
    pct_clean_cut_ci = float((comp_e[comp_e["clean_chg"] > 5]["ci_chg"] < 0).mean() * 100.0)

    high_coal_ci = df_e23[df_e23["coal_share_elec"] > 30]["carbon_intensity_elec"].dropna()
    clean_leader_ci = df_e23[df_e23["low_carbon_share_elec"] > 50]["carbon_intensity_elec"].dropna()
    t_stat_coal, p_ttest_coal = stats.ttest_ind(high_coal_ci, clean_leader_ci, equal_var=False)
    coal_groups_order = ["Low Coal (<5%)", "Moderate Coal (5-30%)", "High Coal (>30%)"]
    groups_anova = [df_e23[df_e23["coal_dependency_group"] == g]["carbon_intensity_elec"].dropna().values for g in coal_groups_order]
    f_anova, p_anova = stats.f_oneway(*groups_anova)
    wilcox_stat, p_wilcox = stats.wilcoxon(comp_e["ci_2005"], comp_e["ci_2023"])

    top5_e23 = df_e23.nlargest(5, "greenhouse_gas_emissions").copy()

    # Pure NumPy OLS model (same features & split as Cell 226-228)
    ols_features = ["coal_share_elec", "gas_share_elec", "oil_share_elec", "renewables_share_elec", "nuclear_share_elec", "per_capita_electricity"]
    model_df = df_owid_clean.dropna(subset=ols_features + ["carbon_intensity_elec"]).copy()
    tr_m = model_df[model_df["year"] < 2022]
    te_m = model_df[model_df["year"] >= 2022]
    X_tr = np.c_[np.ones(len(tr_m)), tr_m[ols_features].values]
    X_te = np.c_[np.ones(len(te_m)), te_m[ols_features].values]
    y_tr = tr_m["carbon_intensity_elec"].values
    y_te = te_m["carbon_intensity_elec"].values
    beta, _, _, _ = np.linalg.lstsq(X_tr, y_tr, rcond=None)
    preds_te = X_te.dot(beta)
    r2_ols = float(1.0 - np.sum((y_te - preds_te) ** 2) / np.sum((y_te - y_te.mean()) ** 2))
    rmse_ols = float(np.sqrt(np.mean((y_te - preds_te) ** 2)))
    mae_ols = float(np.mean(np.abs(y_te - preds_te)))

    # --- Global True Analytical KPIs ---
    gt_2025 = float(df_gt_series[df_gt_series["year"] == 2025]["emissions_mtco2eq"].iloc[0])
    gt_2024 = float(df_gt_series[df_gt_series["year"] == 2024]["emissions_mtco2eq"].iloc[0])
    gt_1970 = float(df_gt_series[df_gt_series["year"] == 1970]["emissions_mtco2eq"].iloc[0])
    nat_2025 = float(annual_national.loc[2025])
    nat_2024 = float(annual_national.loc[2024])
    nat_1970 = float(annual_national.loc[1970])
    air_sea_2025 = gt_2025 - nat_2025

    g_gdp_1990 = float(global_intensity_df.loc[global_intensity_df["year"] == 1990, "global_ghg_per_gdp"].iloc[0])
    g_gdp_2025 = float(global_intensity_df.loc[global_intensity_df["year"] == 2025, "global_ghg_per_gdp"].iloc[0])
    g_cap_1970 = float(global_intensity_df["global_ghg_per_cap_1970"].iloc[0])
    g_cap_2025 = float(global_intensity_df.loc[global_intensity_df["year"] == 2025, "global_ghg_per_cap"].iloc[0])

    temp_2025 = float(ta_ann.loc[ta_ann["year"] == 2025, "temp_anomaly_c"].iloc[0])
    temp_2024 = float(ta_ann.loc[ta_ann["year"] == 2024, "temp_anomaly_c"].iloc[0])
    co2_2025 = float(ta_ann.loc[ta_ann["year"] == 2025, "co2_trend_ppm"].iloc[0])
    co2_2024 = float(ta_ann.loc[ta_ann["year"] == 2024, "co2_trend_ppm"].iloc[0])
    co2_latest = float(ta["co2_trend_ppm"].dropna().iloc[-1])
    co2_1979 = float(ta_ann.loc[ta_ann["year"] == 1979, "co2_trend_ppm"].iloc[0])
    ann_co2_temp_r = float(stats.pearsonr(ta_ann["co2_trend_ppm"], ta_ann["temp_anomaly_c"])[0])

    w23 = df_world[df_world["year"] == 2023].iloc[0]
    w00 = df_world[df_world["year"] == 2000].iloc[0]

    global_kpis = [
        {
            "label": "Global GHG Emissions (2025)",
            "value": f"{gt_2025:,.1f} Mt",
            "delta": f"+{(gt_2025 / gt_2024 - 1) * 100:.2f}% YoY",
            "delta_dir": "warn",
            "sub": f"{nat_2025:,.1f} national + {air_sea_2025:,.1f} bunkers | +{(gt_2025 / gt_1970 - 1) * 100:.1f}% vs 1970",
            "icon": "cloud-smoke",
        },
        {
            "label": "Carbon Intensity of GDP (2025)",
            "value": f"{g_gdp_2025:.3f} kg/$",
            "delta": f"{(g_gdp_2025 / g_gdp_1990 - 1) * 100:+.1f}% vs 1990",
            "delta_dir": "good",
            "sub": f"Relative decoupling from {g_gdp_1990:.3f} kg CO2e/$PPP in 1990",
            "icon": "gauge",
        },
        {
            "label": "Global GHG per Capita (2025)",
            "value": f"{g_cap_2025:.2f} t/cap",
            "delta": f"{(g_cap_2025 / g_cap_1970 - 1) * 100:+.1f}% vs 1970",
            "delta_dir": "warn",
            "sub": f"1970 baseline: {g_cap_1970:.2f} tCO2e/person (CAGR +{(gt_2025 / gt_1970) ** (1 / 55) - 1:.2%}/yr)",
            "icon": "users",
        },
        {
            "label": "Surface Temp Anomaly (2025)",
            "value": f"+{temp_2025:.2f} °C",
            "delta": f"+{dec_rates[-1]:.3f} °C/dec",
            "delta_dir": "alert",
            "sub": f"2024 record peak: +{temp_2024:.2f} °C | +{((dec_rates[-1] / dec_rates[2]) - 1) * 100:.0f}% faster vs 1990s->00s",
            "icon": "thermo",
        },
        {
            "label": "Atmospheric CO2 Trend (2026)",
            "value": f"{co2_latest:.1f} ppm",
            "delta": f"+{co2_2025 - co2_2024:.2f} ppm/yr",
            "delta_dir": "alert",
            "sub": f"+{(co2_latest / co2_1979 - 1) * 100:.1f}% vs 1979 ({co2_1979:.1f} ppm) | Temp r = {ann_co2_temp_r:+.3f}",
            "icon": "wind",
        },
        {
            "label": "Absolute Decoupling Rate (05–25)",
            "value": f"{dec['absolute_decoupling'].mean() * 100:.1f}%",
            "delta": f"{int(dec['absolute_decoupling'].sum())} / {len(dec)} nations",
            "delta_dir": "good",
            "sub": f"Grew Real GDP while cutting GHG | Sinks: {int((lu['class'] == 'Net sink').sum())}/{len(lu)} LULUCF",
            "icon": "leaf",
        },
        {
            "label": "Global Low-Carbon Power (2023)",
            "value": f"{float(w23['low_carbon_share_elec']):.1f}%",
            "delta": f"{float(w23['low_carbon_share_elec']) - float(w00['low_carbon_share_elec']):+.1f} pp vs 2000",
            "delta_dir": "good",
            "sub": f"{float(w23['renewables_share_elec']):.1f}% Renewables + {float(w23['nuclear_share_elec']):.1f}% Nuclear ({pct_clean_cut_ci:.1f}% cut CI)",
            "icon": "sun",
        },
        {
            "label": "Global Grid Intensity (2023)",
            "value": f"{float(w23['carbon_intensity_elec']):.1f} g/kWh",
            "delta": f"{(float(w23['carbon_intensity_elec']) / float(w00['carbon_intensity_elec']) - 1) * 100:+.1f}% vs 2000",
            "delta_dir": "good",
            "sub": f"Clean Leaders {clean_leader_ci.mean():.0f} vs High-Coal {high_coal_ci.mean():.0f} gCO2/kWh",
            "icon": "bolt",
        },
    ]

    # --- Country Payload (Union of EDGAR, Track B, OWID) ---
    edgar_by_iso = {iso: grp.sort_values("year") for iso, grp in df_country.groupby("iso_code")}
    panel_by_iso = {iso: grp.sort_values("year") for iso, grp in panel.groupby("iso_code")}
    owid_by_iso = {iso: grp.sort_values("year") for iso, grp in df_owid_clean.groupby("iso_code")}

    rank_2025_map = latest_data.set_index("iso_code")["rank_2025"].to_dict()
    rank_cum_map = cumulative.set_index("iso_code")["rank_cum"].to_dict()
    cum_val_map = cumulative.set_index("iso_code")["emissions_mtco2eq"].to_dict()
    dec_map = dec.to_dict("index")
    lu_map = lu.to_dict("index")

    all_isos = sorted(set(edgar_by_iso.keys()) | set(owid_by_iso.keys()) | (set(panel_by_iso.keys()) & set(FALLBACK_CENTROIDS.keys())))

    def pearson_pair(x_ser: pd.Series, y_ser: pd.Series, label: str) -> dict:
        df_p = pd.concat([pd.to_numeric(x_ser, errors="coerce"), pd.to_numeric(y_ser, errors="coerce")], axis=1).dropna()
        if len(df_p) < 5 or df_p.iloc[:, 0].nunique() < 2 or df_p.iloc[:, 1].nunique() < 2:
            return {"pair": label, "r": None, "r2": None, "p": None, "n": int(len(df_p)), "tag": "Insufficient data"}
        r_v, p_v = stats.pearsonr(df_p.iloc[:, 0], df_p.iloc[:, 1])
        tag = "Strong +" if r_v > 0.7 else ("Strong -" if r_v < -0.7 else ("Moderate +" if r_v > 0.3 else ("Moderate -" if r_v < -0.3 else "Weak / Decoupled")))
        return {"pair": label, "r": float(r_v), "r2": float(r_v ** 2), "p": float(p_v), "n": int(len(df_p)), "tag": tag}

    countries = {}
    for iso in all_isos:
        ed = edgar_by_iso.get(iso)
        tb = panel_by_iso.get(iso)
        ow = owid_by_iso.get(iso)

        name = None
        if ed is not None and not ed.empty:
            name = str(ed["Country"].iloc[-1])
        elif ow is not None and not ow.empty:
            name = str(ow["country"].iloc[-1])
        elif tb is not None and not tb.empty:
            name = str(tb["country_name"].iloc[-1])
        if not name or name.upper() in ("NAN", "NONE"):
            name = iso

        lon, lat = FALLBACK_CENTROIDS.get(iso, [0.0, 20.0])

        # Metrics
        em_2025 = float(ed[ed["year"] == 2025]["emissions_mtco2eq"].iloc[0]) if ed is not None and (ed["year"] == 2025).any() else None
        em_2024 = float(ed[ed["year"] == 2024]["emissions_mtco2eq"].iloc[0]) if ed is not None and (ed["year"] == 2024).any() else None
        em_1970 = float(ed[ed["year"] == 1970]["emissions_mtco2eq"].iloc[0]) if ed is not None and (ed["year"] == 1970).any() else None
        em_yoy = ((em_2025 / em_2024) - 1.0) * 100.0 if (em_2025 is not None and em_2024 and em_2024 > 0) else None
        em_vs70 = ((em_2025 / em_1970) - 1.0) * 100.0 if (em_2025 is not None and em_1970 and em_1970 > 0) else None
        em_cum = float(cum_val_map[iso]) if iso in cum_val_map else None
        em_share = (em_2025 / nat_2025) * 100.0 if em_2025 is not None else None

        tb_25 = tb[tb["year"] == 2025].iloc[0] if tb is not None and (tb["year"] == 2025).any() else None
        tb_latest_pop = tb[tb["population"].notna()].iloc[-1] if tb is not None and tb["population"].notna().any() else None
        tb_latest_gdp = tb[tb["real_gdp"].notna()].iloc[-1] if tb is not None and tb["real_gdp"].notna().any() else None
        ghg_pc = float(tb_25["ghg_per_capita"]) if tb_25 is not None and pd.notna(tb_25["ghg_per_capita"]) else None
        ghg_gdp = float(tb_25["ghg_per_gdp"]) if tb_25 is not None and pd.notna(tb_25["ghg_per_gdp"]) else None
        pop_val = float(tb_latest_pop["population"]) if tb_latest_pop is not None else None
        gdp_val = float(tb_latest_gdp["real_gdp"]) if tb_latest_gdp is not None else None

        dec_info = dec_map.get(iso)
        lu_info = lu_map.get(iso)

        ow_23 = ow[ow["year"] == 2023].iloc[0] if ow is not None and (ow["year"] == 2023).any() else None
        ow_00 = ow[ow["year"] == 2000].iloc[0] if ow is not None and (ow["year"] == 2000).any() else None
        ci_23 = float(ow_23["carbon_intensity_elec"]) if ow_23 is not None and pd.notna(ow_23["carbon_intensity_elec"]) else None
        lc_23 = float(ow_23["low_carbon_share_elec"]) if ow_23 is not None and pd.notna(ow_23["low_carbon_share_elec"]) else None
        lc_00 = float(ow_00["low_carbon_share_elec"]) if ow_00 is not None and pd.notna(ow_00["low_carbon_share_elec"]) else None
        coal_23 = float(ow_23["coal_share_elec"]) if ow_23 is not None and pd.notna(ow_23["coal_share_elec"]) else None

        # Per-country correlations
        corrs = []
        if ed is not None:
            corrs.append(pearson_pair(ed["year"], ed["emissions_mtco2eq"], "Year vs Total GHG (1970–2025)"))
        if tb is not None:
            corrs.append(pearson_pair(tb["real_gdp"], tb["total_ghg_emissions"], "Real GDP vs Total GHG (1970–2025)"))
            corrs.append(pearson_pair(tb["population"], tb["total_ghg_emissions"], "Population vs Total GHG (1970–2025)"))
        if ow is not None:
            corrs.append(pearson_pair(ow["primary_energy_consumption"], ow["greenhouse_gas_emissions"], "Primary Energy vs GHG (2000–2023)"))
            corrs.append(pearson_pair(ow["low_carbon_share_elec"], ow["carbon_intensity_elec"], "Low-Carbon % vs Grid Intensity"))
            corrs.append(pearson_pair(ow["coal_share_elec"], ow["carbon_intensity_elec"], "Coal % vs Grid Intensity"))

        # EDGAR series
        ed_dict = {}
        if ed is not None and not ed.empty:
            base_e = float(ed.iloc[0]["emissions_mtco2eq"])
            g_idx = ((ed["emissions_mtco2eq"] / base_e) * 100.0).tolist() if base_e > 0 else [None] * len(ed)
            ed_25_row = ed[ed["year"] == 2025].iloc[0] if (ed["year"] == 2025).any() else ed.iloc[-1]
            ed_dict = {
                "years": ed["year"].tolist(),
                "total": ed["emissions_mtco2eq"].tolist(),
                "growth_idx": g_idx,
                "cum_curve": ed["emissions_mtco2eq"].cumsum().tolist(),
                "sectors": {c: ed[c].tolist() for c in sector_cols},
                "sectors_2025": {c: float(ed_25_row[c]) if pd.notna(ed_25_row[c]) else 0.0 for c in sector_cols},
                "gases": {gas_labels[c]: ed[c].tolist() for c in gas_cols},
                "gases_2025": {gas_labels[c]: float(ed_25_row[c]) if pd.notna(ed_25_row[c]) else 0.0 for c in gas_cols},
            }

        # Track B series
        tb_dict = {}
        if tb is not None and not tb.empty:
            tb_sub = tb[tb["year"] >= 1970].copy()
            b05 = tb_sub[tb_sub["year"] == 2005]
            gdp05 = float(b05["real_gdp"].iloc[0]) if not b05.empty and pd.notna(b05["real_gdp"].iloc[0]) and b05["real_gdp"].iloc[0] > 0 else None
            ghg05 = float(b05["total_ghg_emissions"].iloc[0]) if not b05.empty and pd.notna(b05["total_ghg_emissions"].iloc[0]) and b05["total_ghg_emissions"].iloc[0] > 0 else None
            cap05 = float(b05["ghg_per_capita"].iloc[0]) if not b05.empty and pd.notna(b05["ghg_per_capita"].iloc[0]) and b05["ghg_per_capita"].iloc[0] > 0 else None
            lu_sub = tb_sub.dropna(subset=["co2_blue_emissions"])
            tb_dict = {
                "years": tb_sub["year"].astype(int).tolist(),
                "gdp_idx05": ((tb_sub["real_gdp"] / gdp05) * 100.0).tolist() if gdp05 else [],
                "ghg_idx05": ((tb_sub["total_ghg_emissions"] / ghg05) * 100.0).tolist() if ghg05 else [],
                "cap_idx05": ((tb_sub["ghg_per_capita"] / cap05) * 100.0).tolist() if cap05 else [],
                "blue_years": lu_sub["year"].astype(int).tolist(),
                "blue_vals": lu_sub["co2_blue_emissions"].tolist(),
            }

        # OWID series
        ow_dict = {}
        if ow is not None and not ow.empty:
            ow_dict = {
                "years": ow["year"].astype(int).tolist(),
                "ci": ow["carbon_intensity_elec"].tolist(),
                "low_carbon": ow["low_carbon_share_elec"].tolist(),
                "coal": ow["coal_share_elec"].tolist(),
                "gas": ow["gas_share_elec"].tolist(),
                "oil": ow["oil_share_elec"].tolist(),
                "hydro": ow["hydro_share_elec"].tolist(),
                "wind": ow["wind_share_elec"].tolist(),
                "solar": ow["solar_share_elec"].tolist(),
                "nuclear": ow["nuclear_share_elec"].tolist(),
                "gen_twh": ow["electricity_generation"].tolist(),
            }

        countries[iso] = {
            "iso": iso,
            "name": name,
            "lon": lon,
            "lat": lat,
            "summary": {
                "em_2025": em_2025,
                "em_yoy_pct": em_yoy,
                "em_vs70_pct": em_vs70,
                "em_cum": em_cum,
                "em_share_pct": em_share,
                "rank_2025": rank_2025_map.get(iso),
                "rank_cum": rank_cum_map.get(iso),
                "ghg_pc_2025": ghg_pc,
                "ghg_gdp_2025": ghg_gdp,
                "pop_latest": pop_val,
                "gdp_latest": gdp_val,
                "gdp_chg_05_25": float(dec_info["gdp_growth_pct"]) if dec_info else None,
                "ghg_chg_05_25": float(dec_info["ghg_change_pct"]) if dec_info else None,
                "abs_decoupling": bool(dec_info["absolute_decoupling"]) if dec_info else None,
                "income_group": str(dec_info["income_group"]) if dec_info else None,
                "lulucf_mean": float(lu_info["mean"]) if lu_info else None,
                "lulucf_class": str(lu_info["class"]) if lu_info else None,
                "ci_2023": ci_23,
                "lc_2023": lc_23,
                "lc_chg_00_23": (lc_23 - lc_00) if (lc_23 is not None and lc_00 is not None) else None,
                "coal_2023": coal_23,
                "coal_group": str(ow_23["coal_dependency_group"]) if ow_23 is not None and pd.notna(ow_23["coal_dependency_group"]) else None,
                "clean_group": str(ow_23["clean_energy_group"]) if ow_23 is not None and pd.notna(ow_23["clean_energy_group"]) else None,
            },
            "correlations": corrs,
            "edgar": ed_dict,
            "track_b": tb_dict,
            "owid": ow_dict,
        }

    # --- Global Tab Payloads ---
    payload = {
        "global_kpis": global_kpis,
        "countries": countries,
        "edgar_tab": {
            "years": annual_national.index.tolist(),
            "national_sum": annual_national.values.tolist(),
            "global_total": df_gt_series["emissions_mtco2eq"].tolist(),
            "top15_2025_names": top15_latest["Country"].tolist()[::-1],
            "top15_2025_vals": top15_latest["emissions_mtco2eq"].tolist()[::-1],
            "top15_cum_names": top15_cum["Country"].tolist()[::-1],
            "top15_cum_vals": top15_cum["emissions_mtco2eq"].tolist()[::-1],
            "top10_trajectories": [
                {
                    "iso": code,
                    "name": df_country[df_country["iso_code"] == code]["Country"].iloc[0],
                    "years": df_country[df_country["iso_code"] == code].sort_values("year")["year"].tolist(),
                    "annual": df_country[df_country["iso_code"] == code].sort_values("year")["emissions_mtco2eq"].tolist(),
                    "cum": df_country[df_country["iso_code"] == code].sort_values("year")["emissions_mtco2eq"].cumsum().tolist(),
                }
                for code in top10_codes
            ],
            "sector_names": sector_totals.index.tolist()[::-1],
            "sector_vals": sector_totals.values.tolist()[::-1],
            "gas_names": gas_totals.index.tolist(),
            "gas_vals": gas_totals.values.tolist(),
            "heat_countries": top15_names[::-1],
            "heat_sectors": sector_cols,
            "heat_sec_abs": sec_heat_abs.iloc[::-1].values.tolist(),
            "heat_sec_pct": sec_heat_pct.iloc[::-1].round(1).values.tolist(),
            "heat_gases": ["CO2", "CH4", "N2O", "F-gases"],
            "heat_gas_abs": gas_heat_abs.iloc[::-1].values.tolist(),
            "heat_gas_pct": gas_heat_pct.iloc[::-1].round(1).values.tolist(),
            "growth_series": [
                {
                    "name": grp["Country"].iloc[0],
                    "years": grp.sort_values("year")["year"].tolist(),
                    "idx": grp.sort_values("year")["growth_idx"].tolist(),
                }
                for _, grp in df_growth.groupby("iso_code")
            ],
        },
        "weather_tab": {
            "dates": ta["date_str"].tolist(),
            "temp_anomaly": ta["temp_anomaly_c"].tolist(),
            "temp_smooth": ta["temp_smooth"].tolist(),
            "co2_idx": ta["co2_idx"].tolist(),
            "ch4_idx": ta["ch4_idx"].tolist(),
            "n2o_idx": ta["n2o_idx"].tolist(),
            "cfc_idx": ta["cfc_idx"].tolist(),
            "reg_co2": linreg_pack(ta, "co2_trend_ppm", "temp_anomaly_c"),
            "reg_ch4": linreg_pack(ta, "ch4_trend_ppb", "temp_anomaly_c"),
            "reg_n2o": linreg_pack(ta, "n2o_trend_ppb", "temp_anomaly_c"),
            "reg_cfc_pre": linreg_pack(ta[ta["year"] <= 1995], "cfc12_ppt", "temp_anomaly_c"),
            "reg_cfc_post": linreg_pack(ta[ta["year"] >= 2001], "cfc12_ppt", "temp_anomaly_c"),
            "corr_labels": ["Temp (°C)", "CO2 Trend", "CH4 Trend", "N2O Trend", "CFC-12"],
            "corr_full": corr_full,
            "corr_post": corr_post,
            "ann_years": ta_ann["year"].tolist(),
            "ann_co2": ta_ann["co2_trend_ppm"].tolist(),
            "ann_temp": ta_ann["temp_anomaly_c"].tolist(),
            "reg_ann": linreg_pack(ta_ann, "co2_trend_ppm", "temp_anomaly_c"),
            "dec_labels": dec_labels,
            "dec_means": dec_means.tolist(),
            "dec_stds": dec_stds.tolist(),
            "dec_counts": dec_counts.tolist(),
            "dec_rates": dec_rates[1:],
            "dec_pairs": [f"{dec_labels[i - 1]}→{dec_labels[i]}" for i in range(1, len(dec_labels))],
            "months": month_abbr,
            "cyc_co2": cyc["co2_dev"].tolist(),
            "cyc_ch4": cyc["ch4_dev"].tolist(),
        },
        "macro_tab": {
            "decoupling": {
                "iso": dec.index.tolist(),
                "names": dec["country_name"].tolist(),
                "gdp_chg": dec["gdp_growth_pct"].tolist(),
                "ghg_chg": dec["ghg_change_pct"].tolist(),
                "income_group": dec["income_group"].tolist(),
                "abs_dec": dec["absolute_decoupling"].tolist(),
            },
            "ekc": {
                "iso": ekc["iso_code"].tolist(),
                "names": ekc["country_name"].tolist(),
                "gdp_pc": ekc["gdp_per_capita"].tolist(),
                "ghg_pc": ekc["ghg_per_capita"].tolist(),
                "pop": ekc["population"].tolist(),
                "fit_x": ekc_curve_x,
                "fit_y": ekc_curve_y,
            },
            "lulucf": {
                "iso": lu_top.index.tolist(),
                "names": lu_top["country_name"].tolist(),
                "mean": lu_top["mean"].tolist(),
                "err_lo": (lu_top["mean"] - lu_top["lo"]).tolist(),
                "err_hi": (lu_top["hi"] - lu_top["mean"]).tolist(),
                "sinks_count": int((lu["class"] == "Net sink").sum()),
                "emitters_count": int((lu["class"] == "Net emitter").sum()),
            },
            "corr_metrics": tb_corr.index.tolist(),
            "corr_raw": tb_corr["pearson_raw"].tolist(),
            "corr_log": tb_corr["pearson_log"].tolist(),
            "corr_spearman": tb_corr["spearman"].tolist(),
            "rank_shift_top": rank_shift_df.nsmallest(15, "rank_total")[["country_name", "rank_total", "rank_per_capita", "rank_shift"]].to_dict("records"),
            "global_intensity_years": global_intensity_df["year"].tolist(),
            "global_ghg_per_gdp": global_intensity_df["global_ghg_per_gdp"].tolist(),
            "global_ghg_per_cap": global_intensity_df["global_ghg_per_cap"].tolist(),
        },
        "energy_tab": {
            "corr_labels": ["Primary Energy", "Elec Gen", "GHG Emiss", "Carbon Int", "Coal %", "Gas %", "Renew %", "Low-Carb %"],
            "corr_mat": e_corr_mat,
            "lc_x": df_e23["low_carbon_share_elec"].tolist(),
            "lc_y": df_e23["carbon_intensity_elec"].tolist(),
            "lc_names": df_e23["country"].tolist(),
            "lc_isos": df_e23["iso_code"].tolist(),
            "lc_r": float(r_clean_ci),
            "lc_slope": float(sl_lc),
            "lc_intercept": float(int_lc),
            "box_groups": [
                {
                    "group": g,
                    "vals": df_e23[df_e23["coal_dependency_group"] == g]["carbon_intensity_elec"].dropna().tolist(),
                    "names": df_e23[df_e23["coal_dependency_group"] == g]["country"].tolist(),
                }
                for g in coal_groups_order
            ],
            "tests": {
                "high_coal_mean": float(high_coal_ci.mean()),
                "clean_leader_mean": float(clean_leader_ci.mean()),
                "t_stat": float(t_stat_coal),
                "p_ttest": f"{p_ttest_coal:.2e}",
                "f_anova": float(f_anova),
                "p_anova": f"{p_anova:.2e}",
                "wilcox_stat": float(wilcox_stat),
                "p_wilcox": f"{p_wilcox:.2e}",
                "pct_clean_cut_ci": pct_clean_cut_ci,
            },
            "top5_names": top5_e23["country"].tolist(),
            "top5_ghg": top5_e23["greenhouse_gas_emissions"].tolist(),
            "top5_coal": top5_e23["coal_share_elec"].tolist(),
            "top5_renew": top5_e23["renewables_share_elec"].tolist(),
            "top5_ci": top5_e23["carbon_intensity_elec"].tolist(),
            "world_years": df_world["year"].astype(int).tolist(),
            "world_coal": df_world["coal_share_elec"].tolist(),
            "world_renew": df_world["renewables_share_elec"].tolist(),
            "world_low_carbon": df_world["low_carbon_share_elec"].tolist(),
            "world_ci": df_world["carbon_intensity_elec"].tolist(),
            "ols": {
                "actual": y_te.tolist(),
                "pred": preds_te.tolist(),
                "names": te_m["country"].tolist(),
                "years": te_m["year"].astype(int).tolist(),
                "r2": r2_ols,
                "rmse": rmse_ols,
                "mae": mae_ols,
            },
        },
        "_meta": {
            "df_country": df_country,
            "df_growth": df_growth,
            "sector_cols": sector_cols,
            "gas_cols": gas_cols,
            "gas_labels": gas_labels,
            "latest_year": latest_year,
            "annual_national": annual_national,
            "df_gt_series": df_gt_series,
            "cumulative": cumulative,
            "latest_data": latest_data,
            "top15_cum": top15_cum,
            "top10_codes": top10_codes,
            "sector_totals": sector_totals,
            "gas_totals": gas_totals,
            "sec_heat_abs": sec_heat_abs,
            "gas_heat_abs": gas_heat_abs,
        },
    }
    return payload


def generate_static_dashboard(payload: dict) -> Path:
    """Render upgraded Climate_Change_Static_Dashboard.png with true KPIs & fixed pie labels."""
    m = payload["_meta"]
    df_country = m["df_country"]
    df_growth = m["df_growth"]
    sector_cols = m["sector_cols"]
    latest_year = m["latest_year"]
    annual_national = m["annual_national"]
    df_gt_series = m["df_gt_series"]
    cumulative = m["cumulative"]
    latest_data = m["latest_data"]
    top15 = m["top15_cum"]
    top10_codes = m["top10_codes"]
    sector_totals = m["sector_totals"]
    gas_totals = m["gas_totals"]
    sec_heat = m["sec_heat_abs"]
    gas_heat = m["gas_heat_abs"]

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.titlecolor": COLORS["navy"],
        "axes.labelcolor": COLORS["gray"],
        "xtick.color": COLORS["gray"],
        "ytick.color": COLORS["gray"],
        "text.color": COLORS["navy"],
        "axes.edgecolor": "#D6E3EE",
        "figure.facecolor": COLORS["background"],
        "axes.facecolor": COLORS["white"],
        "savefig.facecolor": COLORS["background"],
    })

    fig = plt.figure(figsize=(24, 32))
    fig.patch.set_facecolor(COLORS["background"])

    # Subtle decorative cloud silhouette in upper atmospheric header
    for cx, cy, r in [(0.11, 0.962, 0.022), (0.135, 0.968, 0.026), (0.16, 0.962, 0.020),
                      (0.84, 0.960, 0.020), (0.865, 0.967, 0.026), (0.89, 0.960, 0.021)]:
        fig.add_artist(Circle((cx, cy), r, transform=fig.transFigure, facecolor="#FFFFFF", edgecolor="none", alpha=0.55, zorder=0))

    gs = GridSpec(5, 2, figure=fig, left=0.07, right=0.94, top=0.84, bottom=0.04, hspace=0.38, wspace=0.18)

    fig.text(0.5, 0.965, "GLOBAL GREENHOUSE GAS EMISSIONS & CLIMATE TELEMETRY", ha="center", fontsize=24, fontweight="bold", color=COLORS["navy"])
    fig.text(0.5, 0.943, f"EDGAR 2026 | National Inventory, Growth Velocity & Sectoral Drivers | 1970–{latest_year}", ha="center", fontsize=12, color=COLORS["gray"])

    # Compute 4 True Quantitative EDGAR KPIs
    nat_25 = float(annual_national.loc[latest_year])
    nat_24 = float(annual_national.loc[latest_year - 1])
    nat_70 = float(annual_national.loc[1970])
    yoy_pct = (nat_25 / nat_24 - 1.0) * 100.0
    vs70_pct = (nat_25 / nat_70 - 1.0) * 100.0
    cagr_pct = ((nat_25 / nat_70) ** (1.0 / (latest_year - 1970)) - 1.0) * 100.0
    avg_step = (nat_25 - nat_70) / (latest_year - 1970)
    top5_25 = latest_data.head(5)
    top5_share = float(top5_25["emissions_mtco2eq"].sum() / nat_25 * 100.0)
    top3_str = " · ".join(f"{r['iso_code']} {r['emissions_mtco2eq']/nat_25*100:.1f}%" for _, r in top5_25.head(3).iterrows())
    co2_25_share = float(latest_data["CO2"].sum() / nat_25 * 100.0)
    pwr_25_share = float(latest_data["Power Industry"].sum() / nat_25 * 100.0)

    kpis = [
        (f"{latest_year} NATIONAL GHG EMISSIONS", f"{nat_25:,.1f} Mt", f"+{yoy_pct:.2f}% YoY | +{vs70_pct:.1f}% vs 1970"),
        ("HISTORICAL GROWTH RATE (CAGR)", f"+{cagr_pct:.2f}% / yr", f"+{avg_step:,.1f} MtCO2eq/yr avg (1970–{latest_year})"),
        (f"TOP 5 CONCENTRATION ({latest_year})", f"{top5_share:.1f}% Share", top3_str),
        (f"CO2 & POWER DOMINANCE ({latest_year})", f"{co2_25_share:.1f}% CO2", f"Power Sector #1 driver: {pwr_25_share:.1f}% share"),
    ]
    card_positions = [0.07, 0.295, 0.52, 0.745]
    for i, (label, value, sub) in enumerate(kpis):
        x = card_positions[i]
        card = FancyBboxPatch(
            (x, 0.865), 0.19, 0.057,
            boxstyle="round,pad=0.008,rounding_size=0.012",
            transform=fig.transFigure, facecolor=COLORS["white"], edgecolor="#D6E3EE", linewidth=1.2,
        )
        fig.add_artist(card)
        fig.text(x + 0.012, 0.905, label, fontsize=8.8, fontweight="bold", color=COLORS["gray"])
        fig.text(x + 0.012, 0.881, value, fontsize=16.5, fontweight="bold", color=COLORS["teal"])
        fig.text(x + 0.012, 0.869, sub, fontsize=8.0, color=COLORS["navy"], alpha=0.78)

    # Chart 1: Global Annual Emissions Trend
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.plot(annual_national.index, annual_national.values, color=COLORS["teal"], linewidth=2.6, label="208 Countries Sum")
    ax1.plot(df_gt_series["year"], df_gt_series["emissions_mtco2eq"], color=COLORS["navy"], linewidth=2.0, linestyle="--", label="Official Global Total (incl. Bunkers)")
    ax1.fill_between(annual_national.index, annual_national.values, color=COLORS["teal"], alpha=0.12)
    ax1.set_title("Global Annual Emissions Trend", loc="left", pad=12)
    ax1.set_xlabel("Year")
    ax1.set_ylabel("Emissions (MtCO2eq)")
    ax1.legend(frameon=False, fontsize=8.5)
    ax1.grid(axis="y", alpha=0.22)

    # Chart 2: Top 15 Emitters Latest Year
    ax2 = fig.add_subplot(gs[0, 1])
    t15_25 = latest_data.head(15).sort_values("emissions_mtco2eq")
    ax2.barh(t15_25["Country"], t15_25["emissions_mtco2eq"], color=COLORS["blue"])
    ax2.set_title(f"Top 15 Emitters - {latest_year}", loc="left", pad=12)
    ax2.set_xlabel("Emissions (MtCO2eq)")
    ax2.grid(axis="x", alpha=0.22)

    # Chart 3: Top 15 Historical Emitters
    ax3 = fig.add_subplot(gs[1, 0])
    t15_s = top15.sort_values("emissions_mtco2eq")
    ax3.barh(t15_s["Country"], t15_s["emissions_mtco2eq"], color=COLORS["orange"])
    ax3.set_title("Top 15 Historical Emitters (1970–2025)", loc="left", pad=12)
    ax3.set_xlabel("Cumulative Emissions (MtCO2eq)")
    ax3.grid(axis="x", alpha=0.22)

    # Chart 4: Top 10 Trajectories
    ax4 = fig.add_subplot(gs[1, 1])
    for code in top10_codes:
        cd = df_country[df_country["iso_code"] == code].sort_values("year")
        ax4.plot(cd["year"], cd["emissions_mtco2eq"], linewidth=1.7, alpha=0.88, label=cd["Country"].iloc[0])
    ax4.set_title("Annual Emissions - Top 10 Historical Emitters", loc="left", pad=12)
    ax4.set_xlabel("Year")
    ax4.set_ylabel("Emissions (MtCO2eq)")
    ax4.grid(alpha=0.22)
    ax4.legend(fontsize=7.5, ncol=2, frameon=False)

    # Chart 5: Sectoral Contribution
    ax5 = fig.add_subplot(gs[2, 0])
    sec_s = sector_totals.sort_values(ascending=True)
    sec_colors = [COLORS["gray"], COLORS["red"], COLORS["purple"], COLORS["gold"], COLORS["orange"], COLORS["blue"], COLORS["green"], COLORS["teal"]]
    ax5.barh(sec_s.index, sec_s.values, color=sec_colors[: len(sec_s)])
    ax5.set_title("Emissions Contribution by Sector (1970–2025)", loc="left", pad=12)
    ax5.set_xlabel("Cumulative Emissions (MtCO2eq)")
    ax5.grid(axis="x", alpha=0.22)

    # Chart 6: Fixed Greenhouse Gas Donut (No Overlapping Labels)
    ax6 = fig.add_subplot(gs[2, 1])
    gas_colors = [COLORS["green"], COLORS["orange"], COLORS["purple"], COLORS["blue"]]
    total_gas = float(gas_totals.sum())
    wedges, _ = ax6.pie(
        gas_totals.values,
        colors=gas_colors[: len(gas_totals)],
        startangle=140,
        wedgeprops={"edgecolor": "white", "linewidth": 2.2, "width": 0.48},
    )
    legend_labels = [f"{name}: {val / total_gas * 100:.1f}% ({val:,.0f} Mt)" for name, val in zip(gas_totals.index, gas_totals.values)]
    ax6.legend(wedges, legend_labels, title="Greenhouse Gas Share", loc="center left", bbox_to_anchor=(0.90, 0.5), frameon=False, fontsize=9)
    ax6.text(0, 0, f"{total_gas/1e6:.2f}M\nMtCO2eq", ha="center", va="center", fontsize=11, fontweight="bold", color=COLORS["navy"])
    ax6.set_title("Greenhouse Gas Contribution (1970–2025)", loc="left", pad=12)
    ax6.axis("equal")

    # Chart 7: Sectoral Heatmap
    ax7 = fig.add_subplot(gs[3, 0])
    im1 = ax7.imshow(sec_heat.fillna(0).values, aspect="auto", cmap="YlGnBu")
    ax7.set_xticks(range(len(sector_cols)))
    ax7.set_xticklabels(sector_cols, rotation=38, ha="right", fontsize=8)
    ax7.set_yticks(range(len(sec_heat.index)))
    ax7.set_yticklabels(sec_heat.index, fontsize=8)
    ax7.set_title("Sectoral Emissions by Country (Top 15)", loc="left", pad=12)
    fig.colorbar(im1, ax=ax7, fraction=0.046, pad=0.04, label="MtCO2eq")

    # Chart 8: Gas Heatmap
    ax8 = fig.add_subplot(gs[3, 1])
    im2 = ax8.imshow(gas_heat.fillna(0).values, aspect="auto", cmap="PuBu")
    ax8.set_xticks(range(len(gas_heat.columns)))
    ax8.set_xticklabels(gas_heat.columns, fontsize=9)
    ax8.set_yticks(range(len(gas_heat.index)))
    ax8.set_yticklabels(gas_heat.index, fontsize=8)
    ax8.set_title("Greenhouse Gas Emissions by Country (Top 15)", loc="left", pad=12)
    fig.colorbar(im2, ax=ax8, fraction=0.046, pad=0.04, label="MtCO2eq")

    # Chart 9: Growth Index
    ax9 = fig.add_subplot(gs[4, :])
    g_colors = [COLORS["navy"], COLORS["teal"], COLORS["orange"], COLORS["purple"], COLORS["red"], COLORS["green"], COLORS["blue"]]
    for i, country in enumerate(df_growth["Country"].dropna().unique()):
        cd = df_growth[df_growth["Country"] == country].sort_values("year")
        if cd["growth_idx"].notna().any():
            ax9.plot(cd["year"], cd["growth_idx"], linewidth=2.1, color=g_colors[i % len(g_colors)], label=country)
    ax9.axhline(y=100, color=COLORS["gray"], linestyle="--", linewidth=1.4, label="1970 Baseline (100)")
    ax9.set_title("GHG Emissions Growth Index (1970 = 100) — Top 5 + International Aviation & Shipping", loc="left", pad=12)
    ax9.set_xlabel("Year")
    ax9.set_ylabel("Growth Index")
    ax9.grid(alpha=0.22)
    ax9.legend(loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=9, frameon=False)

    for ax in fig.axes:
        if hasattr(ax, "spines"):
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)

    out_png = BASE_DIR / "Climate_Change_Static_Dashboard.png"
    plt.savefig(out_png, dpi=180, bbox_inches="tight", facecolor=COLORS["background"])
    plt.close(fig)
    return out_png


def generate_interactive_html(payload: dict) -> Path:
    """Write self-contained 10-page zero-scroll Interactive_Climate_Globe_Dashboard.html."""
    export_data = {k: v for k, v in payload.items() if k != "_meta"}
    safe_json = json.dumps(clean_json_val(export_data), allow_nan=False, separators=(",", ":"))
    plotly_js = plotly.offline.get_plotlyjs()

    html_template = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Global Climate Observatory — 10-Page Telemetry</title>
<style>
  :root {
    --bg-0: #060d1a;
    --bg-1: #0b192c;
    --card: rgba(17, 34, 56, 0.88);
    --card-soft: rgba(22, 43, 70, 0.74);
    --border: rgba(125, 211, 252, 0.22);
    --text: #e2f1ff;
    --muted: #8fb0cc;
    --accent: #38bdf8;
    --accent-2: #00f5d4;
    --cloud: rgba(186, 230, 253, 0.08);
    --good-bg: rgba(34, 197, 94, 0.16);
    --good-fg: #4ade80;
    --warn-bg: rgba(245, 158, 11, 0.18);
    --warn-fg: #fbbf24;
    --alert-bg: rgba(239, 68, 68, 0.20);
    --alert-fg: #f87171;
    --shadow: 0 12px 32px rgba(0, 0, 0, 0.36);
  }

  /* 10 Distinct Eye-Friendly Low-Glare Themes */
  body[data-theme="orbital"]    { --bg-0:#050b16; --bg-1:#0d1c33; --card:rgba(15,31,54,0.88); --card-soft:rgba(21,42,72,0.74); --border:rgba(56,189,248,0.24); --text:#e2f1ff; --muted:#8cb0cf; --accent:#38bdf8; --accent-2:#2dd4bf; --cloud:rgba(186,230,253,0.08); }
  body[data-theme="nord"]       { --bg-0:#1b212c; --bg-1:#242b38; --card:rgba(46,52,64,0.92); --card-soft:rgba(59,66,82,0.78); --border:rgba(136,192,208,0.24); --text:#eceff4; --muted:#a5b4c7; --accent:#88c0d0; --accent-2:#ebcb8b; --cloud:rgba(216,222,233,0.06); }
  body[data-theme="catppuccin"] { --bg-0:#181a26; --bg-1:#24273a; --card:rgba(36,39,58,0.92); --card-soft:rgba(49,50,68,0.82); --border:rgba(138,173,244,0.24); --text:#cad3f5; --muted:#939ab7; --accent:#8aadf4; --accent-2:#f5a97f; --cloud:rgba(202,211,245,0.06); }
  body[data-theme="tokyonight"] { --bg-0:#16161e; --bg-1:#1a1b26; --card:rgba(36,40,59,0.92); --card-soft:rgba(41,46,66,0.82); --border:rgba(122,162,247,0.24); --text:#c0caf5; --muted:#8994b8; --accent:#7aa2f7; --accent-2:#bb9af7; --cloud:rgba(192,202,245,0.06); }
  body[data-theme="solarized"]  { --bg-0:#041e26; --bg-1:#073642; --card:rgba(9,49,60,0.92); --card-soft:rgba(13,62,75,0.80); --border:rgba(42,161,152,0.28); --text:#eee8d5; --muted:#93a1a1; --accent:#2aa198; --accent-2:#cb4b16; --cloud:rgba(238,232,213,0.06); }
  body[data-theme="rosepine"]   { --bg-0:#191724; --bg-1:#232136; --card:rgba(42,39,63,0.92); --card-soft:rgba(57,53,82,0.80); --border:rgba(235,111,146,0.25); --text:#e0def4; --muted:#908caa; --accent:#eb6f92; --accent-2:#f6c177; --cloud:rgba(224,222,244,0.06); }
  body[data-theme="aurora"]     { --bg-0:#131a24; --bg-1:#1c2533; --card:rgba(31,41,55,0.92); --card-soft:rgba(41,53,70,0.80); --border:rgba(96,165,250,0.24); --text:#e2e8f0; --muted:#94a3b8; --accent:#60a5fa; --accent-2:#f472b6; --cloud:rgba(226,232,240,0.06); }
  body[data-theme="oceanic"]    { --bg-0:#0a1620; --bg-1:#112433; --card:rgba(18,37,52,0.92); --card-soft:rgba(25,49,68,0.82); --border:rgba(45,212,191,0.26); --text:#e2f2f7; --muted:#8fb4c9; --accent:#2dd4bf; --accent-2:#38bdf8; --cloud:rgba(186,230,253,0.06); }
  body[data-theme="boreal"]     { --bg-0:#0d1524; --bg-1:#162238; --card:rgba(24,36,58,0.92); --card-soft:rgba(32,47,74,0.82); --border:rgba(52,211,153,0.26); --text:#e4eef8; --muted:#93abc7; --accent:#34d399; --accent-2:#fb923c; --cloud:rgba(203,213,225,0.06); }
  body[data-theme="onedark"]    { --bg-0:#161b22; --bg-1:#1f252e; --card:rgba(38,44,54,0.92); --card-soft:rgba(48,56,68,0.82); --border:rgba(86,182,194,0.26); --text:#dcdfe4; --muted:#8b95a5; --accent:#56b6c2; --accent-2:#98c379; --cloud:rgba(220,223,228,0.06); }
  body[data-theme="nile"]       { --bg-0:#08121f; --bg-1:#102136; --card:rgba(16,33,54,0.92); --card-soft:rgba(23,45,72,0.82); --border:rgba(245,196,81,0.25); --text:#e6f0fa; --muted:#92adc8; --accent:#f5c451; --accent-2:#2dd4bf; --cloud:rgba(219,234,254,0.06); }

  * { box-sizing: border-box; }
  html, body {
    margin: 0; padding: 0;
    height: 100vh; width: 100vw;
    overflow: hidden;
    font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
    color: var(--text);
    background: radial-gradient(ellipse at 50% 0%, var(--bg-1) 0%, var(--bg-0) 78%);
    transition: background 0.35s ease, color 0.25s ease;
  }

  .sky-backdrop { position: fixed; inset: 0; pointer-events: none; z-index: 0; overflow: hidden; }
  .sky-cloud { position: absolute; fill: var(--cloud); }
  .sky-cloud.c1 { top: 44px; left: -30px; width: 320px; }
  .sky-cloud.c2 { top: 52px; right: 3%; width: 360px; }
  .sky-cloud.c3 { bottom: -18px; left: 26%; width: 420px; opacity: 0.6; }

  .app-shell { position: relative; z-index: 1; display: flex; flex-direction: column; height: 100vh; width: 100%; overflow: hidden; }

  /* Compact 50px Top Bar — all 11 tabs fit with zero horizontal scroll */
  .topbar {
    height: 50px; flex-shrink: 0;
    display: flex; align-items: center; justify-content: space-between; gap: 8px;
    padding: 0 12px;
    background: rgba(10, 18, 30, 0.60);
    backdrop-filter: blur(12px);
    border-bottom: 1px solid var(--border);
  }
  .brand { display: flex; align-items: center; gap: 7px; flex-shrink: 0; }
  .brand-dot { width: 9px; height: 9px; border-radius: 50%; background: var(--accent); box-shadow: 0 0 10px var(--accent); }
  .brand-title { font-size: 13px; font-weight: 800; color: var(--text); white-space: nowrap; }

  .page-tabs { display: flex; align-items: center; gap: 3px; overflow: hidden; flex-wrap: nowrap; }
  .tab-btn {
    border: 1px solid transparent; background: var(--card-soft); color: var(--muted);
    font-size: 10.8px; font-weight: 600; padding: 5px 7px; border-radius: 999px;
    cursor: pointer; white-space: nowrap; transition: all 0.16s ease;
  }
  .tab-btn:hover { color: var(--text); border-color: var(--border); }
  .tab-btn.active { background: var(--accent); color: #09131f; font-weight: 700; border-color: var(--accent); }

  .pager { display: flex; align-items: center; gap: 5px; flex-shrink: 0; }
  .step-btn {
    border: 1px solid var(--border); background: var(--card-soft); color: var(--text);
    width: 26px; height: 26px; border-radius: 7px; cursor: pointer; font-weight: 700;
  }
  .step-btn:hover { border-color: var(--accent); color: var(--accent); }
  .page-counter { font-size: 11px; font-weight: 700; color: var(--muted); min-width: 38px; text-align: center; }

  .stage { flex: 1; min-height: 0; padding: 10px 14px 12px; display: flex; flex-direction: column; overflow: hidden; }
  .page-panel { display: none; flex-direction: column; height: 100%; min-height: 0; gap: 10px; overflow: hidden; }
  .page-panel.active { display: flex; }

  .kpi-strip { flex-shrink: 0; display: grid; gap: 10px; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); }
  .kpi-card {
    position: relative; overflow: hidden; background: var(--card); border: 1px solid var(--border);
    border-radius: 14px; padding: 9px 13px; box-shadow: var(--shadow);
  }
  .kpi-card::after {
    content: ""; position: absolute; right: -16px; bottom: -16px; width: 88px; height: 42px;
    background: radial-gradient(circle, var(--cloud), transparent 72%); pointer-events: none;
  }
  .kpi-top { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
  .kpi-label { font-size: 10.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.45px; color: var(--muted); }
  .kpi-badge { font-size: 10.5px; font-weight: 700; padding: 2px 7px; border-radius: 999px; white-space: nowrap; }
  .kpi-badge.good  { background: var(--good-bg); color: var(--good-fg); }
  .kpi-badge.warn  { background: var(--warn-bg); color: var(--warn-fg); }
  .kpi-badge.alert { background: var(--alert-bg); color: var(--alert-fg); }
  .kpi-value { font-size: 19px; font-weight: 800; color: var(--text); margin: 3px 0 1px; }
  .kpi-sub { font-size: 10.5px; color: var(--muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

  .grid-row { flex: 1; min-height: 0; display: grid; gap: 10px; overflow: hidden; }
  .cols-2 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .cols-3 { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .grid-2x2 { flex: 1; min-height: 0; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); grid-template-rows: repeat(2, minmax(0, 1fr)); gap: 10px; overflow: hidden; }

  .card {
    position: relative; overflow: hidden; display: flex; flex-direction: column; min-height: 0;
    background: var(--card); border: 1px solid var(--border); border-radius: 16px; padding: 11px 13px; box-shadow: var(--shadow);
  }
  .card.cloud-card .card-cloud-bg {
    position: absolute; top: -10px; right: -10px; width: 170px; height: 82px; fill: var(--cloud); pointer-events: none; z-index: 0;
  }
  .card-head { position: relative; z-index: 1; flex-shrink: 0; display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 4px; }
  .card-title { margin: 0; font-size: 13.5px; font-weight: 700; color: var(--text); }
  .card-sub { margin: 1px 0 0; font-size: 11px; color: var(--muted); }
  .plot-box { position: relative; z-index: 1; flex: 1; min-height: 0; width: 100%; height: 100%; overflow: hidden; }

  select, .pill-btn {
    border: 1px solid var(--border); background: var(--card-soft); color: var(--text);
    padding: 5px 10px; border-radius: 9px; font-size: 11.5px; font-weight: 600; outline: none;
  }
  select option { background: #141c2b; color: #e2f1ff; }
  .pill-btn { cursor: pointer; border-radius: 999px; transition: all 0.15s ease; }
  .pill-btn:hover, .pill-btn.active { background: var(--accent); color: #09131f; border-color: var(--accent); }

  /* PAGE 1: FULL-SCREEN IMMERSIVE 3D GLOBE + FLOATING OVERLAY CARD */
  .globe-stage {
    position: relative; flex: 1; min-height: 0; height: 100%; width: 100%;
    border-radius: 18px; border: 1px solid var(--border);
    background: radial-gradient(circle at 50% 50%, rgba(56, 189, 248, 0.16) 0%, rgba(11, 25, 46, 0.72) 48%, rgba(5, 11, 22, 0.96) 100%);
    overflow: hidden; box-shadow: var(--shadow);
  }
  .globe-float-controls {
    position: absolute; top: 14px; left: 16px; z-index: 6;
    display: flex; align-items: center; gap: 8px;
    background: rgba(15, 28, 48, 0.88); backdrop-filter: blur(12px);
    border: 1px solid rgba(125, 211, 252, 0.30); border-radius: 12px; padding: 6px 8px;
    color: #d8ecff;
  }
  .legend-btn-inner { display: inline-flex; align-items: center; gap: 6px; }
  .legend-btn-dot {
    width: 14px; height: 9px; border-radius: 999px; display: inline-block;
    border: 1px solid rgba(255, 255, 255, 0.45);
  }
  .globe-legend-popover {
    display: none;
    position: absolute; bottom: 48px; left: 16px; z-index: 8;
    width: min(306px, calc(100% - 32px));
    background: rgba(13, 25, 45, 0.94); backdrop-filter: blur(16px);
    border: 1px solid rgba(125, 211, 252, 0.34); border-radius: 14px;
    padding: 11px 13px; color: #e2f1ff;
    box-shadow: 0 16px 36px rgba(0, 0, 0, 0.50);
  }
  .globe-legend-popover.open { display: block; }
  .legend-head {
    display: flex; align-items: center; justify-content: space-between; gap: 8px;
    margin-bottom: 4px;
  }
  .legend-title { font-size: 12.5px; font-weight: 800; color: #f0f7ff; }
  .legend-close {
    border: 1px solid rgba(148, 197, 240, 0.25); background: rgba(25, 45, 75, 0.75);
    color: #cbd5e1; border-radius: 999px; width: 22px; height: 22px;
    font-size: 11px; line-height: 1; cursor: pointer;
  }
  .legend-close:hover { border-color: var(--accent); color: #ffffff; }
  .legend-desc { font-size: 10.8px; color: #9cb8d4; margin: 0 0 8px; line-height: 1.35; }
  .legend-ramp {
    height: 10px; border-radius: 999px; border: 1px solid rgba(255, 255, 255, 0.24);
    margin-bottom: 4px;
  }
  .legend-ticks {
    display: flex; justify-content: space-between; font-size: 10px; font-weight: 700;
    color: #cbd5e1; margin-bottom: 8px;
  }
  .legend-stops {
    display: flex; flex-wrap: wrap; gap: 6px 10px;
    padding-top: 6px; border-top: 1px solid rgba(125, 211, 252, 0.16);
  }
  .legend-stop-item { display: inline-flex; align-items: center; gap: 5px; font-size: 10px; color: #cbd5e1; }
  .legend-stop-dot {
    width: 9px; height: 9px; border-radius: 3px; border: 1px solid rgba(255, 255, 255, 0.28); flex-shrink: 0;
  }
  .globe-hud-bottom {
    position: absolute; bottom: 12px; left: 50%; transform: translateX(-50%); z-index: 5; pointer-events: none;
    background: rgba(15, 28, 48, 0.88); backdrop-filter: blur(10px);
    border: 1px solid rgba(125, 211, 252, 0.30);
    padding: 5px 14px; border-radius: 999px; font-size: 11.5px; color: #d8ecff; white-space: nowrap;
  }
  .js-plotly-plot .plotly .modebar {
    background: rgba(15, 26, 44, 0.88) !important;
    border: 1px solid rgba(148, 163, 184, 0.25);
    border-radius: 8px;
    padding: 2px 4px;
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.16s ease;
  }
  .js-plotly-plot:hover .plotly .modebar { opacity: 1; pointer-events: auto; }
  .js-plotly-plot .plotly .modebar-btn svg path { fill: #9fb7d0 !important; }
  .js-plotly-plot .plotly .modebar-btn:hover svg path { fill: var(--accent) !important; }
  .js-plotly-plot .plotly .hoverlayer .hovertext rect {
    fill: rgba(15, 28, 48, 0.94) !important;
    fill-opacity: 1 !important;
    stroke: rgba(148, 197, 240, 0.35);
    stroke-width: 1px;
  }
  .js-plotly-plot .plotly .hoverlayer .hovertext text.name,
  .js-plotly-plot .plotly .hoverlayer .hovertext text.name tspan {
    fill: #e2f1ff !important;
  }

  /* Sleek Floating Country Overlay Card over the Globe */
  .country-float-card {
    display: none;
    position: absolute; top: 20px; right: 18px; bottom: 20px;
    width: min(650px, 50vw);
    z-index: 10;
    flex-direction: column; gap: 8px; overflow: hidden;
    background: rgba(16, 30, 52, 0.94);
    backdrop-filter: blur(18px);
    border: 1px solid rgba(125, 211, 252, 0.34);
    border-radius: 18px; padding: 12px 14px;
    box-shadow: 0 20px 48px rgba(0, 0, 0, 0.55);
  }
  .country-float-card.open { display: flex; }
  .float-head {
    flex-shrink: 0; display: flex; align-items: flex-start; justify-content: space-between; gap: 8px;
    padding-bottom: 8px; border-bottom: 1px solid var(--border);
  }
  .float-kpis {
    flex-shrink: 0; display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 7px;
  }
  .fkpi {
    background: rgba(26, 47, 78, 0.78); border: 1px solid rgba(148, 197, 240, 0.24);
    border-radius: 10px; padding: 6px 8px;
  }
  .fkpi-l { font-size: 9.5px; font-weight: 700; color: #9cc0e0; text-transform: uppercase; }
  .fkpi-v { font-size: 13.5px; font-weight: 800; color: #f0f8ff; margin: 2px 0; }
  .fkpi-s { font-size: 9.5px; color: #94b8d8; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

  .float-toolbar {
    flex-shrink: 0; display: flex; align-items: center; justify-content: space-between; gap: 8px;
  }
  .tag-pill { display: inline-block; padding: 2px 7px; border-radius: 999px; font-size: 10px; font-weight: 700; }
  .tag-pos { background: var(--alert-bg); color: var(--alert-fg); }
  .tag-neg { background: var(--good-bg); color: var(--good-fg); }
  .tag-neu { background: rgba(148, 163, 184, 0.18); color: var(--text); }

  @media (max-width: 960px) {
    html, body { height: auto; overflow-y: auto; }
    .app-shell { height: auto; }
    .stage { overflow: visible; }
    .cols-2, .cols-3, .grid-2x2, .float-kpis { grid-template-columns: 1fr; }
    .globe-stage { height: 540px; }
    .country-float-card { position: static; width: 100%; height: 480px; margin-top: 10px; }
    .plot-box { min-height: 280px; }
  }
</style>
<script>
__PLOTLY_JS__
</script>
</head>
<body data-theme="orbital">

<div class="sky-backdrop" aria-hidden="true">
  <svg class="sky-cloud c1" viewBox="0 0 260 110"><path d="M55,90 H210 C232,90 248,75 248,56 C248,39 235,25 218,23 C212,9 197,0 179,0 C161,0 146,10 139,24 C132,17 122,13 111,13 C88,13 70,30 68,51 C44,52 25,67 25,84 C25,88 38,90 55,90 Z"/></svg>
  <svg class="sky-cloud c2" viewBox="0 0 260 110"><path d="M40,92 H218 C239,92 254,77 254,59 C254,42 241,29 224,27 C216,11 199,1 180,1 C160,1 143,12 136,28 C127,21 116,17 104,17 C81,17 62,34 60,55 C37,56 19,70 19,86 C19,90 28,92 40,92 Z"/></svg>
  <svg class="sky-cloud c3" viewBox="0 0 260 110"><path d="M48,90 H212 C233,90 248,75 248,57 C248,41 235,28 219,26 C211,11 195,2 177,2 C158,2 142,12 135,27 C126,20 115,16 103,16 C81,16 63,33 61,54 C39,55 21,69 21,85 C21,88 33,90 48,90 Z"/></svg>
</div>

<div class="app-shell">
  <header class="topbar">
    <div class="brand">
      <span class="brand-dot"></span>
      <span class="brand-title">Climate Observatory</span>
    </div>
    <nav class="page-tabs" id="nav-tabs">
      <button class="tab-btn active" data-page="p1" data-theme="orbital">1. Globe</button>
      <button class="tab-btn" data-page="p2" data-theme="nord">2. Overview</button>
      <button class="tab-btn" data-page="p3" data-theme="catppuccin">3. Emitters</button>
      <button class="tab-btn" data-page="p4" data-theme="tokyonight">4. Sector &amp; Gas</button>
      <button class="tab-btn" data-page="p5" data-theme="solarized">5. Forcing</button>
      <button class="tab-btn" data-page="p6" data-theme="rosepine">6. Stripes</button>
      <button class="tab-btn" data-page="p7" data-theme="aurora">7. Regressions</button>
      <button class="tab-btn" data-page="p8" data-theme="oceanic">8. Decoupling</button>
      <button class="tab-btn" data-page="p9" data-theme="boreal">9. LULUCF</button>
      <button class="tab-btn" data-page="p10" data-theme="onedark">10. Energy ML</button>
      <button class="tab-btn" data-page="p11" data-theme="nile">11. Egypt</button>
    </nav>
    <div class="pager">
      <button class="step-btn" id="prev-page" title="Previous Page (Left Arrow)">&#8249;</button>
      <span class="page-counter" id="page-counter">1 / 11</span>
      <button class="step-btn" id="next-page" title="Next Page (Right Arrow)">&#8250;</button>
    </div>
  </header>

  <main class="stage">
    <!-- PAGE 1: FULL-SCREEN 3D GLOBE + FLOATING COUNTRY OVERLAY CARD -->
    <section id="p1" class="page-panel active">
      <div class="globe-stage">
        <div class="globe-float-controls">
          <select id="globe-metric-select" title="Globe Color Metric">
            <option value="em_2025">2025 GHG Emissions (MtCO2eq)</option>
            <option value="em_cum">Cumulative GHG 1970-2025 (Mt)</option>
            <option value="ghg_pc_2025">GHG per Capita 2025 (t/person)</option>
            <option value="ghg_chg_05_25">GHG Change 2005-2025 (%)</option>
            <option value="lulucf_mean">LULUCF Net Sink/Source (Tg C/yr)</option>
            <option value="ci_2023">Grid Carbon Intensity 2023 (g/kWh)</option>
            <option value="lc_2023">Low-Carbon Power Share 2023 (%)</option>
            <option value="coal_2023">Coal Power Share 2023 (%)</option>
          </select>
          <button class="pill-btn" id="spin-btn" title="Toggle gentle globe rotation">Auto-Spin: Off</button>
          <button class="pill-btn legend-btn-inner" id="legend-btn" aria-expanded="false" aria-controls="globe-legend-popover" title="Toggle color key legend">
            <span class="legend-btn-dot" id="legend-btn-dot"></span>
            <span>Color Key</span>
          </button>
        </div>

        <aside class="globe-legend-popover" id="globe-legend-popover" role="region" aria-label="Globe Color Context Legend">
          <div class="legend-head">
            <span class="legend-title" id="legend-title">2025 GHG (Mt)</span>
            <button class="legend-close" id="close-legend-btn" title="Close legend (Esc)">&#10005;</button>
          </div>
          <p class="legend-desc" id="legend-desc"></p>
          <div class="legend-ramp" id="legend-ramp"></div>
          <div class="legend-ticks">
            <span id="legend-min">Min</span>
            <span id="legend-mid">Mid</span>
            <span id="legend-max">Max</span>
          </div>
          <div class="legend-stops" id="legend-stops"></div>
        </aside>

        <div id="globe-plot" class="plot-box"></div>
        <div class="globe-hud-bottom" id="globe-hint">Drag to rotate · Scroll to zoom · Click any country on the globe</div>

        <!-- Floating Overlay Card right over the Globe -->
        <aside class="country-float-card" id="country-float-card">
          <div class="float-head">
            <div>
              <h2 class="card-title" id="insp-title" style="font-size:15.5px;">Country</h2>
              <p class="card-sub" id="insp-sub">Rank &amp; status</p>
              <div id="insp-badges" style="display:flex;gap:5px;flex-wrap:wrap;margin-top:5px;"></div>
            </div>
            <button class="pill-btn" id="close-float-card" title="Close card">&#10005;</button>
          </div>

          <div class="float-kpis" id="insp-kpis"></div>

          <div class="float-toolbar">
            <span class="card-sub" id="float-chart-desc" style="font-weight:600;color:var(--text);">Country Graph View</span>
            <select id="country-chart-select" title="Choose country visualization">
              <option value="ghg_traj">Annual GHG &amp; Growth Index (1970-2025)</option>
              <option value="sectors">Sectoral Breakdown (1970-2025)</option>
              <option value="gases">Greenhouse Gas Mix (2025)</option>
              <option value="decoupling">Macro Decoupling (2005=100) &amp; LULUCF</option>
              <option value="elec_mix">Electricity Mix Evolution (2000-2023)</option>
              <option value="intensity">Grid Carbon Intensity vs Low-Carbon %</option>
              <option value="correlations">Country Pearson Correlations (r &amp; R2)</option>
            </select>
          </div>

          <div id="c-floating-plot" class="plot-box"></div>
        </aside>
      </div>
    </section>

    <!-- PAGE 2: GLOBAL EMISSIONS OVERVIEW (NORD + 4 CONTEXTUAL KPIs) -->
    <section id="p2" class="page-panel">
      <div class="kpi-strip" id="kpi-p2"></div>
      <div class="grid-row" style="grid-template-columns: 1.12fr 1.12fr 0.96fr;">
        <div class="card cloud-card">
          <svg class="card-cloud-bg" viewBox="0 0 260 110" aria-hidden="true"><path d="M48,90 H212 C233,90 248,75 248,57 C248,41 235,28 219,26 C211,11 195,2 177,2 C158,2 142,12 135,27 C126,20 115,16 103,16 C81,16 63,33 61,54 C39,55 21,69 21,85 C21,88 33,90 48,90 Z"/></svg>
          <div class="card-head"><div><h3 class="card-title">Global Annual GHG Trend (1970-2025)</h3><p class="card-sub">208 Countries Sum vs Official Global Total incl. Bunkers</p></div></div>
          <div id="e-plot-1" class="plot-box"></div>
        </div>
        <div class="card">
          <div class="card-head"><div><h3 class="card-title">Emissions Growth Velocity (1970 = 100)</h3><p class="card-sub">Top 5 Countries + International Aviation &amp; Shipping</p></div></div>
          <div id="e-plot-9" class="plot-box"></div>
        </div>
        <div class="card cloud-card">
          <div class="card-head"><div><h3 class="card-title">Greenhouse Gas Contribution</h3><p class="card-sub">Cumulative warming burden share (1970-2025)</p></div></div>
          <div id="e-plot-6" class="plot-box"></div>
        </div>
      </div>
    </section>

    <!-- PAGE 3: TOP EMITTERS LEADERBOARD (CATPPUCCIN, NO KPI BAR) -->
    <section id="p3" class="page-panel">
      <div class="grid-row" style="grid-template-columns: 1fr 1fr 1.18fr;">
        <div class="card">
          <div class="card-head"><div><h3 class="card-title">Top 15 Emitters — 2025</h3><p class="card-sub">Annual national inventory (MtCO2eq)</p></div></div>
          <div id="e-plot-2" class="plot-box"></div>
        </div>
        <div class="card">
          <div class="card-head"><div><h3 class="card-title">Top 15 Historical Emitters (1970-2025)</h3><p class="card-sub">Cumulative national emissions (MtCO2eq)</p></div></div>
          <div id="e-plot-3" class="plot-box"></div>
        </div>
        <div class="card cloud-card">
          <div class="card-head"><div><h3 class="card-title">Top 10 Historical Annual Trajectories</h3><p class="card-sub">Long-run annual emissions curves (1970-2025)</p></div></div>
          <div id="e-plot-4" class="plot-box"></div>
        </div>
      </div>
    </section>

    <!-- PAGE 4: SECTORAL & GAS MATRIX (TOKYO NIGHT, NO KPI BAR) -->
    <section id="p4" class="page-panel">
      <div class="grid-row" style="grid-template-columns: 0.88fr 1.22fr 0.95fr;">
        <div class="card">
          <div class="card-head"><div><h3 class="card-title">Global Emissions by Sector</h3><p class="card-sub">Cumulative totals (1970-2025)</p></div></div>
          <div id="e-plot-5" class="plot-box"></div>
        </div>
        <div class="card cloud-card">
          <div class="card-head"><div><h3 class="card-title">Sectoral Share Heatmap (Top 15 Countries)</h3><p class="card-sub">Country emissions breakdown (% of national total)</p></div></div>
          <div id="e-plot-7" class="plot-box"></div>
        </div>
        <div class="card">
          <div class="card-head"><div><h3 class="card-title">Gas Share Heatmap (Top 15 Countries)</h3><p class="card-sub">CO2, CH4, N2O &amp; F-gases (% share)</p></div></div>
          <div id="e-plot-8" class="plot-box"></div>
        </div>
      </div>
    </section>

    <!-- PAGE 5: ATMOSPHERIC FORCING & TREATY MILESTONES (SOLARIZED + 3 CONTEXTUAL KPIs) -->
    <section id="p5" class="page-panel">
      <div class="kpi-strip" id="kpi-p5"></div>
      <div class="grid-row" style="grid-template-columns: 1.28fr 1.02fr;">
        <div class="card cloud-card">
          <svg class="card-cloud-bg" viewBox="0 0 260 110" aria-hidden="true"><path d="M48,90 H212 C233,90 248,75 248,57 C248,41 235,28 219,26 C211,11 195,2 177,2 C158,2 142,12 135,27 C126,20 115,16 103,16 C81,16 63,33 61,54 C39,55 21,69 21,85 C21,88 33,90 48,90 Z"/></svg>
          <div class="card-head"><div><h3 class="card-title">Master Atmospheric Forcing Index (1979=100) &amp; Surface Warming</h3><p class="card-sub">CO2, CH4, N2O, CFC-12 indices + 12m rolling temp &amp; Montreal/Kyoto/Paris milestones</p></div></div>
          <div id="w-plot-1" class="plot-box"></div>
        </div>
        <div class="card">
          <div class="card-head"><div><h3 class="card-title">Weather Noise vs. Climate Signal</h3><p class="card-sub">Monthly (N=571, r=+0.858) vs Annual Mean CO2-Temp Coupling (N=47, r=+0.939)</p></div></div>
          <div id="w-plot-4" class="plot-box"></div>
        </div>
      </div>
    </section>

    <!-- PAGE 6: WARMING STRIPES, SEASONAL CYCLE & CORRELATIONS (ROSE PINE, NO KPI BAR) -->
    <section id="p6" class="page-panel">
      <div class="grid-row" style="grid-template-columns: 1.15fr 0.95fr 0.90fr;">
        <div class="card cloud-card">
          <div class="card-head"><div><h3 class="card-title">Warming Stripes &amp; Decadal Acceleration</h3><p class="card-sub">1979-2025 annual anomalies + decadal step rates (C/dec)</p></div></div>
          <div id="w-plot-2" class="plot-box"></div>
        </div>
        <div class="card cloud-card">
          <div class="card-head"><div><h3 class="card-title">Planetary Seasonal Breathing Cycle</h3><p class="card-sub">Biospheric CO2 drawdown &amp; OH radical CH4 summer sink</p></div></div>
          <div id="w-plot-3" class="plot-box"></div>
        </div>
        <div class="card">
          <div class="card-head"><div><h3 class="card-title">Post-2001 GHG Cross-Correlation Matrix</h3><p class="card-sub">Concurrent era (N=306) highlighting CFC-12 inversion (r=-0.834)</p></div></div>
          <div id="w-plot-5" class="plot-box"></div>
        </div>
      </div>
    </section>

    <!-- PAGE 7: 4-PANEL MULTI-GAS SENSITIVITY REGRESSIONS (AURORA, NO KPI BAR) -->
    <section id="p7" class="page-panel">
      <div class="grid-2x2">
        <div class="card">
          <div class="card-head"><div><h3 class="card-title">(A) CO2 Trend vs Surface Temperature Anomaly</h3><p class="card-sub" id="reg-sub-co2"></p></div></div>
          <div id="w-reg-co2" class="plot-box"></div>
        </div>
        <div class="card">
          <div class="card-head"><div><h3 class="card-title">(B) CH4 Trend vs Surface Temperature Anomaly</h3><p class="card-sub" id="reg-sub-ch4"></p></div></div>
          <div id="w-reg-ch4" class="plot-box"></div>
        </div>
        <div class="card">
          <div class="card-head"><div><h3 class="card-title">(C) N2O Trend vs Surface Temperature (2001-2026)</h3><p class="card-sub" id="reg-sub-n2o"></p></div></div>
          <div id="w-reg-n2o" class="plot-box"></div>
        </div>
        <div class="card cloud-card">
          <div class="card-head"><div><h3 class="card-title">(D) CFC-12 Regime Shift: Montreal Protocol Turnaround</h3><p class="card-sub" id="reg-sub-cfc"></p></div></div>
          <div id="w-reg-cfc" class="plot-box"></div>
        </div>
      </div>
    </section>

    <!-- PAGE 8: MACROECONOMIC DECOUPLING & KUZNETS CURVE (EVERFOREST, NO KPI BAR) -->
    <section id="p8" class="page-panel">
      <div class="grid-row cols-2">
        <div class="card cloud-card">
          <div class="card-head"><div><h3 class="card-title">Four-Quadrant Decoupling (2005-2025)</h3><p class="card-sub">44 of 175 nations achieved absolute decoupling (GDP up, GHG down)</p></div></div>
          <div id="m-plot-1" class="plot-box"></div>
        </div>
        <div class="card">
          <div class="card-head"><div><h3 class="card-title">Environmental Kuznets Curve (2025 Log-Log Bubble Fit)</h3><p class="card-sub">GDP per capita vs GHG per capita (bubble = population) + quadratic fit</p></div></div>
          <div id="m-plot-2" class="plot-box"></div>
        </div>
      </div>
    </section>

    <!-- PAGE 9: LULUCF SINKS & MACRO INTENSITY (GRUVBOX + 3 CONTEXTUAL KPIs) -->
    <section id="p9" class="page-panel">
      <div class="kpi-strip" id="kpi-p9"></div>
      <div class="grid-row cols-2">
        <div class="card cloud-card">
          <div class="card-head"><div><h3 class="card-title">LULUCF Biosphere Flux (2015-2024): Top 15 Sinks vs Emitters</h3><p class="card-sub">BLUE land-use CO2 (Tg C/yr) with 10-year min-max range bars</p></div></div>
          <div id="m-plot-3" class="plot-box"></div>
        </div>
        <div class="card">
          <div class="card-head"><div><h3 class="card-title">Global Intensity Trajectory &amp; 2023 Macro Correlations</h3><p class="card-sub">Global GHG/$PPP &amp; GHG/Capita (1990-2025) + Raw/Log/Spearman</p></div></div>
          <div id="m-plot-4" class="plot-box"></div>
        </div>
      </div>
    </section>

    <!-- PAGE 10: CLEAN ENERGY TRANSITION & OLS ML (ONEDARK + 3 CONTEXTUAL KPIs) -->
    <section id="p10" class="page-panel">
      <div class="kpi-strip" id="kpi-p10"></div>
      <div class="grid-2x2">
        <div class="card cloud-card">
          <div class="card-head"><div><h3 class="card-title">Low-Carbon Share vs Grid Carbon Intensity (2023)</h3><p class="card-sub">Strong negative coupling (r = -0.930, p = 3.10e-92)</p></div></div>
          <div id="a-plot-1" class="plot-box"></div>
        </div>
        <div class="card">
          <div class="card-head"><div><h3 class="card-title">Global Electricity Mix Trajectory (2000-2023)</h3><p class="card-sub">Coal, Renewables, Low-Carbon % &amp; Grid Carbon Intensity</p></div></div>
          <div id="a-plot-2" class="plot-box"></div>
        </div>
        <div class="card">
          <div class="card-head"><div><h3 class="card-title">Coal Dependency Tiers (2023 Boxplots)</h3><p class="card-sub" id="a-tests-sub">Welch t-test &amp; ANOVA significance</p></div></div>
          <div id="a-plot-3" class="plot-box"></div>
        </div>
        <div class="card cloud-card">
          <div class="card-head"><div><h3 class="card-title">Pure NumPy OLS Carbon Intensity Model (2022-2023 Test)</h3><p class="card-sub" id="a-ols-sub"></p></div></div>
          <div id="a-plot-6" class="plot-box"></div>
        </div>
      </div>
    </section>

    <!-- PAGE 11: EGYPT SPOTLIGHT (NILE MIDNIGHT THEME + 4 EGYPT KPIs) -->
    <section id="p11" class="page-panel">
      <div class="kpi-strip" id="kpi-p11"></div>
      <div class="grid-row" style="grid-template-columns: 1.02fr 1.08fr 1.15fr;">
        <div class="card cloud-card">
          <div class="card-head"><div><h3 class="card-title">Egypt Emissions (1970-2025) &amp; Regional Peers</h3><p class="card-sub">#21 Global, #2 Africa, #5 MENA (390.9 Mt in 2025)</p></div></div>
          <div id="egy-plot-1" class="plot-box"></div>
        </div>
        <div class="card">
          <div class="card-head"><div><h3 class="card-title">Egypt Sector Mix &amp; 20-Year Shift (2005-2025)</h3><p class="card-sub">Transport (+134%) &amp; Ind. Processes (+81%) surge; Agri (-27%) drops</p></div></div>
          <div id="egy-plot-2" class="plot-box"></div>
        </div>
        <div class="card cloud-card">
          <div class="card-head"><div><h3 class="card-title">Egypt Power Paradox (0% Coal, 88.3% Fossil)</h3><p class="card-sub">Gas lock-in vs Nile Hydro drop, 2017 Peak (594.7) &amp; World 483 g Avg</p></div></div>
          <div id="egy-plot-3" class="plot-box"></div>
        </div>
      </div>
    </section>
  </main>
</div>

<script>
const DATA = __DATA_JSON__;
const CFG = { responsive: true, displayModeBar: "hover", displaylogo: false };

const THEME_PALETTES = {
  orbital:    { text: "#e2f1ff", muted: "#8cb0cf", grid: "rgba(125,211,252,0.12)", accent: "#38bdf8", accent2: "#2dd4bf", hoverBg: "#102038", land: "#152842", ocean: "#061325", border: "#335275" },
  nord:       { text: "#eceff4", muted: "#a5b4c7", grid: "rgba(216,222,233,0.12)", accent: "#88c0d0", accent2: "#ebcb8b", hoverBg: "#262d3b" },
  catppuccin: { text: "#cad3f5", muted: "#939ab7", grid: "rgba(202,211,245,0.12)", accent: "#8aadf4", accent2: "#f5a97f", hoverBg: "#202336" },
  tokyonight: { text: "#c0caf5", muted: "#8994b8", grid: "rgba(192,202,245,0.12)", accent: "#7aa2f7", accent2: "#bb9af7", hoverBg: "#1e2132" },
  solarized:  { text: "#eee8d5", muted: "#93a1a1", grid: "rgba(238,232,213,0.12)", accent: "#2aa198", accent2: "#cb4b16", hoverBg: "#082d38" },
  rosepine:   { text: "#e0def4", muted: "#908caa", grid: "rgba(224,222,244,0.12)", accent: "#eb6f92", accent2: "#f6c177", hoverBg: "#211f33" },
  aurora:     { text: "#e2e8f0", muted: "#94a3b8", grid: "rgba(226,232,240,0.12)", accent: "#60a5fa", accent2: "#f472b6", hoverBg: "#1b2434" },
  oceanic:    { text: "#e2f2f7", muted: "#8fb4c9", grid: "rgba(186,230,253,0.12)", accent: "#2dd4bf", accent2: "#38bdf8", hoverBg: "#122636" },
  boreal:     { text: "#e4eef8", muted: "#93abc7", grid: "rgba(203,213,225,0.12)", accent: "#34d399", accent2: "#fb923c", hoverBg: "#18263d" },
  onedark:    { text: "#dcdfe4", muted: "#8b95a5", grid: "rgba(220,223,228,0.12)", accent: "#56b6c2", accent2: "#98c379", hoverBg: "#1d222b" },
  nile:       { text: "#e6f0fa", muted: "#92adc8", grid: "rgba(186,216,245,0.12)", accent: "#f5c451", accent2: "#2dd4bf", hoverBg: "#12243b" },
};

const PAGE_LIST = ["p1", "p2", "p3", "p4", "p5", "p6", "p7", "p8", "p9", "p10", "p11"];
const PAGE_THEME = { p1:"orbital", p2:"nord", p3:"catppuccin", p4:"tokyonight", p5:"solarized", p6:"rosepine", p7:"aurora", p8:"oceanic", p9:"boreal", p10:"onedark", p11:"nile" };
let currentPage = "p1";
let selectedIso = null;
let cardOpen = false;
let globeInited = false;
let spinTimer = null;
let spinLon = 30;
let globeRafId = null;
let globeSettleTimer = null;
let wheelActiveUntil = 0;
let lastSpinTs = 0;
const renderedPages = new Set(["p1"]);

function fmtNum(v, dec=1, suffix="") {
  if (v === null || v === undefined || Number.isNaN(v)) return "N/A";
  return Number(v).toLocaleString(undefined, { minimumFractionDigits: dec, maximumFractionDigits: dec }) + suffix;
}

function tLayout(pageId, extra={}) {
  const th = THEME_PALETTES[PAGE_THEME[pageId] || "orbital"];
  const baseAxis = {
    gridcolor: th.grid,
    zerolinecolor: th.grid,
    ticks: "outside",
    ticklen: 5,
    tickcolor: "rgba(0,0,0,0)",
    automargin: true,
    tickfont: { color: th.muted, size: 10 },
    title: { font: { color: th.muted, size: 10.5 }, standoff: 8 },
  };
  function normAxis(baseAx, customAx) {
    const mergedAx = Object.assign({}, baseAx, customAx || {});
    if (typeof mergedAx.title === "string") {
      mergedAx.title = { text: mergedAx.title, font: { color: th.muted, size: 10.5 }, standoff: 8 };
    } else if (mergedAx.title && typeof mergedAx.title === "object") {
      mergedAx.title = Object.assign({ font: { color: th.muted, size: 10.5 }, standoff: 8 }, mergedAx.title);
    }
    return mergedAx;
  }
  const base = {
    paper_bgcolor: "rgba(0,0,0,0)",
    plot_bgcolor: "rgba(0,0,0,0)",
    font: { family: "Segoe UI, sans-serif", color: th.text, size: 11 },
    hoverlabel: {
      bgcolor: th.hoverBg || "#132238",
      bordercolor: th.accent,
      font: { family: "Segoe UI, sans-serif", size: 12, color: th.text },
      align: "left",
      namelength: -1,
    },
    margin: { t: 18, b: 38, l: 54, r: 18 },
    xaxis: baseAxis,
    yaxis: baseAxis,
    legend: { font: { color: th.text, size: 10 }, bgcolor: "rgba(0,0,0,0)" },
  };
  const merged = Object.assign({}, base, extra);
  merged.xaxis = normAxis(baseAxis, extra.xaxis);
  merged.yaxis = normAxis(baseAxis, extra.yaxis);
  ["xaxis2", "xaxis3", "yaxis2", "yaxis3"].forEach(k => {
    if (extra[k]) merged[k] = normAxis(baseAxis, extra[k]);
  });
  if (extra.legend) merged.legend = Object.assign({}, base.legend, extra.legend);
  if (extra.hoverlabel) merged.hoverlabel = Object.assign({}, base.hoverlabel, extra.hoverlabel);
  return merged;
}

function resizeActivePlots() {
  const active = document.getElementById(currentPage);
  if (!active) return;
  active.querySelectorAll(".plot-box").forEach(el => {
    if (el.data && el.offsetParent !== null) Plotly.Plots.resize(el);
  });
}

(function renderSelectiveKPIs() {
  const k = DATA.global_kpis;
  const et = DATA.edgar_tab;
  const nat25 = et.national_sum[et.national_sum.length - 1];
  const nat70 = et.national_sum[0];
  const cagr = (Math.pow(nat25 / nat70, 1 / (et.years.length - 1)) - 1) * 100;
  const top5Sum = et.top15_2025_vals.slice(-5).reduce((a, b) => a + b, 0);
  const top5Share = (top5Sum / nat25) * 100;
  const co2Share = (et.gas_vals[0] / et.gas_vals.reduce((a, b) => a + b, 0)) * 100;
  const pwrShare = (et.sector_vals[et.sector_vals.length - 1] / et.sector_vals.reduce((a, b) => a + b, 0)) * 100;

  const p2Cards = [
    k[0],
    { label: "National Growth Rate (CAGR)", value: `+${cagr.toFixed(2)}% / yr`, delta: "1970-2025", delta_dir: "warn", sub: `208 countries grew from ${fmtNum(nat70,0," Mt")} to ${fmtNum(nat25,0," Mt")}` },
    { label: "Top 5 Emitters Share (2025)", value: `${top5Share.toFixed(1)}%`, delta: "High Concentration", delta_dir: "alert", sub: "China, USA, India, Russia & Indonesia account for >57% of national GHG" },
    { label: "CO2 & Power Dominance", value: `${co2Share.toFixed(1)}% CO2`, delta: `Power ${pwrShare.toFixed(1)}%`, delta_dir: "warn", sub: "CO2 is #1 forcing gas; Power Industry is #1 cumulative sector" },
  ];
  const p5Cards = [
    k[3],
    k[4],
    { label: "Annual CO2-Temp Coupling", value: `r = +${DATA.weather_tab.reg_ann.r.toFixed(3)}`, delta: `R2 = ${DATA.weather_tab.reg_ann.r2.toFixed(3)}`, delta_dir: "alert", sub: "Annual averaging removes weather noise (N=47 years, 1979-2025)" },
  ];
  const p9Cards = [k[1], k[2], k[5]];
  const en = DATA.energy_tab;
  const p10Cards = [
    k[6],
    k[7],
    { label: "OLS Carbon Intensity Model", value: `R2 = ${en.ols.r2.toFixed(4)}`, delta: `RMSE ${en.ols.rmse.toFixed(1)} g/kWh`, delta_dir: "good", sub: `2022-2023 Holdout Test | MAE ${en.ols.mae.toFixed(1)} gCO2/kWh | Welch t=${en.tests.t_stat.toFixed(2)}` },
  ];
  const egy = DATA.countries.EGY, es = egy.summary, eed = egy.edgar, eow = egy.owid;
  const egyCagr = (Math.pow(es.em_2025 / eed.total[0], 1 / (eed.years.length - 1)) - 1) * 100;
  const egyElas = es.ghg_chg_05_25 / es.gdp_chg_05_25;
  const egyFossil23 = eow.coal[eow.coal.length - 1] + eow.gas[eow.gas.length - 1] + eow.oil[eow.oil.length - 1];
  const egySw23 = eow.solar[eow.solar.length - 1] + eow.wind[eow.wind.length - 1];
  const p11Cards = [
    { label: "Egypt GHG Emissions (2025)", value: fmtNum(es.em_2025, 2, " Mt"), delta: `+${es.em_yoy_pct.toFixed(2)}% YoY`, delta_dir: "warn", sub: `#${es.rank_2025} Global · #2 Africa · #5 MENA · ${es.em_share_pct.toFixed(2)}% national sum` },
    { label: "55-Year Growth (1970–2025)", value: `+${es.em_vs70_pct.toFixed(1)}%`, delta: `+${egyCagr.toFixed(2)}%/yr CAGR`, delta_dir: "alert", sub: `${fmtNum(es.em_cum, 0, " Mt")} cumulative (#${es.rank_cum} hist -> #${es.rank_2025} now, +${es.rank_cum - es.rank_2025} ranks)` },
    { label: "Relative Decoupling (05–25)", value: `${egyElas.toFixed(2)} Elasticity`, delta: `+${es.gdp_chg_05_25.toFixed(1)}% GDP`, delta_dir: "good", sub: `GHG +${es.ghg_chg_05_25.toFixed(1)}% | ${es.ghg_gdp_2025.toFixed(3)} kg/$ | Per-capita ${es.ghg_pc_2025.toFixed(2)} t` },
    { label: "Power Grid Intensity (2023)", value: `${es.ci_2023.toFixed(1)} g/kWh`, delta: `0% Coal / ${egyFossil23.toFixed(1)}% Fossil`, delta_dir: "warn", sub: `${eow.gas[eow.gas.length - 1].toFixed(1)}% Gas + ${eow.oil[eow.oil.length - 1].toFixed(1)}% Oil | Solar+Wind ${egySw23.toFixed(1)}% | 2017 peak 594.7` },
  ];

  const fillStrip = (id, cards) => {
    document.getElementById(id).innerHTML = cards.map(c => `
      <div class="kpi-card">
        <div class="kpi-top"><span class="kpi-label">${c.label}</span><span class="kpi-badge ${c.delta_dir}">${c.delta}</span></div>
        <div class="kpi-value">${c.value}</div>
        <div class="kpi-sub">${c.sub}</div>
      </div>
    `).join("");
  };
  fillStrip("kpi-p2", p2Cards);
  fillStrip("kpi-p5", p5Cards);
  fillStrip("kpi-p9", p9Cards);
  fillStrip("kpi-p10", p10Cards);
  fillStrip("kpi-p11", p11Cards);
})();

function goToPage(pid) {
  if (!PAGE_THEME[pid]) return;
  currentPage = pid;
  document.querySelectorAll(".tab-btn").forEach(b => b.classList.toggle("active", b.dataset.page === pid));
  document.querySelectorAll(".page-panel").forEach(p => p.classList.toggle("active", p.id === pid));
  document.body.dataset.theme = PAGE_THEME[pid];
  document.getElementById("page-counter").textContent = `${PAGE_LIST.indexOf(pid) + 1} / ${PAGE_LIST.length}`;

  if (!renderedPages.has(pid)) {
    renderedPages.add(pid);
    if (pid === "p2") renderPage2();
    if (pid === "p3") renderPage3();
    if (pid === "p4") renderPage4();
    if (pid === "p5") renderPage5();
    if (pid === "p6") renderPage6();
    if (pid === "p7") renderPage7();
    if (pid === "p8") renderPage8();
    if (pid === "p9") renderPage9();
    if (pid === "p10") renderPage10();
    if (pid === "p11") renderPage11();
  }
  setTimeout(resizeActivePlots, 40);
}

document.querySelectorAll(".tab-btn").forEach(btn => btn.addEventListener("click", () => goToPage(btn.dataset.page)));
document.getElementById("prev-page").addEventListener("click", () => {
  const idx = (PAGE_LIST.indexOf(currentPage) - 1 + PAGE_LIST.length) % PAGE_LIST.length;
  goToPage(PAGE_LIST[idx]);
});
document.getElementById("next-page").addEventListener("click", () => {
  const idx = (PAGE_LIST.indexOf(currentPage) + 1) % PAGE_LIST.length;
  goToPage(PAGE_LIST[idx]);
});
window.addEventListener("keydown", e => {
  if (e.key === "Escape") { setLegendOpen(false); if (cardOpen) closeFloatCard(); return; }
  if (e.target && (e.target.tagName === "SELECT" || e.target.tagName === "INPUT")) return;
  if (e.key === "ArrowRight") document.getElementById("next-page").click();
  if (e.key === "ArrowLeft") document.getElementById("prev-page").click();
});
window.addEventListener("resize", () => setTimeout(resizeActivePlots, 60));

// ============================================================
// PAGE 1: FULL-SCREEN 3D GLOBE + FLOATING COUNTRY OVERLAY CARD
// ============================================================
const METRIC_META = {
  em_2025: {
    title: "2025 GHG Emissions (Mt)", unit: "Mt", dec: 1, rev: false, log: true, zmin: 0, zmax: 4.2,
    scale: [[0,"#16324f"],[0.25,"#1d6386"],[0.55,"#eab308"],[0.8,"#f97316"],[1,"#e11d48"]],
    desc: "Annual 2025 emissions (log-scaled for contrast). Cool blue = minor emitters; yellow to crimson = top global emitters.",
    stops: [{color:"#16324f",label:"Low (<5 Mt)"},{color:"#1d6386",label:"Mod (5–50)"},{color:"#eab308",label:"High (50–500)"},{color:"#e11d48",label:"Peak (>1 Gt)"}],
  },
  em_cum: {
    title: "Cumulative GHG 1970-2025 (Mt)", unit: "Mt", dec: 0, rev: false, log: true, zmin: 1.0, zmax: 5.6,
    scale: [[0,"#162d4d"],[0.28,"#374c8c"],[0.58,"#7c3aed"],[0.82,"#db2777"],[1,"#f59e0b"]],
    desc: "Historical 55-yr totals (log-scaled). Indigo = low legacy output; violet, magenta, and gold reveal historic industrial giants.",
    stops: [{color:"#162d4d",label:"Low"},{color:"#374c8c",label:"Mod"},{color:"#7c3aed",label:"Large"},{color:"#f59e0b",label:"Historic Peak"}],
  },
  ghg_pc_2025: {
    title: "GHG per Capita 2025 (t/person)", unit: "t", dec: 2, rev: false, zmin: 0, zmax: 25,
    scale: [[0,"#113b4a"],[0.28,"#0d9488"],[0.58,"#fbbf24"],[0.82,"#f97316"],[1,"#dc2626"]],
    desc: "2025 per-person footprint (capped at 25 t for contrast). Deep teal = low footprint; amber to red = high intensity lifestyles.",
    stops: [{color:"#113b4a",label:"<3 t"},{color:"#0d9488",label:"3–10 t"},{color:"#fbbf24",label:"10–18 t"},{color:"#dc2626",label:"20+ t"}],
  },
  ghg_chg_05_25: {
    title: "GHG Change 2005-2025 (%)", unit: "%", dec: 1, zmid: 0, zmin: -80, zmax: 80, rev: false,
    scale: [[0,"#10b981"],[0.28,"#2dd4bf"],[0.5,"#1e3a52"],[0.75,"#fb923c"],[1,"#e11d48"]],
    desc: "20-year % change centered at 0% (clamped ±80%). Emerald/teal = cuts (<0%); orange/crimson = emissions growth (>0%).",
    stops: [{color:"#10b981",label:"Deep Cut (<0%)"},{color:"#1e3a52",label:"Flat (~0%)"},{color:"#fb923c",label:"Rising"},{color:"#e11d48",label:"Surge (+80%+)"}],
  },
  lulucf_mean: {
    title: "LULUCF Net Sink / Source (Tg C/yr)", unit: "Tg C/yr", dec: 1, zmid: 0, zmin: -30, zmax: 30, rev: false,
    scale: [[0,"#059669"],[0.28,"#34d399"],[0.5,"#1e3a52"],[0.75,"#f59e0b"],[1,"#dc2626"]],
    desc: "2015-2024 land-use CO2 flux (clamped ±30 Tg C). Emerald = net carbon sinks (<0); amber/red = deforestation sources (>0).",
    stops: [{color:"#059669",label:"Net Sink (<0)"},{color:"#1e3a52",label:"Neutral (0)"},{color:"#f59e0b",label:"Net Source"},{color:"#dc2626",label:"Deforest (+30+)"}],
  },
  ci_2023: {
    title: "Grid Carbon Intensity 2023 (g/kWh)", unit: "g/kWh", dec: 0, rev: false, zmin: 0, zmax: 800,
    scale: [[0,"#0d9488"],[0.28,"#38bdf8"],[0.58,"#fbbf24"],[0.82,"#f97316"],[1,"#dc2626"]],
    desc: "CO2 per kWh of electricity in 2023. Teal/sky = clean hydro/nuclear/renewable grids; amber/red = fossil-heavy grids.",
    stops: [{color:"#0d9488",label:"Ultra-Clean"},{color:"#38bdf8",label:"<250 g"},{color:"#fbbf24",label:"450 g"},{color:"#dc2626",label:"700+ g"}],
  },
  lc_2023: {
    title: "Low-Carbon Power Share 2023 (%)", unit: "%", dec: 1, rev: false, zmin: 0, zmax: 100,
    scale: [[0,"#1a3049"],[0.28,"#1d5f7a"],[0.56,"#0d9488"],[0.8,"#10b981"],[1,"#4ade80"]],
    desc: "Share of 2023 electricity from renewables + nuclear. Dark navy = fossil reliance; bright emerald = clean-power leaders.",
    stops: [{color:"#1a3049",label:"Fossil (<20%)"},{color:"#1d5f7a",label:"Emerging"},{color:"#0d9488",label:"Moderate"},{color:"#4ade80",label:"Clean (>80%)"}],
  },
  coal_2023: {
    title: "Coal Power Share 2023 (%)", unit: "%", dec: 1, rev: false, zmin: 0, zmax: 75,
    scale: [[0,"#172e47"],[0.25,"#475569"],[0.55,"#d97706"],[0.8,"#ea580c"],[1,"#dc2626"]],
    desc: "Share of 2023 electricity from coal (0% nations blend into slate #172e47; amber to crimson highlights heavy coal reliance).",
    stops: [{color:"#172e47",label:"0% Coal"},{color:"#475569",label:"Low (<15%)"},{color:"#d97706",label:"Moderate"},{color:"#dc2626",label:"High (60%+)"}],
  },
};

function buildGlobeTraces() {
  const metric = document.getElementById("globe-metric-select").value;
  const meta = METRIC_META[metric];
  const allList = Object.values(DATA.countries);
  const baseLocs = [], baseText = [];
  const locs = [], zvals = [], rawVals = [], texts = [];

  allList.forEach(c => {
    const val = c.summary[metric];
    if (val !== null && val !== undefined) {
      locs.push(c.iso);
      rawVals.push(val);
      zvals.push(meta.log ? Math.log10(1 + Math.max(0, val)) : val);
      texts.push(`<b>${c.name} (${c.iso})</b><br>${meta.title}: <b>${fmtNum(val, meta.dec || 0, meta.unit ? " " + meta.unit : "")}</b>`);
    } else {
      baseLocs.push(c.iso);
      baseText.push(`<b>${c.name} (${c.iso})</b><br>${meta.title}: No data`);
    }
  });

  const cur = (selectedIso && DATA.countries[selectedIso]) ? DATA.countries[selectedIso] : allList[0];
  const globeHover = { bgcolor: "#102038", bordercolor: "#38bdf8", font: { family: "Segoe UI, sans-serif", size: 12.5, color: "#f0f7ff" } };
  const traceBase = {
    type: "choropleth", locations: baseLocs, customdata: baseLocs, z: baseLocs.map(() => 1),
    text: baseText, hoverinfo: "text", hoverlabel: globeHover, colorscale: [[0, "#152842"], [1, "#152842"]], showscale: false,
    marker: { line: { color: "rgba(148,163,184,0.22)", width: 0.5 } },
  };
  const traceData = {
    type: "choropleth", locations: locs, customdata: locs, z: zvals, _rawZ: rawVals, text: texts, hoverinfo: "text", hoverlabel: globeHover,
    colorscale: meta.scale, reversescale: meta.rev, zauto: false, zmin: meta.zmin, zmax: meta.zmax, zmid: meta.zmid, showscale: false,
    marker: { line: { color: "rgba(186,230,253,0.32)", width: 0.65 } },
  };
  const tracePin = {
    type: "scattergeo", mode: "markers+text", lon: [cur.lon], lat: [cur.lat],
    text: [cardOpen ? cur.iso : ""], customdata: [cur.iso], textposition: "top center",
    textfont: { size: 11, color: "#ffffff", family: "Segoe UI" },
    marker: { size: cardOpen ? 12 : 0, color: "#38bdf8", line: { color: "#ffffff", width: 2 } },
    hoverinfo: "skip", showlegend: false,
  };
  return [traceBase, traceData, tracePin];
}

function expandGlobeViewport(skipRender=false) {
  const gDiv = document.getElementById("globe-plot");
  if (!gDiv || !gDiv._fullLayout || !gDiv._fullLayout.geo || !gDiv._fullLayout.geo._subplot) return;
  const geoSub = gDiv._fullLayout.geo._subplot;
  if (!geoSub.projection) return;
  const fl = gDiv._fullLayout;
  const w = fl.width || gDiv.clientWidth || 1400;
  const h = fl.height || gDiv.clientHeight || 820;
  const fullBox = [[0, 0], [w, h]];
  geoSub.bounds = fullBox;
  if (typeof geoSub.projection.clipExtent === "function") {
    geoSub.projection.clipExtent(fullBox);
  }
  if (typeof geoSub.projection.precision === "function") {
    geoSub.projection.precision(0.8);
  }
  if (geoSub.clipRect) {
    geoSub.clipRect.attr("x", 0).attr("y", 0).attr("width", w).attr("height", h);
  }
  if (geoSub.bgRect) {
    geoSub.bgRect.attr("x", 0).attr("y", 0).attr("width", w).attr("height", h);
  }
  if (geoSub.xaxis) { geoSub.xaxis._offset = 0; geoSub.xaxis._length = w; }
  if (geoSub.yaxis) { geoSub.yaxis._offset = 0; geoSub.yaxis._length = h; }
  if (!skipRender && typeof geoSub._render === "function") geoSub._render();
}

function hookGlobeSubplot() {
  const gDiv = document.getElementById("globe-plot");
  const geoSub = gDiv && gDiv._fullLayout && gDiv._fullLayout.geo && gDiv._fullLayout.geo._subplot;
  if (geoSub && !geoSub._unclippedHooked) {
    geoSub._unclippedHooked = true;
    const origUpdateDims = geoSub.updateDims.bind(geoSub);
    geoSub.updateDims = function(fullLayout, geoLayout) {
      origUpdateDims(fullLayout, geoLayout);
      expandGlobeViewport(true);
    };
    geoSub.render = function() {
      if (!geoSub.projection) return;
      if (typeof geoSub.projection.precision === "function") {
        geoSub.projection.precision(1.6);
      }
      if (!globeRafId) {
        globeRafId = requestAnimationFrame(() => {
          globeRafId = null;
          if (geoSub.projection && typeof geoSub._render === "function") {
            geoSub._render();
          }
        });
      }
      if (globeSettleTimer) clearTimeout(globeSettleTimer);
      globeSettleTimer = setTimeout(() => {
        globeSettleTimer = null;
        if (geoSub.projection && typeof geoSub.projection.precision === "function") {
          geoSub.projection.precision(0.6);
          if (typeof geoSub._render === "function") geoSub._render();
        }
      }, 140);
    };
  }
  expandGlobeViewport(false);
}

function fmtLegendVal(v, dec, unit) {
  if (v === null || v === undefined || !Number.isFinite(v)) return "N/A";
  const abs = Math.abs(v);
  let numStr;
  if (abs >= 1e5) numStr = (v / 1e3).toFixed(0) + "k";
  else if (abs >= 1e4) numStr = (v / 1e3).toFixed(1) + "k";
  else numStr = Number(v).toLocaleString(undefined, { minimumFractionDigits: dec, maximumFractionDigits: dec });
  return unit ? `${numStr} ${unit}` : numStr;
}

function updateGlobeLegend(metric, rawVals) {
  const meta = METRIC_META[metric];
  if (!meta) return;
  const gradStops = meta.scale.map(([pos, col]) => `${col} ${Math.round(pos * 100)}%`).join(", ");
  const gradCss = `linear-gradient(90deg, ${gradStops})`;

  const dotEl = document.getElementById("legend-btn-dot");
  if (dotEl) dotEl.style.background = gradCss;
  const rampEl = document.getElementById("legend-ramp");
  if (rampEl) rampEl.style.background = gradCss;

  document.getElementById("legend-title").textContent = meta.title;
  document.getElementById("legend-desc").textContent = meta.desc || "";

  const valid = (rawVals || []).filter(v => v !== null && v !== undefined && Number.isFinite(v));
  if (valid.length) {
    const minZ = Math.min(...valid);
    const maxZ = Math.max(...valid);
    if (meta.log) {
      const logMidVal = Math.max(0, Math.pow(10, (meta.zmin + meta.zmax) / 2) - 1);
      document.getElementById("legend-min").textContent = fmtLegendVal(minZ, meta.dec || 0, meta.unit || "");
      document.getElementById("legend-mid").textContent = fmtLegendVal(logMidVal, 0, meta.unit || "") + " (Log)";
      document.getElementById("legend-max").textContent = fmtLegendVal(maxZ, meta.dec || 0, meta.unit || "");
    } else if (meta.zmid === 0) {
      document.getElementById("legend-min").textContent = (minZ < meta.zmin ? "≤ " : "") + fmtLegendVal(meta.zmin, 0, meta.unit || "");
      document.getElementById("legend-mid").textContent = `0${meta.unit ? " " + meta.unit : ""} (Flat)`;
      document.getElementById("legend-max").textContent = (maxZ > meta.zmax ? "≥ +" : "+") + fmtLegendVal(meta.zmax, 0, meta.unit || "");
    } else {
      const lo = meta.zmin !== undefined ? meta.zmin : minZ;
      const hi = meta.zmax !== undefined ? meta.zmax : maxZ;
      document.getElementById("legend-min").textContent = fmtLegendVal(lo, 0, meta.unit || "");
      document.getElementById("legend-mid").textContent = fmtLegendVal((lo + hi) / 2, 0, meta.unit || "");
      document.getElementById("legend-max").textContent = (maxZ > hi + 0.5 ? "≥ " : "") + fmtLegendVal(hi, 0, meta.unit || "");
    }
  }

  const stopsEl = document.getElementById("legend-stops");
  if (stopsEl) {
    const allStops = [...(meta.stops || []), { color: "#152842", label: "No data" }];
    stopsEl.innerHTML = allStops.map(s => `<span class="legend-stop-item"><span class="legend-stop-dot" style="background:${s.color}"></span>${s.label}</span>`).join("");
  }
}

function setLegendOpen(open) {
  const pop = document.getElementById("globe-legend-popover");
  const btn = document.getElementById("legend-btn");
  if (!pop || !btn) return;
  pop.classList.toggle("open", open);
  btn.classList.toggle("active", open);
  btn.setAttribute("aria-expanded", open ? "true" : "false");
}

function initGlobe() {
  const th = THEME_PALETTES.orbital;
  const metric = document.getElementById("globe-metric-select").value;
  const traces = buildGlobeTraces();
  updateGlobeLegend(metric, traces[1]._rawZ);

  const layout = {
    margin: { t: 8, b: 8, l: 8, r: 8 },
    paper_bgcolor: "rgba(0,0,0,0)",
    font: { family: "Segoe UI, sans-serif", color: th.text },
    hoverlabel: { bgcolor: "#102038", bordercolor: "#38bdf8", font: { family: "Segoe UI, sans-serif", size: 12.5, color: "#f0f7ff" } },
    geo: {
      projection: { type: "orthographic", rotation: { lon: 30, lat: 18 } },
      showocean: true, oceancolor: th.ocean, showland: true, landcolor: th.land,
      showcountries: false, showcoastlines: false,
      showlakes: false, bgcolor: "rgba(0,0,0,0)",
    },
  };
  const gDiv = document.getElementById("globe-plot");
  Plotly.newPlot("globe-plot", traces, layout, CFG).then(() => {
    hookGlobeSubplot();
  });
  globeInited = true;

  const legBtn = document.getElementById("legend-btn");
  if (legBtn) legBtn.addEventListener("click", () => setLegendOpen(!document.getElementById("globe-legend-popover").classList.contains("open")));
  const legClose = document.getElementById("close-legend-btn");
  if (legClose) legClose.addEventListener("click", () => setLegendOpen(false));

  gDiv.on("plotly_relayout", ev => {
    if (ev && ev["geo.projection.scale"] !== undefined) {
      const sc = Number(ev["geo.projection.scale"]);
      if (Number.isFinite(sc)) {
        const clamped = Math.max(0.75, Math.min(8.0, sc));
        if (Math.abs(clamped - sc) > 1e-4) {
          Plotly.relayout("globe-plot", { "geo.projection.scale": clamped });
        }
      }
    }
  });
  gDiv.addEventListener("wheel", () => { wheelActiveUntil = performance.now() + 260; }, { passive: true });
  gDiv.on("plotly_click", ev => {
    stopSpin();
    if (!ev || !ev.points || !ev.points.length) return;
    const pt = ev.points[0];
    const iso = pt.location || pt.customdata;
    if (iso && DATA.countries[iso]) selectCountry(iso);
  });
  gDiv.addEventListener("mousedown", stopSpin);
}

function updateGlobeMetric() {
  if (!globeInited) return initGlobe();
  const metric = document.getElementById("globe-metric-select").value;
  const traces = buildGlobeTraces();
  Plotly.restyle("globe-plot", {
    locations: [traces[0].locations, traces[1].locations],
    customdata: [traces[0].customdata, traces[1].customdata],
    z: [traces[0].z, traces[1].z],
    text: [traces[0].text, traces[1].text],
  }, [0, 1]);
  Plotly.restyle("globe-plot", {
    colorscale: [traces[1].colorscale],
    reversescale: [traces[1].reversescale],
    zauto: [false],
    zmin: [traces[1].zmin],
    zmax: [traces[1].zmax],
    zmid: [traces[1].zmid !== undefined ? traces[1].zmid : null],
  }, [1]);
  updateGlobeLegend(metric, traces[1]._rawZ);
}

function stopSpin() {
  if (spinTimer) {
    cancelAnimationFrame(spinTimer);
    spinTimer = null;
    document.getElementById("spin-btn").textContent = "Auto-Spin: Off";
    document.getElementById("spin-btn").classList.remove("active");
    const gDiv = document.getElementById("globe-plot");
    const geoSub = gDiv && gDiv._fullLayout && gDiv._fullLayout.geo && gDiv._fullLayout.geo._subplot;
    if (geoSub && geoSub.projection) {
      const r = geoSub.projection.rotate();
      spinLon = -r[0];
      const rotObj = { lon: -r[0], lat: -r[1], roll: r[2] || 0 };
      if (gDiv.layout && gDiv.layout.geo && gDiv.layout.geo.projection) {
        gDiv.layout.geo.projection.rotation = Object.assign({}, rotObj);
      }
      if (gDiv._fullLayout && gDiv._fullLayout.geo && gDiv._fullLayout.geo.projection) {
        gDiv._fullLayout.geo.projection.rotation = Object.assign({}, rotObj);
      }
    }
  }
}

document.getElementById("spin-btn").addEventListener("click", () => {
  if (spinTimer) { stopSpin(); return; }
  document.getElementById("spin-btn").textContent = "Auto-Spin: On";
  document.getElementById("spin-btn").classList.add("active");
  lastSpinTs = performance.now();
  const tick = (ts) => {
    const dt = Math.min(0.05, Math.max(0, (ts - lastSpinTs) / 1000));
    lastSpinTs = ts;
    const gDiv = document.getElementById("globe-plot");
    const geoSub = gDiv && gDiv._fullLayout && gDiv._fullLayout.geo && gDiv._fullLayout.geo._subplot;
    if (geoSub && geoSub.projection && ts >= wheelActiveUntil) {
      const rot = geoSub.projection.rotate();
      let nextLon = ((-rot[0]) + dt * 12) % 360;
      if (nextLon > 180) nextLon -= 360;
      spinLon = nextLon;
      if (typeof geoSub.projection.precision === "function") geoSub.projection.precision(1.2);
      geoSub.projection.rotate([-nextLon, rot[1], rot[2] || 0]);
      if (typeof geoSub._render === "function") geoSub._render();
    }
    spinTimer = requestAnimationFrame(tick);
  };
  spinTimer = requestAnimationFrame(tick);
});

document.getElementById("globe-metric-select").addEventListener("change", updateGlobeMetric);

function openFloatCard() {
  cardOpen = true;
  document.getElementById("country-float-card").classList.add("open");
  document.getElementById("globe-hint").style.display = "none";
}

function closeFloatCard() {
  cardOpen = false;
  document.getElementById("country-float-card").classList.remove("open");
  document.getElementById("globe-hint").style.display = "block";
  Plotly.restyle("globe-plot", { "marker.size": [[0]], text: [[""]] }, [2]);
}

document.getElementById("close-float-card").addEventListener("click", closeFloatCard);

document.getElementById("country-chart-select").addEventListener("change", () => {
  if (selectedIso && DATA.countries[selectedIso]) renderCountrySelectedChart(DATA.countries[selectedIso]);
});

function selectCountry(iso) {
  if (!DATA.countries[iso]) return;
  stopSpin();
  selectedIso = iso;
  const cur = DATA.countries[iso];

  if (!cardOpen) openFloatCard();
  renderCountryCard(cur);

  const clampedLat = Math.max(-58, Math.min(58, cur.lat));
  spinLon = cur.lon;
  Plotly.relayout("globe-plot", { "geo.projection.rotation.lon": cur.lon, "geo.projection.rotation.lat": clampedLat });
  Plotly.restyle("globe-plot", {
    lon: [[cur.lon]], lat: [[cur.lat]], text: [[cur.iso]], customdata: [[cur.iso]], "marker.size": [[12]],
  }, [2]);

  if (renderedPages.has("p8")) renderPage8();
  if (renderedPages.has("p10")) renderPage10();
}

function emptyPlot(divId, msg, pageId="p1") {
  const th = THEME_PALETTES[PAGE_THEME[pageId]];
  Plotly.newPlot(divId, [], {
    paper_bgcolor: "rgba(0,0,0,0)", plot_bgcolor: "rgba(0,0,0,0)",
    xaxis: { visible: false }, yaxis: { visible: false },
    annotations: [{ text: msg, showarrow: false, font: { size: 12.5, color: th.muted } }],
  }, { displayModeBar: false, responsive: true });
}

function renderCountryCard(c) {
  const s = c.summary;
  document.getElementById("insp-title").textContent = `${c.name} (${c.iso})`;
  document.getElementById("insp-sub").textContent = `2025 Rank #${s.rank_2025 || "-"} | Historical Rank #${s.rank_cum || "-"} | Income: ${s.income_group || "N/A"}`;

  const badges = [];
  if (s.abs_decoupling === true) badges.push(`<span class="tag-pill tag-neg">Absolute Decoupling</span>`);
  else if (s.abs_decoupling === false) badges.push(`<span class="tag-pill tag-pos">Coupled Growth</span>`);
  if (s.lulucf_class) badges.push(`<span class="tag-pill ${s.lulucf_class === 'Net sink' ? 'tag-neg' : 'tag-pos'}">LULUCF: ${s.lulucf_class}</span>`);
  if (s.clean_group) badges.push(`<span class="tag-pill tag-neu">${s.clean_group}</span>`);
  document.getElementById("insp-badges").innerHTML = badges.join("");

  const yoyStr = s.em_yoy_pct !== null ? `${s.em_yoy_pct >= 0 ? "+" : ""}${s.em_yoy_pct.toFixed(1)}% YoY` : "N/A";
  const cCards = [
    { l: "2025 GHG", v: fmtNum(s.em_2025, 1, " Mt"), s: `${yoyStr} | ${fmtNum(s.em_share_pct, 2, "%")} global` },
    { l: "GHG / Capita", v: fmtNum(s.ghg_pc_2025, 2, " t"), s: `GDP Int: ${fmtNum(s.ghg_gdp_2025, 3, " kg/$")}` },
    { l: "05-25 Chg GHG", v: s.ghg_chg_05_25 !== null ? `${s.ghg_chg_05_25 >= 0 ? "+" : ""}${s.ghg_chg_05_25.toFixed(1)}%` : "N/A", s: `GDP: ${s.gdp_chg_05_25 !== null ? (s.gdp_chg_05_25>=0?"+":"")+s.gdp_chg_05_25.toFixed(1)+"%" : "N/A"}` },
    { l: "Low-Carb (2023)", v: fmtNum(s.lc_2023, 1, "%"), s: `Grid CI: ${fmtNum(s.ci_2023, 0, " g/kWh")}` },
  ];
  document.getElementById("insp-kpis").innerHTML = cCards.map(x => `
    <div class="fkpi"><div class="fkpi-l">${x.l}</div><div class="fkpi-v">${x.v}</div><div class="fkpi-s">${x.s}</div></div>
  `).join("");

  renderCountrySelectedChart(c);
}

function renderCountrySelectedChart(c) {
  const mode = document.getElementById("country-chart-select").value;
  const ed = c.edgar, tb = c.track_b, ow = c.owid;
  const divId = "c-floating-plot";

  if (mode === "ghg_traj") {
    document.getElementById("float-chart-desc").textContent = "Annual Emissions & 1970=100 Index";
    if (ed && ed.years && ed.years.length) {
      Plotly.newPlot(divId, [
        { x: ed.years, y: ed.total, name: "Annual GHG (Mt)", type: "scatter", mode: "lines", line: { color: "#38bdf8", width: 2.6 }, fill: "tozeroy", fillcolor: "rgba(56,189,248,0.16)" },
        { x: ed.years, y: ed.growth_idx, name: "Growth Index (1970=100)", type: "scatter", mode: "lines", yaxis: "y2", line: { color: "#fbbf24", width: 2.1, dash: "dot" } },
      ], tLayout("p1", {
        margin: { t: 28, b: 38, l: 58, r: 60 },
        xaxis: { range: [1968.5, 2026] },
        yaxis: { title: "MtCO2eq" },
        yaxis2: { title: "Index (1970=100)", overlaying: "y", side: "right", showgrid: false, tickfont: { color: "#fbbf24", size: 10 } },
        legend: { orientation: "h", y: 1.14 },
      }), CFG);
    } else emptyPlot(divId, `No EDGAR emissions series for ${c.name}`);
  } else if (mode === "sectors") {
    document.getElementById("float-chart-desc").textContent = "Sectoral Breakdown (1970-2025)";
    if (ed && ed.sectors && ed.years && ed.years.length) {
      const pal = ["#38bdf8", "#2dd4bf", "#4ade80", "#818cf8", "#fbbf24", "#f472b6", "#a78bfa", "#fb7185"];
      Plotly.newPlot(divId, Object.entries(ed.sectors).map(([sec, arr], i) => ({
        x: ed.years, y: arr, name: sec, stackgroup: "one", type: "scatter", mode: "none", fillcolor: pal[i % pal.length],
      })), tLayout("p1", { margin: { t: 14, b: 60, l: 58, r: 18 }, xaxis: { range: [1968.5, 2026] }, yaxis: { title: "MtCO2eq" }, legend: { orientation: "h", y: -0.22, font: { size: 9.5 } } }), CFG);
    } else emptyPlot(divId, `No sectoral breakdown for ${c.name}`);
  } else if (mode === "gases") {
    document.getElementById("float-chart-desc").textContent = "Greenhouse Gas Mix (2025)";
    if (ed && ed.gases_2025) {
      const gNames = Object.keys(ed.gases_2025), gVals = Object.values(ed.gases_2025);
      const gTot = gVals.reduce((a, b) => a + b, 0) || 1;
      Plotly.newPlot(divId, [{
        type: "pie",
        labels: gNames.map((nm, i) => `${nm} (${(gVals[i] / gTot * 100).toFixed(1)}%)`),
        values: gVals,
        hole: 0.52,
        marker: { colors: ["#2dd4bf", "#fbbf24", "#a78bfa", "#38bdf8"] },
        text: gVals.map(v => (v / gTot * 100) >= 4.0 ? (v / gTot * 100).toFixed(1) + "%" : ""),
        textinfo: "text",
        textposition: "inside",
        insidetextorientation: "horizontal",
        textfont: { size: 11, color: "#0b1320" },
        hoverinfo: "label+value",
      }], tLayout("p1", { margin: { t: 16, b: 40, l: 16, r: 16 }, legend: { orientation: "h", y: -0.06, x: 0.5, xanchor: "center" } }), CFG);
    } else emptyPlot(divId, `No gas breakdown for ${c.name}`);
  } else if (mode === "decoupling") {
    document.getElementById("float-chart-desc").textContent = "Macro Decoupling (2005=100) & LULUCF";
    if (tb && tb.years && tb.years.length && (tb.gdp_idx05.length || tb.blue_vals.length)) {
      const traces = [];
      if (tb.gdp_idx05.length) traces.push({ x: tb.years, y: tb.gdp_idx05, name: "Real GDP (05=100)", line: { color: "#4ade80", width: 2.5 } });
      if (tb.ghg_idx05.length) traces.push({ x: tb.years, y: tb.ghg_idx05, name: "Total GHG (05=100)", line: { color: "#f87171", width: 2.5 } });
      if (tb.cap_idx05.length) traces.push({ x: tb.years, y: tb.cap_idx05, name: "GHG/Cap (05=100)", line: { color: "#38bdf8", width: 1.9, dash: "dot" } });
      if (tb.blue_vals.length) traces.push({ x: tb.blue_years, y: tb.blue_vals, name: "LULUCF (Tg C/yr)", type: "bar", yaxis: "y2", marker: { color: "rgba(45,212,191,0.38)" } });
      Plotly.newPlot(divId, traces, tLayout("p1", {
        margin: { t: 14, b: 60, l: 56, r: 58 },
        xaxis: { range: [2004.2, 2025.8] },
        yaxis: { title: "Index (2005=100)" },
        yaxis2: { title: "Tg C/yr", overlaying: "y", side: "right", showgrid: false, tickfont: { color: "#2dd4bf", size: 10 } },
        legend: { orientation: "h", y: -0.22, font: { size: 9.5 } },
      }), CFG);
    } else emptyPlot(divId, `No Track B decoupling/LULUCF data for ${c.name}`);
  } else if (mode === "elec_mix") {
    document.getElementById("float-chart-desc").textContent = "Electricity Mix Evolution (2000-2023)";
    if (ow && ow.years && ow.years.length) {
      const mix = [["Coal", ow.coal, "#64748b"], ["Gas", ow.gas, "#f59e0b"], ["Oil", ow.oil, "#ef4444"], ["Nuclear", ow.nuclear, "#a78bfa"], ["Hydro", ow.hydro, "#38bdf8"], ["Wind", ow.wind, "#2dd4bf"], ["Solar", ow.solar, "#facc15"]];
      Plotly.newPlot(divId, mix.map(([nm, arr, col]) => ({
        x: ow.years, y: arr, name: nm, stackgroup: "one", type: "scatter", mode: "none", fillcolor: col,
      })), tLayout("p1", {
        margin: { t: 14, b: 60, l: 56, r: 18 },
        xaxis: { range: [1999.2, 2023.6] },
        yaxis: { title: "Share (%)", range: [0, 103], tickvals: [0, 20, 40, 60, 80, 100] },
        legend: { orientation: "h", y: -0.22, font: { size: 9.5 } },
      }), CFG);
    } else emptyPlot(divId, `No OWID electricity mix for ${c.name}`);
  } else if (mode === "intensity") {
    document.getElementById("float-chart-desc").textContent = "Grid Carbon Intensity vs Low-Carbon %";
    if (ow && ow.years && ow.years.length) {
      Plotly.newPlot(divId, [
        { x: ow.years, y: ow.ci, name: "Carbon Intensity (g/kWh)", line: { color: "#fb923c", width: 2.7 } },
        { x: ow.years, y: ow.low_carbon, name: "Low-Carbon Share (%)", yaxis: "y2", line: { color: "#4ade80", width: 2.7 } },
      ], tLayout("p1", {
        margin: { t: 28, b: 38, l: 58, r: 60 },
        xaxis: { range: [1999.2, 2023.6] },
        yaxis: { title: "gCO2/kWh" },
        yaxis2: { title: "Low-Carbon %", overlaying: "y", side: "right", range: [0, 105], showgrid: false, tickfont: { color: "#4ade80", size: 10 } },
        legend: { orientation: "h", y: 1.14 },
      }), CFG);
    } else emptyPlot(divId, `No OWID carbon intensity series for ${c.name}`);
  } else if (mode === "correlations") {
    document.getElementById("float-chart-desc").textContent = "Country Pearson Correlations (Observed Series)";
    const valid = c.correlations.filter(cr => cr.r !== null).slice().reverse();
    if (valid.length) {
      Plotly.newPlot(divId, [{
        type: "bar", orientation: "h",
        y: valid.map(cr => cr.pair.replace(" (1970–2025)", "").replace(" (2000–2023)", "")),
        x: valid.map(cr => cr.r),
        text: valid.map(cr => `r=${cr.r >= 0 ? "+" : ""}${cr.r.toFixed(2)} | R²=${cr.r2.toFixed(2)} (N=${cr.n})`),
        textposition: valid.map(cr => Math.abs(cr.r) >= 0.52 ? "inside" : "outside"),
        insidetextanchor: "middle",
        constraintext: "none",
        cliponaxis: false,
        textfont: {
          color: valid.map(cr => Math.abs(cr.r) >= 0.52 ? "#0b1320" : "#e2f1ff"),
          size: 10.5,
          family: "Segoe UI, sans-serif",
        },
        marker: {
          color: valid.map(cr => cr.r >= 0 ? "#fb7185" : "#34d399"),
          line: { color: "rgba(255,255,255,0.22)", width: 1 },
        },
      }], tLayout("p1", {
        margin: { t: 14, b: 38, l: 158, r: 24 },
        xaxis: { title: "Pearson r (-1 to +1)", range: [-1.18, 1.18] },
      }), CFG);
    } else emptyPlot(divId, `Insufficient historical pairs for ${c.name}`);
  }
  setTimeout(() => { const el = document.getElementById(divId); if (el && el.data) Plotly.Plots.resize(el); }, 30);
}

// ============================================================
// PAGES 2-10
// ============================================================
function renderPage2() {
  const e = DATA.edgar_tab;
  Plotly.newPlot("e-plot-1", [
    { x: e.years, y: e.national_sum, name: "208 Countries Sum", fill: "tozeroy", fillcolor: "rgba(136,192,208,0.16)", line: { color: "#88c0d0", width: 2.6 } },
    { x: e.years, y: e.global_total, name: "Official Global Total (incl. Bunkers)", line: { color: "#ebcb8b", width: 2.2, dash: "dash" } },
  ], tLayout("p2", { margin: { t: 22, b: 38, l: 56, r: 18 }, xaxis: { range: [1968.5, 2026] }, yaxis: { title: "MtCO2eq" }, legend: { orientation: "h", y: 1.1 } }), CFG);

  Plotly.newPlot("e-plot-9", e.growth_series.map(g => ({
    x: g.years, y: g.idx, name: g.name, mode: "lines", line: { width: 2.0 },
  })), tLayout("p2", {
    margin: { t: 18, b: 64, l: 56, r: 18 },
    xaxis: { range: [1968.5, 2026] },
    yaxis: { title: "Growth Index (1970=100)" },
    shapes: [{ type: "line", x0: 1970, x1: 2025, y0: 100, y1: 100, line: { color: "#a5b4c7", dash: "dash", width: 1.3 } }],
    legend: { orientation: "h", y: -0.22, font: { size: 9.5 } },
  }), CFG);

  const gTot = e.gas_vals.reduce((a, b) => a + b, 0) || 1;
  Plotly.newPlot("e-plot-6", [{
    type: "pie",
    labels: e.gas_names.map((nm, i) => `${nm} (${(e.gas_vals[i] / gTot * 100).toFixed(1)}%)`),
    values: e.gas_vals,
    hole: 0.54,
    marker: { colors: ["#8fbcbb", "#ebcb8b", "#b48ead", "#81a1c1"] },
    text: e.gas_vals.map(v => (v / gTot * 100) >= 4.0 ? (v / gTot * 100).toFixed(1) + "%" : ""),
    textinfo: "text",
    textposition: "inside",
    insidetextorientation: "horizontal",
    textfont: { size: 11.5, color: "#0b1320" },
    hoverinfo: "label+value",
  }], tLayout("p2", { margin: { t: 22, b: 44, l: 22, r: 22 }, legend: { orientation: "h", y: -0.08, x: 0.5, xanchor: "center" } }), CFG);
}

function renderPage3() {
  const e = DATA.edgar_tab;
  Plotly.newPlot("e-plot-2", [{
    type: "bar", orientation: "h", x: e.top15_2025_vals, y: e.top15_2025_names, marker: { color: "#8aadf4" },
  }], tLayout("p3", { margin: { t: 14, b: 38, l: 138, r: 20 }, bargap: 0.22, xaxis: { title: "2025 Emissions (MtCO2eq)" } }), CFG);

  Plotly.newPlot("e-plot-3", [{
    type: "bar", orientation: "h", x: e.top15_cum_vals, y: e.top15_cum_names, marker: { color: "#f5a97f" },
  }], tLayout("p3", { margin: { t: 14, b: 38, l: 138, r: 20 }, bargap: 0.22, xaxis: { title: "Cumulative 1970-2025 (MtCO2eq)" } }), CFG);

  Plotly.newPlot("e-plot-4", e.top10_trajectories.map(t => ({
    x: t.years, y: t.annual, name: t.name, mode: "lines",
  })), tLayout("p3", { margin: { t: 16, b: 64, l: 58, r: 18 }, xaxis: { range: [1968.5, 2026] }, yaxis: { title: "Annual MtCO2eq" }, legend: { orientation: "h", y: -0.20, font: { size: 9.5 } } }), CFG);
}

function renderPage4() {
  const e = DATA.edgar_tab;
  const th = THEME_PALETTES.tokyonight;
  Plotly.newPlot("e-plot-5", [{
    type: "bar", orientation: "h", x: e.sector_vals, y: e.sector_names,
    marker: { color: ["#565f89", "#f7768e", "#bb9af7", "#e0af68", "#ff9e64", "#7dcfff", "#9ece6a", "#7aa2f7"] },
  }], tLayout("p4", { margin: { t: 14, b: 38, l: 142, r: 18 }, bargap: 0.24, xaxis: { title: "Cumulative MtCO2eq" } }), CFG);

  Plotly.newPlot("e-plot-7", [{
    type: "heatmap", x: e.heat_sectors, y: e.heat_countries, z: e.heat_sec_pct,
    colorscale: [[0, "#1e2436"], [0.20, "#1e3a5f"], [0.50, "#0284c7"], [0.80, "#38bdf8"], [1, "#f59e0b"]],
    xgap: 2, ygap: 2,
    text: e.heat_sec_pct.map(r => r.map(v => v.toFixed(1) + "%")), texttemplate: "%{text}",
    textfont: { color: "#f8fafc", size: 9.5 },
    colorbar: { tickfont: { color: th.muted, size: 9 } },
  }], tLayout("p4", { margin: { t: 12, b: 86, l: 134, r: 16 }, xaxis: { tickangle: -28 } }), CFG);

  Plotly.newPlot("e-plot-8", [{
    type: "heatmap", x: e.heat_gases, y: e.heat_countries, z: e.heat_gas_pct,
    colorscale: [[0, "#1e2436"], [0.25, "#312e81"], [0.60, "#6366f1"], [0.85, "#a855f7"], [1, "#ec4899"]],
    xgap: 2, ygap: 2,
    text: e.heat_gas_pct.map(r => r.map(v => v.toFixed(1) + "%")), texttemplate: "%{text}",
    textfont: { color: "#f8fafc", size: 10 },
    colorbar: { tickfont: { color: th.muted, size: 9 } },
  }], tLayout("p4", { margin: { t: 12, b: 52, l: 134, r: 16 } }), CFG);
}

function renderPage5() {
  const w = DATA.weather_tab;
  const th = THEME_PALETTES.solarized;
  Plotly.newPlot("w-plot-1", [
    { x: w.dates, y: w.co2_idx, name: "CO2 Trend Index", line: { color: "#cb4b16", width: 2.5 } },
    { x: w.dates, y: w.ch4_idx, name: "CH4 Trend Index", line: { color: "#2aa198", width: 2.0, dash: "dashdot" } },
    { x: w.dates, y: w.n2o_idx, name: "N2O Trend Index", line: { color: "#859900", width: 2.0, dash: "dot" } },
    { x: w.dates, y: w.cfc_idx, name: "CFC-12 Index", line: { color: "#268bd2", width: 2.2, dash: "dash" } },
    { x: w.dates, y: w.temp_smooth, name: "Temp Anomaly (12m, C)", yaxis: "y2", line: { color: "#dc322f", width: 2.8 } },
  ], tLayout("p5", {
    margin: { t: 36, b: 40, l: 54, r: 60 },
    yaxis: { title: "Index (1979=100)" },
    yaxis2: { title: "Temp Anomaly (C)", overlaying: "y", side: "right", showgrid: false, tickfont: { color: th.muted, size: 10 } },
    shapes: [
      { type: "line", x0: "1987-09-16", x1: "1987-09-16", y0: 0, y1: 1, yref: "paper", line: { color: "#268bd2", dash: "dot", width: 1.3 } },
      { type: "line", x0: "1997-12-11", x1: "1997-12-11", y0: 0, y1: 1, yref: "paper", line: { color: "#b58900", dash: "dot", width: 1.3 } },
      { type: "line", x0: "2015-12-12", x1: "2015-12-12", y0: 0, y1: 1, yref: "paper", line: { color: "#dc322f", dash: "dot", width: 1.3 } },
    ],
    annotations: [
      { x: "1987-09-16", y: 1.07, yref: "paper", text: "1987 Montreal", showarrow: false, font: { size: 10, color: "#268bd2" } },
      { x: "1997-12-11", y: 1.07, yref: "paper", text: "1997 Kyoto", showarrow: false, font: { size: 10, color: "#b58900" } },
      { x: "2015-12-12", y: 1.07, yref: "paper", text: "2015 Paris", showarrow: false, font: { size: 10, color: "#dc322f" } },
    ],
    legend: { orientation: "h", y: -0.15 },
  }), CFG);

  const rc = w.reg_co2, ra = w.reg_ann;
  const xM = [Math.min(...rc.x), Math.max(...rc.x)], xA = [Math.min(...ra.x), Math.max(...ra.x)];
  Plotly.newPlot("w-plot-4", [
    { mode: "markers", x: rc.x, y: rc.y, name: `Monthly (r=${rc.r.toFixed(3)})`, marker: { color: "#93a1a1", opacity: 0.42, size: 5 }, xaxis: "x", yaxis: "y" },
    { mode: "lines", x: xM, y: xM.map(v => rc.intercept + rc.slope * v), line: { color: "#dc322f", width: 2.3 }, showlegend: false, xaxis: "x", yaxis: "y" },
    { mode: "markers", x: ra.x, y: ra.y, name: `Annual (r=${ra.r.toFixed(3)})`, marker: { color: w.ann_years, colorscale: [[0,"#2563eb"],[0.5,"#e2e8f0"],[1,"#dc2626"]], size: 7.5 }, xaxis: "x2", yaxis: "y2" },
    { mode: "lines", x: xA, y: xA.map(v => ra.intercept + ra.slope * v), line: { color: "#dc322f", width: 2.3 }, showlegend: false, xaxis: "x2", yaxis: "y2" },
  ], tLayout("p5", {
    xaxis: { domain: [0, 1], anchor: "y" },
    yaxis: { domain: [0.58, 0.95], title: "Monthly C" },
    xaxis2: { domain: [0, 1], anchor: "y2", title: "CO2 Trend (ppm)" },
    yaxis2: { domain: [0, 0.40], anchor: "x2", title: "Annual C", gridcolor: th.grid, tickfont: { color: th.muted, size: 10 } },
    margin: { t: 26, b: 40, l: 54, r: 18 },
    legend: { orientation: "h", y: 1.08 },
  }), CFG);
}

function renderPage6() {
  const w = DATA.weather_tab;
  const th = THEME_PALETTES.rosepine;
  const shortPairs = w.dec_pairs.map(s => s.replace(/(\d{4})s/g, (_, y) => y.slice(2) + "s"));
  const stripeScale = [[0, "#1d4ed8"], [0.35, "#60a5fa"], [0.50, "#cbd5e1"], [0.75, "#f87171"], [1, "#dc2626"]];

  Plotly.newPlot("w-plot-2", [
    { type: "bar", x: w.ann_years, y: w.ann_temp.map(() => 1), marker: { color: w.ann_temp, colorscale: stripeScale, cmin: -0.6, cmax: 0.7 }, xaxis: "x", yaxis: "y", showlegend: false, hovertext: w.ann_years.map((yr, i) => `${yr}: ${w.ann_temp[i].toFixed(3)} C`), hoverinfo: "text" },
    { type: "bar", x: w.dec_labels, y: w.dec_means, marker: { color: w.dec_means.map(v => v < 0 ? "#31748f" : "#eb6f92") }, xaxis: "x2", yaxis: "y2", name: "Decadal Mean C" },
    { type: "scatter", mode: "lines+markers", x: shortPairs, y: w.dec_rates, line: { color: "#f6c177", width: 2.5 }, marker: { size: 7, color: "#eb6f92" }, xaxis: "x3", yaxis: "y3", name: "Step C/dec" },
  ], tLayout("p6", {
    xaxis: { domain: [0, 1], anchor: "y", tickfont: { color: th.muted, size: 9 } },
    yaxis: { domain: [0.78, 0.98], anchor: "x", showticklabels: false, title: "Stripes", ticks: "" },
    xaxis2: { domain: [0.0, 0.41], anchor: "y2", tickfont: { color: th.muted, size: 9 } },
    yaxis2: { domain: [0.08, 0.63], anchor: "x2", title: "Mean C", dtick: 0.2, gridcolor: th.grid, tickfont: { color: th.muted, size: 9 } },
    xaxis3: { domain: [0.58, 1.0], anchor: "y3", tickfont: { color: th.muted, size: 9 } },
    yaxis3: { domain: [0.08, 0.63], anchor: "x3", title: "", dtick: 0.04, gridcolor: th.grid, tickfont: { color: th.muted, size: 9 } },
    margin: { t: 12, b: 48, l: 48, r: 16 }, legend: { orientation: "h", y: -0.16 },
  }), CFG);

  Plotly.newPlot("w-plot-3", [
    { type: "bar", x: w.months, y: w.cyc_co2, name: "CO2 Dev (ppm)", marker: { color: w.cyc_co2.map(v => v >= 0 ? "#eb6f92" : "#9ccfd8") }, xaxis: "x", yaxis: "y" },
    { type: "bar", x: w.months, y: w.cyc_ch4, name: "CH4 Dev (ppb)", marker: { color: w.cyc_ch4.map(v => v >= 0 ? "#f6c177" : "#c4a7e7") }, xaxis: "x2", yaxis: "y2" },
  ], tLayout("p6", {
    xaxis: { domain: [0, 1], anchor: "y" }, yaxis: { domain: [0.56, 0.96], anchor: "x", title: "CO2 ppm" },
    xaxis2: { domain: [0, 1], anchor: "y2" }, yaxis2: { domain: [0, 0.42], anchor: "x2", title: "CH4 ppb", gridcolor: th.grid, tickfont: { color: th.muted, size: 9 } },
    margin: { t: 24, b: 32, l: 50, r: 14 }, legend: { orientation: "h", y: 1.08 },
  }), CFG);

  Plotly.newPlot("w-plot-5", [{
    type: "heatmap", x: w.corr_labels, y: w.corr_labels, z: w.corr_post,
    colorscale: [[0, "#e11d48"], [0.5, "#1f2438"], [1, "#0284c7"]], zmin: -1, zmax: 1,
    xgap: 3, ygap: 3,
    text: w.corr_post.map(r => r.map(v => v.toFixed(2))), texttemplate: "%{text}",
    textfont: { color: "#f8fafc", size: 10.5 },
    colorbar: { tickfont: { color: th.muted, size: 9 } },
  }], tLayout("p6", { margin: { t: 24, b: 74, l: 88, r: 16 }, yaxis: { autorange: "reversed", scaleanchor: "x", scaleratio: 1 }, xaxis: { tickangle: -25, constrain: "domain" } }), CFG);
}

function renderPage7() {
  const w = DATA.weather_tab;
  const plotReg = (divId, subId, reg, label, xTitle, color) => {
    document.getElementById(subId).textContent = `Slope ${reg.slope >= 0 ? "+" : ""}${reg.slope.toFixed(5)} C/unit | r = ${reg.r >= 0 ? "+" : ""}${reg.r.toFixed(3)} | R2 = ${reg.r2.toFixed(3)} (N=${reg.n})`;
    const x0 = Math.min(...reg.x), x1 = Math.max(...reg.x);
    Plotly.newPlot(divId, [
      { mode: "markers", x: reg.x, y: reg.y, name: label, marker: { color, opacity: 0.45, size: 5.5 } },
      { mode: "lines", x: [x0, x1], y: [reg.intercept + reg.slope * x0, reg.intercept + reg.slope * x1], name: "OLS Fit", line: { color, width: 2.6 } },
    ], tLayout("p7", { margin: { t: 10, b: 36, l: 48, r: 14 }, xaxis: { title: xTitle }, yaxis: { title: "Temp (C)" }, legend: { orientation: "h", y: 1.12 } }), CFG);
  };
  plotReg("w-reg-co2", "reg-sub-co2", w.reg_co2, "CO2 Monthly", "CO2 Trend (ppm)", "#fb923c");
  plotReg("w-reg-ch4", "reg-sub-ch4", w.reg_ch4, "CH4 Monthly", "CH4 Trend (ppb)", "#2dd4bf");
  plotReg("w-reg-n2o", "reg-sub-n2o", w.reg_n2o, "N2O Monthly", "N2O Trend (ppb)", "#4ade80");

  const p1 = w.reg_cfc_pre, p2 = w.reg_cfc_post;
  document.getElementById("reg-sub-cfc").textContent = `Pre-1995 r = ${p1.r >= 0 ? "+" : ""}${p1.r.toFixed(3)} vs Post-2001 Montreal Phaseout r = ${p2.r.toFixed(3)} (Decoupling)`;
  const x10 = Math.min(...p1.x), x11 = Math.max(...p1.x), x20 = Math.min(...p2.x), x21 = Math.max(...p2.x);
  Plotly.newPlot("w-reg-cfc", [
    { mode: "markers", x: p1.x, y: p1.y, name: `1979-1995 (r=${p1.r.toFixed(3)})`, marker: { color: "#60a5fa", opacity: 0.5, size: 5.5 } },
    { mode: "lines", x: [x10, x11], y: [p1.intercept + p1.slope * x10, p1.intercept + p1.slope * x11], showlegend: false, line: { color: "#60a5fa", width: 2.4, dash: "dash" } },
    { mode: "markers", x: p2.x, y: p2.y, name: `2001-2026 (r=${p2.r.toFixed(3)})`, marker: { color: "#f87171", opacity: 0.5, size: 5.5 } },
    { mode: "lines", x: [x20, x21], y: [p2.intercept + p2.slope * x20, p2.intercept + p2.slope * x21], showlegend: false, line: { color: "#f87171", width: 2.6 } },
  ], tLayout("p7", { margin: { t: 10, b: 36, l: 48, r: 14 }, xaxis: { title: "CFC-12 (ppt)" }, yaxis: { title: "Temp (C)" }, legend: { orientation: "h", y: 1.12 } }), CFG);
}

function renderPage8() {
  const m = DATA.macro_tab, d = m.decoupling;
  const incColors = { "Low": "#f87171", "Lower-middle": "#fb923c", "Upper-middle": "#38bdf8", "High": "#2dd4bf", "Unknown": "#94a3b8" };
  const tracesDec = Object.keys(incColors).map(g => {
    const idxs = d.income_group.map((v, i) => v === g ? i : -1).filter(i => i >= 0);
    return {
      mode: "markers", type: "scatter", name: g,
      x: idxs.map(i => d.gdp_chg[i]), y: idxs.map(i => d.ghg_chg[i]),
      text: idxs.map(i => `${d.names[i]} (${d.iso[i]})<br>GDP Chg: ${d.gdp_chg[i].toFixed(1)}%<br>GHG Chg: ${d.ghg_chg[i].toFixed(1)}%`),
      hoverinfo: "text", marker: { size: 8, opacity: 0.85, color: incColors[g], line: { color: "#0a1620", width: 0.6 } },
    };
  });
  const selD = selectedIso ? d.iso.indexOf(selectedIso) : -1;
  if (selD >= 0) {
    tracesDec.push({ mode: "markers+text", x: [d.gdp_chg[selD]], y: [d.ghg_chg[selD]], text: [selectedIso], textposition: "top center", name: `Selected (${selectedIso})`, marker: { size: 15, color: "#fbbf24", symbol: "star", line: { color: "#0a1620", width: 1.5 } } });
  }
  Plotly.newPlot("m-plot-1", tracesDec, tLayout("p8", {
    margin: { t: 14, b: 44, l: 55, r: 16 },
    xaxis: { title: "GDP Change 2005-2025 (%)", range: [-60, 260] },
    yaxis: { title: "GHG Change 2005-2025 (%)", range: [-80, 220] },
    shapes: [
      { type: "line", x0: 0, x1: 0, y0: -80, y1: 220, line: { color: "rgba(148,180,201,0.45)", width: 1 } },
      { type: "line", x0: -60, x1: 260, y0: 0, y1: 0, line: { color: "rgba(148,180,201,0.45)", width: 1 } },
      { type: "rect", x0: 0, x1: 260, y0: -80, y1: 0, fillcolor: "rgba(45,212,191,0.12)", line: { width: 0 } },
    ],
    legend: { orientation: "h", y: -0.14 },
  }), CFG);

  const ek = m.ekc, maxPop = Math.max(...ek.pop);
  const ekTraces = [
    {
      mode: "markers", type: "scatter", name: "Countries (2025)", x: ek.gdp_pc, y: ek.ghg_pc,
      text: ek.names.map((nm, i) => `${nm} (${ek.iso[i]})<br>GDP/cap: $${fmtNum(ek.gdp_pc[i],0)}<br>GHG/cap: ${fmtNum(ek.ghg_pc[i],2)} t`),
      hoverinfo: "text",
      marker: { size: ek.pop.map(p => Math.sqrt(p / maxPop) * 42 + 6), color: ek.gdp_pc.map(v => Math.log10(v)), colorscale: [[0,"#1d4ed8"],[0.35,"#0ea5e9"],[0.7,"#2dd4bf"],[1,"#fbbf24"]], opacity: 0.78, line: { color: "#0a1620", width: 0.6 } },
    },
    { mode: "lines", x: ek.fit_x, y: ek.fit_y, name: "Quadratic Log-Log Fit", line: { color: "#f472b6", width: 2.5, dash: "dash" } },
  ];
  const selE = selectedIso ? ek.iso.indexOf(selectedIso) : -1;
  if (selE >= 0) {
    ekTraces.push({ mode: "markers+text", x: [ek.gdp_pc[selE]], y: [ek.ghg_pc[selE]], text: [selectedIso], textposition: "top center", name: `Selected (${selectedIso})`, marker: { size: 15, color: "#fbbf24", symbol: "star" } });
  }
  Plotly.newPlot("m-plot-2", ekTraces, tLayout("p8", {
    margin: { t: 14, b: 44, l: 55, r: 16 },
    xaxis: {
      title: "GDP per capita, PPP (log scale)",
      type: "log",
      tickvals: [500, 1000, 2000, 5000, 10000, 20000, 50000, 100000],
      ticktext: ["$500", "$1k", "$2k", "$5k", "$10k", "$20k", "$50k", "$100k"],
    },
    yaxis: {
      title: "GHG per capita, tCO2e (log scale)",
      type: "log",
      tickvals: [0.2, 0.5, 1, 2, 5, 10, 20, 50, 100],
      ticktext: ["0.2", "0.5", "1", "2", "5", "10", "20", "50", "100"],
    },
    legend: { orientation: "h", y: -0.14 },
  }), CFG);
}

function renderPage9() {
  const m = DATA.macro_tab, lu = m.lulucf, th = THEME_PALETTES.boreal;
  Plotly.newPlot("m-plot-3", [{
    type: "bar", orientation: "h", x: lu.mean, y: lu.names,
    error_x: { type: "data", symmetric: false, array: lu.err_hi, arrayminus: lu.err_lo, color: th.text, thickness: 1.1 },
    marker: { color: lu.mean.map(v => v < 0 ? "#34d399" : "#f87171") },
  }], tLayout("p9", { margin: { t: 10, b: 38, l: 142, r: 20 }, bargap: 0.22, xaxis: { title: "Land-use CO2 (Tg C/yr, negative = net sink)" }, yaxis: { tickfont: { size: 9.5 } } }), CFG);

  Plotly.newPlot("m-plot-4", [
    { x: m.global_intensity_years, y: m.global_ghg_per_gdp, name: "GHG / GDP (kg/$)", line: { color: "#34d399", width: 2.5 }, xaxis: "x", yaxis: "y" },
    { x: m.global_intensity_years, y: m.global_ghg_per_cap, name: "GHG / Capita (t)", yaxis: "y2", line: { color: "#fbbf24", width: 2.2, dash: "dot" }, xaxis: "x" },
    { type: "bar", x: m.corr_metrics, y: m.corr_raw, name: "Pearson Raw", marker: { color: "#38bdf8" }, xaxis: "x2", yaxis: "y3" },
    { type: "bar", x: m.corr_metrics, y: m.corr_log, name: "Pearson Log", marker: { color: "#818cf8" }, xaxis: "x2", yaxis: "y3" },
    { type: "bar", x: m.corr_metrics, y: m.corr_spearman, name: "Spearman", marker: { color: "#fb923c" }, xaxis: "x2", yaxis: "y3" },
  ], tLayout("p9", {
    xaxis: { domain: [0, 1], anchor: "y", range: [1989, 2026] }, yaxis: { domain: [0.58, 0.95], anchor: "x", title: "kg/$" },
    yaxis2: { title: "t/cap", overlaying: "y", side: "right", showgrid: false, tickfont: { color: th.muted, size: 9 } },
    xaxis2: { domain: [0, 1], anchor: "y3" }, yaxis3: { domain: [0, 0.40], anchor: "x2", title: "2023 Corr", range: [0, 1.08], gridcolor: th.grid, tickfont: { color: th.muted, size: 9 } },
    barmode: "group", margin: { t: 16, b: 50, l: 54, r: 58 }, legend: { orientation: "h", y: -0.18 },
  }), CFG);
}

function renderPage10() {
  const a = DATA.energy_tab, t = a.tests, th = THEME_PALETTES.onedark;
  document.getElementById("a-tests-sub").textContent = `Welch t=${t.t_stat.toFixed(2)} (p=${t.p_ttest}) | ANOVA F=${t.f_anova.toFixed(2)} (p=${t.p_anova})`;
  document.getElementById("a-ols-sub").textContent = `Train <2022, Test 2022-2023: R2=${a.ols.r2.toFixed(4)} | RMSE=${a.ols.rmse.toFixed(2)} | MAE=${a.ols.mae.toFixed(2)} g/kWh`;

  const xMin = Math.min(...a.lc_x), xMax = Math.max(...a.lc_x);
  const lcTraces = [
    { mode: "markers", x: a.lc_x, y: a.lc_y, text: a.lc_names.map((n, i) => `${n} (${a.lc_isos[i]})`), name: `2023 (r=${a.lc_r.toFixed(3)})`, marker: { color: "#61afef", opacity: 0.65, size: 6.5 } },
    { mode: "lines", x: [xMin, xMax], y: [a.lc_intercept + a.lc_slope * xMin, a.lc_intercept + a.lc_slope * xMax], name: "OLS Fit", line: { color: "#e5c07b", width: 2.4 } },
  ];
  const selE = selectedIso ? a.lc_isos.indexOf(selectedIso) : -1;
  if (selE >= 0) lcTraces.push({ mode: "markers+text", x: [a.lc_x[selE]], y: [a.lc_y[selE]], text: [selectedIso], textposition: "top center", name: selectedIso, marker: { size: 14, color: "#e06c75", symbol: "star" } });
  Plotly.newPlot("a-plot-1", lcTraces, tLayout("p10", { margin: { t: 10, b: 36, l: 50, r: 14 }, xaxis: { title: "Low-Carbon Power Share (%)", range: [-4, 106] }, yaxis: { title: "gCO2/kWh" }, legend: { orientation: "h", y: 1.12 } }), CFG);

  Plotly.newPlot("a-plot-2", [
    { x: a.world_years, y: a.world_coal, name: "Coal %", mode: "lines+markers", line: { color: "#abb2bf", width: 2.2 } },
    { x: a.world_years, y: a.world_renew, name: "Renewables %", mode: "lines+markers", line: { color: "#98c379", width: 2.4 } },
    { x: a.world_years, y: a.world_low_carbon, name: "Low-Carbon %", mode: "lines+markers", line: { color: "#56b6c2", width: 2.4 } },
    { x: a.world_years, y: a.world_ci, name: "Grid CI (g/kWh)", yaxis: "y2", mode: "lines", line: { color: "#e5c07b", width: 2.0, dash: "dot" } },
  ], tLayout("p10", { margin: { t: 14, b: 36, l: 48, r: 56 }, xaxis: { range: [1999.2, 2023.6] }, yaxis: { title: "Share %" }, yaxis2: { title: "g/kWh", overlaying: "y", side: "right", showgrid: false, tickfont: { color: th.muted, size: 9 } }, legend: { orientation: "h", y: 1.12 } }), CFG);

  const boxColors = ["#98c379", "#e5c07b", "#e06c75"];
  Plotly.newPlot("a-plot-3", a.box_groups.map((bg, i) => ({
    type: "box", y: bg.vals, name: bg.group, text: bg.names, boxpoints: "outliers", marker: { color: boxColors[i] },
  })), tLayout("p10", { margin: { t: 10, b: 34, l: 50, r: 14 }, yaxis: { title: "gCO2/kWh" }, showlegend: false }), CFG);

  const mMax = Math.max(...a.ols.actual, ...a.ols.pred);
  Plotly.newPlot("a-plot-6", [
    { mode: "markers", x: a.ols.actual, y: a.ols.pred, text: a.ols.names.map((n, i) => `${n} (${a.ols.years[i]})`), name: "2022-2023 Test", marker: { color: "#56b6c2", opacity: 0.6, size: 6.5 } },
    { mode: "lines", x: [0, mMax], y: [0, mMax], name: "1:1 Ideal", line: { color: "#e06c75", dash: "dash", width: 2 } },
  ], tLayout("p10", { margin: { t: 10, b: 36, l: 50, r: 14 }, xaxis: { title: "Actual gCO2/kWh", range: [-25, mMax * 1.05] }, yaxis: { title: "Predicted gCO2/kWh", range: [-25, mMax * 1.05] }, legend: { orientation: "h", y: 1.12 } }), CFG);
}

function renderPage11() {
  const egy = DATA.countries.EGY;
  if (!egy) return;
  const ed = egy.edgar, ow = egy.owid, s = egy.summary, th = THEME_PALETTES.nile;

  // Panel 1 (Calc #8): Egypt 1970-2025 Trajectory (top) + Africa/MENA Peers 2025 (bottom)
  const peerList = ["IRN", "SAU", "TUR", "IRQ", "ZAF", "EGY", "NGA", "ARE"]
    .map(iso => {
      const c = DATA.countries[iso];
      if (!c || c.summary.em_2025 === null) return null;
      const shortName = c.name === "United Arab Emirates" ? "UAE" : (c.name === "Saudi Arabia" ? "Saudi Arabia" : c.name);
      return { iso, name: shortName, val: c.summary.em_2025 };
    })
    .filter(Boolean)
    .sort((a, b) => a.val - b.val);

  const msYears = [1970, 2005, 2025].filter(yr => ed.years.includes(yr));
  const msVals = msYears.map(yr => ed.total[ed.years.indexOf(yr)]);

  Plotly.newPlot("egy-plot-1", [
    {
      x: ed.years, y: ed.total, name: "Egypt Annual GHG", mode: "lines",
      fill: "tozeroy", fillcolor: "rgba(245,196,81,0.14)", line: { color: "#f5c451", width: 2.6 },
      xaxis: "x", yaxis: "y",
      hovertemplate: "<b>%{x}</b><br>Egypt GHG: %{y:.1f} MtCO2eq<extra></extra>",
    },
    {
      x: msYears, y: msVals, mode: "markers+text", name: "Milestones", showlegend: false,
      text: msVals.map(v => `${v.toFixed(0)} Mt`), textposition: ["top right", "top left", "top left"],
      textfont: { color: "#f5c451", size: 9.5 },
      marker: { size: 7, color: "#f5c451", line: { color: "#08121f", width: 1.2 } },
      xaxis: "x", yaxis: "y", hoverinfo: "skip",
    },
    {
      type: "bar", orientation: "h",
      x: peerList.map(p => p.val), y: peerList.map(p => p.name),
      text: peerList.map(p => `${p.val.toFixed(0)} Mt`), textposition: "outside",
      textfont: { color: th.text, size: 9.5 }, cliponaxis: false, showlegend: false,
      marker: { color: peerList.map(p => p.iso === "EGY" ? "#f5c451" : "#3b5575") },
      xaxis: "x2", yaxis: "y2",
      hovertemplate: "<b>%{y}</b><br>2025 GHG: %{x:.1f} MtCO2eq<extra></extra>",
    },
  ], tLayout("p11", {
    margin: { t: 10, b: 36, l: 86, r: 44 },
    xaxis: { domain: [0, 1], anchor: "y", range: [1969, 2026], tickfont: { size: 9.5 } },
    yaxis: { domain: [0.58, 0.96], anchor: "x", title: "MtCO2eq", range: [0, Math.max(...ed.total) * 1.18] },
    xaxis2: { domain: [0, 1], anchor: "y2", title: "2025 Africa & MENA Peers (MtCO2eq)", range: [0, Math.max(...peerList.map(p => p.val)) * 1.25] },
    yaxis2: { domain: [0.00, 0.43], anchor: "x2", tickfont: { size: 9.5 } },
    legend: { orientation: "h", y: 1.04 },
  }), CFG);

  // Panel 2 (Calc #10): Egypt 2025 Sectors & 2005->2025 Growth %
  const sectorLabels = {
    "Power Industry": "Power",
    "Transport": "Transport",
    "Processes": "Ind. Processes",
    "Industrial Combustion": "Ind. Combust.",
    "Fuel Production": "Fuel Prod.",
    "Waste": "Waste",
    "Agriculture": "Agriculture",
    "Buildings": "Buildings",
  };
  const i05 = ed.years.indexOf(2005), i25 = ed.years.indexOf(2025);
  const secRows = Object.keys(sectorLabels).map(k => {
    const v25 = ed.sectors[k][i25] || 0;
    const v05 = ed.sectors[k][i05] || 0;
    const chg = v05 > 0 ? ((v25 / v05) - 1) * 100 : 0;
    const share = s.em_2025 > 0 ? (v25 / s.em_2025) * 100 : 0;
    const col = chg >= 100 ? "#f87171" : (chg >= 50 ? "#fb923c" : (chg >= 0 ? "#38bdf8" : "#34d399"));
    return { label: sectorLabels[k], v25, chg, share, col };
  }).sort((a, b) => a.v25 - b.v25);
  const maxSec = Math.max(...secRows.map(r => r.v25));

  Plotly.newPlot("egy-plot-2", [{
    type: "bar", orientation: "h",
    x: secRows.map(r => r.v25), y: secRows.map(r => r.label),
    text: secRows.map(r => `${r.v25.toFixed(1)} Mt · ${r.share.toFixed(1)}% (${r.chg >= 0 ? "+" : ""}${r.chg.toFixed(0)}%)`),
    textposition: "outside", textfont: { color: th.text, size: 9.5 }, cliponaxis: false,
    marker: { color: secRows.map(r => r.col) },
    customdata: secRows.map(r => [r.share, r.chg]),
    hovertemplate: "<b>%{y}</b><br>2025: %{x:.2f} Mt (%{customdata[0]:.1f}% share)<br>2005-2025: %{customdata[1]:+.1f}%<extra></extra>",
  }], tLayout("p11", {
    margin: { t: 10, b: 38, l: 96, r: 16 },
    bargap: 0.24,
    xaxis: { title: "2025 Sector Emissions (Mt) · Share % · 05–25 Change", range: [0, maxSec * 1.62] },
    yaxis: { tickfont: { size: 10 } },
    showlegend: false,
  }), CFG);

  // Panel 3 (Calc #12): Egypt Electricity Paradox (0% Coal, 88.3% Fossil Gas/Oil) + Grid CI
  const worldCi23 = DATA.energy_tab.world_ci[DATA.energy_tab.world_ci.length - 1];
  let peakIdx = 0;
  ow.ci.forEach((v, i) => { if (v !== null && v > ow.ci[peakIdx]) peakIdx = i; });

  Plotly.newPlot("egy-plot-3", [
    { x: ow.years, y: ow.gas, name: "Gas %", stackgroup: "mix", line: { width: 0.8, color: "#f5c451" }, fillcolor: "rgba(245,196,81,0.58)" },
    { x: ow.years, y: ow.oil, name: "Oil %", stackgroup: "mix", line: { width: 0.8, color: "#f87171" }, fillcolor: "rgba(248,113,113,0.58)" },
    { x: ow.years, y: ow.hydro, name: "Hydro %", stackgroup: "mix", line: { width: 0.8, color: "#38bdf8" }, fillcolor: "rgba(56,189,248,0.58)" },
    { x: ow.years, y: ow.wind, name: "Wind %", stackgroup: "mix", line: { width: 0.8, color: "#2dd4bf" }, fillcolor: "rgba(45,212,191,0.68)" },
    { x: ow.years, y: ow.solar, name: "Solar %", stackgroup: "mix", line: { width: 0.8, color: "#34d399" }, fillcolor: "rgba(52,211,153,0.78)" },
    {
      x: ow.years, y: ow.ci, name: "Egypt Grid CI", yaxis: "y2", mode: "lines",
      line: { color: "#e6f0fa", width: 2.5 },
      hovertemplate: "<b>%{x}</b><br>Egypt Grid CI: %{y:.1f} gCO2/kWh<extra></extra>",
    },
    {
      x: [ow.years[peakIdx]], y: [ow.ci[peakIdx]], name: `Peak (${ow.years[peakIdx]})`, yaxis: "y2", mode: "markers",
      marker: { size: 9, color: "#f87171", symbol: "diamond", line: { color: "#08121f", width: 1.5 } },
      hovertemplate: `<b>${ow.years[peakIdx]} Peak</b><br>${ow.ci[peakIdx].toFixed(1)} gCO2/kWh<extra></extra>`,
    },
    {
      x: [ow.years[0], ow.years[ow.years.length - 1]], y: [worldCi23, worldCi23],
      name: `World 2023 (${worldCi23.toFixed(0)} g)`, yaxis: "y2", mode: "lines",
      line: { color: "#2dd4bf", width: 1.8, dash: "dot" },
    },
  ], tLayout("p11", {
    margin: { t: 18, b: 36, l: 46, r: 54 },
    xaxis: { range: [2000, 2023.4] },
    yaxis: { title: "Generation Mix (%)", range: [0, 102] },
    yaxis2: { title: "gCO2 / kWh", overlaying: "y", side: "right", showgrid: false, range: [360, 640], tickfont: { color: th.muted, size: 9.5 } },
    legend: { orientation: "h", y: -0.17, font: { size: 9.5 } },
  }), CFG);
}

initGlobe();
</script>
</body>
</html>
"""

    html = html_template.replace("__PLOTLY_JS__", plotly_js).replace("__DATA_JSON__", safe_json)
    out_html = BASE_DIR / "Interactive_Climate_Globe_Dashboard.html"
    out_html.write_text(html, encoding="utf-8")
    return out_html


def serve_dashboard(port: int, open_browser: bool) -> None:
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(BASE_DIR))
    with socketserver.TCPServer(("127.0.0.1", port), handler) as httpd:
        url = f"http://127.0.0.1:{port}/Interactive_Climate_Globe_Dashboard.html"
        print(f"Serving interactive dashboard at {url} (Ctrl+C to stop)")
        if open_browser:
            webbrowser.open(url)
        httpd.serve_forever()


def main() -> None:
    parser = argparse.ArgumentParser(description="Build & serve interactive 3D Climate Globe Dashboard")
    parser.add_argument("--serve", action="store_true", help="Serve dashboard over local HTTP server")
    parser.add_argument("--port", type=int, default=8050, help="HTTP port when --serve is enabled")
    parser.add_argument("--open", action="store_true", help="Open browser automatically when serving")
    args = parser.parse_args()

    payload = load_all_data()
    out_png = generate_static_dashboard(payload)
    out_html = generate_interactive_html(payload)
    print(f"Generated static dashboard : {out_png}")
    print(f"Generated interactive HTML : {out_html} ({out_html.stat().st_size / (1024*1024):.2f} MB)")
    print(f"Countries indexed on globe : {len(payload['countries'])}")
    print(f"Global analytical KPIs     : {len(payload['global_kpis'])}")

    if args.serve:
        serve_dashboard(args.port, args.open)


if __name__ == "__main__":
    main()
