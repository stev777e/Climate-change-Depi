# Power BI Schema Audit, Fixes & 7-Page Observatory Build Report

> **Output Project:** `PowerBI_Climate_Observatory\final2.pbip` (built cleanly from `C:\Users\Steven\Downloads\power.pbip2\power.pbip`, leaving your original download untouched as a backup)  
> **Reproducible Generator:** `build_powerbi_project.py`  
> **Design System:** `CLIMATE_THEME_DESIGN_SYSTEM.md` + `ClimateObservatory_PowerBI_Theme.json` (`ClimateObservatoryDark`)

---

## 1. Schema, M-Query & DAX Bugs Found and Fixed

| Area | Problem Found in Original `final2.pbip` | Exact Fix Applied in `PowerBI_Climate_Observatory` |
| :--- | :--- | :--- |
| **Power Query Source Paths** | All 6 source tables pointed to a missing teammate path (`C:\Users\pc\Downloads\depi_FinalProject_PowerBI\final_V2\Dataset\*.xlsx`). | Rewired all 6 partitions to your verified CSVs in `C:\Users\Steven\Desktop\Full_Project\Full Project\tableau_exports\*.csv` via `Csv.Document(...)`. |
| **Float-String Integer Casts** | `fact_country_energy.csv` (`population`, `gdp_usd`) and `fact_country_economy.csv` (`population`) contain float-formatted integer strings (`"20130334.0"`), which fail direct `Int64.Type` conversion on refresh. | Cast to `type number` first and safely rounded via `Int64.From(Number.Round(_))` so **Refresh** succeeds without `DataFormat.Error`. |
| **Fan-Out / Double-Count Relationship** | `fact_global_benchmarks.location_code → dim_locations.location_code` (`AutoDetected_3d67f41b`) joined benchmark rows alongside 208 country rows. | Removed `AutoDetected_3d67f41b` so `fact_global_benchmarks` connects **only** via `dim_year[year]`. |
| **Unused Redundant Table** | Unused `Climate Scatter Combined` + extra auto-date `LocalDateTable_12990151` added model bloat. | Removed both tables, their `model.tmdl` references, and relationship `c9bb62db-f90e-4c77-bc70-3725a19e048c`. |
| **Non-Additive `summarizeBy: sum`** | `month`, `record_id`, `Annual Climate Scatter[year]`, all `temp_change_c`/PPM/PPB columns, `grid_carbon_intensity_g_kwh`, `ghg_per_person_t`, `ghg_per_gdp_kg`, and all `*_pct` columns defaulted to `summarizeBy: sum`. | Changed `month`, `record_id`, `Annual Climate Scatter[year]` to `none` and all rate/concentration/temperature columns to `average`. |
| **Category Sort & Year Decade** | `Gas Categories[Gas]` and `Sector Categories[Sector]` lacked `SortOrder` sorting (`Sector Categories` had no `SortOrder` column); `dim_year` lacked `Decade`. | Added `SortOrder` (`1..8`) + `sortByColumn: SortOrder` on both category tables, set `SortOrder` `summarizeBy: none`, and added `Decade` to `dim_year`. |
| **Global Temperature Chart (`Page 1`)** | `Global Temperature Anomaly` plotted **`Sum(fact_global_climate.temp_change_c)`** (`~+12°C` per year instead of `~+1°C` mean!) and used un-sorted hierarchy levels. | Rebound to `Measures_.Average Temperature Change` on `dim_year[year]` sorted **Ascending**. |
| **Broken CO₂ & Date Measures** | `Latest CO2 Concentration` used `MAX(co2_ppm)` (catching seasonal peaks) and `Latest Atmospheric CO2` hardcoded `DATE(2026, 7, 1)`. | Rewrote both to dynamically look up the latest non-blank `fact_global_climate[record_date]` for `co2_trend_ppm`. |
| **Unfiltered Country / Energy Sums** | National emissions/energy/economy measures summed across `WLD` and macro aggregates whenever `dim_locations` wasn't manually filtered. | Enforced `dim_locations[location_type] = "country"` inside all national emissions, sector, gas, economy, energy, and country-ranking measures (while explicitly targeting `WLD` or `EGY` for benchmark/spotlight metrics). |
| **Broken Filters & Copy-Paste Headers (`Pages 2–4`)** | Page 2 was named `" Emitters"` (leading space); `Top 10 Historical Emitters` filtered by `Country Rank Latest Year <= 10` instead of historical rank; global charts on `Sector & Gas` & `Forcing` carried stray `Country Rank Latest Year <= 10` filters; every page header still read `"GLOBAL CLIMATE OVERVIEW"`. | Trimmed `"Emitters"`, fixed historical filter to `Country Historical Rank <= 10`, stripped stray Top-10 filters from `Sector & Gas` and `Forcing`, and gave every page its own `Segoe UI` title + subtitle. |
| **Light `Frontier` Theme + `6px` Card Borders** | Report used light-beige `Frontier.json` with Verdana text and thick `6D` borders around KPI cards, leaving light Fluent2 tiles & `#EBEBEB` badges. | Registered custom dark theme `ClimateObservatoryDark.json` (`Segoe UI`, full dark Fluent2 tokens + `cardVisual`/`pivotTable` overrides), standardized `1D` borders (`10D` radius), disabled `glowCustom`/`shadowCustom`, dark `pageNavigator` across all 7 pages, and dark PivotTable `FillRule` stops (`#182038` → `#2563eb` / `#be123c`). |
| **PBIR Folder/ID & Combo Schema Traps** | Updating existing `pageNavigator` visuals altered `visual.json["name"]` away from folder IDs; Page 7 `lineStackedColumnComboChart` used `ColumnY`/`LineY`/`y2Axis`; `Egypt Global Rank 2025` had leading quote `"#"0`. | Preserved original folder IDs on all `pageNavigator` visuals (`0` mismatches); switched Page 7 combo chart to PBIR `2.14.0` `"Y"` + `"Y2"` + `valueAxis` (`secShow: true`, `450–610`); fixed `formatString: \#0` and omitted `@` on text measures. |
| **Chart Readability & Semantic Polarity (`Pages 5–7`)** | Energy tiers had 7–9 `(Blank)` 2023 rows; LULUCF bar plotted 197 countries with a scrollbar; Egypt Sector Share was monochrome and Sector Growth colored `-27.4%` Agriculture red. | Added explicit non-blank tier filters on Page 6; focused Page 5 LULUCF to Top 8 emitters + Top 8 sinks (`16` bars via `LULUCF Top/Bottom 8 Flag`) with Emerald/Coral conditional `LULUCF Bar Color`; added per-sector semantic colors on Page 7 (`#f5c451` / `#60a5fa` / `#34d399` and `#f87171` / `#34d399`). |

---

## 2. Complete 7-Page Dark-Themed Architecture

| Page | Display Name | Canonical Theme (`CLIMATE_THEME_DESIGN_SYSTEM.md`) | Key Visuals Included |
| :---: | :--- | :--- | :--- |
| **1** | `Global Overview` | **`nord` (`p2`)** (`#1b212c` / `#2e3440` / `#88c0d0`) | 4 KPIs (`2025 GHG`, `CO2`, `Latest Temp Anomaly`, `Latest CO2 ppm`), `Global Annual GHG Trend (1970–2025)`, `Cumulative Warming Burden Share`, `Global Temperature Anomaly` *(fixed to Average °C)* |
| **2** | `Emitters` | **`catppuccin` (`p3`)** (`#181a26` / `#24273a` / `#8aadf4`) | 4 KPIs (`Highest Emitter`, `Top 10 Share %`, `Total Countries`, `Latest GHG`), `Top 10 Emitters - 2025`, `Top 10 Historical Emitters (1970–2025)` *(fixed filter)*, `Emissions Trend by Country` |
| **3** | `Sector & Gas` | **`tokyonight` (`p4`)** (`#16161e` / `#24283b` / `#7aa2f7`) | 4 KPIs (`Top Sector`, `Top Gas`, `Historical GHG`, `Total Sectors`), `Historical Emissions by Sector` *(unfiltered)*, `Historical Emissions by Gas` *(unfiltered)*, `Sectoral Share Heatmap`, `Gas Share Heatmap` |
| **4** | `Forcing` | **`solarized` (`p5`)** (`#041e26` / `#09313c` / `#2aa198`) | 3 KPIs (`Temp Anomaly 2025`, `Annual CO2-Temp Correlation r`, `Latest Atmospheric CO2`), `Master Atmospheric Forcing Index (1979=100)` *(treaty lines brightened to `#38bdf8`)*, `Monthly CO2–Temp Scatter`, `Annual Mean CO2–Temp Scatter` |
| **5** | **`Growth & LULUCF`** *(New)* | **`oceanic` (`p8`)** (`#0a1620` / `#122534` / `#2dd4bf`) | 4 KPIs (`Global GDP $T`, `GHG per Capita`, `Carbon Intensity kg/$`, `LULUCF Sinks vs Emitters`), `GDP vs. GHG Scatter`, `Top 10 Per-Capita Emitters (2025)`, `Global Carbon Intensity of GDP (1990–2025)`, `Land-Use CO2 Balance (2015–2024 Avg)` |
| **6** | **`Energy Transition`** *(New)* | **`onedark` (`p10`)** (`#161b22` / `#262c36` / `#56b6c2`) | 4 KPIs (`World Grid CI 2023`, `Clean Tier Gap ×`, `Solar+Wind Share 2023`, `Solar+Wind Surge ×`), `Electricity/Person vs Grid CI Scatter`, `Coal Tier Bar` (`High` `#f87171` / `Mod` `#e5c07b` / `Low` `#34d399`), `Clean Tier Bar`, `World Electricity Mix 2000–2023` |
| **7** | **`Egypt Spotlight`** *(New)* | **`nile` (`p11`)** (`#08121f` / `#102136` / `#f5c451`) | 4 KPIs (`Egypt GHG 2025 Mt`, `Egypt Global Rank #21`, `Growth Since 1970`, `Power Grid CI 2023`), `Egypt Sector Share 2025`, `Egypt Sector Growth 2005–2025`, `Egypt Electricity Mix (2000–2023) & Grid CI Dual-Axis` (`Gas #a1823c`, `Oil #c94a52`, `Hydro #38bdf8`, `Wind #2dd4bf`, `Solar #34d399`, `Grid CI #f8fafc` on `450–610` axis) |

---

## 3. Automated Integrity Checks Passed

- **JSON Syntax:** All `87` `.json` / `.pbip` files in `PowerBI_Climate_Observatory` parsed with `0` errors.
- **TMDL Data Sources:** `0` remaining references to `C:\Users\pc\`; all `6` CSV files verified present on disk (`tableau_exports\*.csv`).
- **Model & Measure Coverage:** `13` clean tables, `153` formatted & folder-organized DAX measures in `Measures_.tmdl`, `0` PBIR folder-ID mismatches, `0` invalid `formatString` entries, and `0` missing column/measure references across every visual on all `7` pages.
- **CSV Ground-Truth Cross-Check:** Confirmed `52,761.8 Mt` (2025 nations), `390.9 Mt` (`+2.24% YoY`, `0.72%` global total / `0.74%` national sum, `#21` rank, `+561.9%` vs 1970) for Egypt, `13.4%` (`63.8×`), `4.0×` clean gap, `1.4×` coal gap, and exact `16` bars (`8` emitters + `8` sinks) for Page 5 LULUCF.
- **Live Power BI Desktop Verification:** Launched `PBIDesktopStore.exe` directly on `PowerBI_Climate_Observatory\final2.pbip`; confirmed `PBIDesktop` + `msmdsrv` (`TabularMetadata` `LastSchemaUpdate`) mounted the modified semantic model cleanly with `0` logged errors.

### Opening in Power BI Desktop
1. Open [final2.pbip](file:///c:/Users/Steven/Desktop/Full_Project/Full%20Project/PowerBI_Climate_Observatory/final2.pbip) in **Power BI Desktop**.
2. Click **Refresh** on the Home ribbon once to pull fresh rows from `tableau_exports\*.csv` and populate cached values for the new Page 5–7 visuals.
