# Climate Observatory Dashboard — Extracted Hexadecimal Color Palettes

> All 10 dashboard pages share a low-glare dark cool-slate visual system (H = 200°–225°). **Page 8 (`Oceanic`)** and **Page 9 (`Boreal`)** replace the previous warm/muddy `Everforest` and `Gruvbox` themes using analogous cool-slate foundations paired with semantic split-complementary accents.

---

## 1. All 10 Dashboard Page Palettes (`Hex`)

| Page | Theme | BG Deep (`--bg-0`) | BG Mid (`--bg-1`) | Card Surface | Border | Primary Accent | Secondary Accent | Text | Muted Text |
| :-: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **p1** | `orbital` *(Globe)* | `#050b16` | `#0d1c33` | `rgba(15,31,54,0.88)` | `rgba(56,189,248,0.24)` | `#38bdf8` | `#2dd4bf` | `#e2f1ff` | `#8cb0cf` |
| **p2** | `nord` *(Overview)* | `#1b212c` | `#242b38` | `rgba(46,52,64,0.92)` | `rgba(136,192,208,0.24)` | `#88c0d0` | `#ebcb8b` | `#eceff4` | `#a5b4c7` |
| **p3** | `catppuccin` *(Emitters)* | `#181a26` | `#24273a` | `rgba(36,39,58,0.92)` | `rgba(138,173,244,0.24)` | `#8aadf4` | `#f5a97f` | `#cad3f5` | `#939ab7` |
| **p4** | `tokyonight` *(Sector & Gas)* | `#16161e` | `#1a1b26` | `rgba(36,40,59,0.92)` | `rgba(122,162,247,0.24)` | `#7aa2f7` | `#bb9af7` | `#c0caf5` | `#8994b8` |
| **p5** | `solarized` *(Forcing)* | `#041e26` | `#073642` | `rgba(9,49,60,0.92)` | `rgba(42,161,152,0.28)` | `#2aa198` | `#cb4b16` | `#eee8d5` | `#93a1a1` |
| **p6** | `rosepine` *(Stripes)* | `#191724` | `#232136` | `rgba(42,39,63,0.92)` | `rgba(235,111,146,0.25)` | `#eb6f92` | `#f6c177` | `#e0def4` | `#908caa` |
| **p7** | `aurora` *(Regressions)* | `#131a24` | `#1c2533` | `rgba(31,41,55,0.92)` | `rgba(96,165,250,0.24)` | `#60a5fa` | `#f472b6` | `#e2e8f0` | `#94a3b8` |
| **p8** | **`oceanic` *(New — Decoupling)*** | **`#0a1620`** | **`#112433`** | **`rgba(18,37,52,0.92)`** | **`rgba(45,212,191,0.26)`** | **`#2dd4bf`** | **`#38bdf8`** | **`#e2f2f7`** | **`#8fb4c9`** |
| **p9** | **`boreal` *(New — LULUCF)*** | **`#0d1524`** | **`#162238`** | **`rgba(24,36,58,0.92)`** | **`rgba(52,211,153,0.26)`** | **`#34d399`** | **`#fb923c`** | **`#e4eef8`** | **`#93abc7`** |
| **p10** | `onedark` *(Energy ML)* | `#161b22` | `#1f252e` | `rgba(38,44,54,0.92)` | `rgba(86,182,194,0.26)` | `#56b6c2` | `#98c379` | `#dcdfe4` | `#8b95a5` |
| **p11** | **`nile` *(New — Egypt)*** | **`#08121f`** | **`#102136`** | **`rgba(16,33,54,0.92)`** | **`rgba(245,196,81,0.25)`** | **`#f5c451`** | **`#2dd4bf`** | **`#e6f0fa`** | **`#92adc8`** |

### Global Semantic KPI Badges (Shared Across All 10 Pages)
- **Good / Decoupling / Clean:** Text `#4ade80` · Background `rgba(34, 197, 94, 0.16)`
- **Warning / Rising:** Text `#fbbf24` · Background `rgba(245, 158, 11, 0.18)`
- **Alert / High Emissions:** Text `#f87171` · Background `rgba(239, 68, 68, 0.20)`

---

## 2. Chart Series Palettes (Selected Multi-Series Pages)

- **Page 8 (`oceanic` — Decoupling):**
  - Income Groups: Low `#f87171` · Lower-middle `#fb923c` · Upper-middle `#38bdf8` · High `#2dd4bf` · Unknown `#94a3b8` · Selected Star `#fbbf24`
  - EKC Curve: `#f472b6` · Bubble Ramp: `#1d4ed8 → #0ea5e9 → #2dd4bf → #fbbf24` · Decoupling Zone Tint: `rgba(45,212,191,0.12)`
- **Page 9 (`boreal` — LULUCF & Global Intensity):**
  - Land-Use Sinks (`<0`): `#34d399` · Net Emitters (`≥0`): `#f87171`
  - Global Trends & Correlations: GHG/GDP `#34d399` · GHG/Capita `#fbbf24` · Pearson Raw `#38bdf8` · Pearson Log `#818cf8` · Spearman `#fb923c`
- **Page 10 (`onedark` — Energy ML):**
  - Coal `%` `#abb2bf` · Renewables `%` `#98c379` · Low-Carbon `%` `#56b6c2` · Grid CI `#e5c07b` · OLS Scatter `#61afef` · 1:1 Ideal Line `#e06c75`

---

## 3. 3D Globe (`p1`) Base & Perceptual Colorscales

- **Globe Surfaces:** Abyssal Ocean `#061325` · No-Data Land `#152842` · Country Selection Pin `#38bdf8` · Hover Bg `#102038`

| Metric | Type | Hex Color Stops (`Low → High` or `Negative ↔ Positive`) | Semantic Reading |
| :--- | :--- | :--- | :--- |
| **`em_2025`** | Sequential | `#16324f` → `#1d6386` → `#eab308` → `#f97316` → `#e11d48` | Cool navy/teal = minor emitters → crimson = top emitters |
| **`em_cum`** | Sequential | `#162d4d` → `#374c8c` → `#7c3aed` → `#db2777` → `#f59e0b` | Deep indigo = low legacy → magenta/gold = historic peak |
| **`ghg_pc_2025`** | Sequential | `#113b4a` → `#0d9488` → `#fbbf24` → `#f97316` → `#dc2626` | Deep teal = low footprint → coral/red = extreme per-capita |
| **`ghg_chg_05_25`** | **Diverging (`0%` mid)** | `#10b981` → `#2dd4bf` → `#1e3a52` → `#fb923c` → `#e11d48` | **Emerald/teal `<0%` (cuts)** · Neutral `#1e3a52` · **Coral `>0%` (growth)** |
| **`lulucf_mean`** | **Diverging (`0` mid)** | `#059669` → `#34d399` → `#1e3a52` → `#f59e0b` → `#dc2626` | **Emerald `<0` (net sink)** · Neutral `#1e3a52` · **Amber/red `>0` (net emitter)** |
| **`ci_2023`** | Sequential | `#0d9488` → `#38bdf8` → `#fbbf24` → `#f97316` → `#dc2626` | Teal/sky = clean power grid → amber/red = carbon-heavy grid |
| **`lc_2023`** | Sequential | `#1a3049` → `#1d5f7a` → `#0d9488` → `#10b981` → `#4ade80` | Dark slate = fossil-heavy → bright emerald = clean-power leader |
| **`coal_2023`** | Sequential | `#172e47` → `#475569` → `#d97706` → `#ea580c` → `#dc2626` | `0%` coal blends into slate `#172e47` → crimson = coal lock-in |
