# Climate Observatory Design System — Hexadecimal Palettes & Future Build Context

> **Purpose:** Single source of truth for **human builders** (Tableau, Power BI, Figma, Python, web UIs) and **AI agents** generating new pages, reports, or charts in the exact visual identity of `Interactive_Climate_Globe_Dashboard.html`.

---

## 1. Visual Identity & Color-Theory Rules (Non-Negotiable)

1. **Base Hue Family — Cool Low-Glare Slate (`H = 200°–225°`):**
   - All canvases use deep low-glare dark navy/slate backgrounds (`#041e26` to `#1b212c`) rather than pure `#000000` black or warm/muddy olives and browns.
   - **Never** use warm olive/brown backgrounds (`everforest` `#1b221e` / `gruvbox` `#1d2021` were explicitly retired on Pages 8 & 9 in favor of `oceanic` `#0a1620` and `boreal` `#0d1524`).
2. **Semantic Polarity Lock (Always Consistent Across Pages & Maps):**
   - **Positive Climate Outcome / Cut / Carbon Sink / Clean Power:** Emerald `#059669` → `#34d399` → `#4ade80` or Teal `#0d9488` → `#2dd4bf`
   - **Neutral / Zero / Baseline:** Cool Slate `#1e3a52` / `#94a3b8`
   - **Moderate Rise / Transition Warning:** Amber `#d97706` → `#fbbf24` / Orange `#fb923c`
   - **Severe Emissions / Growth / High Coal / Deforestation:** Coral/Crimson `#f87171` → `#e11d48` → `#dc2626`
3. **Dark-Mode Map & Ramp Calibration:**
   - **Never** use raw light-mode Plotly/default scales (`YlOrRd`, `RdBu`, `RdYlGn`) — pale cream/white stops glow harshly against deep `#061325` ocean and invert good/bad polarity.
   - Low or `0%`-coal map values must blend into dark slate (`#16324f`, `#172e47`), while `No Data` stays a distinct quiet navy (`#152842`).
4. **WCAG AA+ Dark Text Contrast:**
   - Primary titles/numbers use soft cool white (`#e2f1ff` – `#eceff4`), never harsh `#ffffff` body walls; secondary labels/axes use desaturated slate blue (`#8cb0cf` – `#a5b4c7`).
5. **Zero-Clutter Legend Rule:**
   - Do **not** pin permanent colorbars over full-viewport maps. Provide a compact on-demand toggle (`Color Key` pill button + live mini gradient swatch) opening a frosted popover that dismisses cleanly via `✕` or `Esc`.

---

## 2. Master Hexadecimal Palette Table (All 10 Pages)

*Includes both the exact CSS translucent `rgba()` values and their pure `#RRGGBB` solid base hex equivalents for Power BI, Tableau, and Figma.*

| Page | Theme ID | Deep BG (`--bg-0`) | Mid BG (`--bg-1`) | Card Solid Hex (`--card`) | Card Soft Hex (`--card-soft`) | Primary Accent (`--accent`) | Secondary Accent (`--accent-2`) | Primary Text (`--text`) | Muted Text (`--muted`) | Hover Bg |
| :-: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **p1** | `orbital` *(Globe)* | `#050b16` | `#0d1c33` | `#0f1f36` *(0.88a)* | `#152a48` *(0.74a)* | `#38bdf8` | `#2dd4bf` | `#e2f1ff` | `#8cb0cf` | `#102038` |
| **p2** | `nord` *(Overview)* | `#1b212c` | `#242b38` | `#2e3440` *(0.92a)* | `#3b4252` *(0.78a)* | `#88c0d0` | `#ebcb8b` | `#eceff4` | `#a5b4c7` | `#262d3b` |
| **p3** | `catppuccin` *(Emitters)* | `#181a26` | `#24273a` | `#24273a` *(0.92a)* | `#313244` *(0.82a)* | `#8aadf4` | `#f5a97f` | `#cad3f5` | `#939ab7` | `#202336` |
| **p4** | `tokyonight` *(Sector/Gas)* | `#16161e` | `#1a1b26` | `#24283b` *(0.92a)* | `#292e42` *(0.82a)* | `#7aa2f7` | `#bb9af7` | `#c0caf5` | `#8994b8` | `#1e2132` |
| **p5** | `solarized` *(Forcing)* | `#041e26` | `#073642` | `#09313c` *(0.92a)* | `#0d3e4b` *(0.80a)* | `#2aa198` | `#cb4b16` | `#eee8d5` | `#93a1a1` | `#082d38` |
| **p6** | `rosepine` *(Stripes)* | `#191724` | `#232136` | `#2a273f` *(0.92a)* | `#393552` *(0.80a)* | `#eb6f92` | `#f6c177` | `#e0def4` | `#908caa` | `#211f33` |
| **p7** | `aurora` *(Regressions)* | `#131a24` | `#1c2533` | `#1f2937` *(0.92a)* | `#293546` *(0.80a)* | `#60a5fa` | `#f472b6` | `#e2e8f0` | `#94a3b8` | `#1b2434` |
| **p8** | **`oceanic` *(Decoupling)*** | **`#0a1620`** | **`#112433`** | **`#122534`** *(0.92a)* | **`#193144`** *(0.82a)* | **`#2dd4bf`** | **`#38bdf8`** | **`#e2f2f7`** | **`#8fb4c9`** | **`#122636`** |
| **p9** | **`boreal` *(LULUCF)*** | **`#0d1524`** | **`#162238`** | **`#18243a`** *(0.92a)* | **`#202f4a`** *(0.82a)* | **`#34d399`** | **`#fb923c`** | **`#e4eef8`** | **`#93abc7`** | **`#18263d`** |
| **p10** | `onedark` *(Energy ML)* | `#161b22` | `#1f252e` | `#262c36` *(0.92a)* | `#303844` *(0.82a)* | `#56b6c2` | `#98c379` | `#dcdfe4` | `#8b95a5` | `#1d222b` |
| **p11** | **`nile` *(Egypt)*** | **`#08121f`** | **`#102136`** | **`#102136`** *(0.92a)* | **`#172d48`** *(0.82a)* | **`#f5c451`** | **`#2dd4bf`** | **`#e6f0fa`** | **`#92adc8`** | **`#12243b`** |

### Global Semantic KPI Badges (Shared Everywhere)
- **Good / Decoupling / Clean:** Text `#4ade80` · Background `rgba(34, 197, 94, 0.16)` *(Solid BI fill: `#143528`)*
- **Warning / Transitioning:** Text `#fbbf24` · Background `rgba(245, 158, 11, 0.18)` *(Solid BI fill: `#332914`)*
- **Alert / High Emissions:** Text `#f87171` · Background `rgba(239, 68, 68, 0.20)` *(Solid BI fill: `#3b181f`)*

### Which Theme Should a New Future Build Pick?
- **Building a New Spatial / Executive Landing Page?** Use **`orbital` (`p1`)** (`#050b16` bg, `#38bdf8` sky, `#2dd4bf` teal).
- **Building an Economic / Egypt Decoupling & KPI Page?** Use **`oceanic` (`p8`)** (`#0a1620` bg, `#2dd4bf` teal, `#38bdf8` sky, `#fbbf24` highlight).
- **Building a Sustainability / Sinks vs. Sources / Policy Benchmark Page?** Use **`boreal` (`p9`)** (`#0d1524` bg, `#34d399` sink emerald, `#f87171` / `#fb923c` emitter coral/amber).
- **Building an Electricity Grid & Clean-Energy Page?** Use **`onedark` (`p10`)** (`#161b22` bg, `#56b6c2` low-carbon, `#98c379` renewables, `#e5c07b` grid CI).

---

## 3. 3D Globe & Choropleth Hex Colorscales

- **Globe Surfaces:** Abyssal Ocean `#061325` · No-Data Land `#152842` · Country Selection Pin `#38bdf8` · Tooltip Card `#102038`

| Metric Key | Type | Stop Positions & Hex Colors | Polarity / Meaning |
| :--- | :--- | :--- | :--- |
| **`em_2025`** | Sequential | `0.00` `#16324f` → `0.25` `#1d6386` → `0.55` `#eab308` → `0.80` `#f97316` → `1.00` `#e11d48` | Minor emitters → global peaks |
| **`em_cum`** | Sequential | `0.00` `#162d4d` → `0.28` `#374c8c` → `0.58` `#7c3aed` → `0.82` `#db2777` → `1.00` `#f59e0b` | Low legacy → cumulative giants |
| **`ghg_pc_2025`** | Sequential | `0.00` `#113b4a` → `0.28` `#0d9488` → `0.58` `#fbbf24` → `0.82` `#f97316` → `1.00` `#dc2626` | Low per-capita → extreme intensity |
| **`ghg_chg_05_25`** | **Diverging (`0%` mid)** | `0.00` `#10b981` → `0.28` `#2dd4bf` → `0.50` `#1e3a52` → `0.75` `#fb923c` → `1.00` `#e11d48` | **Cuts `<0%` (Emerald)** ↔ `0%` ↔ **Growth `>0%` (Crimson)** |
| **`lulucf_mean`** | **Diverging (`0` mid)** | `0.00` `#059669` → `0.28` `#34d399` → `0.50` `#1e3a52` → `0.75` `#f59e0b` → `1.00` `#dc2626` | **Net Sinks `<0` (Emerald)** ↔ `0` ↔ **Deforestation `>0` (Red)** |
| **`ci_2023`** | Sequential | `0.00` `#0d9488` → `0.28` `#38bdf8` → `0.58` `#fbbf24` → `0.82` `#f97316` → `1.00` `#dc2626` | Clean grids (`g/kWh`) → fossil grids |
| **`lc_2023`** | Sequential | `0.00` `#1a3049` → `0.28` `#1d5f7a` → `0.56` `#0d9488` → `0.80` `#10b981` → `1.00` `#4ade80` | Fossil-heavy → clean-power leaders |
| **`coal_2023`** | Sequential | `0.00` `#172e47` → `0.25` `#475569` → `0.55` `#d97706` → `0.80` `#ea580c` → `1.00` `#dc2626` | `0%` coal blends into `#172e47` → coal lock-in |

---

## 4. Drop-In Templates for Later Builds

### 4.1 Power BI Custom Theme JSON (`ClimateObservatoryTheme.json`)
Save as `.json` and load via **View → Themes → Browse for themes** in Power BI Desktop:

```json
{
  "name": "Climate Observatory (Orbital / Oceanic / Boreal)",
  "dataColors": [
    "#38bdf8",
    "#2dd4bf",
    "#34d399",
    "#fbbf24",
    "#fb923c",
    "#f87171",
    "#818cf8",
    "#f472b6"
  ],
  "background": "#050b16",
  "foreground": "#e2f1ff",
  "tableAccent": "#38bdf8",
  "good": "#4ade80",
  "neutral": "#38bdf8",
  "bad": "#f87171",
  "maximum": "#e11d48",
  "center": "#1e3a52",
  "minimum": "#10b981",
  "null": "#152842",
  "visualStyles": {
    "*": {
      "*": {
        "background": [{ "color": { "solid": { "color": "#0f1f36" } }, "transparency": 8 }],
        "border": [{ "show": true, "color": { "solid": { "color": "#1e3a52" } }, "radius": 12 }],
        "title": [{ "fontColor": { "solid": { "color": "#e2f1ff" } }, "fontFamily": "Segoe UI" }]
      }
    },
    "page": {
      "*": {
        "background": [{ "color": { "solid": { "color": "#050b16" } }, "transparency": 0 }]
      }
    }
  }
}
```

---

### 4.2 Tableau `Preferences.tps` Snippet
Add inside `<preferences> ... </preferences>` in `Documents\My Tableau Repository\Preferences.tps`:

```xml
<color-palette name="Climate Observatory Categorical" type="regular">
  <color>#38bdf8</color>
  <color>#2dd4bf</color>
  <color>#34d399</color>
  <color>#fbbf24</color>
  <color>#fb923c</color>
  <color>#f87171</color>
  <color>#818cf8</color>
  <color>#f472b6</color>
</color-palette>

<color-palette name="Climate Diverging (Cuts vs Growth)" type="ordered-diverging">
  <color>#10b981</color>
  <color>#2dd4bf</color>
  <color>#1e3a52</color>
  <color>#fb923c</color>
  <color>#e11d48</color>
</color-palette>

<color-palette name="Climate Emissions Sequential" type="ordered-sequential">
  <color>#16324f</color>
  <color>#1d6386</color>
  <color>#eab308</color>
  <color>#f97316</color>
  <color>#e11d48</color>
</color-palette>

<color-palette name="Climate Clean Power Sequential" type="ordered-sequential">
  <color>#1a3049</color>
  <color>#1d5f7a</color>
  <color>#0d9488</color>
  <color>#10b981</color>
  <color>#4ade80</color>
</color-palette>
```

---

### 4.3 Web UI CSS Variables (Core Flagship Themes)
Drop directly into any HTML dashboard or React/Tailwind project:

```css
/* Default Flagship Theme: Orbital */
:root,
body[data-theme="orbital"] {
  --bg-0: #050b16;
  --bg-1: #0d1c33;
  --card: rgba(15, 31, 54, 0.88);
  --card-soft: rgba(21, 42, 72, 0.74);
  --border: rgba(56, 189, 248, 0.24);
  --text: #e2f1ff;
  --muted: #8cb0cf;
  --accent: #38bdf8;
  --accent-2: #2dd4bf;
  --good-fg: #4ade80;
  --warn-fg: #fbbf24;
  --alert-fg: #f87171;
}

/* Analytical Theme: Oceanic (Decoupling / Macro / Egypt) */
body[data-theme="oceanic"] {
  --bg-0: #0a1620;
  --bg-1: #112433;
  --card: rgba(18, 37, 52, 0.92);
  --card-soft: rgba(25, 49, 68, 0.82);
  --border: rgba(45, 212, 191, 0.26);
  --text: #e2f2f7;
  --muted: #8fb4c9;
  --accent: #2dd4bf;
  --accent-2: #38bdf8;
}

/* Ecological / Benchmark Theme: Boreal (LULUCF / Forests / Intensity) */
body[data-theme="boreal"] {
  --bg-0: #0d1524;
  --bg-1: #162238;
  --card: rgba(24, 36, 58, 0.92);
  --card-soft: rgba(32, 47, 74, 0.82);
  --border: rgba(52, 211, 153, 0.26);
  --text: #e4eef8;
  --muted: #93abc7;
  --accent: #34d399;
  --accent-2: #fb923c;
}
```

---

### 4.4 Python / Plotly Reusable Dictionary
```python
CLIMATE_THEME = {
    "bg": "#050b16",
    "card": "#0f1f36",
    "grid": "rgba(125, 211, 252, 0.12)",
    "text": "#e2f1ff",
    "muted": "#8cb0cf",
    "ocean": "#061325",
    "no_data": "#152842",
    "series": ["#38bdf8", "#2dd4bf", "#34d399", "#fbbf24", "#fb923c", "#f87171", "#818cf8", "#f472b6"],
    "diverging_cuts_growth": [[0, "#10b981"], [0.28, "#2dd4bf"], [0.5, "#1e3a52"], [0.75, "#fb923c"], [1, "#e11d48"]],
    "diverging_sinks_emitters": [[0, "#059669"], [0.28, "#34d399"], [0.5, "#1e3a52"], [0.75, "#f59e0b"], [1, "#dc2626"]],
}
```

---

## 5. Ready-to-Paste AI Agent Context Block

Paste this paragraph into any future AI prompt when asking an agent to build new dashboards, slides, or charts in this same style:

> *"Style every visual using `CLIMATE_THEME_DESIGN_SYSTEM.md`: dark cool-slate surfaces (`#050b16` orbital, `#0a1620` oceanic, or `#0d1524` boreal; cards `#0f1f36` / `#122534` / `#18243a`; cool-white text `#e2f1ff`; muted labels `#8cb0cf`). Keep semantic polarity locked: Emerald/Teal (`#10b981`, `#34d399`, `#2dd4bf`) always means emissions cuts, carbon sinks, or clean energy; Coral/Crimson (`#fb923c`, `#f87171`, `#e11d48`) always means emissions growth, deforestation, or high fossil intensity; `#1e3a52` marks zero/neutral and `#152842` marks missing data. Never use bright white backgrounds or warm olive/brown themes, and keep map legends inside a clean on-demand popover rather than permanent clutter."*
