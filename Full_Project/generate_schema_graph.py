"""Generate a professor-ready visual explanation of the Climate Change Galaxy Schema.

Produces `Galaxy_Schema_Fact_Architecture.png` illustrating:
1. What each of the 5 fact tables represents and how they link to `dim_locations`.
2. Time span & granularity mismatches across 1850-2026.
3. Why all 5 facts can never be collapsed into 1 physical fact table (strict min = 3).
4. Exact measured NULL sparsity (64%-87%) if the 3 country-year facts are merged.
"""

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch


OUTPUT_PATH = Path(__file__).resolve().parent / "Galaxy_Schema_Fact_Architecture.png"

# Consistent palette matched across all 4 panels
COLORS = {
    "bg": "#F8FAFC",
    "card": "#FFFFFF",
    "card_border": "#CBD5E1",
    "title": "#0F172A",
    "subtitle": "#475569",
    "muted": "#64748B",
    "dim_border": "#334155",
    "dim_fill": "#F1F5F9",
    "climate": "#DC2626",
    "climate_fill": "#FEF2F2",
    "climate_text": "#991B1B",
    "bench": "#D97706",
    "bench_fill": "#FFFBEB",
    "bench_text": "#92400E",
    "emissions": "#2563EB",
    "emissions_fill": "#EFF6FF",
    "emissions_text": "#1E40AF",
    "economy": "#0D9488",
    "economy_fill": "#F0FDFA",
    "economy_text": "#115E59",
    "energy": "#16A34A",
    "energy_fill": "#F0FDF4",
    "energy_text": "#166534",
    "null_fill": "#FEE2E2",
    "null_border": "#FCA5A5",
    "null_text": "#991B1B",
}


def add_rounded_box(ax, x, y, w, h, facecolor, edgecolor, lw=1.4, ls="-", radius=1.8, zorder=2, alpha=1.0):
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0,rounding_size={radius}",
        facecolor=facecolor,
        edgecolor=edgecolor,
        linewidth=lw,
        linestyle=ls,
        alpha=alpha,
        zorder=zorder,
    )
    ax.add_patch(patch)
    return patch


def add_card_frame(fig, rect, title_text, subtitle_text=None):
    """Create a white card background axes with clean header text."""
    ax_card = fig.add_axes(rect, zorder=1)
    ax_card.set_xlim(0, 100)
    ax_card.set_ylim(0, 100)
    ax_card.axis("off")
    add_rounded_box(
        ax_card,
        0.2,
        0.2,
        99.6,
        99.6,
        facecolor=COLORS["card"],
        edgecolor=COLORS["card_border"],
        lw=1.3,
        radius=2.0,
        zorder=1,
    )
    ax_card.text(
        2.8,
        94.2,
        title_text,
        fontsize=12.0,
        fontweight="bold",
        color=COLORS["title"],
        va="center",
        ha="left",
        zorder=5,
    )
    if subtitle_text:
        ax_card.text(
            2.8,
            88.5,
            subtitle_text,
            fontsize=8.8,
            color=COLORS["subtitle"],
            va="center",
            ha="left",
            zorder=5,
        )
    return ax_card


def draw_panel_a_schema(fig):
    """Panel A (Top-Left, ~54% width): Galaxy Schema Map of all 5 Facts."""
    ax = fig.add_axes([0.022, 0.478, 0.525, 0.408], zorder=2)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    add_rounded_box(ax, 0.15, 0.15, 99.7, 99.7, COLORS["card"], COLORS["card_border"], lw=1.3, radius=1.8, zorder=1)
    ax.text(
        2.2,
        95.2,
        "1. What Each Fact Table Represents (Galaxy Schema Architecture)",
        fontsize=12.0,
        fontweight="bold",
        color=COLORS["title"],
        va="center",
        ha="left",
        zorder=5,
    )

    # Central Conformed Dimension: dim_locations
    add_rounded_box(ax, 30.5, 76.5, 39.0, 14.5, COLORS["dim_fill"], COLORS["dim_border"], lw=1.8, radius=1.5, zorder=3)
    add_rounded_box(ax, 59.5, 86.2, 8.8, 3.6, COLORS["dim_border"], COLORS["dim_border"], lw=0.5, radius=0.8, zorder=4)
    ax.text(63.9, 88.0, "DIMENSION", fontsize=6.8, fontweight="bold", color="#FFFFFF", ha="center", va="center", zorder=5)
    ax.text(32.5, 87.6, "dim_locations", fontsize=11.0, fontweight="bold", color=COLORS["title"], va="center", zorder=5)
    ax.text(50.0, 82.7, "286 rows   |   PK: location_code", fontsize=8.5, fontweight="bold", color=COLORS["dim_border"], ha="center", va="center", zorder=5)
    ax.text(50.0, 78.7, "Countries, Macro Regions & Aggregates", fontsize=8.0, color=COLORS["subtitle"], ha="center", va="center", zorder=5)

    # Left Card: fact_global_climate (CANNOT MERGE)
    add_rounded_box(ax, 2.0, 49.6, 26.5, 24.4, COLORS["climate_fill"], COLORS["climate"], lw=1.7, radius=1.5, zorder=3)
    add_rounded_box(ax, 14.8, 69.8, 12.7, 3.3, COLORS["climate"], COLORS["climate"], lw=0.5, radius=0.8, zorder=4)
    ax.text(21.15, 71.45, "CANNOT MERGE", fontsize=6.6, fontweight="bold", color="#FFFFFF", ha="center", va="center", zorder=5)
    ax.text(3.4, 66.2, "fact_global_climate", fontsize=9.6, fontweight="bold", color=COLORS["climate_text"], va="center", zorder=5)
    ax.text(3.4, 62.2, "573 rows  |  11 cols  |  1979–2026", fontsize=7.9, color=COLORS["title"], va="center", zorder=5)
    ax.text(3.4, 58.3, "Grain: Global × Month", fontsize=8.1, fontweight="bold", color=COLORS["climate_text"], va="center", zorder=5)
    ax.text(3.4, 54.8, "PK: record_date", fontsize=7.8, color=COLORS["subtitle"], va="center", zorder=5)
    ax.text(3.4, 51.6, "Global temp & CO2, CH4, N2O", fontsize=7.5, color=COLORS["subtitle"], va="center", zorder=5)

    # Right Card: fact_global_benchmarks (CANNOT MERGE)
    add_rounded_box(ax, 71.5, 49.6, 26.5, 24.4, COLORS["bench_fill"], COLORS["bench"], lw=1.7, radius=1.5, zorder=3)
    add_rounded_box(ax, 84.3, 69.8, 12.7, 3.3, COLORS["bench"], COLORS["bench"], lw=0.5, radius=0.8, zorder=4)
    ax.text(90.65, 71.45, "CANNOT MERGE", fontsize=6.6, fontweight="bold", color="#FFFFFF", ha="center", va="center", zorder=5)
    ax.text(72.9, 66.2, "fact_global_benchmarks", fontsize=9.3, fontweight="bold", color=COLORS["bench_text"], va="center", zorder=5)
    ax.text(72.9, 62.2, "3,528 rows  |  7 cols  |  1970–2025", fontsize=7.9, color=COLORS["title"], va="center", zorder=5)
    ax.text(72.9, 58.3, "Grain: Region × Yr × Type × Gas × Sec", fontsize=7.25, fontweight="bold", color=COLORS["bench_text"], va="center", zorder=5)
    ax.text(72.9, 54.8, "Up to 26 rows per entity-year", fontsize=7.8, color=COLORS["subtitle"], va="center", zorder=5)
    ax.text(72.9, 51.6, "GLOBAL, EU27, AIR, SEA totals", fontsize=7.5, color=COLORS["subtitle"], va="center", zorder=5)

    # Blocked connector left: dim_locations <-X-> fact_global_climate
    ax.plot([30.5, 15.25, 15.25], [84.0, 84.0, 74.3], color=COLORS["climate"], lw=1.5, ls="--", zorder=2)
    add_rounded_box(ax, 4.5, 77.2, 21.5, 4.4, "#FFFFFF", COLORS["climate"], lw=1.0, radius=0.9, zorder=4)
    ax.text(15.25, 79.4, "✕  No country key", fontsize=7.9, fontweight="bold", color=COLORS["climate_text"], ha="center", va="center", zorder=5)

    # Sleek warning connector right: dim_locations -> fact_global_benchmarks
    arrow_r = FancyArrowPatch(
        (69.5, 84.0),
        (84.75, 74.3),
        connectionstyle="angle,angleA=0,angleB=-90,rad=2",
        arrowstyle="-|>",
        mutation_scale=12,
        color=COLORS["bench"],
        lw=1.6,
        zorder=2,
    )
    ax.add_patch(arrow_r)
    add_rounded_box(ax, 72.3, 76.6, 25.0, 6.2, "#FFFFFF", COLORS["bench"], lw=1.0, radius=0.9, zorder=4)
    ax.text(84.8, 79.7, "Macro totals only:\nGLOBAL, EU27, AIR, SEA", fontsize=7.3, fontweight="bold", color=COLORS["bench_text"], ha="center", va="center", zorder=5)

    # Bottom Dashed Container: Optional Merge Zone (5 -> 3 Facts)
    add_rounded_box(ax, 2.0, 2.2, 96.0, 44.2, "#F8FAFF", COLORS["emissions"], lw=1.5, ls="--", radius=1.5, zorder=2)
    add_rounded_box(ax, 18.5, 40.2, 63.0, 4.6, "#DBEAFE", COLORS["emissions"], lw=1.1, radius=1.0, zorder=4)
    ax.text(
        50.0,
        42.5,
        "Optional Merge Zone → 3-Fact Minimum   |   Same PK: (location_code, year)",
        fontsize=8.3,
        fontweight="bold",
        color=COLORS["emissions_text"],
        ha="center",
        va="center",
        zorder=5,
    )

    # Single sleek trunk arrow from dim_locations into the Optional Merge Zone
    arrow_m = FancyArrowPatch(
        (50.0, 76.5),
        (50.0, 46.8),
        arrowstyle="-|>",
        mutation_scale=13,
        color=COLORS["dim_border"],
        lw=1.7,
        zorder=3,
    )
    ax.add_patch(arrow_m)
    add_rounded_box(ax, 38.5, 59.5, 23.0, 4.6, "#FFFFFF", COLORS["dim_border"], lw=1.0, radius=0.9, zorder=4)
    ax.text(50.0, 61.8, "Joined via location_code", fontsize=7.9, fontweight="bold", color=COLORS["dim_border"], ha="center", va="center", zorder=5)

    # 3 Country-Year Cards inside Optional Merge Zone
    cy_cards = [
        (3.5, COLORS["emissions_fill"], COLORS["emissions"], COLORS["emissions_text"],
         "fact_country_emissions", "11,648 rows | 15 cols | 1970–2025",
         "208 nations (Annual)", "EDGAR sector & gas GHG", "PK: (location_code, year)"),
        (35.25, COLORS["economy_fill"], COLORS["economy"], COLORS["economy_text"],
         "fact_country_economy", "40,492 rows | 8 cols | 1850–2025",
         "Countries + aggregates (Annual)", "BLUE / WB GDP, pop & land CO2", "PK: (location_code, year)"),
        (67.0, COLORS["energy_fill"], COLORS["energy"], COLORS["energy_text"],
         "fact_country_energy", "5,260 rows | 27 cols | 2000–2023",
         "Countries + WLD (Annual)", "OWID elec mix & grid carbon", "PK: (location_code, year)"),
    ]
    for cx, fill, edge, tcolor, name, meta, scope, desc, pk in cy_cards:
        # Sleek small join arrow from header level down to card top
        ax.annotate(
            "",
            xy=(cx + 14.75, 36.4),
            xytext=(cx + 14.75, 40.0),
            arrowprops=dict(arrowstyle="-|>", mutation_scale=10, color=COLORS["dim_border"], lw=1.2),
            zorder=3,
        )
        add_rounded_box(ax, cx, 10.6, 29.5, 25.6, fill, edge, lw=1.6, radius=1.3, zorder=3)
        ax.text(cx + 14.75, 32.8, name, fontsize=9.1, fontweight="bold", color=tcolor, ha="center", va="center", zorder=5)
        ax.text(cx + 14.75, 27.6, meta, fontsize=7.6, fontweight="bold", color=COLORS["title"], ha="center", va="center", zorder=5)
        ax.text(cx + 14.75, 23.0, scope, fontsize=7.5, color=COLORS["subtitle"], ha="center", va="center", zorder=5)
        ax.text(cx + 14.75, 18.4, desc, fontsize=7.6, color=COLORS["title"], ha="center", va="center", zorder=5)
        ax.text(cx + 14.75, 13.7, pk, fontsize=7.3, fontweight="bold", color=tcolor, ha="center", va="center", zorder=5)

    # Bottom footer pill inside Optional Merge Zone
    add_rounded_box(ax, 5.5, 3.6, 89.0, 4.9, "#EEF2FF", "#4F46E5", lw=1.1, radius=1.0, zorder=4)
    ax.text(
        50.0,
        6.05,
        "Already unified virtually in view_country_year_combined (40,540 rows × 48 cols) for Tableau / BI",
        fontsize=8.2,
        fontweight="bold",
        color="#312E81",
        ha="center",
        va="center",
        zorder=5,
    )


def draw_panel_b_timeline(fig):
    """Panel B (Top-Right, ~43% width): Time Span & Granularity Mismatch (1850-2026)."""
    ax_card = add_card_frame(
        fig,
        [0.562, 0.478, 0.416, 0.408],
        "2. Time Span & Granularity Mismatch (1850–2026)",
        "Span ranges from 24 to 176 years across monthly, annual & multi-row tables",
    )

    ax = fig.add_axes([0.692, 0.518, 0.266, 0.300], zorder=3)
    ax.set_facecolor("#FFFFFF")

    items = [
        ("fact_country_energy", 2000, 2023, COLORS["energy"], "2000–2023 (24 yrs, Annual)", False),
        ("fact_global_climate", 1979, 2026, COLORS["climate"], "1979–2026 (47 yrs, Monthly 12× finer)", False),
        ("fact_global_benchmarks", 1970, 2025, COLORS["bench"], "1970–2025 (56 yrs, ≤26 rows/yr)", False),
        ("fact_country_emissions", 1970, 2025, COLORS["emissions"], "1970–2025 (56 yrs, Annual)", False),
        ("fact_country_economy", 1850, 2025, COLORS["economy"], "1850–2025  (176 yrs, Annual)", True),
    ]

    ax.axvspan(2000, 2023, color="#FEF08A", alpha=0.55, zorder=1)
    ax.axvline(2000, color="#CA8A04", ls="--", lw=1.0, alpha=0.75, zorder=2)
    ax.axvline(2023, color="#CA8A04", ls="--", lw=1.0, alpha=0.75, zorder=2)

    y_pos = list(range(len(items)))
    for idx, (label, start, end, color, desc, inside) in enumerate(items):
        width = max(end - start, 1)
        ax.barh(idx, width, left=start, height=0.52, color=color, edgecolor="none", alpha=0.92, zorder=3)
        if inside:
            ax.text(
                start + width / 2.0,
                idx,
                desc,
                fontsize=8.3,
                fontweight="bold",
                color="#FFFFFF",
                ha="center",
                va="center",
                zorder=5,
            )
        else:
            ax.text(
                start - 3.5,
                idx,
                desc,
                fontsize=8.1,
                fontweight="bold",
                color=COLORS["title"],
                ha="right",
                va="center",
                zorder=5,
            )

    ax.annotate(
        "Only 24-yr Full Overlap (13.6% of 176-yr span)",
        xy=(2011.5, 4.28),
        xytext=(2024, 4.74),
        ha="right",
        va="center",
        fontsize=7.9,
        fontweight="bold",
        color="#854D0E",
        bbox=dict(boxstyle="round,pad=0.3", fc="#FEF9C3", ec="#CA8A04", lw=1.0),
        arrowprops=dict(arrowstyle="-|>", mutation_scale=11, color="#CA8A04", lw=1.1, connectionstyle="arc3,rad=-0.12"),
        zorder=6,
    )

    ax.set_yticks(y_pos)
    ax.set_yticklabels([it[0] for it in items], fontsize=8.8, fontweight="bold", color=COLORS["title"])
    ax.tick_params(axis="y", length=0, pad=6)
    ax.set_xlim(1845, 2030)
    ax.set_ylim(-0.55, 5.18)
    ax.set_xticks([1850, 1885, 1920, 1955, 1990, 2025])
    ax.tick_params(axis="x", labelsize=8.5, colors=COLORS["subtitle"])
    ax.grid(axis="x", linestyle=":", alpha=0.45, color="#94A3B8", zorder=0)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    ax.spines["left"].set_color(COLORS["card_border"])
    ax.spines["bottom"].set_color(COLORS["card_border"])

    ax_card.text(
        54.0,
        3.6,
        "Year Range Covered by Fact Table",
        fontsize=8.5,
        fontweight="bold",
        color=COLORS["subtitle"],
        ha="center",
        va="center",
        zorder=5,
    )


def draw_panel_c_failures(fig):
    """Panel C (Bottom-Left, 48% width): Why Merging Into 1 Fact Table Breaks the Data."""
    ax = fig.add_axes([0.022, 0.036, 0.468, 0.408], zorder=2)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    add_rounded_box(ax, 0.15, 0.15, 99.7, 99.7, COLORS["card"], COLORS["card_border"], lw=1.3, radius=1.8, zorder=1)
    ax.text(
        2.5,
        94.4,
        "3. Why Merging Into 1 Fact Table Breaks the Data",
        fontsize=12.0,
        fontweight="bold",
        color=COLORS["title"],
        va="center",
        ha="left",
        zorder=5,
    )

    cards = [
        (
            64.0,
            COLORS["climate_fill"],
            COLORS["climate"],
            COLORS["climate_text"],
            "fact_global_climate (Monthly) + Country-Year  →  Impossible Without Corruption",
            "• Repeats global temperature 208× per month (~119,184 fake duplicate rows across countries)",
            "• Or aggregates months into years, destroying the monthly CO2 & CH4 seasonal breathing cycle",
        ),
        (
            34.0,
            COLORS["bench_fill"],
            COLORS["bench"],
            COLORS["bench_text"],
            "fact_global_benchmarks + Country-Year  →  26× Fan-Out & 2× World Double-Counting",
            "• Up to 26 rows per entity-year (sector & gas breakdown) inflates SUM(GDP) by up to 26×",
            "• Mixing GLOBAL TOTAL (54,149 Mt) + 208 nations (52,762 Mt) sums to 106,911 Mt (~2.0× world)",
        ),
        (
            4.0,
            COLORS["emissions_fill"],
            COLORS["emissions"],
            COLORS["emissions_text"],
            "Merging the 3 Country-Year Facts (5 → 3 Facts)  →  Valid Minimum, With Trade-Offs",
            "• Same PK (location_code, year) with 0 duplicates → 3 physical facts is the strict Kimball min",
            "• Trade-off: forces 64%–87% physical NULL cells & mixes EDGAR, BLUE/WB & OWID methods",
        ),
    ]

    for y0, fill, accent, tcolor, header, b1, b2 in cards:
        add_rounded_box(ax, 2.5, y0, 95.0, 26.0, fill, accent, lw=1.2, radius=1.3, zorder=2)
        # Crisp inset vertical accent pill inside card
        add_rounded_box(ax, 3.6, y0 + 2.5, 0.9, 21.0, accent, accent, lw=0.4, radius=0.45, zorder=3)
        ax.text(6.1, y0 + 20.5, header, fontsize=9.25, fontweight="bold", color=tcolor, va="center", ha="left", zorder=5)
        ax.text(6.1, y0 + 12.8, b1, fontsize=8.45, color=COLORS["title"], va="center", ha="left", zorder=5)
        ax.text(6.1, y0 + 5.8, b2, fontsize=8.45, color=COLORS["title"], va="center", ha="left", zorder=5)


def draw_panel_d_sparsity(fig):
    """Panel D (Bottom-Right, 47% width): Measured NULL Sparsity if 3 Country-Year Facts Merge."""
    ax_card = add_card_frame(
        fig,
        [0.506, 0.036, 0.472, 0.408],
        "4. Measured NULL Sparsity If 3 Country-Year Facts Merge (40,540 Rows)",
        "Outer-joining 3 facts on (location_code, year) turns shorter histories into NULL bloat",
    )

    ax = fig.add_axes([0.530, 0.125, 0.425, 0.228], zorder=3)
    ax.set_facecolor("#FFFFFF")

    bars = [
        (
            "real_gdp_usd  (Economy, 1850–2025)",
            14561,
            25979,
            35.9,
            64.1,
            COLORS["economy"],
        ),
        (
            "emissions_total_ghg_mt  (Emissions, 1970–2025)",
            11648,
            28892,
            28.7,
            71.3,
            COLORS["emissions"],
        ),
        (
            "grid_carbon_intensity_g_kwh  (Energy, 2000–2023)",
            5100,
            35440,
            12.6,
            87.4,
            COLORS["energy"],
        ),
    ]

    bar_h = 0.42
    for idx, (col_title, pop_n, null_n, pop_pct, null_pct, pop_color) in enumerate(bars):
        ax.text(
            0.0,
            idx + 0.34,
            col_title,
            fontsize=8.8,
            fontweight="bold",
            color=COLORS["title"],
            ha="left",
            va="bottom",
            zorder=5,
        )
        ax.text(
            100.0,
            idx + 0.34,
            f"Populated: {pop_n:,} / 40,540",
            fontsize=8.2,
            fontweight="bold",
            color=pop_color,
            ha="right",
            va="bottom",
            zorder=5,
        )

        ax.barh(idx, pop_pct, left=0.0, height=bar_h, color=pop_color, edgecolor="none", alpha=0.92, zorder=3)
        ax.barh(
            idx,
            null_pct,
            left=pop_pct,
            height=bar_h,
            color=COLORS["null_fill"],
            edgecolor=COLORS["null_border"],
            linewidth=1.0,
            zorder=3,
        )

        ax.text(
            pop_pct / 2.0,
            idx,
            f"{pop_pct:.1f}%",
            fontsize=8.4,
            fontweight="bold",
            color="#FFFFFF",
            ha="center",
            va="center",
            zorder=5,
        )
        ax.text(
            pop_pct + null_pct / 2.0,
            idx,
            f"{null_pct:.1f}% NULL  ({null_n:,} empty rows)",
            fontsize=8.5,
            fontweight="bold",
            color=COLORS["null_text"],
            ha="center",
            va="center",
            zorder=5,
        )

    ax.set_xlim(0, 100)
    ax.set_ylim(-0.42, 2.75)
    ax.set_yticks([])
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"], fontsize=8.4, color=COLORS["subtitle"])
    ax.tick_params(axis="x", length=3, colors=COLORS["subtitle"])
    ax.grid(axis="x", linestyle=":", alpha=0.35, color="#94A3B8", zorder=0)
    for spine in ("top", "right", "left"):
        ax.spines[spine].set_visible(False)
    ax.spines["bottom"].set_color(COLORS["card_border"])

    # Tri-color legend matching Energy / Emissions / Economy vs Physical NULL
    add_rounded_box(ax_card, 49.0, 81.2, 2.2, 3.0, COLORS["energy"], COLORS["energy"], lw=0.4, radius=0.4, zorder=4)
    add_rounded_box(ax_card, 51.6, 81.2, 2.2, 3.0, COLORS["emissions"], COLORS["emissions"], lw=0.4, radius=0.4, zorder=4)
    add_rounded_box(ax_card, 54.2, 81.2, 2.2, 3.0, COLORS["economy"], COLORS["economy"], lw=0.4, radius=0.4, zorder=4)
    ax_card.text(57.2, 82.7, "Populated (by source)", fontsize=8.0, fontweight="bold", color=COLORS["title"], va="center", ha="left", zorder=5)

    add_rounded_box(ax_card, 77.5, 81.2, 2.8, 3.0, COLORS["null_fill"], COLORS["null_border"], lw=1.0, radius=0.4, zorder=4)
    ax_card.text(81.1, 82.7, "Physical NULL", fontsize=8.0, fontweight="bold", color=COLORS["null_text"], va="center", ha="left", zorder=5)

    # Bottom Verdict Strip inside Panel D card
    add_rounded_box(ax_card, 2.5, 3.5, 95.0, 10.5, "#EEF2FF", "#4F46E5", lw=1.2, radius=1.2, zorder=4)
    ax_card.text(
        50.0,
        8.75,
        "Best Architecture: 5 Physical Facts + view_country_year_combined (Zero NULL bloat, 1-table BI view)   |   Strict Min: 3 Physical Facts",
        fontsize=8.05,
        fontweight="bold",
        color="#312E81",
        ha="center",
        va="center",
        zorder=5,
    )


def main():
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Segoe UI", "Arial"]
    plt.rcParams["axes.unicode_minus"] = False

    fig = plt.figure(figsize=(20, 12.5), dpi=220, facecolor=COLORS["bg"])

    fig.text(
        0.5,
        0.958,
        "Why This Climate Warehouse Uses a Galaxy Schema (5 Facts → Min. 3, Never 1)",
        fontsize=18.5,
        fontweight="bold",
        color=COLORS["title"],
        ha="center",
        va="center",
    )
    fig.text(
        0.5,
        0.918,
        "Each Fact Table Has a Distinct Grain, Time Span, or Source Methodology — Merging Incompatible Grains Corrupts Aggregations",
        fontsize=11.2,
        color=COLORS["subtitle"],
        ha="center",
        va="center",
    )

    draw_panel_a_schema(fig)
    draw_panel_b_timeline(fig)
    draw_panel_c_failures(fig)
    draw_panel_d_sparsity(fig)

    fig.savefig(OUTPUT_PATH, dpi=220, facecolor=COLORS["bg"])
    plt.close(fig)
    print(f"Saved: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
