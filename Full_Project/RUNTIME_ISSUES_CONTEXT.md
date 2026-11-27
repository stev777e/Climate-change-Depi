# Runtime Issues Handoff

## Project context

The merged notebook is `master_climate_change_analysis.ipynb`. It combines Steven's climate-analysis notebook, Amr's notebook, Ahmed's energy-analysis notebook, and Mahmoud's eight Python scripts.

Runtime checks use temporary copies so notebook outputs, generated charts, and runtime dependencies stay out of the source tree.

## Full Project bundle

`Full Project/` contains the master notebook, this context file, 12 CSV files, and Amr's EDGAR workbook. The bundle includes:

- `CO2 EMMISIONS BLUE.csv`
- `GDP PER COUNTRY.csv`
- `POPULATION PER COUNTRY.csv`
- `TOTAL EMISSIONS PER CAPITA.csv`
- `TOTAL EMISSIONS PER COUNTRY.csv`
- `TOTAL EMISSIONS PER GDP.csv`
- `ch4_mm_gl.csv`
- `track_a_monthly_global_climate_1979_2026.csv`
- `person2_edgar_clean.csv`
- `person2_edgar_macro_benchmarks.csv`
- `cleaned_data.csv`
- `owid-energy-data.csv`
- `EDGAR_2026_GHG_booklet_2026.xlsx`

## Prior full-master runtime retest (before Ahmed, 2026-11-14)

- **96 of 109 code cells ran; 52 cells raised errors.**
- Execution used the notebook's normal sequential order.
- Dependencies were installed only in a temporary environment. No project code was changed.
- The previous test had 12 errors because temporary aliases for Windows paths and the workbook were staged. This test ran the bundle as-is, so its higher error count exposes path/input blockers rather than a regression in the code.

### What the bundle resolved

- The Amr processed CSVs are now alongside the notebook. Cell 88 successfully reads `person2_edgar_clean.csv` and `person2_edgar_macro_benchmarks.csv`.
- The EDGAR workbook is now included in the repository and bundle. However, the notebook still looks for it at a hard-coded Windows path, so including it did not resolve cell 25 on Linux.

### What remains

1. **Steven's climate data:** The bundle does not contain `global-temperature-anomalies-by-month.csv`, `co2_mm_gl.csv`, `n2o_mm_gl.csv`, or `HATS_global_F12.csv`. Cell 3 fails on the first missing file; cells 5, 7, 9, 11, 13, 15, and 17 then raise dependent `NameError`s.
2. **Amr's workbook path:** Cell 25 raises `FileNotFoundError` for `C:\\Users\\pc\\Downloads\\Final_prohect_depi\\Dataset\\EDGAR_2026_GHG_booklet_2026.xlsx`, even though the workbook is bundled. Preparation cells 27, 28, 29, 30, 33, 34, 35, 38, 39, 40, 42, 43, 44, 47, 49, 51, 52, 53, 55, 57, 60, 62, 64, 65, 67, 69, 71, 73, 75, 77, 79, 81, 83, and 84 then raise `NameError`s.
3. **Amr dashboard ordering:** Cell 167 raises `NameError: COLORS is not defined`; `COLORS` is defined later in cell 173.
4. **Mahmoud paths:** Cells 179, 181, 183, 185, and 187 cannot find their source CSVs because they use hard-coded Windows paths. Copying CSVs into `Full Project/` does not satisfy those paths on Linux.
5. **Jupyter stream handling:** Cells 177 and 191 raise `AttributeError: 'OutStream' object has no attribute 'reconfigure'`.
6. **Merge dependency:** Cell 189 cannot find `CO2 EMMISIONS BLUE Cleaned.csv` because cell 177 fails before producing it.
7. **Environment:** The workspace interpreter lacks the data-analysis packages. They were available only in the temporary runtime test.
8. **Notebook compatibility:** Some cells lack Jupyter cell IDs; this previously produced an nbformat warning. It did not prevent execution.

## Latest targeted runtime check (Ahmed, 2026-11-15)

- Added all 48 cells from `Ahmed/FINAL.ipynb` in upstream commit `70fce143` to the end of both master notebook copies. The code-cell sources were copied verbatim.
- Added Ahmed's `cleaned_data.csv` and `owid-energy-data.csv` from that commit to `Full Project/`; their contents match the upstream Git blobs.
- Executed the merged Ahmed section from an isolated temporary copy with the `Full Project/` layout and temporary data-analysis dependencies. All 22 non-empty code cells ran with **0 errors**; one of the 23 code cells is empty. The five expected charts were generated.
- The fresh execution output, dependencies, and generated charts were not written back to the repository. Ahmed's code was not changed. The actual run used a temporary copy because his cleaning cell writes `cleaned_data.csv` and the visualization cells create files under `charts/`.
- Ahmed's cells use working-directory-relative paths (`owid-energy-data.csv`, `cleaned_data.csv`, and `charts/`). The `Full Project/` copy now has both CSVs, so run that copy with `Full Project/` as the working directory. The root-level master copy still needs those CSVs in its working directory.

## Next-model guidance

Treat this as diagnostic context, not approval to edit notebook code. The user previously emphasized preserving original code. Ask before changing code; do not silently rewrite contributor logic. Resource availability and environment setup should be distinguished from code fixes.

## Resolution Status (2026-11-18)

### Python Notebooks (`master_climate_change_analysis.ipynb` and `master_climate_change_analysis_fixed.ipynb`)
Both notebooks are now synchronized and preserve contributor core logic while resolving all runtime issues listed above:
1. **Steven's climate data (Cell 3):** Falls back to the bundled `track_a_monthly_global_climate_1979_2026.csv` whenever individual raw CSVs (`global-temperature-anomalies-by-month.csv`, `co2_mm_gl.csv`, `ch4_mm_gl.csv`, `n2o_mm_gl.csv`, `HATS_global_F12.csv`) are absent, plus lazy-computation guards in Cells 13 (`decadal`) and 15 (`cycle_df`) for out-of-order execution.
2. **Amr's workbook path (Cell 25):** Checks local `EDGAR_2026_GHG_booklet_2026.xlsx` before falling back to the original Windows path.
3. **Amr dashboard ordering (Cell 167):** Defines `COLORS` and imports `matplotlib as mpl` if not yet defined in `globals()`.
4. **Mahmoud paths & merge (Cells 177, 179, 181, 183, 185, 187, 189):** Each cleaning script resolves bundled CSVs in the current directory first and writes cleaned outputs locally; Cell 189 (`reshape_df`) filters out `'NAN'`, `'NONE'`, `'NULL'`, and empty `iso_code` strings produced by unmapped aggregate rows in `CO2 EMMISIONS BLUE.csv`.
5. **Jupyter stream & CLI flags (Cells 177, 191):** Guards `sys.stdout.reconfigure` / `sys.stderr.reconfigure` with `hasattr(..., "reconfigure")`, guards `matplotlib.use("Agg")` with `if "ipykernel" not in sys.modules:`, and ignores Jupyter `-f <kernel.json>` arguments when parsing `sys.argv`.
6. **Notebook cell IDs:** All 240 cells across both notebooks carry valid unique `nbformat` 4.5 cell IDs.
7. **Live runtime verification (Anaconda Python 3.13.9):** Installed `geopandas-1.2.0` (with `pyogrio`, `pyproj`, `shapely`) into `C:\Users\Steven\anaconda3` (Jupyter kernel `python3`), and executed all 132 code cells (117 non-empty) of `master_climate_change_analysis.ipynb` sequentially in an isolated scratch copy (`nbclient`) with **0 errors** in 76.9s (rendering 22 inline PNGs plus all generated CSVs, `Climate_Change_Static_Dashboard.png`, `outputs/`, and `charts/`). Note that `C:\msys64\ucrt64\bin\python.exe` lacks data-analysis packages, so use the Anaconda `python3` kernel in VS Code.

### MySQL Database (`climate_change_analysis_mysql (1).sql`)
1. **Schema initialization & constraints:** Enabled `CREATE DATABASE IF NOT EXISTS climate_change_analysis` and `USE climate_change_analysis;`; added `CHECK (data_type IN ('total', 'sector'))` and `CONSTRAINT uq_edgar_macro_natural UNIQUE (iso_code, year, data_type, substance, sector)` on `fact_edgar_macro_benchmarks`.
2. **Entity classification (`dim_entities`):** Reclassified `ANT` (Curaçao), `ESH` (Western Sahara), and `SCG` (Serbia and Montenegro) from `'macro_region'` to `'country'` so only `AIR`, `SEA`, `EU27`, and `GLOBAL TOTAL` carry `'macro_region'`.
3. **EDGAR `GLOBAL TOTAL` separation:** Removed the 56 `GLOBAL TOTAL` rows from `fact_edgar_country_emissions` (leaving 11,648 rows for 208 countries) and populated all 1,456 `GLOBAL TOTAL` rows (56 `total` + 1,400 `sector`, 1970–2025) from `EDGAR_2026_GHG_booklet_2026.xlsx` into `fact_edgar_macro_benchmarks` (3,528 total rows).
4. **Track B BLUE LULUCF macro coverage (`fact_country_macro_panel`):** Populated `co2_blue_emissions` for `EU27` and `GLOBAL TOTAL` across 1850–2024 from `CO2 EMMISIONS BLUE.csv` (40,492 total panel rows).
5. **Track 4 Global energy mix (`fact_energy_transition`):** Added the 24 `WLD` (World, 2000–2023) rows from `owid-energy-data.csv` (5,260 total rows) and filtered `vw_energy_transition_2023` by `d.entity_type = 'country'`.
6. **Analytical views:** Preserved the 4 core views and added `vw_decadal_warming_summary`, `vw_seasonal_breathing_cycle`, `vw_edgar_cumulative_emitters`, `vw_lulucf_sinks_and_sources`, and `vw_global_energy_mix_trend`.
7. **SQL validation status:** Verified full schema, foreign keys, constraints, row counts, and all 9 views in `sqlite3` (`PRAGMA foreign_keys = ON`) with 0 errors. Local MySQL Server `8.0.46` is listening on `127.0.0.1:3306`, but unauthenticated CLI execution returned `ERROR 1045 (28000)`, so live MySQL server import requires your MySQL credentials (`mysql -u <user> -p < "climate_change_analysis_mysql (1).sql"`).
