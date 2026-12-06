---
spec_id: DEPI-TABLEAU-P5-P6-HARMONIZATION-V1
schema_version: "1.0"
design_system_ref: "CLIMATE_THEME_DESIGN_SYSTEM.md"
dashboards:
  - page_number: 5
    page_total: 6
    tab_name: "Energy"
    banner_title: "POWERING THE TRANSITION · 5 / 6"
    canonical_theme: "onedark (p10)"
    fix_ids: ["P5-01", "P5-02", "P5-03", "P5-04", "P5-05", "P5-06", "P5-07", "P5-08", "P5-09"]
  - page_number: 6
    page_total: 6
    tab_name: "Egypt"
    banner_title: "EGYPT SPOTLIGHT · 6 / 6"
    canonical_theme: "nile (p11)"
    fix_ids: ["P6-01", "P6-02", "P6-03", "P6-04", "P6-05", "P6-06", "P6-07", "P6-08", "P6-09", "P6-10"]
fix_counts:
  total: 19
  page_5: 9
  page_6: 10
  by_priority:
    P0: 6
    P1: 7
    P2: 6
---

# Tableau Page 5 & Page 6 — AI Patch Specification (`DEPI Climate Observatory`)

> **Consumer:** Autonomous coding/BI agents, Tableau `.twb` XML transformers, and automated QA reviewers.  
> **Source Artifacts Audited:** Uploaded Tableau screenshots of Page 5 (`POWERING THE TRANSITION · 5 / 6` / `Energy`) and Page 6 (`EGYPT SPOTLIGHT · 6 / 6` / `Egypt`), aligned strictly against `CLIMATE_THEME_DESIGN_SYSTEM.md` (`p10 onedark` & `p11 nile`).

---

## 1. Canonical Color Tokens (Machine Dictionary)

```json
{
  "themes": {
    "onedark": {
      "theme_id": "p10",
      "applies_to_dashboard": "Energy",
      "bg_0_canvas_and_header": "#161b22",
      "bg_1_mid_surface": "#1f252e",
      "card_bg": "#262c36",
      "card_soft_and_border": "#303844",
      "accent_primary": "#56b6c2",
      "accent_secondary": "#98c379",
      "text_primary": "#dcdfe4",
      "text_muted": "#8b95a5",
      "hover_bg": "#1d222b"
    },
    "nile": {
      "theme_id": "p11",
      "applies_to_dashboard": "Egypt",
      "bg_0_canvas_and_header": "#08121f",
      "bg_1_mid_surface": "#102136",
      "card_bg": "#102136",
      "card_soft": "#172d48",
      "card_border": "#1e3a5f",
      "accent_primary_nile_gold": "#f5c451",
      "accent_secondary_teal": "#2dd4bf",
      "text_primary": "#e6f0fa",
      "text_muted": "#92adc8",
      "hover_bg": "#12243b",
      "active_tab_text_on_gold": "#08121f"
    }
  },
  "semantic_polarity_lock": {
    "clean_cut_sink_emerald": "#34d399",
    "clean_badge_fg": "#4ade80",
    "clean_teal": "#2dd4bf",
    "caution_moderate_amber": "#fbbf24",
    "caution_onedark_amber": "#e5c07b",
    "severe_coal_growth_coral": "#f87171",
    "severe_crimson": "#e11d48",
    "neutral_slate": "#1e3a52"
  },
  "forbidden_colors_to_retire": {
    "solarized_header_leak_on_p5_p6": "#051d25",
    "rosepine_bg": "#191724",
    "rosepine_card_plum": "#2a273f",
    "rosepine_bubblegum_pink": "#eb6f92"
  }
}
```

---

## 2. Target Dashboard & Worksheet Inventory (Observed Tab Names)

| Scope | Observed Sheet / Tab Name | Dashboard Placement | Fixes Assigned |
| :--- | :--- | :--- | :--- |
| Page 5 Dashboard | `Energy` | Main Page 5 Canvas & Nav Strip | `P5-04` |
| Page 5 KPI 1 *(inferred grid pos)* | Grid Intensity KPI Sheet | Row 1, Col 1 (`483.2 g CO₂/kWh`) | `P5-04` (border/bg sync) |
| Page 5 KPI 2 *(inferred grid pos)* | Clean Tier Gap KPI Sheet | Row 1, Col 2 (`4.0×`) | `P5-04` (border/bg sync) |
| Page 5 KPI 3 | `P5 KPI Solar Wind` | Row 1, Col 3 (`13.4%`) | `P5-01`, `P5-04` |
| Page 5 KPI 4 | `P5 KPI Coal Gap` | Row 1, Col 4 (`1.4`) | `P5-02`, `P5-04` |
| Page 5 Mid-Left Scatter | Electricity Growth vs Grid CI Sheet | Row 2, Left (`~59%` width) | `P5-08`, `P5-09` |
| Page 5 Mid-Right Bar | Coal Tier Carbon Intensity Sheet | Row 2, Right (`~41%` width) | `P5-07` |
| Page 5 Bottom-Left Bar | Clean-Energy Tier Carbon Intensity Sheet | Row 3, Left (`~27%` width) | `P5-06` |
| Page 5 Bottom-Right Line | World Electricity Mix Sheet | Row 3, Right (`~73%` width) | `P5-03`, `P5-05` |
| Page 6 Dashboard | `Egypt` | Main Page 6 Canvas, Nav Strip & `Selected Year` Filter | `P6-03`, `P6-04`, `P6-10` |
| Page 6 KPI 1 (Current Slot 1) | `P6 KPI Egypt YoY` | Row 1, Slot 1 (`+2.24%`) | `P6-03`, `P6-04` |
| Page 6 KPI 2 (Current Slot 2) | `P6 KPI Egypt GHG` | Row 1, Slot 2 (`390.9 Mt CO₂e`) | `P6-02`, `P6-03`, `P6-04` |
| Page 6 KPI 3 (Current Slot 3) | `P6 KPI Egypt Rank` | Row 1, Slot 3 (`#21 globally`) | `P6-03`, `P6-04` |
| Page 6 KPI 4 (Current Slot 4) | `P6 Egypt Growth 1970` | Row 1, Slot 4 (`+561.9%`) | `P6-03`, `P6-04` |
| Page 6 Mid-Left Bar | `P6 Egypt Sector Share` | Row 2, Left | `P6-07`, `P6-08` |
| Page 6 Mid-Right Diverging Bar | `P6 Egypt Sector Growth` | Row 2, Right | `P6-01`, `P6-07`, `P6-08` |
| Page 6 Bottom Dual-Axis | `P6 Egypt Power Mix` | Row 3, Full Width (`~45%` height) | `P6-05`, `P6-06`, `P6-09` |

---

## 3. Deterministic Patch Manifest — Page 5 (`Energy` · `onedark`)

| Fix ID | Priority | Target Sheet / Container | Property | Before (Broken State) | After (Required State) | Tableau XML / UI Action |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| **`P5-01`** | `P0` | `P5 KPI Solar Wind` | Subtext unit & copy | `▲ 63.8% since 2000` (false `%` unit for `0.2% → 13.4%` which is `63.8×` / `+6,280%`; contradicts banner `64×`) | `▲ 63.8× since 2000` (or `▲ 64× since 2000 (0.2% → 13.4%)`) | Open Text Mark Editor on `P5 KPI Solar Wind`; replace `%` suffix with `×` (or format ratio measure as `0.0"×"`). |
| **`P5-02`** | `P0` | `P5 KPI Coal Gap` | Primary KPI number format & subtext | `1.4` and `(583.5 vs 416.1 g/kWh)` (missing `×` vs Card 2 `4.0×`) | `1.4×` and `583.5 vs 416.1 g/kWh` | Right-click metric pill → `Format...` → Custom Number Format `0.0"×"`; remove outer parentheses in Text Mark subtext to match Card 2. |
| **`P5-03`** | `P0` | Bottom-Right: `World electricity mix, 2000–2023` | Line-end mark labels & X-axis bounds | Start labels (`2000`) collide (`Gas` overlaps `Nuclear`, `Solar + Wind` clips `0`); X-axis pads empty `1999` & `2024` | Right-end (`2023`) labels ONLY (`Coal`, `Gas`, `Solar + Wind`, `Nuclear` + value); X-axis locked `[2000, 2023]` | Marks → `Label` → Marks to Label = `Line Ends` → uncheck `Label start of line`, keep `Label end of line` checked. Edit X-axis → `Fixed` Start `2000`, End `2023`, tick interval `2` or `1`. |
| **`P5-04`** | `P1` | `Energy` Dashboard (Header + Cards) | Background shading & borders | Top-left banner uses dark teal `#051d25` (`solarized`) next to `#161b22`/`#262c36` `onedark` cards; harsh container outlines | Header BG = `#161b22`; Dashboard canvas = `#161b22`; Cards = `#1f252e` or `#262c36`; Borders = `1px solid #303844` | Dashboard → Layout tab → select Header container & Worksheet containers → Background `#161b22` / `#262c36`, Border `#303844` (`1px`). |
| **`P5-05`** | `P1` | Bottom-Right: `World electricity mix, 2000–2023` | Series color encoding | `Coal` = neutral grey; `Gas` = coral-red (semantic inversion) | `Coal` = `#f87171`; `Gas` = `#e5c07b`; `Solar + Wind` = `#34d399`; `Nuclear` = `#56b6c2` | Edit Colors on `Measure Names` (or Fuel Dimension) → assign exact `#RRGGBB` hex values. |
| **`P5-06`** | `P1` | Bottom-Left: `Grid carbon intensity by clean-energy tier, 2023` | Bar category color encoding | `Low Clean (<20%)` coral, `Moderate Clean (20-50%)` amber, `Clean Leader (>50%)` sky blue `#61afef` | `Low Clean (<20%)` = `#f87171`; `Moderate Clean (20-50%)` = `#e5c07b`; `Clean Leader (>50%)` = `#34d399` | Edit Colors on Clean-Energy Tier pill → set `Clean Leader (>50%)` to `#34d399` (or `#98c379`). |
| **`P5-07`** | `P1`/`P2` | Middle-Right: `Grid carbon intensity by coal tier, 2023` | Tier sort order, bar color & subtitle | Sorted descending (`High 583.5` → `Low 416.1` → `Moderate 405.0`), `Low Coal (<5%)` is sky blue | Manual order: `High Coal (>30%)` → `Moderate Coal (5-30%)` → `Low Coal (<5%)`; Colors: High `#f87171`, Moderate `#e5c07b`, Low `#34d399`; subtitle explains oil/gas `0%`-coal lift | Right-click Coal Tier pill → `Sort` → `Manual` (`High`, `Moderate`, `Low`). Recolor `Low Coal` to `#34d399`. Edit subtitle: `High-coal grids average 583.5 g/kWh; oil/gas-heavy 0%-coal grids keep Low Coal at 416.1`. |
| **`P5-08`** | `P2` | Middle-Left: `Electricity growth vs. grid carbon intensity` | Egypt mark contrast & reference benchmark | Egypt gold dot (`+93%`, `571.3`) buried among 150+ opaque teal circles | Peer dots `#56b6c2` at `45%–50%` opacity; Egypt `2×` mark size in `#f5c451` with `#161b22` halo + annotation `Egypt · 571.3 g (+93%)`; dashed horizontal ref line at `483.2` | Color Card → Opacity `48%`; Dual-axis or Size pill for `Country == "Egypt"`; Format border `#161b22`; Right-click Egypt mark → `Annotate → Mark`; Analytics → Constant Line `483.2` (`World Avg`). |
| **`P5-09`** | `P2` | Middle-Left: `Electricity growth vs. grid carbon intensity` | Y-axis numeric format | `1,000.0`, `500.0`, `0.0` | `1,000`, `500`, `0` | Right-click Y-axis → `Format...` → Scale Numbers → Number (Custom) `#,##0` (`0` decimal places). |

---

## 4. Deterministic Patch Manifest — Page 6 (`Egypt` · `nile`)

| Fix ID | Priority | Target Sheet / Container | Property | Before (Broken State) | After (Required State) | Tableau XML / UI Action |
| :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| **`P6-01`** | `P0` | `P6 Egypt Sector Growth` | Chart title | `Emissions by sector · 2025 Share of national emissions` (copy-paste duplicate of left chart) | `Sector emissions growth · 2005–2025 (% change)` | Double-click Sheet Title on `P6 Egypt Sector Growth` → replace with `Sector emissions growth · 2005–2025 (% change)`. |
| **`P6-02`** | `P0` | `P6 KPI Egypt GHG` | KPI subtitle copy | `0.74% of national emissions` (self-contradictory; `0.74%` is global share) | `0.74% of global emissions` | Edit Text Mark on `P6 KPI Egypt GHG` → replace `national` with `global`. |
| **`P6-03`** | `P0` | `Egypt` Top KPI Row (`4` cards) | Card ordering & KPI coverage | Slot 1 `P6 KPI Egypt YoY` (`+2.24%`), Slot 2 `P6 KPI Egypt GHG` (`390.9`), Slot 3 `P6 KPI Egypt Rank` (`#21`), Slot 4 `P6 Egypt Growth 1970` (`+561.9%`); no Power Grid CI KPI | **Target 4-Card Order:**<br>1. `EGYPT · GHG EMISSIONS · 2025`: `390.9 Mt CO₂e` (`▲ +2.24% YoY · 0.74% of global emissions`)<br>2. `EGYPT · GLOBAL RANK · 2025`: `#21 globally` (`#2 in Africa · #5 in MENA · #28 cumulative`)<br>3. `EGYPT · GROWTH SINCE 1970`: `+561.9%` (`from 59.05 Mt in 1970`)<br>4. `EGYPT · POWER GRID CI · 2023`: `571.3 g/kWh` (`0% coal · 88.3% fossil vs 483.2 world avg`) | Consolidate YoY `+2.24%` into `P6 KPI Egypt GHG` subtext, place `P6 KPI Egypt GHG` in Slot 1, and convert Slot 4 (or swap former YoY slot) into `P6 KPI Egypt Grid CI`. *(Fallback if preserving 4 existing sheets: move `P6 KPI Egypt GHG` to Slot 1 and `P6 KPI Egypt YoY` to Slot 2.)* |
| **`P6-04`** | `P1` | `Egypt` Dashboard (All Containers & Nav) | Theme family (`rosepine` → `nile`) | Header `#051d25`, cards `#2a273f` (`rosepine` plum), flat `#eb6f92` pink accents | Dashboard & Header BG = `#08121f`; Card BG = `#102136`; Card Soft = `#172d48`; Card Border = `1px solid #1e3a5f`; Active `Egypt` nav button = `#f5c451` with `#08121f` text; Hero numbers = `#f5c451`; Secondary accent = `#2dd4bf`; Text = `#e6f0fa`; Muted = `#92adc8` | Dashboard → Format Dashboard (`#08121f`), Format Worksheets (`#102136`), Layout Borders (`#1e3a5f`), Active `Egypt` Navigation button Fill `#f5c451` / Font `#08121f`. |
| **`P6-05`** | `P1` | `P6 Egypt Power Mix` | Area stack order & color encoding | `Oil` (fossil) = blue; `Hydro` (renewable) = dark red; `Gas` + `Hydro` blend in maroon/plum; `Gas` stacked on top crushing renewables | **Bottom → Top Stack Order:** `Natural Gas` → `Oil` → `Hydro` → `Wind` → `Solar`<br>**Hex Colors:** `Natural Gas` `#a1823c` (opacity `65–70%`), `Oil` `#c94a52` (opacity `75%`), `Hydro` `#38bdf8` (`90%`), `Wind` `#2dd4bf` (`95%`), `Solar` `#34d399` (`95%`) | Reorder pills inside `Measure Values` shelf top-to-bottom (`Solar`, `Wind`, `Hydro`, `Oil`, `Natural Gas` — or reverse in Tableau depending on stack direction) so `Natural Gas` renders at bottom (`0%`) and `Solar` sits on top (`~88%–100%`). Assign exact hex codes. |
| **`P6-06`** | `P1` | `P6 Egypt Power Mix` (Dual Axis) | Grid CI line styling, range & benchmark | Yellow line over maroon/pink without benchmark context; right Y-axis bottom ~`525` | Line Color = `#f8fafc` (Crisp White, or bright `#f5c451` against deep `#08121f`/`#a1823c`), Stroke `2.5px–3px`; Right Y-Axis Fixed Range `450` to `610`; Annotations: `2000 (525.6)`, `2017 Peak (594.7)`, `2023 (571.3)`; Dashed Constant Reference Line on right axis at `483.2` (`World 2023 Avg: 483.2`) | Select Grid CI Marks card → Color `#f8fafc`, Size thicker; Edit Right Y-axis → Fixed `450`–`610`; Analytics → Reference Line `483.2` dashed `#92adc8`. |
| **`P6-07`** | `P1` | `P6 Egypt Sector Share` & `P6 Egypt Sector Growth` | Bar color encoding | Left bars are uniform bubblegum pink `#eb6f92` | **Left (`Share`):** Top surging tier (`Power`, `Transport`, `Ind. Processes`) = `#f5c451` (or `#fb923c`); Mid tier (`Ind. Combustion`, `Fuel Production`, `Waste`) = `#60a5fa` (or `#38bdf8`); Shrinking tier (`Agriculture`, `Buildings`) = `#34d399`.<br>**Right (`Growth`):** Positive (`>= 0`) = `#f87171`; Negative (`< 0`) = `#34d399`. | Create calculated `Sector Tier` color pill on `P6 Egypt Sector Share` (or color bars via growth sign / custom palette); verify `P6 Egypt Sector Growth` uses exact `#f87171` / `#34d399`. |
| **`P6-08`** | `P2` | `P6 Egypt Sector Share` & `P6 Egypt Sector Growth` | Y-axis category aliases & widths | Redundant/truncated `"Share %"` and `"Growth %"` suffixes (`Industry Combustion Share ..`, `Industrial Processes Gro..`, `Industry Combustion Gro..`) | Clean labels matching **Alias Map Section 5.2**: `Power`, `Transport`, `Ind. Processes`, `Ind. Combustion`, `Fuel Production`, `Waste`, `Agriculture`, `Buildings` | Edit Aliases on `Measure Names` (or Sector dimension) in both sheets; widen left header column slightly so zero ellipsis `..` appears. |
| **`P6-09`** | `P2` | `P6 Egypt Power Mix` | Legend header, measure aliases & X-axis | Title shows `Measure Names`; raw `Avg. Gas Elec Pct` etc.; X-axis shows empty `1999` & `2024` | Hide `Measure Names` legend title; rename per **Alias Map Section 5.1**; lock X-axis Fixed Start `2000`, End `2023` | Color Legend dropdown → uncheck `Show Title`; `Data Pane / Measure Values` → `Edit Aliases...`; Edit X-axis → Fixed `2000`–`2023`. |
| **`P6-10`** | `P2` | `Egypt` Top-Right `Selected Year` Filter | Container width & control type | `< >` slider stepper overflows past right edge of card box | Single-value compact Dropdown (or widened container `>= 150px` with hidden stepper) flush to right margin, card BG `#102136`, border `#1e3a5f` | Filter card caret (`▼`) → change from `Slider` to `Single Value (Dropdown)` (or uncheck `Customize → Show Readout/Slider` buttons) and align container padding. |

---

## 5. Exact Lookup Maps (Copy/Paste Data Contracts)

### 5.1 Page 6 Power Mix — Measure Aliases, Stack Order & Color Map
```json
{
  "sheet": "P6 Egypt Power Mix",
  "legend_show_title": false,
  "x_axis_fixed": { "start": 2000, "end": 2023 },
  "right_y_axis_fixed": { "start": 450, "end": 610, "reference_line": { "value": 483.2, "label": "World 2023 Avg (483.2 g/kWh)", "style": "dashed", "color": "#92adc8" } },
  "grid_ci_line": { "color": "#f8fafc", "alt_color": "#f5c451", "key_annotations": { "2000": 525.6, "2017_peak": 594.7, "2023": 571.3 } },
  "area_stack_bottom_to_top": [
    { "raw_field": "Avg. Gas Elec Pct",   "alias": "Natural Gas", "role": "fossil_base",     "color": "#a1823c", "opacity_pct": 68 },
    { "raw_field": "Avg. Oil Elec Pct",   "alias": "Oil",         "role": "fossil_secondary","color": "#c94a52", "opacity_pct": 75 },
    { "raw_field": "Avg. Hydro Elec Pct", "alias": "Hydro",       "role": "renewable",       "color": "#38bdf8", "opacity_pct": 90 },
    { "raw_field": "Avg. Wind Elec Pct",  "alias": "Wind",        "role": "renewable",       "color": "#2dd4bf", "opacity_pct": 95 },
    { "raw_field": "Avg. Solar Elec Pct", "alias": "Solar",       "role": "renewable",       "color": "#34d399", "opacity_pct": 95 }
  ]
}
```

### 5.2 Page 6 Sector Charts — Exact Label Cleanup Map (`P6 Egypt Sector Share` & `P6 Egypt Sector Growth`)
```json
{
  "sheet_left_title_keep": "Emissions by sector · 2025 Share of national emissions",
  "sheet_right_title_fix": "Sector emissions growth · 2005–2025 (% change)",
  "sector_aliases": [
    { "raw_left": "Power Share %",               "raw_right": "Power Growth %",               "clean_alias": "Power",           "p6_share_bar_color": "#f5c451" },
    { "raw_left": "Transport Share %",           "raw_right": "Transport Growth %",           "clean_alias": "Transport",       "p6_share_bar_color": "#f5c451" },
    { "raw_left": "Industrial Processes Share %","raw_right": "Industrial Processes Gro..",   "clean_alias": "Ind. Processes",  "p6_share_bar_color": "#f5c451" },
    { "raw_left": "Industry Combustion Share ..","raw_right": "Industry Combustion Gro..",    "clean_alias": "Ind. Combustion", "p6_share_bar_color": "#60a5fa" },
    { "raw_left": "Fuel Production Share %",     "raw_right": "Fuel Production Growth %",     "clean_alias": "Fuel Production", "p6_share_bar_color": "#60a5fa" },
    { "raw_left": "Waste Share %",               "raw_right": "Waste Growth %",               "clean_alias": "Waste",           "p6_share_bar_color": "#60a5fa" },
    { "raw_left": "Agriculture Share %",         "raw_right": "Agriculture Growth %",         "clean_alias": "Agriculture",     "p6_share_bar_color": "#34d399" },
    { "raw_left": "Buildings Share %",           "raw_right": "Buildings Growth %",           "clean_alias": "Buildings",       "p6_share_bar_color": "#34d399" }
  ]
}
```

---

## 6. Drop-In Tableau `Preferences.tps` XML Block

Append inside `<preferences> ... </preferences>` in `Documents\My Tableau Repository\Preferences.tps` (and restart Tableau Desktop):

```xml
<color-palette name="DEPI Page 5 Energy (OneDark Semantic)" type="regular">
  <color>#f87171</color> <!-- Coal / High Coal / Low Clean (Severe) -->
  <color>#e5c07b</color> <!-- Gas / Moderate Tier (Caution) -->
  <color>#34d399</color> <!-- Solar + Wind / Clean Leader / Low Coal (Clean) -->
  <color>#56b6c2</color> <!-- Nuclear / Peer Country Dots (OneDark Cyan) -->
  <color>#f5c451</color> <!-- Egypt Highlight Dot (Nile Gold) -->
</color-palette>

<color-palette name="DEPI Page 6 Egypt (Nile Spotlight)" type="regular">
  <color>#a1823c</color> <!-- Natural Gas (Muted Ochre Fossil Base) -->
  <color>#c94a52</color> <!-- Oil (Muted Coral Fossil Secondary) -->
  <color>#38bdf8</color> <!-- Hydro (Nile Sky Blue) -->
  <color>#2dd4bf</color> <!-- Wind (Nile Teal) -->
  <color>#34d399</color> <!-- Solar / Negative Sector Cuts (Emerald) -->
  <color>#f5c451</color> <!-- Nile Gold (Hero KPIs / Top Sectors) -->
  <color>#60a5fa</color> <!-- Mid-Tier Sector Share (Sky) -->
  <color>#f87171</color> <!-- Positive Sector Growth (Coral) -->
  <color>#f8fafc</color> <!-- Grid Carbon Intensity Overlay Line (Crisp White) -->
</color-palette>
```

---

## 7. Automated / Post-Edit QA Verification Assertions

- `ASSERT-01` (`P5-01`): `P5 KPI Solar Wind` subtext contains `×` (`63.8×` or `64×`), never `63.8%`.
- `ASSERT-02` (`P5-02`): `P5 KPI Coal Gap` primary value ends with `×` (`1.4×`) matching `4.0×` on Card 2.
- `ASSERT-03` (`P5-03`): `World electricity mix` has `0` text labels at `x = 2000`, `4` non-overlapping labels at `x = 2023`, and X-axis bounds `[2000, 2023]` with no `1999` or `2024` ticks.
- `ASSERT-04` (`P5-04`): Page 5 header background hex equals `#161b22` (not `#051d25`).
- `ASSERT-05` (`P5-05`): `World electricity mix` encodes `Coal` warmer/redder (`#f87171`) than `Gas` (`#e5c07b`) and `Solar + Wind` in Emerald (`#34d399`).
- `ASSERT-06` (`P5-06`): `Grid carbon intensity by clean-energy tier` encodes `Clean Leader (>50%)` in Emerald `#34d399` (never blue).
- `ASSERT-07` (`P5-07`): `Grid carbon intensity by coal tier` orders rows `High Coal` → `Moderate Coal` → `Low Coal` and encodes `Low Coal` in `#34d399`.
- `ASSERT-08` (`P5-08`–`09`): Page 5 scatter plot shows Egypt distinctly enlarged in `#f5c451` over dimmed peer dots, with integer Y-axis ticks (`0`, `500`, `1,000`).
- `ASSERT-09` (`P6-01`): `P6 Egypt Sector Growth` title reads `Sector emissions growth · 2005–2025 (% change)` (distinct from left chart).
- `ASSERT-10` (`P6-02`): `P6 KPI Egypt GHG` subtitle reads `0.74% of global emissions` (never `national`).
- `ASSERT-11` (`P6-03`): Page 6 KPI Slot 1 displays `390.9 Mt CO₂e` ahead of YoY / Rank / Power Grid CI (`571.3 g/kWh`).
- `ASSERT-12` (`P6-04`): Zero pixels of `#2a273f` (plum), `#eb6f92` (bubblegum pink), or `#051d25` remain on Page 6; canvas `#08121f`, cards `#102136`, active `Egypt` tab `#f5c451`.
- `ASSERT-13` (`P6-05`–`06`): `P6 Egypt Power Mix` stacks `Natural Gas` & `Oil` at the bottom (`0%` up), `Hydro` → `Wind` → `Solar` on top, uses crisp white `#f8fafc` for Grid CI, fixed right axis `[450, 610]`, and `World 2023 Avg` line at `483.2`.
- `ASSERT-14` (`P6-07`–`08`): `P6 Egypt Sector Share` & `Growth` have zero `"Share %"` / `"Growth %"` suffixes, zero `".."` truncations, and no `#eb6f92` pink bars.
- `ASSERT-15` (`P6-09`–`10`): `P6 Egypt Power Mix` hides `"Measure Names"` header, shows clean aliases, spans `[2000, 2023]`, and `Selected Year` fits flush inside the right column without horizontal overflow.
