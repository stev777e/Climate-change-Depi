# Climate Change BI Calculations, Insights & AI Agent Context Guide (Tableau + Power BI)

> **Purpose:** Dual-use master reference designed for (1) **human analysts** building Tableau or Power BI dashboards and (2) **AI agents** (Claude / copilots) generating DAX measures, Tableau calculated fields, SQL queries, or analytical commentary directly on the **6 normalized Galaxy Schema tables** — with **zero dependency on `tableau_country_year_master.csv`**.

---

## 1. AI Agent Context & Normalized Galaxy Schema Contract

### 1.1 Normalized Source Tables (`tableau_exports/` & MySQL `climate_change_analysis`)

| Table Name | Role | CSV File (`tableau_exports/`) | Rows × Cols | Grain (`Primary Key`) | Years Covered |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`dim_locations`** | **Conformed Dimension** | `tableau_exports/dim_locations.csv` | `286 × 3` | **1 row per Location** (`location_code`) | Static |
| **`fact_country_emissions`** | **Fact 1 (EDGAR Nations)** | `tableau_exports/fact_country_emissions.csv` | `11,648 × 15` | **1 row per `(location_code, year)`** | `1970–2025` (`208` nations) |
| **`fact_country_economy`** | **Fact 2 (Macro & LULUCF)** | `tableau_exports/fact_country_economy.csv` | `40,492 × 8` | **1 row per `(location_code, year)`** | `1850–2025` |
| **`fact_country_energy`** | **Fact 3 (OWID Electricity)** | `tableau_exports/fact_country_energy.csv` | `5,260 × 27` | **1 row per `(location_code, year)`** | `2000–2023` |
| **`fact_global_climate`** | **Fact 4 (Global Monthly)** | `tableau_exports/fact_global_climate.csv` | `573 × 11` | **1 row per Global Month** (`record_date`) | `1979–2026` |
| **`fact_global_benchmarks`** | **Fact 5 (Macro Benchmarks)** | `tableau_exports/fact_global_benchmarks.csv` | `3,528 × 7` | **1 row per `(location_code, year, record_type, gas_type, sector)`** | `1970–2025` (`GLOBAL TOTAL`, `EU27`, `AIR`, `SEA`) |

*(Note: Do **not** rely on `tableau_country_year_master.csv` or `view_country_year_combined`. All 30 metrics work directly on the 6 normalized tables above without artificial `NULL` padding.)*

---

### 1.2 Exact Model Setup (Power BI & Tableau Relationships)

#### Power BI Desktop (Kimball Galaxy Schema in Model View)
1. Import all **6 normalized tables** above.
2. Create one conformed **`DimYear`** table (*Modeling → New Table*):
   ```dax
   DimYear = GENERATESERIES(1850, 2026, 1)
   ```
   *(Optionally add `Decade = INT(DimYear[Value] / 10) * 10` for decadal visuals.)*
3. Wire **One-to-Many (`1 → *`)** single-direction relationships:
   - `dim_locations[location_code]` → `fact_country_emissions[location_code]`
   - `dim_locations[location_code]` → `fact_country_economy[location_code]`
   - `dim_locations[location_code]` → `fact_country_energy[location_code]`
   - `DimYear[Value]` → `[year]` on all **5 fact tables** (`fact_country_emissions`, `fact_country_economy`, `fact_country_energy`, `fact_global_climate`, `fact_global_benchmarks`).
4. Keep **`fact_global_climate`** and **`fact_global_benchmarks`** connected **only** via `DimYear[Value]` (do **not** join `fact_global_benchmarks[location_code]` into country visuals without explicitly filtering `location_code IN {"GLOBAL TOTAL","EU27","AIR","SEA"}`, or `GLOBAL TOTAL` + `208` nations will double-count world emissions!).

#### Tableau Desktop / Public (Logical Relationships / "Noodles")
1. **Data Source 1 — Country Galaxy Model:** Drag **`dim_locations.csv`** onto the canvas first, then relate (*noodle*, never physical outer-join) `fact_country_emissions.csv`, `fact_country_economy.csv`, and `fact_country_energy.csv` to `dim_locations` on `location_code = location_code`.
   - *Cross-fact Year filtering:* Either relate a `DimYear` (`1850–2026`) sheet to all 3 country facts on `year = year`, or use a shared `Selected Year` Parameter when filtering visuals from multiple facts on the same page.
   - *Column disambiguation note:* Both `fact_country_emissions` and `fact_country_economy` contain a column named `total_ghg_mt` (and `fact_country_economy` + `fact_country_energy` both contain `population`). When combining them in one Tableau workbook, pick the exact table's pill (`[total_ghg_mt (fact_country_emissions)]` vs. `[total_ghg_mt (fact_country_economy)]`).
2. **Data Source 2 — Global Monthly Climate:** Add **`fact_global_climate.csv`** via *Data → New Data Source* (standalone).
3. **Data Source 3 — Macro Benchmarks:** Add **`fact_global_benchmarks.csv`** via *Data → New Data Source* (standalone).

---

### 1.3 Non-Negotiable AI Agent & BI Guardrails

1. **NEVER physically join `fact_global_climate` or `fact_global_benchmarks` into country rows:**
   - Joining `fact_global_climate` (`Global × Month`) duplicates global temperatures across `208` countries (`~119K` fake rows) or destroys monthly seasonality.
   - Joining `fact_global_benchmarks` (`≤26` rows per entity-year) causes up to **`26×` fan-out** on `SUM(real_gdp_usd)` and mixes `GLOBAL TOTAL` (`54,149.2 Mt`) with `208` nations (`52,761.8 Mt`), nearly doubling world emissions (`~2.0×`).
2. **ALWAYS filter `dim_locations[location_type] = "country"` when summing or ranking nations:**
   - `fact_country_economy` and `fact_country_energy` include world/aggregate entities (`WLD`, etc.). Every national sum, rank, or map must filter `location_type = "country"` (only when plotting the world aggregate line on Energy charts should you explicitly filter `location_code = "WLD"`).
3. **ALWAYS compute intensity metrics as Ratio of Sums (`SUM / SUM`), NEVER `AVG(ratio)`:**
   - Global Carbon Intensity of GDP must be `SUM(fact_country_economy[total_ghg_mt]) / SUM(fact_country_economy[real_gdp_usd])` (scaled), not `AVERAGE(fact_country_economy[ghg_per_gdp_kg])` — averaging pre-computed country ratios gives tiny nations equal weight to China or the USA.
4. **Match source coverage windows cleanly:**
   - `fact_country_emissions`: **`1970–2025`** (`208` nations; pairs `total_ghg_mt` with EDGAR sectors and gases).
   - `fact_country_economy`: **`1850–2025`** (pairs `total_ghg_mt` with `real_gdp_usd`, `population`, `land_use_co2_tgc`, `ghg_per_person_t`, `ghg_per_gdp_kg`).
   - `fact_country_energy`: **`2000–2023`** (filter `DimYear[Value] >= 2000 && DimYear[Value] <= 2023` on Power Grid pages so charts never drop to blank in `2024–2025`).

---

### 1.4 Exact Column Glossary (Verified From CSV Headers)

- **`dim_locations`:** `location_code` (`EGY`, `CHN`, `USA`, `WLD`...), `location_name`, `location_type` (`country` | `macro_region` | `aggregate`)
- **`fact_country_emissions`:** `location_code`, `year`, `total_ghg_mt` (`MtCO2eq`), `agriculture`, `buildings`, `fuel_production`, `industry_combustion`, `power_generation`, `industrial_processes`, `transport`, `waste`, `co2_mt`, `methane_ch4_mt`, `f_gases_mt`, `nitrous_n2o_mt`
- **`fact_country_economy`:** `location_code`, `year`, `total_ghg_mt` (`MtCO2eq`), `land_use_co2_tgc` (`Tg C/yr`, negative = net sink), `real_gdp_usd` (`USD`), `population`, `ghg_per_person_t`, `ghg_per_gdp_kg`
- **`fact_country_energy`:** `location_code`, `year`, `population`, `gdp_usd`, `energy_use_twh`, `energy_per_person_kwh`, `energy_per_gdp`, `electricity_generated_twh`, `electricity_demand_twh`, `electricity_per_person_kwh`, `energy_ghg_mt`, `grid_carbon_intensity_g_kwh`, `renewables_elec_pct`, `renewables_energy_pct`, `low_carbon_elec_pct`, `low_carbon_energy_pct`, `coal_elec_pct`, `coal_energy_pct`, `gas_elec_pct`, `oil_elec_pct`, `fossil_elec_pct`, `solar_elec_pct`, `wind_elec_pct`, `hydro_elec_pct`, `nuclear_elec_pct`, `coal_tier`, `clean_energy_tier`
- **`fact_global_climate`:** `record_date`, `year`, `month`, `temp_change_c`, `co2_ppm`, `co2_trend_ppm`, `methane_ch4_ppb`, `methane_ch4_trend_ppb`, `nitrous_n2o_ppb`, `nitrous_n2o_trend_ppb`, `cfc12_ppt`
- **`fact_global_benchmarks`:** `record_id`, `location_code` (`GLOBAL TOTAL`, `EU27`, `AIR`, `SEA`), `year`, `record_type` (`total` | `sector`), `gas_type`, `sector`, `emissions_mt`

---

## 2. Top 30 Ranked Calculations & Insights (Normalized Tables Only)

> **Build Priority:** Items marked **`[★ 24-Calc Core]`** form the recommended **24-calculation workbook** (**18 global core + 3 Egypt + 3 new general BI**). The remaining `6` items are marked **`[Optional Deep Dive]`**.

---

### Tier 1 — Executive Headline KPIs (Ranks #1–#8)

#### 1. National-Safe Total GHG Emissions (`MtCO2eq`) `[★ 24-Calc Core]`
- **Source & Visual:** `fact_country_emissions` + `dim_locations` | Executive KPI Card + Choropleth World Map
- **Tableau Formula:**
  ```tableau
  SUM(IF [location_type] = "country" THEN [total_ghg_mt] END)
  ```
- **Power BI (DAX):**
  ```dax
  National GHG Mt =
  CALCULATE(
      SUM(fact_country_emissions[total_ghg_mt]),
      dim_locations[location_type] = "country"
  )
  ```
- **Verified Insight:** The `208` nations emitted **`52,761.8 Mt`** in 2025 (`54,149.2 Mt` including international aviation/shipping bunkers in `fact_global_benchmarks`, **`+0.71% YoY`** vs. `53,769.6 Mt` in 2024 and **`+133.9%`** vs. `23,146.1 Mt` in 1970). Built-in filter eliminates aggregate double-counting.

#### 2. Surface Warming Anomaly & Decadal Acceleration (`°C`) `[★ 24-Calc Core]`
- **Source & Visual:** `fact_global_climate` | KPI Card + Decade Acceleration Bar/Line Chart (`year < 2026`)
- **Tableau Formula:**
  ```tableau
  // Average Anomaly
  AVG([temp_change_c])

  // Decadal Warming Step (compute along Decade = INT([year]/10)*10, year >= 1980)
  AVG([temp_change_c]) - LOOKUP(AVG([temp_change_c]), -1)
  ```
- **Power BI (DAX):**
  ```dax
  Avg Temp Anomaly C = AVERAGE(fact_global_climate[temp_change_c])

  Decade Mean Temp C =
  CALCULATE(
      AVERAGE(fact_global_climate[temp_change_c]),
      DimYear[Value] >= 1980,
      NOT ISBLANK(fact_global_climate[temp_change_c])
  )

  Warming Rate Per Decade C =
  VAR CurDec = SELECTEDVALUE(DimYear[Decade])
  VAR PrevMean = CALCULATE([Decade Mean Temp C], REMOVEFILTERS(DimYear), DimYear[Decade] = CurDec - 10)
  RETURN [Decade Mean Temp C] - PrevMean
  ```
  *(Requires calculated column `Decade = INT(DimYear[Value] / 10) * 10` on `DimYear`.)*
- **Verified Insight:** `2024` set the dataset record peak at **`+0.720 °C`** (`2025`: **`+0.592 °C`**). Warming speed more than **doubled** from **`+0.133 °C/decade`** in the `1990s` (`1980s→1990s`) to `+0.198` (`2000s`), `+0.234` (`2010s`), and **`+0.298 °C/decade`** in the `2020s`.

#### 3. Top-N Country Concentration Share (%) `[★ 24-Calc Core]`
- **Source & Visual:** `fact_country_emissions` + `dim_locations` | Pareto Bar Chart / Donut
- **Tableau Formula:**
  ```tableau
  SUM(IF [location_type] = "country" THEN [total_ghg_mt] END)
  / TOTAL(SUM(IF [location_type] = "country" THEN [total_ghg_mt] END))
  ```
- **Power BI (DAX):**
  ```dax
  Share of National GHG % =
  DIVIDE(
      [National GHG Mt],
      CALCULATE([National GHG Mt], ALL(dim_locations[location_code], dim_locations[location_name]))
  )
  ```
- **Verified Insight:** Global emissions are heavily concentrated: in 2025, the **Top 3 emitters** (China `15,981.0 Mt`, USA `6,018.3 Mt`, India `4,508.0 Mt`) generated **`50.2%`** of all national emissions; **Top 5** (adding Russia `2,574.4`, Indonesia `1,358.9`) reached **`57.7%`**; **Top 10** reached **`67.4%`**.

#### 4. Weighted Carbon Intensity of GDP (`kg CO2e / USD`) `[★ 24-Calc Core]`
- **Source & Visual:** `fact_country_economy` + `dim_locations` | Executive KPI Card + Long-Run Line Chart
- **Tableau Formula:**
  ```tableau
  (SUM(IF [location_type] = "country" THEN [total_ghg_mt] END) * 1000000000)
  / SUM(IF [location_type] = "country" THEN [real_gdp_usd] END)
  ```
- **Power BI (DAX):**
  ```dax
  Weighted Carbon Intensity kg per USD =
  DIVIDE(
      CALCULATE(SUM(fact_country_economy[total_ghg_mt]), dim_locations[location_type] = "country") * 1E9,
      CALCULATE(SUM(fact_country_economy[real_gdp_usd]), dim_locations[location_type] = "country")
  )
  ```
- **Verified Insight:** Global weighted GDP carbon intensity dropped **`-38.7%`** from **`0.860 kg/USD`** in 1990 to **`0.527 kg/USD`** in 2025, proving worldwide *relative decoupling* (economic output grew faster than emissions), though absolute global emissions still rose.

#### 5. Weighted GHG Emissions per Capita (`t CO2e / person`) `[★ 24-Calc Core]`
- **Source & Visual:** `fact_country_economy` + `dim_locations` | Choropleth Map + Country Bar (`population > 1M` optional filter)
- **Tableau Formula:**
  ```tableau
  (SUM(IF [location_type] = "country" THEN [total_ghg_mt] END) * 1000000)
  / SUM(IF [location_type] = "country" THEN [population] END)
  ```
- **Power BI (DAX):**
  ```dax
  Weighted GHG per Person t =
  DIVIDE(
      CALCULATE(SUM(fact_country_economy[total_ghg_mt]), dim_locations[location_type] = "country") * 1E6,
      CALCULATE(SUM(fact_country_economy[population]), dim_locations[location_type] = "country")
  )
  ```
- **Verified Insight:** The 2025 country median is **`4.50 t/person`** (country mean `6.86 t/person`). Highest (>1M population): **Qatar `54.8 t`**, **Kuwait `38.5 t`**, **Bahrain `36.6 t`**, **Mongolia `31.2 t`**, **UAE `26.7 t`** — Qatar is **`15.6×`** Egypt's **`3.51 t/person`**.

#### 6. Absolute Decoupling Status (`2005–2025`) `[★ 24-Calc Core]`
- **Source & Visual:** `fact_country_economy` + `fact_country_emissions` + `dim_locations` | 4-Quadrant Scatter (`X = GDP Growth %`, `Y = GHG Change %`)
- **Tableau Formula:**
  ```tableau
  // [GDP Growth 05-25 %] (from fact_country_economy related to dim_locations)
  (
    {FIXED [dim_locations].[location_code] : SUM(IF [fact_country_economy].[year] = 2025 THEN [real_gdp_usd] END)}
    / {FIXED [dim_locations].[location_code] : SUM(IF [fact_country_economy].[year] = 2005 THEN [real_gdp_usd] END)}
  ) - 1

  // [GHG Change 05-25 %] (from fact_country_emissions related to dim_locations)
  (
    {FIXED [dim_locations].[location_code] : SUM(IF [fact_country_emissions].[year] = 2025 THEN [total_ghg_mt (fact_country_emissions)] END)}
    / {FIXED [dim_locations].[location_code] : SUM(IF [fact_country_emissions].[year] = 2005 THEN [total_ghg_mt (fact_country_emissions)] END)}
  ) - 1

  // Classification Label
  IF [GDP Growth 05-25 %] > 0 AND [GHG Change 05-25 %] < 0
  THEN "Absolute Decoupler"
  ELSE "Coupled / Relative Growth"
  END
  ```
- **Power BI (DAX):**
  ```dax
  GDP Growth 05-25 % =
  VAR g25 = CALCULATE(SUM(fact_country_economy[real_gdp_usd]), REMOVEFILTERS(DimYear), DimYear[Value] = 2025)
  VAR g05 = CALCULATE(SUM(fact_country_economy[real_gdp_usd]), REMOVEFILTERS(DimYear), DimYear[Value] = 2005)
  RETURN DIVIDE(g25 - g05, g05)

  GHG Change 05-25 % =
  VAR e25 = CALCULATE(SUM(fact_country_emissions[total_ghg_mt]), REMOVEFILTERS(DimYear), DimYear[Value] = 2025)
  VAR e05 = CALCULATE(SUM(fact_country_emissions[total_ghg_mt]), REMOVEFILTERS(DimYear), DimYear[Value] = 2005)
  RETURN DIVIDE(e25 - e05, e05)

  Absolute Decoupler Flag =
  IF(NOT ISBLANK([GDP Growth 05-25 %]) && NOT ISBLANK([GHG Change 05-25 %]) && [GDP Growth 05-25 %] > 0 && [GHG Change 05-25 %] < 0, 1, 0)
  ```
- **Verified Insight:** Only **`44 of 175` tracked countries (`25.1%`)** achieved *absolute decoupling* between 2005 and 2025 (Real GDP up, GHG down), led by **Denmark (`-47.3%` GHG, `+32.6%` GDP)**, **UK (`-45.5%` GHG, `+28.6%` GDP)**, **Luxembourg (`-45.4%`)**, **Estonia (`-42.3%`)**, and **Italy (`-39.0%`)**.

#### 7. Grid Carbon Intensity & Clean-Energy Tier Gap (`gCO2/kWh`) `[★ 24-Calc Core]`
- **Source & Visual:** `fact_country_energy` + `dim_locations` (`2000–2023`) | KPI Card + Tier Bar Chart
- **Tableau Formula:**
  ```tableau
  AVG(IF [year] >= 2000 AND [year] <= 2023 THEN [grid_carbon_intensity_g_kwh] END)
  ```
- **Power BI (DAX):**
  ```dax
  Avg Grid Carbon Intensity g/kWh =
  CALCULATE(
      AVERAGE(fact_country_energy[grid_carbon_intensity_g_kwh]),
      DimYear[Value] >= 2000,
      DimYear[Value] <= 2023
  )
  ```
- **Verified Insight:** Global average grid intensity fell **`-8.4%`** from `527.3` (2000) to **`483.2 gCO2/kWh`** (2023). Across `210` tiered nations in 2023, the **`75 Clean Leaders (>50% low-carbon)`** average **`168.7 g/kWh`** vs. **`667.4 g/kWh`** for **`78 Low Clean (<20%)`** countries (**`4.0×` cleaner**).

#### 8. 🇪🇬 Egypt (`EGY`) Headline Scorecard: Rank, Share & Growth `[★ 24-Calc Core]`
- **Source & Visual:** `fact_country_emissions` + `dim_locations` | Dedicated Egypt KPI Strip
- **Tableau Formula:**
  ```tableau
  SUM(IF [location_code] = "EGY" THEN [total_ghg_mt] END)
  ```
- **Power BI (DAX):**
  ```dax
  Egypt GHG Mt =
  CALCULATE(
      SUM(fact_country_emissions[total_ghg_mt]),
      dim_locations[location_code] = "EGY"
  )
  ```
- **Verified Insight:** Egypt emitted **`390.89 Mt`** in 2025 (**`0.74%`** of the `208`-nation total): **`#21` globally** (`#28` cumulatively at `11.75 Gt`), **`#2` in Africa** (behind South Africa `518.7 Mt`, ahead of Nigeria `368.0 Mt`), and **`#5` in MENA**. Emissions grew **`+561.9%`** since 1970 (`59.05 → 390.89 Mt`, **`+2.24% YoY`** vs. 2024's `382.32 Mt`).

---

### Tier 2 — Core Cross-Domain & Strategic Breakdowns (Ranks #9–#17)

#### 9. Global Sector Contribution Share (%) `[★ 24-Calc Core]`
- **Source & Visual:** `fact_country_emissions` + `dim_locations` | 100% Stacked Bar / Horizontal Ranking (`year = 2025`)
- **Tableau Formula:**
  ```tableau
  // Example for Power Generation (repeat for transport, agriculture, industry_combustion, fuel_production, industrial_processes, buildings, waste)
  SUM(IF [location_type] = "country" THEN [power_generation] END)
  / SUM(IF [location_type] = "country" THEN [total_ghg_mt] END)
  ```
- **Power BI (DAX):**
  ```dax
  Power Sector Share % =
  DIVIDE(
      CALCULATE(SUM(fact_country_emissions[power_generation]), dim_locations[location_type] = "country"),
      [National GHG Mt]
  )
  ```
- **Verified Insight:** Global 2025 sector mix (`208` nations): **Power Generation `30.0%` (`15,811.9 Mt`)**, **Transport `14.1%` (`7,422.1 Mt`)**, **Agriculture `12.0%` (`6,322.7 Mt`)**, **Industry Combustion `11.9%` (`6,253.5 Mt`)**, **Fuel Production `11.6%` (`6,094.9 Mt`)**, **Industrial Processes `10.1%` (`5,354.0 Mt`)**, **Buildings `6.8%` (`3,570.8 Mt`)**, and **Waste `3.7%` (`1,936.3 Mt`)**.

#### 10. 🇪🇬 Egypt Sector Composition & 20-Year Sector Growth (`2005–2025`) `[★ 24-Calc Core]`
- **Source & Visual:** `fact_country_emissions` + `dim_locations` (`location_code = "EGY"`) | Ranked Bar + `% Growth vs. 2005` Callouts
- **Tableau Formula:**
  ```tableau
  // 2025 Share (repeat per sector; example: transport)
  SUM(IF [location_code] = "EGY" AND [year] = 2025 THEN [transport] END)
  / SUM(IF [location_code] = "EGY" AND [year] = 2025 THEN [total_ghg_mt] END)

  // 2005->2025 Sector Growth %
  (
    SUM(IF [location_code] = "EGY" AND [year] = 2025 THEN [transport] END)
    / SUM(IF [location_code] = "EGY" AND [year] = 2005 THEN [transport] END)
  ) - 1
  ```
- **Power BI (DAX):**
  ```dax
  Egypt Transport Growth 05-25 % =
  VAR t25 = CALCULATE(SUM(fact_country_emissions[transport]), dim_locations[location_code] = "EGY", DimYear[Value] = 2025)
  VAR t05 = CALCULATE(SUM(fact_country_emissions[transport]), dim_locations[location_code] = "EGY", DimYear[Value] = 2005)
  RETURN DIVIDE(t25 - t05, t05)
  ```
- **Verified Insight:** Egypt's top 2025 drivers are **Power Generation `22.6%`** (`88.44 Mt`, `+69.8%` vs. 2005), **Transport `19.1%`** (`74.56 Mt`, **`+134.0%`** — fastest-growing major sector), and **Industrial Processes `16.8%`** (`65.81 Mt`, `+80.5%`, **`1.7×` the `10.1%` world average**, driven by cement/steel/chemicals), while **Agriculture dropped `-27.4%`** (`34.99 → 25.40 Mt`) and **Buildings dipped `-8.8%`**.

#### 11. 🇪🇬 Egypt Relative Decoupling Elasticity (`2005–2025`) `[Optional Deep Dive]`
- **Source & Visual:** `fact_country_emissions` + `fact_country_economy` + `dim_locations` (`location_code = "EGY"`) | Dual-Axis Line + KPI
- **Tableau Formula:**
  ```tableau
  (
    (SUM(IF [dim_locations].[location_code]="EGY" AND [fact_country_emissions].[year]=2025 THEN [total_ghg_mt (fact_country_emissions)] END)
     / SUM(IF [dim_locations].[location_code]="EGY" AND [fact_country_emissions].[year]=2005 THEN [total_ghg_mt (fact_country_emissions)] END)) - 1
  )
  /
  (
    (SUM(IF [dim_locations].[location_code]="EGY" AND [fact_country_economy].[year]=2025 THEN [real_gdp_usd] END)
     / SUM(IF [dim_locations].[location_code]="EGY" AND [fact_country_economy].[year]=2005 THEN [real_gdp_usd] END)) - 1
  )
  ```
- **Power BI (DAX):**
  ```dax
  Egypt Decoupling Elasticity 05-25 =
  DIVIDE(
      CALCULATE([GHG Change 05-25 %], dim_locations[location_code] = "EGY"),
      CALCULATE([GDP Growth 05-25 %], dim_locations[location_code] = "EGY")
  )
  ```
- **Verified Insight:** Egypt achieved strong **relative decoupling** (`elasticity = 0.34`): Real GDP expanded **`+135.5%`** (`$213.8B → $503.4B`) while emissions grew **`+45.7%`** (`268.2 → 390.9 Mt`). Carbon intensity of GDP dropped **`-38.1%`** (`0.309 → 0.191 kg/USD`, cleaner than the `0.272` world median, rank `#131/198`), and per-capita GHG stayed flat (`3.49 → 3.51 t`, rank `#122/208`) despite `+37.3M` new citizens.

#### 12. 🇪🇬 Egypt Electricity Paradox: 0% Coal, 88.3% Fossil Lock-In (`2000–2023`) `[★ 24-Calc Core]`
- **Source & Visual:** `fact_country_energy` + `dim_locations` (`location_code = "EGY"`, `2000–2023`) | 100% Stacked Area Mix + `grid_carbon_intensity_g_kwh` Line
- **Tableau Formula:**
  ```tableau
  AVG(IF [location_code] = "EGY" AND [year] >= 2000 AND [year] <= 2023 THEN [gas_elec_pct] END)
  AVG(IF [location_code] = "EGY" AND [year] >= 2000 AND [year] <= 2023 THEN [fossil_elec_pct] END)
  ```
- **Power BI (DAX):**
  ```dax
  Egypt Gas Power % =
  CALCULATE(AVERAGE(fact_country_energy[gas_elec_pct]), dim_locations[location_code] = "EGY", DimYear[Value] >= 2000, DimYear[Value] <= 2023)

  Egypt Fossil Power % =
  CALCULATE(AVERAGE(fact_country_energy[fossil_elec_pct]), dim_locations[location_code] = "EGY", DimYear[Value] >= 2000, DimYear[Value] <= 2023)
  ```
- **Verified Insight:** Egypt's electricity output tripled **`+202.7%`** (`73.3 → 221.9 TWh`, `2000–2023`). Even with **`0.0%` coal** (`Low Coal (<5%)` tier), fossil generation share climbed **`80.6% → 88.3%`** (**`80.8%` natural gas** + `7.5%` oil) as Nile hydropower fell from `19.3%` to `6.8%` of a much larger grid — keeping Egypt's 2023 grid intensity at **`571.3 gCO2/kWh`** (`+18.2%` dirtier than the `483.2 g/kWh` global average, placing Egypt in `Low Clean (<20%)` at `11.7%`).

#### 13. Cumulative Responsibility vs. 2025 Rank Shift (`1970–2025`) `[★ 24-Calc Core]`
- **Source & Visual:** `fact_country_emissions` + `dim_locations` | Slopegraph / Bump Chart + Table
- **Tableau Formula:**
  ```tableau
  // Cumulative GHG (1970-2025)
  {FIXED [location_code] : SUM(IF [location_type] = "country" THEN [total_ghg_mt] END)}

  // Rank Shift (positive = climbed in 2025 vs. cumulative rank)
  RANK({FIXED [location_code] : SUM(IF [location_type] = "country" THEN [total_ghg_mt] END)})
  - RANK({FIXED [location_code] : SUM(IF [location_type] = "country" AND [year] = 2025 THEN [total_ghg_mt] END)})
  ```
- **Power BI (DAX):**
  ```dax
  Cumulative GHG Mt =
  CALCULATE([National GHG Mt], ALL(DimYear[Value]))

  Rank Shift Historical vs 2025 =
  VAR CumRank = RANKX(FILTER(ALL(dim_locations[location_name]), NOT ISBLANK([Cumulative GHG Mt])), [Cumulative GHG Mt], , DESC)
  VAR Rank25  = RANKX(FILTER(ALL(dim_locations[location_name]), NOT ISBLANK(CALCULATE([National GHG Mt], DimYear[Value] = 2025))), CALCULATE([National GHG Mt], DimYear[Value] = 2025), , DESC)
  RETURN CumRank - Rank25
  ```
- **Verified Insight:** China (`391.6 Gt`, `#1→#1`) and USA (`354.6 Gt`, `#2→#2`) top historical cumulative volume since 1970; India climbed `#4→#3`, Japan fell `#5→#8`, and **Egypt (`11.75 Gt` cumulative) climbed `7` spots (`#28` historically → `#21` in 2025)**.

#### 14. Greenhouse Gas Species Mix (`CO2` vs. `CH4`, `N2O`, `F-Gases`) `[★ 24-Calc Core]`
- **Source & Visual:** `fact_country_emissions` + `dim_locations` | Donut Chart / Stacked Bar (`year = 2025`)
- **Tableau Formula:**
  ```tableau
  SUM(IF [location_type] = "country" THEN [co2_mt] END) / SUM(IF [location_type] = "country" THEN [total_ghg_mt] END)
  // Repeat for [methane_ch4_mt], [nitrous_n2o_mt], [f_gases_mt]
  ```
- **Power BI (DAX):**
  ```dax
  CO2 Share % = DIVIDE(CALCULATE(SUM(fact_country_emissions[co2_mt]), dim_locations[location_type] = "country"), [National GHG Mt])
  CH4 Share % = DIVIDE(CALCULATE(SUM(fact_country_emissions[methane_ch4_mt]), dim_locations[location_type] = "country"), [National GHG Mt])
  ```
- **Verified Insight:** Global 2025 mix across `208` nations: **`CO2 73.2%` (`38,628.8 Mt`)**, **`CH4 18.1%` (`9,531.2 Mt`)**, **`N2O 5.4%` (`2,830.2 Mt`)**, and **`F-Gases 3.4%` (`1,775.9 Mt`)**. Over **one-quarter (`26.8%`)** of warming pressure comes from fast-acting non-CO2 gases.

#### 15. Atmospheric `CO2` Surge & `CO2`–Temperature Correlation `[★ 24-Calc Core]`
- **Source & Visual:** `fact_global_climate` | Dual-Axis Monthly/Annual Line + Scatter Plot (`CO2` vs. `Temp Anomaly`)
- **Tableau Formula:**
  ```tableau
  CORR([co2_trend_ppm], [temp_change_c])
  ```
- **Power BI (DAX):**
  ```dax
  Avg CO2 Trend ppm = AVERAGE(fact_global_climate[co2_trend_ppm])

  CO2 vs Temp Pearson r =
  VAR Tbl =
      SUMMARIZE(
          FILTER(fact_global_climate, fact_global_climate[year] < 2026 && NOT ISBLANK(fact_global_climate[co2_trend_ppm]) && NOT ISBLANK(fact_global_climate[temp_change_c])),
          fact_global_climate[year],
          "X", AVERAGE(fact_global_climate[co2_trend_ppm]),
          "Y", AVERAGE(fact_global_climate[temp_change_c])
      )
  VAR MeanX = AVERAGEX(Tbl, [X])
  VAR MeanY = AVERAGEX(Tbl, [Y])
  VAR Num   = SUMX(Tbl, ([X] - MeanX) * ([Y] - MeanY))
  VAR Den   = SQRT(SUMX(Tbl, POWER([X] - MeanX, 2)) * SUMX(Tbl, POWER([Y] - MeanY, 2)))
  RETURN DIVIDE(Num, Den)
  ```
- **Verified Insight:** Atmospheric `CO2` climbed **`+26.4%`** (`336.85 → 425.62 ppm`, `1979–2025`), Methane (`CH4`) rose `1,636.6 → 1,935.9 ppb` (`1983–2025`), Nitrous Oxide (`N2O`) rose `316.4 → 338.9 ppb` (`2001–2025`), and annual `CO2` correlates with global warming at **`r = +0.939`**.

#### 16. Global Power Transition Gap (`Solar + Wind` vs. `Coal` & `Nuclear`) `[★ 24-Calc Core]`
- **Source & Visual:** `fact_country_energy` (`location_code = "WLD"`, `2000–2023`) | Multi-Line Area Chart
- **Tableau Formula:**
  ```tableau
  AVG(IF [location_code] = "WLD" AND [year] >= 2000 AND [year] <= 2023 THEN [solar_elec_pct] + [wind_elec_pct] END)
  ```
- **Power BI (DAX):**
  ```dax
  World Solar plus Wind % =
  CALCULATE(
      AVERAGE(fact_country_energy[solar_elec_pct]) + AVERAGE(fact_country_energy[wind_elec_pct]),
      dim_locations[location_code] = "WLD",
      DimYear[Value] >= 2000,
      DimYear[Value] <= 2023
  )
  ```
- **Verified Insight:** Global `Solar + Wind` exploded **`64×`** from `0.21%` (2000) to **`13.43%`** (2023), lifting total renewables `18.7% → 30.3%`. Yet **`Coal` barely declined (`38.0% → 35.0%`)** because **Nuclear dropped (`16.6% → 9.1%`)** and **`Gas` rose (`18.0% → 22.6%`)**.

#### 17. Unassigned International Bunkers Gap (`AIR` + `SEA` vs. `GLOBAL TOTAL`) `[★ 24-Calc Core]`
- **Source & Visual:** `fact_global_benchmarks` | Waterfall / Stacked Trend (`record_type = "total"`)
- **Tableau Formula:**
  ```tableau
  SUM(IF [record_type] = "total" AND ([location_code] = "AIR" OR [location_code] = "SEA") THEN [emissions_mt] END)
  ```
- **Power BI (DAX):**
  ```dax
  Intl Aviation and Shipping Mt =
  CALCULATE(
      SUM(fact_global_benchmarks[emissions_mt]),
      fact_global_benchmarks[record_type] = "total",
      fact_global_benchmarks[location_code] IN {"AIR", "SEA"}
  )
  ```
- **Verified Insight:** International Aviation (`AIR`) + Shipping (`SEA`) added **`1,387.4 Mt`** outside national borders in 2025 (`GLOBAL TOTAL = 54,149.2 Mt` minus national sum `52,761.8 Mt`). Since 1970, **Aviation jumped `+267.3%`** (`172.5 → 633.4 Mt`) and **Shipping doubled `+100.6%`** (`375.9 → 753.9 Mt`).

---

### Tier 3 — Analytical Diagnostics & Egypt Deep Dives (Ranks #18–#25)

#### 18. 🇪🇬 Egypt Post-2017 Grid Turning Point & Solar/Wind Inflection `[Optional Deep Dive]`
- **Source & Visual:** `fact_country_energy` + `dim_locations` (`location_code = "EGY"`, `year >= 2015`) | Dual-Axis Annotated Line (`Solar+Wind %` vs. `Grid CI`)
- **Tableau Formula:**
  ```tableau
  AVG(IF [location_code] = "EGY" AND [year] >= 2015 AND [year] <= 2023 THEN [solar_elec_pct] + [wind_elec_pct] END)
  ```
- **Power BI (DAX):**
  ```dax
  Egypt Solar and Wind % =
  CALCULATE(
      AVERAGE(fact_country_energy[solar_elec_pct]) + AVERAGE(fact_country_energy[wind_elec_pct]),
      dim_locations[location_code] = "EGY",
      DimYear[Value] >= 2015,
      DimYear[Value] <= 2023
  )
  ```
- **Verified Insight:** Egypt's grid carbon intensity peaked in **2017 at `594.7 gCO2/kWh`** and began falling to **`571.3 g/kWh`** by 2023 as expensive oil generation was cut from `20.0%` (2015) to **`7.5%`** (2023) and **Solar + Wind scaled `4.6×` (`1.06% → 4.92%`; solar alone surged `100×` from `0.02% → 2.22%`)**.

#### 19. 🇪🇬 Egypt F-Gas Boom (`+229%`) vs. Methane Decline (`-11.4%`) (`2005–2025`) `[Optional Deep Dive]`
- **Source & Visual:** `fact_country_emissions` + `dim_locations` (`location_code = "EGY"`) | Diverging Gas Growth Bar Chart
- **Tableau Formula:**
  ```tableau
  (SUM(IF [location_code]="EGY" AND [year]=2025 THEN [f_gases_mt] END)
   / SUM(IF [location_code]="EGY" AND [year]=2005 THEN [f_gases_mt] END)) - 1
  ```
- **Power BI (DAX):**
  ```dax
  Egypt F-Gas Growth 05-25 % =
  VAR f25 = CALCULATE(SUM(fact_country_emissions[f_gases_mt]), dim_locations[location_code]="EGY", DimYear[Value]=2025)
  VAR f05 = CALCULATE(SUM(fact_country_emissions[f_gases_mt]), dim_locations[location_code]="EGY", DimYear[Value]=2005)
  RETURN DIVIDE(f25 - f05, f05)
  ```
- **Verified Insight:** While Egypt's **Methane (`CH4`) dropped `-11.4%`** (`64.46 → 57.09 Mt`, consistent with lower agricultural emissions), **F-gases exploded `+229.0%`** (`5.87 → 19.31 Mt`), now making up **`4.9%`** of Egypt's GHG (well above the `3.4%` global average), signaling rising refrigeration and air-conditioning demand.

#### 20. 🇪🇬 Egypt vs. Africa & MENA Regional Peers Benchmark Delta `[Optional Deep Dive]`
- **Source & Visual:** `fact_country_emissions` + `dim_locations` (`year = 2025`) | Diverging Lollipop / Bullet Chart
- **Tableau Formula:**
  ```tableau
  SUM(IF [location_type]="country" THEN [total_ghg_mt] END)
  - {FIXED [year] : SUM(IF [location_code]="EGY" THEN [total_ghg_mt] END)}
  ```
- **Power BI (DAX):**
  ```dax
  Delta vs Egypt Mt =
  [National GHG Mt] - CALCULATE(SUM(fact_country_emissions[total_ghg_mt]), REMOVEFILTERS(dim_locations), dim_locations[location_code] = "EGY")
  ```
- **Verified Insight:** At **`390.9 Mt`** (`118.4M` people), Egypt emits **`-24.6%` less** than South Africa (`518.7 Mt`), **`+6.2%` more** than Nigeria (`368.0 Mt`), and under half of Saudi Arabia (`845.0 Mt`) or Iran (`1,119.3 Mt`).

#### 21. Land-Use (`LULUCF`) Net Sinks vs. Net Emitters (`2015–2024`) `[★ 24-Calc Core]`
- **Source & Visual:** `fact_country_economy` + `dim_locations` (`2015 <= year <= 2024`) | Diverging Choropleth Map / Tornado Bar
- **Tableau Formula:**
  ```tableau
  AVG(IF [location_type]="country" AND [year]>=2015 AND [year]<=2024 THEN [land_use_co2_tgc] END)
  ```
- **Power BI (DAX):**
  ```dax
  Avg Land Use Flux TgC =
  CALCULATE(
      AVERAGE(fact_country_economy[land_use_co2_tgc]),
      dim_locations[location_type] = "country",
      DimYear[Value] >= 2015,
      DimYear[Value] <= 2024
  )
  ```
- **Verified Insight:** Out of `197` nations with land-use tracking (`2015–2024`), **`52` are Net Carbon Sinks** (led by **China `-61.4 Tg C/yr`**, Poland `-8.8`, Serbia `-5.4`) while **`132` are Net Emitters** (dominated by deforestation in **Brazil `+379.4`**, **Indonesia `+229.5`**, **DR Congo `+178.9 Tg C/yr`**). **Egypt is near-neutral at `+0.65 Tg C/yr`**.

#### 22. Base-100 Indexed Country Trajectory (`2005 = 100`) `[★ 24-Calc Core]`
- **Source & Visual:** `fact_country_economy` + `dim_locations` (`year >= 2005`) | 3-Line Normalized Comparison (`GDP`, `GHG`, `GHG/Person`)
- **Tableau Formula:**
  ```tableau
  // Example for Real GDP Index (repeat for total_ghg_mt and ghg_per_person_t)
  SUM([real_gdp_usd])
  / {FIXED [location_code] : SUM(IF [year] = 2005 THEN [real_gdp_usd] END)} * 100
  ```
- **Power BI (DAX):**
  ```dax
  GDP Index 2005=100 =
  DIVIDE(
      SUM(fact_country_economy[real_gdp_usd]),
      CALCULATE(SUM(fact_country_economy[real_gdp_usd]), REMOVEFILTERS(DimYear), DimYear[Value] = 2005)
  ) * 100
  ```
- **Verified Insight:** Lets users compare growth rates cleanly on one scale (`2005 = 100`). For **Egypt (`EGY`)**, 2025 closes at **GDP Index `= 235.5`**, **GHG Index `= 145.7`**, and **GHG/Person Index `= 100.4`**.

#### 23. Long-Run 55-Year Emissions CAGR (`1970–2025`) `[Optional Deep Dive]`
- **Source & Visual:** `fact_country_emissions` + `dim_locations` | Ranked Horizontal Bar / Heatmap
- **Tableau Formula:**
  ```tableau
  (
    {FIXED [location_code] : SUM(IF [year] = 2025 THEN [total_ghg_mt] END)}
    / {FIXED [location_code] : SUM(IF [year] = 1970 THEN [total_ghg_mt] END)}
  ) ^ (1 / 55) - 1
  ```
- **Power BI (DAX):**
  ```dax
  GHG CAGR 1970-2025 =
  VAR v25 = CALCULATE(SUM(fact_country_emissions[total_ghg_mt]), REMOVEFILTERS(DimYear), DimYear[Value] = 2025)
  VAR v70 = CALCULATE(SUM(fact_country_emissions[total_ghg_mt]), REMOVEFILTERS(DimYear), DimYear[Value] = 1970)
  RETURN IF(v70 > 0, POWER(DIVIDE(v25, v70), 1 / 55) - 1)
  ```
- **Verified Insight:** Smooths multi-decade growth into a single annualized rate: global total GHG compounded at **`+1.56%/yr`** (`1970–2025`), whereas **Egypt compounded more than `2×` faster at `+3.50%/yr`** (`59.05 → 390.89 Mt`).

#### 24. `EU27` Policy Benchmark Reduction (`1970–2025`) `[★ 24-Calc Core]`
- **Source & Visual:** `fact_global_benchmarks` (`location_code IN {"GLOBAL TOTAL", "EU27"}`, `record_type = "total"`) | Indexed Policy Curve
- **Tableau Formula:**
  ```tableau
  SUM(IF [location_code] = "EU27" AND [record_type] = "total" THEN [emissions_mt] END)
  ```
- **Power BI (DAX):**
  ```dax
  EU27 Change vs 1970 % =
  VAR cur = CALCULATE(SUM(fact_global_benchmarks[emissions_mt]), fact_global_benchmarks[location_code]="EU27", fact_global_benchmarks[record_type]="total")
  VAR b70 = CALCULATE(SUM(fact_global_benchmarks[emissions_mt]), REMOVEFILTERS(DimYear), fact_global_benchmarks[location_code]="EU27", fact_global_benchmarks[record_type]="total", DimYear[Value]=1970)
  RETURN DIVIDE(cur - b70, b70)
  ```
- **Verified Insight:** **`EU27`** reduced total emissions **`-31.7%`** (`4,577.0 → 3,127.2 Mt`, `1970–2025`) even as global total rose `+133.9%` — demonstrating sustained long-term policy impact.

#### 25. High-Coal Lock-In Penalty (`Coal Tier` vs. Grid Carbon Intensity) `[★ 24-Calc Core]`
- **Source & Visual:** `fact_country_energy` (`year = 2023`) | Box Plot / Grouped Bar by `[coal_tier]`
- **Tableau Formula:**
  ```tableau
  AVG(IF [year] = 2023 THEN [grid_carbon_intensity_g_kwh] END)
  // Place [coal_tier] on Rows/Columns
  ```
- **Power BI (DAX):**
  ```dax
  Grid Intensity 2023 g/kWh =
  CALCULATE(AVERAGE(fact_country_energy[grid_carbon_intensity_g_kwh]), DimYear[Value] = 2023)
  ```
- **Verified Insight:** In 2023, the `30` **`High Coal (>30%)`** nations average **`583.5 gCO2/kWh`** vs. **`416.1 g/kWh`** across `149` **`Low Coal (<5%)`** nations — coal phase-out delivers an immediate structural drop in grid emissions.

---

### Tier 4 — Scientific Depth & Advanced BI Controls (Ranks #26–#30)

#### 26. Montreal Protocol `CFC-12` Peak-to-2025 Decline (%) `[★ 24-Calc Core]`
- **Source & Visual:** `fact_global_climate` | Annotated Line Chart (`year < 2026`)
- **Tableau Formula:**
  ```tableau
  (AVG(IF [year]=2025 THEN [cfc12_ppt] END) / {FIXED : MAX({INCLUDE [year] : AVG([cfc12_ppt])})}) - 1
  ```
- **Power BI (DAX):**
  ```dax
  CFC12 Drop vs Peak % =
  VAR PeakVal = MAXX(ALL(DimYear[Value]), CALCULATE(AVERAGE(fact_global_climate[cfc12_ppt])))
  VAR Cur25   = CALCULATE(AVERAGE(fact_global_climate[cfc12_ppt]), DimYear[Value] = 2025)
  RETURN DIVIDE(Cur25 - PeakVal, PeakVal)
  ```
- **Verified Insight:** `CFC-12` peaked in **2002 at `543.2 ppt`** and fell **`-12.2%`** to **`476.9 ppt`** by 2025 — the sole synthetic greenhouse gas reversed at planetary scale via the Montreal Protocol.

#### 27. Planetary Seasonal Breathing Cycle (`CO2` Deviation by Month) `[★ 24-Calc Core]`
- **Source & Visual:** `fact_global_climate` | 12-Month Seasonal Cycle Line / Radial Chart (`month` on axis)
- **Tableau Formula:**
  ```tableau
  AVG([co2_ppm] - [co2_trend_ppm])
  ```
- **Power BI (DAX):**
  ```dax
  Seasonal CO2 Deviation ppm =
  AVERAGEX(fact_global_climate, fact_global_climate[co2_ppm] - fact_global_climate[co2_trend_ppm])
  ```
- **Verified Insight:** Earth "breathes" like a giant lung every year: global `CO2` peaks in **April (`+1.75 ppm` above trend)** after Northern Hemisphere winter decay and troughs in **September (`-2.64 ppm`)** at peak summer photosynthesis.

#### 28. Electricity Self-Sufficiency Balance (`TWh`) `[Optional Deep Dive]`
- **Source & Visual:** `fact_country_energy` (`2000–2023`) | Net Surplus/Deficit Bar Chart
- **Tableau Formula:**
  ```tableau
  SUM([electricity_generated_twh] - [electricity_demand_twh])
  ```
- **Power BI (DAX):**
  ```dax
  Net Power Balance TWh =
  SUMX(fact_country_energy, fact_country_energy[electricity_generated_twh] - fact_country_energy[electricity_demand_twh])
  ```
- **Verified Insight:** Separates net power exporters from importers. **Egypt holds a slight net generation surplus (`+1.39 TWh` in 2023: `221.92 TWh` generated vs. `220.53 TWh` domestic demand)** after rapid capacity expansion.

#### 29. Per-Capita Electrification Growth (`kWh/person`, `2000–2023`) `[★ 24-Calc Core]`
- **Source & Visual:** `fact_country_energy` + `dim_locations` (`2000–2023`) | Growth Bar / Scatter vs. Grid Intensity
- **Tableau Formula:**
  ```tableau
  (
    {FIXED [location_code] : AVG(IF [year] = 2023 THEN [electricity_per_person_kwh] END)}
    / {FIXED [location_code] : AVG(IF [year] = 2000 THEN [electricity_per_person_kwh] END)}
  ) - 1
  ```
- **Power BI (DAX):**
  ```dax
  Elec per Person Growth 00-23 % =
  VAR e23 = CALCULATE(AVERAGE(fact_country_energy[electricity_per_person_kwh]), REMOVEFILTERS(DimYear), DimYear[Value] = 2023)
  VAR e00 = CALCULATE(AVERAGE(fact_country_energy[electricity_per_person_kwh]), REMOVEFILTERS(DimYear), DimYear[Value] = 2000)
  RETURN DIVIDE(e23 - e00, e00)
  ```
- **Verified Insight:** Captures rising living standards and electricity demand pressure: **Egypt's electricity use per citizen nearly doubled (`+93.1%`, from `1,003 → 1,938 kWh/person`)**, showing why clean build-outs have had to race just to keep up with growing demand.

#### 30. Kaya Identity Decomposition (`Pop × GDP/Capita × Carbon Intensity`) `[★ 24-Calc Core]`
- **Source & Visual:** `fact_country_economy` + `fact_country_emissions` + `dim_locations` (`2005 vs. 2025`) | Driver Waterfall Chart
- **Tableau Formula:**
  ```tableau
  // Pop Factor (05->25, from fact_country_economy)
  {FIXED [dim_locations].[location_code]: SUM(IF [fact_country_economy].[year]=2025 THEN [population] END)}
  / {FIXED [dim_locations].[location_code]: SUM(IF [fact_country_economy].[year]=2005 THEN [population] END)}

  // Wealth (GDP/Person) Factor (05->25, from fact_country_economy)
  (
    ({FIXED [dim_locations].[location_code]: SUM(IF [fact_country_economy].[year]=2025 THEN [real_gdp_usd] END)} / {FIXED [dim_locations].[location_code]: SUM(IF [fact_country_economy].[year]=2025 THEN [population] END)})
    / ({FIXED [dim_locations].[location_code]: SUM(IF [fact_country_economy].[year]=2005 THEN [real_gdp_usd] END)} / {FIXED [dim_locations].[location_code]: SUM(IF [fact_country_economy].[year]=2005 THEN [population] END)})
  )

  // Carbon Intensity Factor (05->25) -> < 1.0 indicates efficiency gains
  ((1 + [GHG Change 05-25 %]) / ([Pop Factor] * [Wealth Factor]))
  ```
- **Power BI (DAX):**
  ```dax
  Kaya Pop Change % 05-25 =
  VAR p25 = CALCULATE(SUM(fact_country_economy[population]), REMOVEFILTERS(DimYear), DimYear[Value] = 2025)
  VAR p05 = CALCULATE(SUM(fact_country_economy[population]), REMOVEFILTERS(DimYear), DimYear[Value] = 2005)
  RETURN DIVIDE(p25 - p05, p05)

  Kaya GDP per Capita Change % 05-25 =
  VAR w25 = DIVIDE(CALCULATE(SUM(fact_country_economy[real_gdp_usd]), REMOVEFILTERS(DimYear), DimYear[Value]=2025), CALCULATE(SUM(fact_country_economy[population]), REMOVEFILTERS(DimYear), DimYear[Value]=2025))
  VAR w05 = DIVIDE(CALCULATE(SUM(fact_country_economy[real_gdp_usd]), REMOVEFILTERS(DimYear), DimYear[Value]=2005), CALCULATE(SUM(fact_country_economy[population]), REMOVEFILTERS(DimYear), DimYear[Value]=2005))
  RETURN DIVIDE(w25 - w05, w05)

  Kaya Intensity Change % 05-25 =
  DIVIDE(1 + [GHG Change 05-25 %], (1 + [Kaya Pop Change % 05-25]) * (1 + [Kaya GDP per Capita Change % 05-25])) - 1
  ```
- **Verified Insight:** Quantifies *why* a country's emissions moved. In **Egypt (`2005–2025`)**: Population growth (**`+46.0%`**, factor `1.460`) and GDP per capita growth (**`+61.4%`**, factor `1.614`) pushed emissions upward, while GDP carbon-intensity efficiency (**`-38.1%`**, factor `0.619`) absorbed over half of that pressure (`1.460 × 1.614 × 0.619 = 1.457`, matching **`+45.7%`** GHG growth).

---

## 3. Egypt (`EGY`) Quick-Reference Dossier

| Dimension | Metric | 2005 / Baseline | Latest (`2023` Energy / `2025` GHG & Econ) | Key Takeaway for Presentation |
| :--- | :--- | ---: | ---: | :--- |
| **Total GHG (`MtCO2eq`)** | Rank `#21` Global, `#2` Africa, `#5` MENA | `268.23 Mt` *(1970: `59.05`)* | **`390.89 Mt`** (`+2.24% YoY`) | **`0.74%`** of 208-nation total; `+561.9%` since 1970 (`+3.50%/yr` CAGR) |
| **Top Sectors (2025)** | Power / Transport / Ind. Processes | `52.1` / `31.9` / `36.5 Mt` | **`88.4` (`22.6%`) / `74.6` (`19.1%`) / `65.8` (`16.8%`)** | **Transport grew `+134.0%`**; Ind. Processes is `1.7×` global share; **Agri `-27.4%`** |
| **Gas Breakdown (2025)** | CO2 / CH4 / F-Gases / N2O | F-Gases `5.87` / CH4 `64.46 Mt` | **`CO2 75.7%` / `CH4 14.6%` / `F-Gases 4.9%` / `N2O 4.8%`** | **F-gases surged `+229.0%`** (cooling/AC); **CH4 fell `-11.4%`** |
| **Economy & Decoupling** | Real GDP (`USD`) & Intensity | `$213.8B` (`0.309 kg/$`) | **`$503.4B`** (`+135.5%`), **`0.191 kg/$`** (`-38.1%`) | Strong relative decoupling (**elasticity `0.34`**); **per-capita flat at `3.51 t`** (`#122/208`) |
| **Electricity Grid (2023)** | Output / Intensity / Fossil Mix | *(2000)* `73.3 TWh` (`525.6 g/kWh`) | **`221.9 TWh`** (`+202.7%`), **`571.3 g/kWh`**, **`88.3%` fossil** | **`0%` coal**, yet **`80.8%` gas** + `7.5%` oil; post-2017 turnaround (**`594.7 → 571.3`**) as Solar+Wind hit `4.9%` |
| **Land-Use (`2015–2024`)** | `land_use_co2_tgc` | — | **`+0.65 Tg C/yr`** | Classified `Net emitter` by sign, effectively **near-neutral** globally |

---

## 4. Recommended 4-Page Tableau / Power BI Layout (`24`-Calc Core Build)

1. **Page 1 — Global Executive Overview** *(Calcs #1, #2, #3, #4, #5, #15, #17, #26, #27)*
   - Uses `fact_country_emissions` + `fact_country_economy` + `dim_locations` alongside standalone `fact_global_climate` and `fact_global_benchmarks` cards.
2. **Page 2 — Sectors, Gases, Decoupling & Policy** *(Calcs #6, #9, #13, #14, #21, #22, #24, #30)*
   - 4-Quadrant Decoupling Scatter (`44/175`), Sector & Gas breakdown (`Power 30.0%`, `26.8%` non-CO2), `EU27 -31.7%` policy curve (`fact_global_benchmarks`), `LULUCF` (`52` sinks vs `132` emitters), and Kaya Waterfall (`#30`).
3. **Page 3 — Power Grid & Clean Energy Transition (`2000–2023`)** *(Calcs #7, #16, #25, #29)*
   - Uses `fact_country_energy` + `dim_locations` filtered strictly to `DimYear[Value] >= 2000 && DimYear[Value] <= 2023`.
4. **Page 4 — 🇪🇬 Egypt Deep Dive & Regional Peers** *(Calcs #8, #10, #12 + #22 & #30 filtered to `EGY`, optional `#11, #18, #19, #20`)*
   - Dedicated story: `390.9 Mt` (`#2` Africa), Transport `+134.0%`, Electricity Paradox (`0%` coal yet `88.3%` fossil gas/oil, with 2017 annotation `594.7 → 571.3`), and Egypt's Kaya drivers (`+46.0%` Pop × `+61.4%` GDP/cap × `-38.1%` efficiency = `+45.7%` GHG).

---

## 5. AI Agent Verification Checkpoints

- **Normalized Row Counts:** `dim_locations` = **`286`**, `fact_country_emissions` = **`11,648`**, `fact_country_economy` = **`40,492`**, `fact_country_energy` = **`5,260`**, `fact_global_climate` = **`573`**, `fact_global_benchmarks` = **`3,528`**.
- **2025 Totals:** National Sum (`dim_locations[location_type] = "country"`, `208` nations) = **`52,761.8 Mt`**; `GLOBAL TOTAL` in `fact_global_benchmarks` = **`54,149.2 Mt`**; International Bunkers (`AIR 633.4 + SEA 753.9`) = **`1,387.4 Mt`**.
- **Decadal Mean Warming (`fact_global_climate`, `1980s → 2020s`):** `-0.362°C`, `-0.229°C`, `-0.031°C`, `+0.203°C`, `+0.501°C`.
- **2005–2025 Absolute Decouplers:** **`44` / `175` (`25.1%`)**.
- **2015–2024 `LULUCF` (`197` nations):** **`52` Net Sinks**, **`132` Net Emitters**.
- **2023 Grid Carbon Intensity:** World **`483.2 g/kWh`** (`Clean Leaders 168.7` vs. `Low Clean 667.4`); Egypt **`571.3 g/kWh`** (peaked at **`594.7`** in 2017).
- **Egypt 2025 Checkpoints:** GHG = **`390.89 Mt`** (`#21` Global, `#2` Africa, `#5` MENA), Pop = **`118.37M`**, Real GDP = **`$503.37B`**, Per Capita = **`3.51 t/person`**, GDP Intensity = **`0.191 kg/USD`**.
