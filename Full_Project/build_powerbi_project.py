"""Build and repair the 7-page Power BI Climate Observatory PBIP project.

Reads the source project at ``C:\\Users\\Steven\\Downloads\\power.pbip2\\power.pbip``,
clones it cleanly to ``PowerBI_Climate_Observatory`` inside the workspace, fixes
all broken Power Query CSV paths, removes the fan-out benchmark relationship and
unused scatter table, hardens DAX measures, applies dark themes per
``CLIMATE_THEME_DESIGN_SYSTEM.md``, repairs Pages 1-4, and builds Pages 5-7.
"""

from __future__ import annotations

import glob
import hashlib
import json
import os
import re
import shutil

SRC_DIR = r"C:\Users\Steven\Downloads\power.pbip2\power.pbip"
WS_DIR = r"c:\Users\Steven\Desktop\Full_Project\Full Project"
DST_DIR = os.path.join(WS_DIR, "PowerBI_Climate_Observatory")
CSV_DIR = r"C:\Users\Steven\Desktop\Full_Project\Full Project\tableau_exports"

THEMES = {
    "nord": {
        "bg0": "#1b212c",
        "bg1": "#242b38",
        "card": "#2e3440",
        "border": "#3b4252",
        "accent": "#88c0d0",
        "accent2": "#ebcb8b",
        "text": "#eceff4",
        "muted": "#b2c1d4",
        "header_title": "GLOBAL CLIMATE OVERVIEW",
        "header_sub": "Atmospheric CO₂, surface warming, and global GHG trends (1970–2026)",
    },
    "catppuccin": {
        "bg0": "#181a26",
        "bg1": "#202336",
        "card": "#24273a",
        "border": "#313244",
        "accent": "#8aadf4",
        "accent2": "#f5a97f",
        "text": "#cad3f5",
        "muted": "#adb5d3",
        "header_title": "WHO EMITS? · TOP GLOBAL EMITTERS",
        "header_sub": "Country concentration, 2025 leaders, and historical top 10 trajectories",
    },
    "tokyonight": {
        "bg0": "#16161e",
        "bg1": "#1a1b26",
        "card": "#24283b",
        "border": "#292e42",
        "accent": "#7aa2f7",
        "accent2": "#bb9af7",
        "text": "#c0caf5",
        "muted": "#a2aecf",
        "header_title": "WHAT'S EMITTING? · SECTORS & GASES",
        "header_sub": "Global sector mix, greenhouse gas breakdown, and top-10 country heatmaps",
    },
    "solarized": {
        "bg0": "#041e26",
        "bg1": "#073642",
        "card": "#09313c",
        "border": "#0d3e4b",
        "accent": "#2aa198",
        "accent2": "#cb4b16",
        "text": "#eee8d5",
        "muted": "#acc0c0",
        "header_title": "CLIMATE SIGNALS · FORCING & WARMING",
        "header_sub": "Master forcing indices (1979 = 100), treaties, and CO₂–temperature coupling",
    },
    "oceanic": {
        "bg0": "#0a1620",
        "bg1": "#112433",
        "card": "#122534",
        "border": "#193144",
        "accent": "#2dd4bf",
        "accent2": "#38bdf8",
        "text": "#e2f2f7",
        "muted": "#99bed2",
        "header_title": "GROWTH, ECONOMY & LULUCF · 05 / 07",
        "header_sub": "GDP decoupling, carbon intensity (kg/$), per-capita leaders, and land-use sinks",
    },
    "onedark": {
        "bg0": "#161b22",
        "bg1": "#1f252e",
        "card": "#262c36",
        "border": "#303844",
        "accent": "#56b6c2",
        "accent2": "#34d399",
        "text": "#dcdfe4",
        "muted": "#a8b2c2",
        "header_title": "POWERING THE TRANSITION · 06 / 07",
        "header_sub": "Solar + wind surged 63.8× since 2000, yet coal still supplies 35% of world electricity",
    },
    "nile": {
        "bg0": "#08121f",
        "bg1": "#102136",
        "card": "#102136",
        "border": "#1e3a5f",
        "accent": "#f5c451",
        "accent2": "#2dd4bf",
        "text": "#e6f0fa",
        "muted": "#a0bad4",
        "header_title": "EGYPT SPOTLIGHT · 07 / 07",
        "header_sub": "Emissions up 561.9% since 1970, and an 88.3% fossil grid keeps power intensity at 571.3 g/kWh",
    },
}


def uid(seed: str) -> str:
    return hashlib.md5(seed.encode("utf-8")).hexdigest()[:20]


def lit(val: str) -> dict:
    return {"expr": {"Literal": {"Value": val}}}


def solid_color(hex_code: str) -> dict:
    return {"solid": {"color": lit(f"'{hex_code}'")}}


def field_measure(entity: str, prop: str) -> dict:
    return {"Measure": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def field_col(entity: str, prop: str) -> dict:
    return {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}}


def proj_measure(entity: str, prop: str, display: str | None = None) -> dict:
    d = {
        "field": field_measure(entity, prop),
        "queryRef": f"{entity}.{prop}",
        "nativeQueryRef": display or prop,
    }
    if display:
        d["displayName"] = display
    return d


def proj_col(entity: str, prop: str, active: bool = True, display: str | None = None) -> dict:
    d = {
        "field": field_col(entity, prop),
        "queryRef": f"{entity}.{prop}",
        "nativeQueryRef": display or prop,
        "active": active,
    }
    if display:
        d["displayName"] = display
    return d


def filter_col_in(entity: str, prop: str, values: list[str]) -> dict:
    return {
        "name": uid(f"flt_in_{entity}_{prop}_{'_'.join(values)}"),
        "field": field_col(entity, prop),
        "type": "Categorical",
        "filter": {
            "Version": 2,
            "From": [{"Name": "d", "Entity": entity, "Type": 0}],
            "Where": [
                {
                    "Condition": {
                        "In": {
                            "Expressions": [
                                {"Column": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": prop}}
                            ],
                            "Values": [[{"Literal": {"Value": f"'{v}'"}}] for v in values],
                        }
                    }
                }
            ],
        },
    }


def filter_country_only() -> dict:
    return filter_col_in("dim_locations", "location_type", ["country"])


def filter_year_range(start_yr: int, end_yr: int, entity: str = "dim_year") -> dict:
    return {
        "name": uid(f"flt_yr_{entity}_{start_yr}_{end_yr}"),
        "field": field_col(entity, "year"),
        "type": "Advanced",
        "filter": {
            "Version": 2,
            "From": [{"Name": "y", "Entity": entity, "Type": 0}],
            "Where": [
                {
                    "Condition": {
                        "And": {
                            "Left": {
                                "Comparison": {
                                    "ComparisonKind": 2,
                                    "Left": {"Column": {"Expression": {"SourceRef": {"Source": "y"}}, "Property": "year"}},
                                    "Right": {"Literal": {"Value": f"{start_yr}L"}},
                                }
                            },
                            "Right": {
                                "Comparison": {
                                    "ComparisonKind": 4,
                                    "Left": {"Column": {"Expression": {"SourceRef": {"Source": "y"}}, "Property": "year"}},
                                    "Right": {"Literal": {"Value": f"{end_yr}L"}},
                                }
                            },
                        }
                    }
                }
            ],
        },
    }


def filter_measure_lte(measure_name: str, limit: int) -> dict:
    return {
        "name": uid(f"flt_lte_{measure_name}_{limit}"),
        "field": field_measure("Measures_", measure_name),
        "type": "Advanced",
        "filter": {
            "Version": 2,
            "From": [{"Name": "m", "Entity": "Measures_", "Type": 0}],
            "Where": [
                {
                    "Condition": {
                        "Comparison": {
                            "ComparisonKind": 4,
                            "Left": {"Measure": {"Expression": {"SourceRef": {"Source": "m"}}, "Property": measure_name}},
                            "Right": {"Literal": {"Value": f"{limit}D"}},
                        }
                    }
                }
            ],
        },
    }


def filter_measure_eq(measure_name: str, val: int) -> dict:
    return {
        "name": uid(f"flt_eq_{measure_name}_{val}"),
        "field": field_measure("Measures_", measure_name),
        "type": "Advanced",
        "filter": {
            "Version": 2,
            "From": [{"Name": "m", "Entity": "Measures_", "Type": 0}],
            "Where": [
                {
                    "Condition": {
                        "Comparison": {
                            "ComparisonKind": 0,
                            "Left": {"Measure": {"Expression": {"SourceRef": {"Source": "m"}}, "Property": measure_name}},
                            "Right": {"Literal": {"Value": f"{val}D"}},
                        }
                    }
                }
            ],
        },
    }


def filter_measure_not_blank(measure_name: str) -> dict:
    return {
        "name": uid(f"flt_notnull_{measure_name}"),
        "field": field_measure("Measures_", measure_name),
        "type": "Advanced",
        "filter": {
            "Version": 2,
            "From": [{"Name": "m", "Entity": "Measures_", "Type": 0}],
            "Where": [
                {
                    "Condition": {
                        "Not": {
                            "Expression": {
                                "Comparison": {
                                    "ComparisonKind": 0,
                                    "Left": {"Measure": {"Expression": {"SourceRef": {"Source": "m"}}, "Property": measure_name}},
                                    "Right": {"Literal": {"Value": "null"}},
                                }
                            }
                        }
                    }
                }
            ],
        },
    }


def scope_datapoint(entity: str, prop: str, value: str, color_hex: str) -> dict:
    return {
        "properties": {"fill": solid_color(color_hex)},
        "selector": {
            "data": [
                {
                    "scopeId": {
                        "Comparison": {
                            "ComparisonKind": 0,
                            "Left": field_col(entity, prop),
                            "Right": {"Literal": {"Value": f"'{value}'"}},
                        }
                    }
                }
            ]
        },
    }


def base_vco(theme: dict, title: str | None = None, subtitle: str | None = None, is_card: bool = False) -> dict:
    vco: dict = {
        "background": [{"properties": {"show": lit("true"), "color": solid_color(theme["card"]), "transparency": lit("0D")}}],
        "border": [{"properties": {"show": lit("true"), "color": solid_color(theme["border"]), "width": lit("1D"), "radius": lit("10D")}}],
        "dropShadow": [{"properties": {"show": lit("false")}}],
        "divider": [{"properties": {"show": lit("false")}}],
    }
    if title is not None:
        vco["title"] = [
            {
                "properties": {
                    "show": lit("true"),
                    "text": lit(f"'{title}'"),
                    "fontFamily": lit("'Segoe UI'"),
                    "fontSize": lit("'12'" if is_card else "'15'"),
                    "bold": lit("true"),
                    "fontColor": solid_color(theme["muted"] if is_card else theme["text"]),
                    "titleWrap": lit("true"),
                    "alignment": lit("'center'" if is_card else "'left'"),
                }
            }
        ]
    if subtitle is not None:
        vco["subTitle"] = [
            {
                "properties": {
                    "show": lit("true"),
                    "text": lit(f"'{subtitle}'"),
                    "fontFamily": lit("'Segoe UI'"),
                    "fontSize": lit("11D" if is_card else "12D"),
                    "fontColor": solid_color(theme["muted"]),
                }
            }
        ]
    else:
        vco["subTitle"] = [{"properties": {"show": lit("false")}}]
    return vco


def make_header_shape(seed: str, theme: dict, z: int = 0) -> dict:
    return {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.14.0/schema.json",
        "name": uid(seed),
        "position": {"x": 0, "y": 0, "z": z, "height": 112, "width": 1920, "tabOrder": z},
        "visual": {
            "visualType": "shape",
            "objects": {
                "shape": [{"properties": {"tileShape": lit("'rectangle'")}}],
                "fill": [{"properties": {"show": lit("true"), "fillColor": solid_color(theme["bg0"])}, "selector": {"id": "default"}}],
                "outline": [{"properties": {"show": lit("true"), "lineColor": solid_color(theme["border"]), "weight": lit("1D")}, "selector": {"id": "default"}}],
            },
            "visualContainerObjects": {
                "visualHeader": [{"properties": {"show": lit("false")}}],
            },
            "drillFilterOtherVisuals": True,
        },
        "howCreated": "InsertVisualButton",
    }


def make_header_textbox(seed: str, theme: dict, z: int = 1000) -> dict:
    return {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.14.0/schema.json",
        "name": uid(seed),
        "position": {"x": 28, "y": 14, "z": z, "height": 86, "width": 780, "tabOrder": z},
        "visual": {
            "visualType": "textbox",
            "objects": {
                "general": [
                    {
                        "properties": {
                            "paragraphs": [
                                {
                                    "textRuns": [
                                        {
                                            "value": theme["header_title"],
                                            "textStyle": {
                                                "fontFamily": "Segoe UI",
                                                "fontWeight": "bold",
                                                "fontSize": "24pt",
                                                "color": theme["text"],
                                            },
                                        }
                                    ]
                                },
                                {
                                    "textRuns": [
                                        {
                                            "value": theme["header_sub"],
                                            "textStyle": {
                                                "fontFamily": "Segoe UI",
                                                "fontSize": "12pt",
                                                "color": theme["muted"],
                                            },
                                        }
                                    ]
                                },
                            ]
                        }
                    }
                ]
            },
            "visualContainerObjects": {
                "background": [{"properties": {"show": lit("false")}}],
                "border": [{"properties": {"show": lit("false")}}],
                "visualHeader": [{"properties": {"show": lit("false")}}],
            },
            "drillFilterOtherVisuals": True,
        },
    }


def make_page_navigator(seed: str, theme: dict, z: int = 9000) -> dict:
    return {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.14.0/schema.json",
        "name": uid(seed),
        "position": {"x": 816, "y": 30, "z": z, "height": 52, "width": 1076, "tabOrder": z},
        "visual": {
            "visualType": "pageNavigator",
            "objects": {
                "shape": [{"properties": {"tileShape": lit("'rectangleRoundedByPixel'"), "roundEdge": lit("8L")}, "selector": {"id": "default"}}],
                "layout": [{"properties": {"orientation": lit("2L"), "cellPadding": lit("6D")}}],
                "text": [
                    {
                        "properties": {
                            "show": lit("true"),
                            "fontFamily": lit("'Segoe UI'"),
                            "fontSize": lit("11.5D"),
                            "fontColor": solid_color(theme["muted"]),
                            "bold": lit("false"),
                            "leftMargin": lit("6L"),
                            "rightMargin": lit("6L"),
                            "topMargin": lit("4L"),
                            "bottomMargin": lit("4L"),
                        },
                        "selector": {"id": "default"},
                    },
                    {
                        "properties": {
                            "fontSize": lit("11.5D"),
                            "fontColor": solid_color("#08121f"),
                            "bold": lit("true"),
                            "leftMargin": lit("6L"),
                            "rightMargin": lit("6L"),
                            "topMargin": lit("4L"),
                            "bottomMargin": lit("4L"),
                        },
                        "selector": {"id": "selected"},
                    },
                    {"properties": {"fontColor": solid_color(theme["text"])}, "selector": {"id": "hover"}},
                    {"properties": {"fontColor": solid_color(theme["text"]), "bold": lit("true")}, "selector": {"id": "press"}},
                ],
                "fill": [
                    {"properties": {"show": lit("true"), "fillColor": solid_color(theme["card"]), "transparency": lit("0D")}, "selector": {"id": "default"}},
                    {"properties": {"fillColor": solid_color(theme["accent"]), "transparency": lit("0D")}, "selector": {"id": "selected"}},
                    {"properties": {"fillColor": solid_color(theme["border"]), "transparency": lit("0D")}, "selector": {"id": "hover"}},
                    {"properties": {"fillColor": solid_color(theme["accent"]), "transparency": lit("25D")}, "selector": {"id": "press"}},
                ],
                "outline": [
                    {"properties": {"show": lit("true"), "lineColor": solid_color(theme["border"]), "weight": lit("1D"), "transparency": lit("0D")}, "selector": {"id": "default"}},
                    {"properties": {"lineColor": solid_color(theme["accent"]), "weight": lit("1D"), "transparency": lit("0D")}, "selector": {"id": "selected"}},
                    {"properties": {"lineColor": solid_color(theme["accent"]), "weight": lit("1D"), "transparency": lit("0D")}, "selector": {"id": "hover"}},
                    {"properties": {"lineColor": solid_color(theme["accent"]), "weight": lit("1D"), "transparency": lit("0D")}, "selector": {"id": "press"}},
                ],
            },
            "visualContainerObjects": {
                "background": [{"properties": {"show": lit("false")}}],
                "border": [{"properties": {"show": lit("false")}}],
                "visualHeader": [{"properties": {"show": lit("false")}}],
            },
            "drillFilterOtherVisuals": True,
        },
        "howCreated": "InsertVisualButton",
    }


def make_kpi_card(
    seed: str,
    theme: dict,
    x: int,
    y: int,
    w: int,
    h: int,
    z: int,
    measure: str,
    title: str,
    subtitle: str,
    value_color: str | None = None,
    filters: list | None = None,
    value_size: int = 32,
) -> dict:
    vc: dict = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.14.0/schema.json",
        "name": uid(seed),
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": z},
        "visual": {
            "visualType": "cardVisual",
            "query": {
                "queryState": {"Data": {"projections": [proj_measure("Measures_", measure, title)]}},
                "sortDefinition": {"sort": [{"field": field_measure("Measures_", measure), "direction": "Descending"}], "isDefaultSort": True},
            },
            "objects": {
                "value": [
                    {
                        "properties": {
                            "horizontalAlignment": lit("'center'"),
                            "fontSize": lit(f"{value_size}D"),
                            "bold": lit("true"),
                            "fontFamily": lit("'Segoe UI'"),
                            "fontColor": solid_color(value_color or theme["text"]),
                        },
                        "selector": {"id": "default"},
                    }
                ],
                "label": [{"properties": {"show": lit("false")}, "selector": {"id": "default"}}],
                "fillCustom": [{"properties": {"show": lit("true"), "fillColor": solid_color(theme["card"]), "transparency": lit("0D")}, "selector": {"id": "default"}}],
                "glowCustom": [{"properties": {"show": lit("false")}, "selector": {"id": "default"}}],
                "shadowCustom": [{"properties": {"show": lit("false")}, "selector": {"id": "default"}}],
                "outline": [{"properties": {"show": lit("false")}, "selector": {"id": "default"}}],
                "divider": [{"properties": {"show": lit("false")}, "selector": {"id": "default"}}],
                "accentBar": [{"properties": {"show": lit("true"), "color": solid_color(value_color or theme["accent"]), "width": lit("3D"), "position": lit("'Top'")}, "selector": {"id": "default"}}],
            },
            "visualContainerObjects": base_vco(theme, title=title, subtitle=subtitle, is_card=True),
            "drillFilterOtherVisuals": True,
        },
    }
    if filters:
        vc["filterConfig"] = {"filters": filters}
    return vc


def axis_style(
    theme: dict,
    show_title: bool = False,
    title_text: str | None = None,
    gridlines: bool = True,
    font_size: float = 11,
    label_color: str | None = None,
    max_margin_factor: int | None = None,
) -> dict:
    props: dict = {
        "show": lit("true"),
        "labelColor": solid_color(label_color or theme["muted"]),
        "fontFamily": lit("'Segoe UI'"),
        "fontSize": lit(f"{font_size}D"),
        "showAxisTitle": lit("true" if show_title else "false"),
        "titleColor": solid_color(theme["muted"]),
        "titleFontSize": lit("12D"),
        "gridlineShow": lit("true" if gridlines else "false"),
        "gridlineColor": solid_color(theme["border"]),
    }
    if max_margin_factor is not None:
        props["maxMarginFactor"] = lit(f"{max_margin_factor}L")
    if title_text:
        props["titleText"] = lit(f"'{title_text}'")
    return props


def make_chart(
    seed: str,
    theme: dict,
    visual_type: str,
    x: int,
    y: int,
    w: int,
    h: int,
    z: int,
    title: str,
    subtitle: str,
    query_state: dict,
    sort_def: dict | None = None,
    objects: dict | None = None,
    filters: list | None = None,
    show_legend: bool = False,
    show_x_title: bool = False,
    x_title: str | None = None,
    show_y_title: bool = False,
    y_title: str | None = None,
) -> dict:
    if visual_type == "clusteredBarChart":
        cat_axis = axis_style(
            theme,
            show_title=show_x_title,
            title_text=x_title,
            gridlines=False,
            font_size=11.5,
            label_color=theme["text"],
            max_margin_factor=45,
        )
    else:
        cat_axis = axis_style(theme, show_title=show_x_title, title_text=x_title, gridlines=False, font_size=11)
    obj: dict = {
        "categoryAxis": [{"properties": cat_axis}],
        "valueAxis": [{"properties": axis_style(theme, show_title=show_y_title, title_text=y_title, gridlines=True, font_size=11)}],
        "legend": [
            {
                "properties": {
                    "show": lit("true" if show_legend else "false"),
                    "position": lit("'BottomCenter'"),
                    "showTitle": lit("false"),
                    "labelColor": solid_color(theme["text"]),
                    "titleColor": solid_color(theme["muted"]),
                    "fontFamily": lit("'Segoe UI'"),
                    "fontSize": lit("12D"),
                }
            }
        ],
        "labels": [
            {
                "properties": {
                    "show": lit("true" if visual_type in ("clusteredBarChart",) else "false"),
                    "color": solid_color(theme["text"]),
                    "fontFamily": lit("'Segoe UI'"),
                    "fontSize": lit("11D"),
                }
            }
        ],
    }
    if objects:
        for k, v in objects.items():
            obj[k] = v

    vc: dict = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.14.0/schema.json",
        "name": uid(seed),
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": z},
        "visual": {
            "visualType": visual_type,
            "query": {"queryState": query_state},
            "objects": obj,
            "visualContainerObjects": base_vco(theme, title=title, subtitle=subtitle, is_card=False),
            "drillFilterOtherVisuals": True,
        },
    }
    if sort_def:
        vc["visual"]["query"]["sortDefinition"] = sort_def
    if filters:
        vc["filterConfig"] = {"filters": filters}
    return vc


# ---------------------------------------------------------------------------
# Part 1: Semantic Model Repairs
# ---------------------------------------------------------------------------

def patch_csv_partition(tmdl_text: str, csv_name: str, cols: list[tuple[str, str]], float_int_cols: set[str] | None = None) -> str:
    float_int_cols = float_int_cols or set()
    csv_path = os.path.join(CSV_DIR, csv_name)
    col_types = ", ".join(
        f'{{"{c}", type number}}' if c in float_int_cols else f'{{"{c}", {t}}}'
        for c, t in cols
    )
    m_lines = [
        "\t\t\t\tlet",
        f'\t\t\t\t    Source = Csv.Document(File.Contents("{csv_path}"),[Delimiter=",", Columns={len(cols)}, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
        '\t\t\t\t    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
        f'\t\t\t\t    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers",{{{col_types}}})',
    ]
    if float_int_cols:
        round_ops = ", ".join(
            f'{{"{cname}", each if _ = null then null else Int64.From(Number.Round(_)), Int64.Type}}'
            for cname, _ in cols
            if cname in float_int_cols
        )
        m_lines[-1] += ","
        m_lines.append(f'\t\t\t\t    #"Rounded Ints" = Table.TransformColumns(#"Changed Type", {{{round_ops}}})')
        m_lines.append("\t\t\t\tin")
        m_lines.append('\t\t\t\t    #"Rounded Ints"')
    else:
        m_lines.append("\t\t\t\tin")
        m_lines.append('\t\t\t\t    #"Changed Type"')

    new_source = "\n".join(m_lines)
    pattern = re.compile(r"(\tsource =\n)([\s\S]*?)(\n\n\tannotation PBI_NavigationStepName)")
    assert pattern.search(tmdl_text), f"Partition source pattern not found for {csv_name}"
    patched = pattern.sub(lambda m: m.group(1) + new_source + m.group(3), tmdl_text)
    patched = re.sub(r"\n\tannotation PBI_NavigationStepName = Navigation\r?\n", "\n", patched)
    return patched


def set_col_summarize_by(tmdl_text: str, col_name: str, mode: str) -> str:
    pat = re.compile(rf"(\tcolumn {re.escape(col_name)}\n(?:.*\n)*?\t\tsummarizeBy: )\w+")
    if pat.search(tmdl_text):
        return pat.sub(rf"\g<1>{mode}", tmdl_text, count=1)
    return tmdl_text


def patch_semantic_model(sm_def: str) -> None:
    model_path = os.path.join(sm_def, "model.tmdl")
    model_txt = open(model_path, encoding="utf-8").read()
    model_txt = re.sub(r"ref table 'Climate Scatter Combined'\r?\n", "", model_txt)
    model_txt = re.sub(r"ref table LocalDateTable_12990151-cf62-4e21-846e-e70d68f2becd\r?\n", "", model_txt)
    open(model_path, "w", encoding="utf-8").write(model_txt)

    tables_dir = os.path.join(sm_def, "tables")
    for dead in ("Climate Scatter Combined.tmdl", "LocalDateTable_12990151-cf62-4e21-846e-e70d68f2becd.tmdl"):
        dp = os.path.join(tables_dir, dead)
        if os.path.exists(dp):
            os.remove(dp)

    rel_path = os.path.join(sm_def, "relationships.tmdl")
    rel_txt = open(rel_path, encoding="utf-8").read()
    for rel_id in ("AutoDetected_3d67f41b-9464-427d-8c1f-50477844027e", "c9bb62db-f90e-4c77-bc70-3725a19e048c"):
        rel_txt = re.sub(
            rf"relationship {re.escape(rel_id)}\r?\n(?:\t.*\r?\n)*\r?\n?",
            "",
            rel_txt,
        )
    open(rel_path, "w", encoding="utf-8").write(rel_txt.rstrip() + "\n")

    # dim_locations
    p = os.path.join(tables_dir, "dim_locations.tmdl")
    t = open(p, encoding="utf-8").read()
    t = patch_csv_partition(t, "dim_locations.csv", [("location_code", "type text"), ("location_name", "type text"), ("location_type", "type text")])
    open(p, "w", encoding="utf-8").write(t)

    # fact_country_emissions
    p = os.path.join(tables_dir, "fact_country_emissions.tmdl")
    t = open(p, encoding="utf-8").read()
    t = patch_csv_partition(
        t,
        "fact_country_emissions.csv",
        [
            ("location_code", "type text"),
            ("year", "Int64.Type"),
            ("total_ghg_mt", "type number"),
            ("agriculture", "type number"),
            ("buildings", "type number"),
            ("fuel_production", "type number"),
            ("industry_combustion", "type number"),
            ("power_generation", "type number"),
            ("industrial_processes", "type number"),
            ("transport", "type number"),
            ("waste", "type number"),
            ("co2_mt", "type number"),
            ("methane_ch4_mt", "type number"),
            ("f_gases_mt", "type number"),
            ("nitrous_n2o_mt", "type number"),
        ],
    )
    open(p, "w", encoding="utf-8").write(t)

    # fact_country_economy
    p = os.path.join(tables_dir, "fact_country_economy.tmdl")
    t = open(p, encoding="utf-8").read()
    t = patch_csv_partition(
        t,
        "fact_country_economy.csv",
        [
            ("location_code", "type text"),
            ("year", "Int64.Type"),
            ("total_ghg_mt", "type number"),
            ("land_use_co2_tgc", "type number"),
            ("real_gdp_usd", "type number"),
            ("population", "Int64.Type"),
            ("ghg_per_person_t", "type number"),
            ("ghg_per_gdp_kg", "type number"),
        ],
        float_int_cols={"population"},
    )
    for col in ("ghg_per_person_t", "ghg_per_gdp_kg"):
        t = set_col_summarize_by(t, col, "average")
    open(p, "w", encoding="utf-8").write(t)

    # fact_country_energy
    p = os.path.join(tables_dir, "fact_country_energy.tmdl")
    t = open(p, encoding="utf-8").read()
    t = patch_csv_partition(
        t,
        "fact_country_energy.csv",
        [
            ("location_code", "type text"),
            ("year", "Int64.Type"),
            ("population", "Int64.Type"),
            ("gdp_usd", "Int64.Type"),
            ("energy_use_twh", "type number"),
            ("energy_per_person_kwh", "type number"),
            ("energy_per_gdp", "type number"),
            ("electricity_generated_twh", "type number"),
            ("electricity_demand_twh", "type number"),
            ("electricity_per_person_kwh", "type number"),
            ("energy_ghg_mt", "type number"),
            ("grid_carbon_intensity_g_kwh", "type number"),
            ("renewables_elec_pct", "type number"),
            ("renewables_energy_pct", "type number"),
            ("low_carbon_elec_pct", "type number"),
            ("low_carbon_energy_pct", "type number"),
            ("coal_elec_pct", "type number"),
            ("coal_energy_pct", "type number"),
            ("gas_elec_pct", "type number"),
            ("oil_elec_pct", "type number"),
            ("fossil_elec_pct", "type number"),
            ("solar_elec_pct", "type number"),
            ("wind_elec_pct", "type number"),
            ("hydro_elec_pct", "type number"),
            ("nuclear_elec_pct", "type number"),
            ("coal_tier", "type text"),
            ("clean_energy_tier", "type text"),
        ],
        float_int_cols={"population", "gdp_usd"},
    )
    for col in (
        "energy_per_person_kwh",
        "energy_per_gdp",
        "electricity_per_person_kwh",
        "grid_carbon_intensity_g_kwh",
        "renewables_elec_pct",
        "renewables_energy_pct",
        "low_carbon_elec_pct",
        "low_carbon_energy_pct",
        "coal_elec_pct",
        "coal_energy_pct",
        "gas_elec_pct",
        "oil_elec_pct",
        "fossil_elec_pct",
        "solar_elec_pct",
        "wind_elec_pct",
        "hydro_elec_pct",
        "nuclear_elec_pct",
    ):
        t = set_col_summarize_by(t, col, "average")
    open(p, "w", encoding="utf-8").write(t)

    # fact_global_climate
    p = os.path.join(tables_dir, "fact_global_climate.tmdl")
    t = open(p, encoding="utf-8").read()
    t = patch_csv_partition(
        t,
        "fact_global_climate.csv",
        [
            ("record_date", "type date"),
            ("year", "Int64.Type"),
            ("month", "Int64.Type"),
            ("temp_change_c", "type number"),
            ("co2_ppm", "type number"),
            ("co2_trend_ppm", "type number"),
            ("methane_ch4_ppb", "type number"),
            ("methane_ch4_trend_ppb", "type number"),
            ("nitrous_n2o_ppb", "type number"),
            ("nitrous_n2o_trend_ppb", "type number"),
            ("cfc12_ppt", "type number"),
        ],
    )
    t = set_col_summarize_by(t, "month", "none")
    for col in (
        "temp_change_c",
        "co2_ppm",
        "co2_trend_ppm",
        "methane_ch4_ppb",
        "methane_ch4_trend_ppb",
        "nitrous_n2o_ppb",
        "nitrous_n2o_trend_ppb",
        "cfc12_ppt",
    ):
        t = set_col_summarize_by(t, col, "average")
    open(p, "w", encoding="utf-8").write(t)

    # fact_global_benchmarks
    p = os.path.join(tables_dir, "fact_global_benchmarks.tmdl")
    t = open(p, encoding="utf-8").read()
    t = patch_csv_partition(
        t,
        "fact_global_benchmarks.csv",
        [
            ("record_id", "Int64.Type"),
            ("location_code", "type text"),
            ("year", "Int64.Type"),
            ("record_type", "type text"),
            ("gas_type", "type text"),
            ("sector", "type text"),
            ("emissions_mt", "type number"),
        ],
    )
    t = set_col_summarize_by(t, "record_id", "none")
    open(p, "w", encoding="utf-8").write(t)

    open(os.path.join(tables_dir, "Gas Categories.tmdl"), "w", encoding="utf-8").write(
        """table 'Gas Categories'
\tlineageTag: 30c02b60-e0a7-4d4a-a755-ab5f7c0a3757

\tcolumn Gas
\t\tlineageTag: 8b82d214-5a4b-4ad3-a1b1-79ead20fbf1b
\t\tsummarizeBy: none
\t\tsortByColumn: SortOrder
\t\tisNameInferred
\t\tsourceColumn: [Gas]

\t\tannotation SummarizationSetBy = Automatic

\tcolumn SortOrder
\t\tformatString: 0
\t\tlineageTag: de6cfbc6-a1a9-489d-8bf8-089719150f87
\t\tsummarizeBy: none
\t\tisNameInferred
\t\tsourceColumn: [SortOrder]

\t\tannotation SummarizationSetBy = Automatic

\tpartition 'Gas Categories' = calculated
\t\tmode: import
\t\tsource =
\t\t\t\tDATATABLE(
\t\t\t\t    "Gas", STRING,
\t\t\t\t    "SortOrder", INTEGER,
\t\t\t\t    {
\t\t\t\t        {"CO2", 1},
\t\t\t\t        {"CH4", 2},
\t\t\t\t        {"N2O", 3},
\t\t\t\t        {"F-gases", 4}
\t\t\t\t    }
\t\t\t\t)

\tannotation PBI_Id = 1a365c234f31448fa4d33ae4c7ba4830
"""
    )

    open(os.path.join(tables_dir, "Sector Categories.tmdl"), "w", encoding="utf-8").write(
        """table 'Sector Categories'
\tlineageTag: f57939b5-2f31-429c-a712-97b065cb4ccc

\tcolumn Sector
\t\tlineageTag: f314148e-0182-444f-8aca-48f24ad459c5
\t\tsummarizeBy: none
\t\tsortByColumn: SortOrder
\t\tisNameInferred
\t\tsourceColumn: [Sector]

\t\tannotation SummarizationSetBy = Automatic

\tcolumn SortOrder
\t\tformatString: 0
\t\tlineageTag: b3a1b710-79a4-4f88-a731-16f51b71f001
\t\tsummarizeBy: none
\t\tisNameInferred
\t\tsourceColumn: [SortOrder]

\t\tannotation SummarizationSetBy = Automatic

\tpartition 'Sector Categories' = calculated
\t\tmode: import
\t\tsource =
\t\t\t\tDATATABLE(
\t\t\t\t    "Sector", STRING,
\t\t\t\t    "SortOrder", INTEGER,
\t\t\t\t    {
\t\t\t\t        {"Power Generation", 1},
\t\t\t\t        {"Transport", 2},
\t\t\t\t        {"Agriculture", 3},
\t\t\t\t        {"Industry Combustion", 4},
\t\t\t\t        {"Fuel Production", 5},
\t\t\t\t        {"Industrial Processes", 6},
\t\t\t\t        {"Buildings", 7},
\t\t\t\t        {"Waste", 8}
\t\t\t\t    }
\t\t\t\t)

\tannotation PBI_Id = ade4ab38f9ce4233ae73e9870c4f276c
"""
    )

    open(os.path.join(tables_dir, "dim_year.tmdl"), "w", encoding="utf-8").write(
        """table dim_year
\tlineageTag: 24fe216a-a860-44ac-83a5-67f52cc09e1e

\tcolumn year
\t\tformatString: 0
\t\tlineageTag: 3057742d-2b51-4a77-b792-1ec5c9fbc2b4
\t\tsummarizeBy: none
\t\tisNameInferred
\t\tsourceColumn: [year]

\t\tannotation SummarizationSetBy = Automatic

\tcolumn Decade
\t\tformatString: 0
\t\tlineageTag: c20e889b-027f-4fa1-91f2-18257d3077aa
\t\tsummarizeBy: none
\t\tisNameInferred
\t\tsourceColumn: [Decade]

\t\tannotation SummarizationSetBy = Automatic

\tpartition dim_year = calculated
\t\tmode: import
\t\tsource =
\t\t\t\tSELECTCOLUMNS(
\t\t\t\t    GENERATESERIES(1850, 2026, 1),
\t\t\t\t    "year", [Value],
\t\t\t\t    "Decade", INT([Value] / 10) * 10
\t\t\t\t)

\tannotation PBI_Id = 65f16298989b4d4ca9c669f836488955
"""
    )

    p = os.path.join(tables_dir, "Annual Climate Scatter.tmdl")
    t = open(p, encoding="utf-8").read()
    t = set_col_summarize_by(t, "year", "none")
    t = set_col_summarize_by(t, "'Annual CO2 Mean'", "average")
    t = set_col_summarize_by(t, "'Annual Temperature Mean'", "average")
    open(p, "w", encoding="utf-8").write(t)

    write_measures_tmdl(os.path.join(tables_dir, "Measures_.tmdl"))


def write_measures_tmdl(out_path: str) -> None:
    measures_def: list[tuple[str, str, str | None, str]] = [
        # --- 01 Emissions Core ---
        ("Total GHG Emissions", "01 Emissions", '#,##0.0" Mt"', "CALCULATE(SUM(fact_country_emissions[total_ghg_mt]), dim_locations[location_type] = \"country\")"),
        ("Total CO2 Emissions", "01 Emissions", '#,##0.0" Mt"', "CALCULATE(SUM(fact_country_emissions[co2_mt]), dim_locations[location_type] = \"country\")"),
        ("Total CH4 Emissions", "01 Emissions", '#,##0.0" Mt"', "CALCULATE(SUM(fact_country_emissions[methane_ch4_mt]), dim_locations[location_type] = \"country\")"),
        ("Total N2O Emissions", "01 Emissions", '#,##0.0" Mt"', "CALCULATE(SUM(fact_country_emissions[nitrous_n2o_mt]), dim_locations[location_type] = \"country\")"),
        ("Total F-Gases Emissions", "01 Emissions", '#,##0.0" Mt"', "CALCULATE(SUM(fact_country_emissions[f_gases_mt]), dim_locations[location_type] = \"country\")"),
        ("Total Countries", "01 Emissions", "0", "CALCULATE(DISTINCTCOUNT(fact_country_emissions[location_code]), dim_locations[location_type] = \"country\")"),
        ("Latest Available Year", "01 Emissions", "0", "CALCULATE(MAX(fact_country_emissions[year]), REMOVEFILTERS(dim_year))"),
        ("Agriculture Emissions", "01 Emissions", '#,##0.0" Mt"', "CALCULATE(SUM(fact_country_emissions[agriculture]), dim_locations[location_type] = \"country\")"),
        ("Buildings Emissions", "01 Emissions", '#,##0.0" Mt"', "CALCULATE(SUM(fact_country_emissions[buildings]), dim_locations[location_type] = \"country\")"),
        ("Fuel Production Emissions", "01 Emissions", '#,##0.0" Mt"', "CALCULATE(SUM(fact_country_emissions[fuel_production]), dim_locations[location_type] = \"country\")"),
        ("Industry Combustion Emissions", "01 Emissions", '#,##0.0" Mt"', "CALCULATE(SUM(fact_country_emissions[industry_combustion]), dim_locations[location_type] = \"country\")"),
        ("Power Generation Emissions", "01 Emissions", '#,##0.0" Mt"', "CALCULATE(SUM(fact_country_emissions[power_generation]), dim_locations[location_type] = \"country\")"),
        ("Industrial Processes Emissions", "01 Emissions", '#,##0.0" Mt"', "CALCULATE(SUM(fact_country_emissions[industrial_processes]), dim_locations[location_type] = \"country\")"),
        ("Transport Emissions", "01 Emissions", '#,##0.0" Mt"', "CALCULATE(SUM(fact_country_emissions[transport]), dim_locations[location_type] = \"country\")"),
        ("Waste Emissions", "01 Emissions", '#,##0.0" Mt"', "CALCULATE(SUM(fact_country_emissions[waste]), dim_locations[location_type] = \"country\")"),
        ("GHG Emissions Latest Year", "01 Emissions", '#,##0.0" Mt"', "VAR LatestYear = [Latest Available Year]\nRETURN CALCULATE([Total GHG Emissions], REMOVEFILTERS(dim_year), dim_year[year] = LatestYear)"),
        ("Total GHG KPI", "01 Emissions", '#,##0.0" Mt"', "[GHG Emissions Latest Year]"),
        ("CO2 KPI", "01 Emissions", '#,##0.0" Mt"', "VAR LatestYear = [Latest Available Year]\nRETURN CALCULATE([Total CO2 Emissions], REMOVEFILTERS(dim_year), dim_year[year] = LatestYear)"),
        ("Previous Year GHG Emissions", "01 Emissions", '#,##0.0" Mt"', "VAR CurrentYear = MAX(dim_year[year])\nRETURN CALCULATE([Total GHG Emissions], REMOVEFILTERS(dim_year), dim_year[year] = CurrentYear - 1)"),
        ("GHG Emissions Growth", "01 Emissions", '#,##0.0" Mt"', "[Total GHG Emissions] - [Previous Year GHG Emissions]"),
        ("GHG Emissions Growth %", "01 Emissions", "+0.00%;-0.00%;0.00%", "DIVIDE([GHG Emissions Growth], [Previous Year GHG Emissions])"),
        ("CO2 Emissions Growth %", "01 Emissions", "+0.00%;-0.00%;0.00%", "VAR CurrentCO2 = [Total CO2 Emissions]\nVAR PreviousCO2 = CALCULATE([Total CO2 Emissions], REMOVEFILTERS(dim_year), dim_year[year] = MAX(dim_year[year]) - 1)\nRETURN DIVIDE(CurrentCO2 - PreviousCO2, PreviousCO2)"),

        # --- 02 Sector & Gas Breakdown ---
        ("Agriculture Share %", "02 Sectors & Gases", "0.0%", "DIVIDE([Agriculture Emissions], [Total GHG Emissions])"),
        ("Buildings Share %", "02 Sectors & Gases", "0.0%", "DIVIDE([Buildings Emissions], [Total GHG Emissions])"),
        ("Fuel Production Share %", "02 Sectors & Gases", "0.0%", "DIVIDE([Fuel Production Emissions], [Total GHG Emissions])"),
        ("Industry Combustion Share %", "02 Sectors & Gases", "0.0%", "DIVIDE([Industry Combustion Emissions], [Total GHG Emissions])"),
        ("Power Generation Share %", "02 Sectors & Gases", "0.0%", "DIVIDE([Power Generation Emissions], [Total GHG Emissions])"),
        ("Industrial Processes Share %", "02 Sectors & Gases", "0.0%", "DIVIDE([Industrial Processes Emissions], [Total GHG Emissions])"),
        ("Transport Share %", "02 Sectors & Gases", "0.0%", "DIVIDE([Transport Emissions], [Total GHG Emissions])"),
        ("Waste Share %", "02 Sectors & Gases", "0.0%", "DIVIDE([Waste Emissions], [Total GHG Emissions])"),
        ("CO2 Share %", "02 Sectors & Gases", "0.0%", "DIVIDE([Total CO2 Emissions], [Total GHG Emissions])"),
        ("CH4 Share %", "02 Sectors & Gases", "0.0%", "DIVIDE([Total CH4 Emissions], [Total GHG Emissions])"),
        ("N2O Share %", "02 Sectors & Gases", "0.0%", "DIVIDE([Total N2O Emissions], [Total GHG Emissions])"),
        ("F-Gases Share %", "02 Sectors & Gases", "0.0%", "DIVIDE([Total F-Gases Emissions], [Total GHG Emissions])"),
        ("Total Sectors", "02 Sectors & Gases", "0", "8"),
        ("Emissions by Sector Historical", "02 Sectors & Gases", '#,##0.0" Mt"', "SWITCH(SELECTEDVALUE('Sector Categories'[Sector]), \"Agriculture\", [Agriculture Emissions], \"Buildings\", [Buildings Emissions], \"Fuel Production\", [Fuel Production Emissions], \"Industry Combustion\", [Industry Combustion Emissions], \"Power Generation\", [Power Generation Emissions], \"Industrial Processes\", [Industrial Processes Emissions], \"Transport\", [Transport Emissions], \"Waste\", [Waste Emissions])"),
        ("Emissions by Gas Historical", "02 Sectors & Gases", '#,##0.0" Mt"', "SWITCH(SELECTEDVALUE('Gas Categories'[Gas]), \"CO2\", [Total CO2 Emissions], \"CH4\", [Total CH4 Emissions], \"N2O\", [Total N2O Emissions], \"F-gases\", [Total F-Gases Emissions], \"F-Gases\", [Total F-Gases Emissions])"),
        ("Sector Share %", "02 Sectors & Gases", "0.0%", "VAR SelectedSector = SELECTEDVALUE('Sector Categories'[Sector])\nVAR SectorVal = SWITCH(SelectedSector, \"Agriculture\", [Agriculture Emissions], \"Buildings\", [Buildings Emissions], \"Fuel Production\", [Fuel Production Emissions], \"Industry Combustion\", [Industry Combustion Emissions], \"Power Generation\", [Power Generation Emissions], \"Industrial Processes\", [Industrial Processes Emissions], \"Transport\", [Transport Emissions], \"Waste\", [Waste Emissions], BLANK())\nRETURN DIVIDE(SectorVal, [Total GHG Emissions])"),
        ("Gas Share %", "02 Sectors & Gases", "0.0%", "VAR SelectedGas = SELECTEDVALUE('Gas Categories'[Gas])\nVAR GasVal = SWITCH(SelectedGas, \"CO2\", [Total CO2 Emissions], \"CH4\", [Total CH4 Emissions], \"N2O\", [Total N2O Emissions], \"F-gases\", [Total F-Gases Emissions], \"F-Gases\", [Total F-Gases Emissions], BLANK())\nRETURN DIVIDE(GasVal, [Total GHG Emissions], 0)"),
        ("Highest Emitting Sector", "02 Sectors & Gases", None, "VAR SectorTable = UNION(ROW(\"Sector\", \"Agriculture\", \"Emissions\", [Agriculture Emissions]), ROW(\"Sector\", \"Buildings\", \"Emissions\", [Buildings Emissions]), ROW(\"Sector\", \"Fuel Production\", \"Emissions\", [Fuel Production Emissions]), ROW(\"Sector\", \"Industry Combustion\", \"Emissions\", [Industry Combustion Emissions]), ROW(\"Sector\", \"Power Generation\", \"Emissions\", [Power Generation Emissions]), ROW(\"Sector\", \"Industrial Processes\", \"Emissions\", [Industrial Processes Emissions]), ROW(\"Sector\", \"Transport\", \"Emissions\", [Transport Emissions]), ROW(\"Sector\", \"Waste\", \"Emissions\", [Waste Emissions]))\nVAR TopSector = TOPN(1, SectorTable, [Emissions], DESC)\nRETURN CONCATENATEX(TopSector, [Sector], \", \")"),
        ("Highest Emitting Gas", "02 Sectors & Gases", None, "VAR LatestYear = [Latest Available Year]\nVAR GasTable = CALCULATETABLE(UNION(ROW(\"Gas\", \"CO2\", \"Emissions\", [Total CO2 Emissions]), ROW(\"Gas\", \"CH4\", \"Emissions\", [Total CH4 Emissions]), ROW(\"Gas\", \"N2O\", \"Emissions\", [Total N2O Emissions]), ROW(\"Gas\", \"F-gases\", \"Emissions\", [Total F-Gases Emissions])), REMOVEFILTERS(dim_year), dim_year[year] = LatestYear)\nVAR TopGas = TOPN(1, GasTable, [Emissions], DESC)\nRETURN CONCATENATEX(TopGas, [Gas], \", \")"),

        # --- 03 Country Rankings ---
        ("Country Emissions Rank", "03 Country Rankings", "0", "RANKX(FILTER(ALL(dim_locations), dim_locations[location_type] = \"country\"), [Total GHG Emissions], , DESC, DENSE)"),
        ("Country Historical Rank", "03 Country Rankings", "0", "RANKX(FILTER(ALL(dim_locations), dim_locations[location_type] = \"country\"), CALCULATE([Total GHG Emissions], REMOVEFILTERS(dim_year)), , DESC, DENSE)"),
        ("Country Rank Latest Year", "03 Country Rankings", "0", "RANKX(FILTER(ALL(dim_locations), dim_locations[location_type] = \"country\"), [GHG Emissions Latest Year], , DESC, DENSE)"),
        ("Highest Emitting Country", "03 Country Rankings", None, "VAR TopCountry = TOPN(1, FILTER(ALL(dim_locations), dim_locations[location_type] = \"country\"), [GHG Emissions Latest Year], DESC)\nRETURN CONCATENATEX(TopCountry, dim_locations[location_name], \", \")"),
        ("Top 10 Countries Share %", "03 Country Rankings", "0.0%", "VAR Top10Emissions = CALCULATE([GHG Emissions Latest Year], FILTER(ALL(dim_locations), dim_locations[location_type] = \"country\" && [Country Rank Latest Year] <= 10))\nVAR TotalEmissions = CALCULATE([GHG Emissions Latest Year], FILTER(ALL(dim_locations), dim_locations[location_type] = \"country\"))\nRETURN DIVIDE(Top10Emissions, TotalEmissions)"),
        ("Country Emissions Growth Rank", "03 Country Rankings", "0", "RANKX(FILTER(ALL(dim_locations), dim_locations[location_type] = \"country\" && NOT ISBLANK([GHG Emissions Growth %])), [GHG Emissions Growth %], , DESC, DENSE)"),
        ("Country Emissions Decline Rank", "03 Country Rankings", "0", "RANKX(FILTER(ALL(dim_locations), dim_locations[location_type] = \"country\" && [GHG Emissions Growth %] < 0), [GHG Emissions Growth %], , ASC, DENSE)"),

        # --- 04 Global Climate & Forcing ---
        ("Average Temperature Change", "04 Global Climate", '+0.00" °C";-0.00" °C";0.00" °C"', "AVERAGE(fact_global_climate[temp_change_c])"),
        ("Maximum Temperature Change", "04 Global Climate", '+0.00" °C";-0.00" °C";0.00" °C"', "MAX(fact_global_climate[temp_change_c])"),
        ("Minimum Temperature Change", "04 Global Climate", '+0.00" °C";-0.00" °C";0.00" °C"', "MIN(fact_global_climate[temp_change_c])"),
        ("Latest Temperature Change", "04 Global Climate", '+0.00" °C";-0.00" °C";0.00" °C"', "VAR LatestDate = MAXX(FILTER(ALL(fact_global_climate), NOT ISBLANK(fact_global_climate[temp_change_c])), fact_global_climate[record_date])\nRETURN CALCULATE(AVERAGE(fact_global_climate[temp_change_c]), REMOVEFILTERS(fact_global_climate), fact_global_climate[record_date] = LatestDate)"),
        ("Surface Temp Anomaly 2025", "04 Global Climate", '+0.00" °C";-0.00" °C";0.00" °C"', "CALCULATE(AVERAGE(fact_global_climate[temp_change_c]), REMOVEFILTERS(dim_year), dim_year[year] = 2025)"),
        ("Average CO2 Concentration", "04 Global Climate", '#,##0.0" ppm"', "AVERAGE(fact_global_climate[co2_ppm])"),
        ("Average CO2 Trend", "04 Global Climate", '#,##0.0" ppm"', "AVERAGE(fact_global_climate[co2_trend_ppm])"),
        ("Latest CO2 Concentration", "04 Global Climate", '#,##0.0" ppm"', "VAR LatestDate = MAXX(FILTER(ALL(fact_global_climate), NOT ISBLANK(fact_global_climate[co2_trend_ppm])), fact_global_climate[record_date])\nRETURN CALCULATE(AVERAGE(fact_global_climate[co2_trend_ppm]), REMOVEFILTERS(fact_global_climate), fact_global_climate[record_date] = LatestDate)"),
        ("Latest CO2 Trend", "04 Global Climate", '#,##0.0" ppm"', "[Latest CO2 Concentration]"),
        ("Latest Atmospheric CO2", "04 Global Climate", '#,##0.0" ppm"', "[Latest CO2 Concentration]"),
        ("Average Methane Concentration", "04 Global Climate", '#,##0.0" ppb"', "AVERAGE(fact_global_climate[methane_ch4_ppb])"),
        ("Average Methane Trend", "04 Global Climate", '#,##0.0" ppb"', "AVERAGE(fact_global_climate[methane_ch4_trend_ppb])"),
        ("Latest Methane Concentration", "04 Global Climate", '#,##0.0" ppb"', "VAR LatestDate = MAXX(FILTER(ALL(fact_global_climate), NOT ISBLANK(fact_global_climate[methane_ch4_trend_ppb])), fact_global_climate[record_date])\nRETURN CALCULATE(AVERAGE(fact_global_climate[methane_ch4_trend_ppb]), REMOVEFILTERS(fact_global_climate), fact_global_climate[record_date] = LatestDate)"),
        ("Average N2O Concentration", "04 Global Climate", '#,##0.0" ppb"', "AVERAGE(fact_global_climate[nitrous_n2o_ppb])"),
        ("Average N2O Trend", "04 Global Climate", '#,##0.0" ppb"', "AVERAGE(fact_global_climate[nitrous_n2o_trend_ppb])"),
        ("Latest N2O Concentration", "04 Global Climate", '#,##0.0" ppb"', "VAR LatestDate = MAXX(FILTER(ALL(fact_global_climate), NOT ISBLANK(fact_global_climate[nitrous_n2o_trend_ppb])), fact_global_climate[record_date])\nRETURN CALCULATE(AVERAGE(fact_global_climate[nitrous_n2o_trend_ppb]), REMOVEFILTERS(fact_global_climate), fact_global_climate[record_date] = LatestDate)"),
        ("Average CFC-12 Concentration", "04 Global Climate", '#,##0.0" ppt"', "AVERAGE(fact_global_climate[cfc12_ppt])"),
        ("Latest CFC-12 Concentration", "04 Global Climate", '#,##0.0" ppt"', "VAR LatestDate = MAXX(FILTER(ALL(fact_global_climate), NOT ISBLANK(fact_global_climate[cfc12_ppt])), fact_global_climate[record_date])\nRETURN CALCULATE(AVERAGE(fact_global_climate[cfc12_ppt]), REMOVEFILTERS(fact_global_climate), fact_global_climate[record_date] = LatestDate)"),
        ("CO2 Trend Index", "04 Global Climate", "0.0", "VAR CurrentValue = AVERAGE(fact_global_climate[co2_trend_ppm])\nVAR Baseline1979 = CALCULATE(AVERAGE(fact_global_climate[co2_trend_ppm]), REMOVEFILTERS(fact_global_climate), REMOVEFILTERS(dim_year), fact_global_climate[year] = 1979)\nRETURN DIVIDE(CurrentValue, Baseline1979) * 100"),
        ("CH4 Trend Index", "04 Global Climate", "0.0", "VAR CurrentValue = AVERAGE(fact_global_climate[methane_ch4_trend_ppb])\nVAR Baseline1983 = CALCULATE(AVERAGE(fact_global_climate[methane_ch4_trend_ppb]), REMOVEFILTERS(fact_global_climate), REMOVEFILTERS(dim_year), fact_global_climate[year] = 1983)\nRETURN DIVIDE(CurrentValue, Baseline1983) * 100"),
        ("N2O Trend Index", "04 Global Climate", "0.0", "VAR CurrentValue = AVERAGE(fact_global_climate[nitrous_n2o_trend_ppb])\nVAR Baseline2001 = CALCULATE(AVERAGE(fact_global_climate[nitrous_n2o_trend_ppb]), REMOVEFILTERS(fact_global_climate), REMOVEFILTERS(dim_year), fact_global_climate[year] = 2001)\nRETURN DIVIDE(CurrentValue, Baseline2001) * 100"),
        ("CFC-12 Index", "04 Global Climate", "0.0", "VAR CurrentValue = AVERAGE(fact_global_climate[cfc12_ppt])\nVAR Baseline1979 = CALCULATE(AVERAGE(fact_global_climate[cfc12_ppt]), REMOVEFILTERS(fact_global_climate), REMOVEFILTERS(dim_year), fact_global_climate[year] = 1979)\nRETURN DIVIDE(CurrentValue, Baseline1979) * 100"),
        ("Temperature 12M Rolling Average", "04 Global Climate", '+0.00" °C";-0.00" °C";0.00" °C"', "CALCULATE(AVERAGE(fact_global_climate[temp_change_c]), DATESINPERIOD(fact_global_climate[record_date], MAX(fact_global_climate[record_date]), -12, MONTH))"),
        ("Annual CO2-Temperature Correlation", "04 Global Climate", "0.000", "VAR Data = FILTER(ALL('Annual Climate Scatter'), 'Annual Climate Scatter'[year] <= 2025 && NOT ISBLANK('Annual Climate Scatter'[Annual CO2 Mean]) && NOT ISBLANK('Annual Climate Scatter'[Annual Temperature Mean]))\nVAR MeanX = AVERAGEX(Data, 'Annual Climate Scatter'[Annual CO2 Mean])\nVAR MeanY = AVERAGEX(Data, 'Annual Climate Scatter'[Annual Temperature Mean])\nVAR Num = SUMX(Data, ('Annual Climate Scatter'[Annual CO2 Mean] - MeanX) * ('Annual Climate Scatter'[Annual Temperature Mean] - MeanY))\nVAR Den = SQRT(SUMX(Data, POWER('Annual Climate Scatter'[Annual CO2 Mean] - MeanX, 2)) * SUMX(Data, POWER('Annual Climate Scatter'[Annual Temperature Mean] - MeanY, 2)))\nRETURN DIVIDE(Num, Den)"),
        ("Annual CO2-Temperature R2", "04 Global Climate", "0.000", "POWER([Annual CO2-Temperature Correlation], 2)"),
        ("Annual Data Points", "04 Global Climate", "0", "COUNTROWS(FILTER(ALL('Annual Climate Scatter'), 'Annual Climate Scatter'[year] <= 2025 && NOT ISBLANK('Annual Climate Scatter'[Annual CO2 Mean]) && NOT ISBLANK('Annual Climate Scatter'[Annual Temperature Mean])))"),
        ("Annual Year Range", "04 Global Climate", None, "FORMAT(MIN('Annual Climate Scatter'[year]), \"0\") & \" - \" & FORMAT(MAX('Annual Climate Scatter'[year]), \"0\")"),
        ("Annual Coupling Details", "04 Global Climate", None, "\"R² = \" & FORMAT([Annual CO2-Temperature R2], \"0.000\") & \" · N = \" & FORMAT([Annual Data Points], \"0\") & \" years\""),

        # --- 05 Economy & LULUCF (Page 5) ---
        ("Total GDP", "05 Economy & LULUCF", "$#,##0,,.00\"T\"", "CALCULATE(SUM(fact_country_economy[real_gdp_usd]), dim_locations[location_type] = \"country\")"),
        ("Previous Year GDP", "05 Economy & LULUCF", "$#,##0,,.00\"T\"", "VAR CurrentYear = MAX(dim_year[year])\nRETURN CALCULATE([Total GDP], REMOVEFILTERS(dim_year), dim_year[year] = CurrentYear - 1)"),
        ("GDP Growth", "05 Economy & LULUCF", "$#,##0,,.00\"T\"", "[Total GDP] - [Previous Year GDP]"),
        ("GDP Growth %", "05 Economy & LULUCF", "+0.00%;-0.00%;0.00%", "DIVIDE([GDP Growth], [Previous Year GDP])"),
        ("Average GDP per Country", "05 Economy & LULUCF", "$#,##0,.0\"B\"", "CALCULATE(AVERAGE(fact_country_economy[real_gdp_usd]), dim_locations[location_type] = \"country\")"),
        ("Total Population", "05 Economy & LULUCF", "#,##0", "CALCULATE(SUM(fact_country_economy[population]), dim_locations[location_type] = \"country\")"),
        ("Previous Year Population", "05 Economy & LULUCF", "#,##0", "VAR CurrentYear = MAX(dim_year[year])\nRETURN CALCULATE([Total Population], REMOVEFILTERS(dim_year), dim_year[year] = CurrentYear - 1)"),
        ("Population Growth", "05 Economy & LULUCF", "#,##0", "[Total Population] - [Previous Year Population]"),
        ("Population Growth %", "05 Economy & LULUCF", "+0.00%;-0.00%;0.00%", "DIVIDE([Population Growth], [Previous Year Population])"),
        ("Economy GHG Emissions", "05 Economy & LULUCF", '#,##0.0" Mt"', "CALCULATE(SUM(fact_country_economy[total_ghg_mt]), dim_locations[location_type] = \"country\")"),
        ("GHG Emissions per Capita", "05 Economy & LULUCF", '0.00" t"', "DIVIDE([Economy GHG Emissions] * 1000000, [Total Population])"),
        ("Average GHG per Person", "05 Economy & LULUCF", '0.00" t"', "CALCULATE(AVERAGE(fact_country_economy[ghg_per_person_t]), dim_locations[location_type] = \"country\")"),
        ("GHG Emissions per GDP", "05 Economy & LULUCF", '0.000" kg/$"', "DIVIDE([Economy GHG Emissions] * 1000000000, [Total GDP])"),
        ("Average GHG per GDP", "05 Economy & LULUCF", '0.000" kg/$"', "CALCULATE(AVERAGE(fact_country_economy[ghg_per_gdp_kg]), dim_locations[location_type] = \"country\")"),
        ("Total Land Use CO2", "05 Economy & LULUCF", '+0.00" Tg C";-0.00" Tg C";0.00" Tg C"', "CALCULATE(SUM(fact_country_economy[land_use_co2_tgc]), dim_locations[location_type] = \"country\")"),
        ("Latest Economy Year", "05 Economy & LULUCF", "0", "CALCULATE(MAX(fact_country_economy[year]), REMOVEFILTERS(dim_year), NOT ISBLANK(fact_country_economy[real_gdp_usd]))"),
        ("Global GDP Latest ($T)", "05 Economy & LULUCF", '$#,##0.0" T"', "VAR Yr = [Latest Economy Year]\nRETURN DIVIDE(CALCULATE([Total GDP], REMOVEFILTERS(dim_year), dim_year[year] = Yr), 1000000000000)"),
        ("Global GHG per Capita Latest", "05 Economy & LULUCF", '0.00" t/person"', "VAR Yr = [Latest Economy Year]\nRETURN CALCULATE([GHG Emissions per Capita], REMOVEFILTERS(dim_year), dim_year[year] = Yr)"),
        ("Global Carbon Intensity (kg/$)", "05 Economy & LULUCF", '0.000" kg/$"', "VAR Yr = [Latest Economy Year]\nRETURN CALCULATE([GHG Emissions per GDP], REMOVEFILTERS(dim_year), dim_year[year] = Yr)"),
        ("LULUCF Mean 2015-2024 (Tg C)", "05 Economy & LULUCF", '+0.0" Tg C";-0.0" Tg C";0.0" Tg C"', "CALCULATE(AVERAGE(fact_country_economy[land_use_co2_tgc]), REMOVEFILTERS(dim_year), dim_year[year] >= 2015 && dim_year[year] <= 2024, dim_locations[location_type] = \"country\")"),
        ("LULUCF Top/Bottom 8 Flag", "05 Economy & LULUCF", "0", "VAR Cur = [LULUCF Mean 2015-2024 (Tg C)]\nVAR EmitRank = RANKX(FILTER(ALL(dim_locations), dim_locations[location_type] = \"country\" && [LULUCF Mean 2015-2024 (Tg C)] > 0), [LULUCF Mean 2015-2024 (Tg C)], , DESC, DENSE)\nVAR SinkRank = RANKX(FILTER(ALL(dim_locations), dim_locations[location_type] = \"country\" && [LULUCF Mean 2015-2024 (Tg C)] < 0), [LULUCF Mean 2015-2024 (Tg C)], , ASC, DENSE)\nRETURN IF(NOT ISBLANK(Cur) && ((Cur > 0 && EmitRank <= 8) || (Cur < 0 && SinkRank <= 8)), 1, BLANK())"),
        ("LULUCF Bar Color", "05 Economy & LULUCF", None, "IF([LULUCF Mean 2015-2024 (Tg C)] < 0, \"#34d399\", \"#f87171\")"),
        ("Net Carbon Sinks Count", "05 Economy & LULUCF", "0", "COUNTROWS(FILTER(VALUES(dim_locations[location_code]), CALCULATE(MAX(dim_locations[location_type])) = \"country\" && [LULUCF Mean 2015-2024 (Tg C)] < 0))"),
        ("Net Land Emitters Count", "05 Economy & LULUCF", "0", "COUNTROWS(FILTER(VALUES(dim_locations[location_code]), CALCULATE(MAX(dim_locations[location_type])) = \"country\" && [LULUCF Mean 2015-2024 (Tg C)] > 0))"),
        ("Sinks vs Emitters KPI", "05 Economy & LULUCF", None, "[Net Carbon Sinks Count] & \" sinks · \" & [Net Land Emitters Count] & \" emitters\""),
        ("Per Capita GHG 2025", "05 Economy & LULUCF", '0.0" t"', "VAR Yr = [Latest Available Year]\nRETURN CALCULATE([GHG Emissions per Capita], REMOVEFILTERS(dim_year), dim_year[year] = Yr)"),
        ("Per Capita Rank Latest", "05 Economy & LULUCF", "0", "RANKX(FILTER(ALL(dim_locations), dim_locations[location_type] = \"country\" && NOT ISBLANK([Per Capita GHG 2025])), [Per Capita GHG 2025], , DESC, DENSE)"),
        ("GHG Growth 2005-2025 %", "05 Economy & LULUCF", "+0.0%;-0.0%;0.0%", "VAR V2025 = CALCULATE([Total GHG Emissions], REMOVEFILTERS(dim_year), dim_year[year] = 2025)\nVAR V2005 = CALCULATE([Total GHG Emissions], REMOVEFILTERS(dim_year), dim_year[year] = 2005)\nRETURN DIVIDE(V2025 - V2005, V2005)"),

        # --- 06 Energy & Power Grid (Page 6) ---
        ("Total Energy Consumption", "06 Energy & Grid", '#,##0.0" TWh"', "CALCULATE(SUM(fact_country_energy[energy_use_twh]), dim_locations[location_type] = \"country\")"),
        ("Total Electricity Generated", "06 Energy & Grid", '#,##0.0" TWh"', "CALCULATE(SUM(fact_country_energy[electricity_generated_twh]), dim_locations[location_type] = \"country\")"),
        ("Total Electricity Demand", "06 Energy & Grid", '#,##0.0" TWh"', "CALCULATE(SUM(fact_country_energy[electricity_demand_twh]), dim_locations[location_type] = \"country\")"),
        ("Energy-Related GHG Emissions", "06 Energy & Grid", '#,##0.0" Mt"', "CALCULATE(SUM(fact_country_energy[energy_ghg_mt]), dim_locations[location_type] = \"country\")"),
        ("Average Energy per Person", "06 Energy & Grid", '#,##0" kWh"', "CALCULATE(AVERAGE(fact_country_energy[energy_per_person_kwh]), dim_locations[location_type] = \"country\")"),
        ("Average Energy per GDP", "06 Energy & Grid", "0.000", "CALCULATE(AVERAGE(fact_country_energy[energy_per_gdp]), dim_locations[location_type] = \"country\")"),
        ("Renewable Electricity %", "06 Energy & Grid", "0.0%", "DIVIDE(CALCULATE(AVERAGE(fact_country_energy[renewables_elec_pct]), dim_locations[location_type] = \"country\"), 100)"),
        ("Renewable Energy %", "06 Energy & Grid", "0.0%", "DIVIDE(CALCULATE(AVERAGE(fact_country_energy[renewables_energy_pct]), dim_locations[location_type] = \"country\"), 100)"),
        ("Low Carbon Electricity %", "06 Energy & Grid", "0.0%", "DIVIDE(CALCULATE(AVERAGE(fact_country_energy[low_carbon_elec_pct]), dim_locations[location_type] = \"country\"), 100)"),
        ("Low Carbon Energy %", "06 Energy & Grid", "0.0%", "DIVIDE(CALCULATE(AVERAGE(fact_country_energy[low_carbon_energy_pct]), dim_locations[location_type] = \"country\"), 100)"),
        ("Fossil Electricity %", "06 Energy & Grid", "0.0%", "DIVIDE(CALCULATE(AVERAGE(fact_country_energy[fossil_elec_pct]), dim_locations[location_type] = \"country\"), 100)"),
        ("Coal Electricity %", "06 Energy & Grid", "0.0%", "DIVIDE(CALCULATE(AVERAGE(fact_country_energy[coal_elec_pct]), dim_locations[location_type] = \"country\"), 100)"),
        ("Gas Electricity %", "06 Energy & Grid", "0.0%", "DIVIDE(CALCULATE(AVERAGE(fact_country_energy[gas_elec_pct]), dim_locations[location_type] = \"country\"), 100)"),
        ("Oil Electricity %", "06 Energy & Grid", "0.0%", "DIVIDE(CALCULATE(AVERAGE(fact_country_energy[oil_elec_pct]), dim_locations[location_type] = \"country\"), 100)"),
        ("Solar Electricity %", "06 Energy & Grid", "0.0%", "DIVIDE(CALCULATE(AVERAGE(fact_country_energy[solar_elec_pct]), dim_locations[location_type] = \"country\"), 100)"),
        ("Wind Electricity %", "06 Energy & Grid", "0.0%", "DIVIDE(CALCULATE(AVERAGE(fact_country_energy[wind_elec_pct]), dim_locations[location_type] = \"country\"), 100)"),
        ("Hydro Electricity %", "06 Energy & Grid", "0.0%", "DIVIDE(CALCULATE(AVERAGE(fact_country_energy[hydro_elec_pct]), dim_locations[location_type] = \"country\"), 100)"),
        ("Nuclear Electricity %", "06 Energy & Grid", "0.0%", "DIVIDE(CALCULATE(AVERAGE(fact_country_energy[nuclear_elec_pct]), dim_locations[location_type] = \"country\"), 100)"),
        ("Average Grid Carbon Intensity", "06 Energy & Grid", '#,##0.0" g/kWh"', "CALCULATE(AVERAGE(fact_country_energy[grid_carbon_intensity_g_kwh]), dim_locations[location_type] = \"country\")"),
        ("Electricity Generation Gap", "06 Energy & Grid", '#,##0.0" TWh"', "[Total Electricity Demand] - [Total Electricity Generated]"),
        ("Electricity Demand Coverage %", "06 Energy & Grid", "0.0%", "DIVIDE([Total Electricity Generated], [Total Electricity Demand])"),
        ("World Grid CI 2023", "06 Energy & Grid", '#,##0.0" g/kWh"', "CALCULATE(AVERAGE(fact_country_energy[grid_carbon_intensity_g_kwh]), REMOVEFILTERS(dim_locations), REMOVEFILTERS(dim_year), dim_locations[location_code] = \"WLD\", dim_year[year] = 2023)"),
        ("World Grid CI Change vs 2000 %", "06 Energy & Grid", "+0.0%;-0.0%;0.0%", "VAR V2023 = [World Grid CI 2023]\nVAR V2000 = CALCULATE(AVERAGE(fact_country_energy[grid_carbon_intensity_g_kwh]), REMOVEFILTERS(dim_locations), REMOVEFILTERS(dim_year), dim_locations[location_code] = \"WLD\", dim_year[year] = 2000)\nRETURN DIVIDE(V2023 - V2000, V2000)"),
        ("World Solar + Wind Share 2023 %", "06 Energy & Grid", "0.0%", "CALCULATE(DIVIDE(AVERAGE(fact_country_energy[solar_elec_pct]) + AVERAGE(fact_country_energy[wind_elec_pct]), 100), REMOVEFILTERS(dim_locations), REMOVEFILTERS(dim_year), dim_locations[location_code] = \"WLD\", dim_year[year] = 2023)"),
        ("World Solar + Wind Multiple vs 2000", "06 Energy & Grid", '0.0"×"', "VAR V2023 = [World Solar + Wind Share 2023 %]\nVAR V2000 = CALCULATE(DIVIDE(AVERAGE(fact_country_energy[solar_elec_pct]) + AVERAGE(fact_country_energy[wind_elec_pct]), 100), REMOVEFILTERS(dim_locations), REMOVEFILTERS(dim_year), dim_locations[location_code] = \"WLD\", dim_year[year] = 2000)\nRETURN DIVIDE(V2023, V2000)"),
        ("Clean Tier Gap Ratio", "06 Energy & Grid", '0.0"×"', "VAR LowClean = CALCULATE(AVERAGE(fact_country_energy[grid_carbon_intensity_g_kwh]), REMOVEFILTERS(dim_year), dim_year[year] = 2023, dim_locations[location_type] = \"country\", fact_country_energy[clean_energy_tier] = \"Low Clean (<20%)\")\nVAR CleanLeader = CALCULATE(AVERAGE(fact_country_energy[grid_carbon_intensity_g_kwh]), REMOVEFILTERS(dim_year), dim_year[year] = 2023, dim_locations[location_type] = \"country\", fact_country_energy[clean_energy_tier] = \"Clean Leader (>50%)\")\nRETURN DIVIDE(LowClean, CleanLeader)"),
        ("Coal Tier Gap Ratio", "06 Energy & Grid", '0.0"×"', "VAR HighCoal = CALCULATE(AVERAGE(fact_country_energy[grid_carbon_intensity_g_kwh]), REMOVEFILTERS(dim_year), dim_year[year] = 2023, dim_locations[location_type] = \"country\", fact_country_energy[coal_tier] = \"High Coal (>30%)\")\nVAR LowCoal = CALCULATE(AVERAGE(fact_country_energy[grid_carbon_intensity_g_kwh]), REMOVEFILTERS(dim_year), dim_year[year] = 2023, dim_locations[location_type] = \"country\", fact_country_energy[coal_tier] = \"Low Coal (<5%)\")\nRETURN DIVIDE(HighCoal, LowCoal)"),
        ("World Coal Share %", "06 Energy & Grid", "0.0%", "DIVIDE(CALCULATE(AVERAGE(fact_country_energy[coal_elec_pct]), REMOVEFILTERS(dim_locations), dim_locations[location_code] = \"WLD\"), 100)"),
        ("World Gas Share %", "06 Energy & Grid", "0.0%", "DIVIDE(CALCULATE(AVERAGE(fact_country_energy[gas_elec_pct]), REMOVEFILTERS(dim_locations), dim_locations[location_code] = \"WLD\"), 100)"),
        ("World Solar + Wind Share %", "06 Energy & Grid", "0.0%", "DIVIDE(CALCULATE(AVERAGE(fact_country_energy[solar_elec_pct]) + AVERAGE(fact_country_energy[wind_elec_pct]), REMOVEFILTERS(dim_locations), dim_locations[location_code] = \"WLD\"), 100)"),
        ("World Nuclear Share %", "06 Energy & Grid", "0.0%", "DIVIDE(CALCULATE(AVERAGE(fact_country_energy[nuclear_elec_pct]), REMOVEFILTERS(dim_locations), dim_locations[location_code] = \"WLD\"), 100)"),
        ("Country Grid CI 2023", "06 Energy & Grid", '#,##0.0" g/kWh"', "CALCULATE(AVERAGE(fact_country_energy[grid_carbon_intensity_g_kwh]), REMOVEFILTERS(dim_year), dim_year[year] = 2023, dim_locations[location_type] = \"country\")"),
        ("Country Elec per Person 2023", "06 Energy & Grid", '#,##0" kWh"', "CALCULATE(AVERAGE(fact_country_energy[electricity_per_person_kwh]), REMOVEFILTERS(dim_year), dim_year[year] = 2023, dim_locations[location_type] = \"country\")"),
        ("Tier Grid CI 2023", "06 Energy & Grid", '#,##0.0" g/kWh"', "CALCULATE(AVERAGE(fact_country_energy[grid_carbon_intensity_g_kwh]), REMOVEFILTERS(dim_year), dim_year[year] = 2023, dim_locations[location_type] = \"country\")"),

        # --- 07 Egypt Spotlight (Page 7) ---
        ("Egypt GHG 2025 (Mt)", "07 Egypt Spotlight", '#,##0.0" Mt"', "CALCULATE(SUM(fact_country_emissions[total_ghg_mt]), REMOVEFILTERS(dim_locations), REMOVEFILTERS(dim_year), dim_locations[location_code] = \"EGY\", dim_year[year] = 2025)"),
        ("Egypt YoY Growth %", "07 Egypt Spotlight", "+0.00%;-0.00%;0.00%", "VAR V2025 = [Egypt GHG 2025 (Mt)]\nVAR V2024 = CALCULATE(SUM(fact_country_emissions[total_ghg_mt]), REMOVEFILTERS(dim_locations), REMOVEFILTERS(dim_year), dim_locations[location_code] = \"EGY\", dim_year[year] = 2024)\nRETURN DIVIDE(V2025 - V2024, V2024)"),
        ("Egypt Global Share %", "07 Egypt Spotlight", "0.00%", "VAR EGY2025 = [Egypt GHG 2025 (Mt)]\nVAR WLD2025 = CALCULATE(SUM(fact_global_benchmarks[emissions_mt]), REMOVEFILTERS(dim_year), fact_global_benchmarks[location_code] = \"GLOBAL TOTAL\", fact_global_benchmarks[record_type] = \"total\", dim_year[year] = 2025)\nRETURN DIVIDE(EGY2025, WLD2025)"),
        ("Egypt Global Rank 2025", "07 Egypt Spotlight", "\\#0", "CALCULATE([Country Rank Latest Year], REMOVEFILTERS(dim_locations), REMOVEFILTERS(dim_year), dim_locations[location_code] = \"EGY\")"),
        ("Egypt Growth Since 1970 %", "07 Egypt Spotlight", "+0.0%;-0.0%;0.0%", "VAR V2025 = [Egypt GHG 2025 (Mt)]\nVAR V1970 = CALCULATE(SUM(fact_country_emissions[total_ghg_mt]), REMOVEFILTERS(dim_locations), REMOVEFILTERS(dim_year), dim_locations[location_code] = \"EGY\", dim_year[year] = 1970)\nRETURN DIVIDE(V2025 - V1970, V1970)"),
        ("Egypt Grid CI 2023", "07 Egypt Spotlight", '#,##0.0" g/kWh"', "CALCULATE(AVERAGE(fact_country_energy[grid_carbon_intensity_g_kwh]), REMOVEFILTERS(dim_locations), REMOVEFILTERS(dim_year), dim_locations[location_code] = \"EGY\", dim_year[year] = 2023)"),
        ("Egypt Fossil Elec Share 2023 %", "07 Egypt Spotlight", "0.0%", "DIVIDE(CALCULATE(AVERAGE(fact_country_energy[fossil_elec_pct]), REMOVEFILTERS(dim_locations), REMOVEFILTERS(dim_year), dim_locations[location_code] = \"EGY\", dim_year[year] = 2023), 100)"),
        ("Egypt Sector Share 2025 %", "07 Egypt Spotlight", "0.0%", "CALCULATE([Sector Share %], REMOVEFILTERS(dim_locations), REMOVEFILTERS(dim_year), dim_locations[location_code] = \"EGY\", dim_year[year] = 2025)"),
        ("Egypt Sector Growth 2005-2025 %", "07 Egypt Spotlight", "+0.0%;-0.0%;0.0%", "VAR V2025 = CALCULATE([Emissions by Sector Historical], REMOVEFILTERS(dim_locations), REMOVEFILTERS(dim_year), dim_locations[location_code] = \"EGY\", dim_year[year] = 2025)\nVAR V2005 = CALCULATE([Emissions by Sector Historical], REMOVEFILTERS(dim_locations), REMOVEFILTERS(dim_year), dim_locations[location_code] = \"EGY\", dim_year[year] = 2005)\nRETURN DIVIDE(V2025 - V2005, V2005)"),
        ("Egypt Natural Gas Elec %", "07 Egypt Spotlight", "0.0%", "DIVIDE(CALCULATE(AVERAGE(fact_country_energy[gas_elec_pct]), REMOVEFILTERS(dim_locations), dim_locations[location_code] = \"EGY\"), 100)"),
        ("Egypt Oil Elec %", "07 Egypt Spotlight", "0.0%", "DIVIDE(CALCULATE(AVERAGE(fact_country_energy[oil_elec_pct]), REMOVEFILTERS(dim_locations), dim_locations[location_code] = \"EGY\"), 100)"),
        ("Egypt Hydro Elec %", "07 Egypt Spotlight", "0.0%", "DIVIDE(CALCULATE(AVERAGE(fact_country_energy[hydro_elec_pct]), REMOVEFILTERS(dim_locations), dim_locations[location_code] = \"EGY\"), 100)"),
        ("Egypt Wind Elec %", "07 Egypt Spotlight", "0.0%", "DIVIDE(CALCULATE(AVERAGE(fact_country_energy[wind_elec_pct]), REMOVEFILTERS(dim_locations), dim_locations[location_code] = \"EGY\"), 100)"),
        ("Egypt Solar Elec %", "07 Egypt Spotlight", "0.0%", "DIVIDE(CALCULATE(AVERAGE(fact_country_energy[solar_elec_pct]), REMOVEFILTERS(dim_locations), dim_locations[location_code] = \"EGY\"), 100)"),
        ("Egypt Grid CI Trend", "07 Egypt Spotlight", '#,##0.0" g/kWh"', "CALCULATE(AVERAGE(fact_country_energy[grid_carbon_intensity_g_kwh]), REMOVEFILTERS(dim_locations), dim_locations[location_code] = \"EGY\")"),
    ]

    lines = [
        "table Measures_",
        "\tlineageTag: dfaa56d5-19b9-476a-b6b9-e11946bc117e",
        "",
    ]
    for name, folder, fmt, expr in measures_def:
        qname = f"'{name}'" if any(ch in name for ch in (" ", "%", "-", "+", "/", "(", ")", "$", ".", ":")) else name
        lines.append(f"\tmeasure {qname} =")
        for el in expr.splitlines():
            lines.append(f"\t\t\t{el}")
        if fmt is not None:
            lines.append(f"\t\tformatString: {fmt}")
        lines.append(f"\t\tdisplayFolder: {folder}")
        lines.append(f"\t\tlineageTag: {hashlib.md5(name.encode('utf-8')).hexdigest()[:8]}-4a10-9c22-8f1a-{hashlib.md5(('m_'+name).encode('utf-8')).hexdigest()[:12]}")
        lines.append("")

    lines.extend(
        [
            "\tpartition Measures_ = m",
            "\t\tmode: import",
            "\t\tsource =",
            "\t\t\t\tlet",
            '\t\t\t\t    Source = Table.FromRows(Json.Document(Binary.Decompress(Binary.FromText("i44FAA==", BinaryEncoding.Base64), Compression.Deflate)), let _t = ((type nullable text) meta [Serialized.Text = true]) in type table [Column1 = _t]),',
            '\t\t\t\t    #"Changed Type" = Table.TransformColumnTypes(Source,{{"Column1", type text}}),',
            '\t\t\t\t    #"Removed Columns" = Table.RemoveColumns(#"Changed Type",{"Column1"})',
            "\t\t\t\tin",
            '\t\t\t\t    #"Removed Columns"',
            "",
            "\tannotation PBI_ResultType = Table",
            "",
        ]
    )
    open(out_path, "w", encoding="utf-8").write("\n".join(lines))


# ---------------------------------------------------------------------------
# Part 2: Theme + Existing Pages (1-4) + New Pages (5-7)
# ---------------------------------------------------------------------------

def write_custom_dark_theme(rep_root: str) -> None:
    reg_dir = os.path.join(rep_root, "StaticResources", "RegisteredResources")
    os.makedirs(reg_dir, exist_ok=True)
    src_theme = os.path.join(WS_DIR, "ClimateObservatory_PowerBI_Theme.json")
    theme_obj = json.load(open(src_theme, encoding="utf-8"))
    theme_obj["name"] = "ClimateObservatoryDark"
    theme_obj["background"] = "#08121f"
    theme_obj["foreground"] = "#e6f0fa"
    theme_obj["foregroundNeutralSecondary"] = "#92adc8"
    theme_obj["foregroundNeutralTertiary"] = "#64748b"
    theme_obj["backgroundLight"] = "#102136"
    theme_obj["backgroundNeutral"] = "#172d48"
    theme_obj["shapeStroke"] = "#1e3a5f"
    theme_obj["disabledText"] = "#475569"
    theme_obj["tableAccent"] = "#38bdf8"

    tc = theme_obj.setdefault("textClasses", {})
    tc.setdefault("callout", {})["fontSize"] = 32
    tc.setdefault("title", {})["fontSize"] = 15
    tc.setdefault("header", {})["fontSize"] = 13
    tc.setdefault("label", {})["fontSize"] = 11

    vs = theme_obj.setdefault("visualStyles", {})
    star = vs.setdefault("*", {}).setdefault("*", {})
    star.setdefault("title", [{}])[0]["fontSize"] = 15
    for ax_key in ("categoryAxis", "valueAxis"):
        ax_props = star.setdefault(ax_key, [{}])[0]
        ax_props["fontSize"] = 11
        ax_props["titleFontSize"] = 12
    star.setdefault("legend", [{}])[0]["fontSize"] = 12
    star.setdefault("labels", [{}])[0]["fontSize"] = 11

    vs["cardVisual"] = {
        "*": {
            "fillCustom": [{"$id": "default", "show": True, "fillColor": {"solid": {"color": "#102136"}}, "transparency": 0}],
            "glowCustom": [{"$id": "default", "show": False}],
            "shadowCustom": [{"$id": "default", "show": False}],
            "outline": [{"$id": "default", "show": False}],
            "value": [{"$id": "default", "fontFamily": "Segoe UI", "fontSize": 32, "color": {"solid": {"color": "#e6f0fa"}}}],
            "label": [{"$id": "default", "fontFamily": "Segoe UI", "fontSize": 13, "color": {"solid": {"color": "#92adc8"}}}],
            "referenceLabelTitle": [{"$id": "default", "titleFontColor": {"solid": {"color": "#92adc8"}}}],
            "referenceLabelValue": [{"$id": "default", "valueFontColor": {"solid": {"color": "#e6f0fa"}}}],
            "referenceLabelDetail": [{"$id": "default", "detailFontColor": {"solid": {"color": "#92adc8"}}, "enableBackground": True, "detailBackgroundColor": {"solid": {"color": "#172d48"}}}],
        }
    }
    vs["pivotTable"] = {
        "*": {
            "stylePreset": [{"name": "None"}],
            "grid": [{"gridHorizontal": True, "gridHorizontalColor": {"solid": {"color": "#1e3a5f"}}, "outlineColor": {"solid": {"color": "#1e3a5f"}}, "rowPadding": 5, "textSize": 11}],
            "columnHeaders": [{"fontColor": {"solid": {"color": "#e6f0fa"}}, "backColor": {"solid": {"color": "#172d48"}}, "fontFamily": "Segoe UI", "fontSize": 11}],
            "rowHeaders": [{"fontColor": {"solid": {"color": "#f8fafc"}}, "fontColorPrimary": {"solid": {"color": "#f8fafc"}}, "fontColorSecondary": {"solid": {"color": "#f8fafc"}}, "backColor": {"solid": {"color": "#102136"}}, "backColorPrimary": {"solid": {"color": "#102136"}}, "backColorSecondary": {"solid": {"color": "#12253c"}}, "fontFamily": "Segoe UI", "fontSize": 11}],
            "values": [{"fontColor": {"solid": {"color": "#f8fafc"}}, "fontColorPrimary": {"solid": {"color": "#f8fafc"}}, "fontColorSecondary": {"solid": {"color": "#f8fafc"}}, "bandedRowHeaders": False, "backColorPrimary": {"solid": {"color": "#102136"}}, "backColorSecondary": {"solid": {"color": "#12253c"}}, "fontFamily": "Segoe UI", "fontSize": 11}],
        }
    }
    open(os.path.join(reg_dir, "ClimateObservatoryDark.json"), "w", encoding="utf-8").write(json.dumps(theme_obj, indent=2))

    report_json_path = os.path.join(rep_root, "definition", "report.json")
    r = json.load(open(report_json_path, encoding="utf-8"))
    r["themeCollection"]["customTheme"] = {
        "name": "ClimateObservatoryDark",
        "reportVersionAtImport": {"visual": "2.14.0", "report": "3.4.0", "page": "2.3.1"},
        "type": "RegisteredResources",
    }
    pkgs = [p for p in r.get("resourcePackages", []) if p.get("name") != "RegisteredResources"]
    for p in pkgs:
        if p.get("name") == "SharedResources":
            p["items"] = [it for it in p.get("items", []) if it.get("name") != "Frontier"]
    pkgs.append(
        {
            "name": "RegisteredResources",
            "type": "RegisteredResources",
            "items": [{"name": "ClimateObservatoryDark", "path": "ClimateObservatoryDark.json", "type": "CustomTheme"}],
        }
    )
    r["resourcePackages"] = pkgs
    open(report_json_path, "w", encoding="utf-8").write(json.dumps(r, indent=2))


def restyle_page_canvas(pmeta: dict, theme: dict, display_name: str) -> dict:
    pmeta["displayName"] = display_name
    pmeta.setdefault("objects", {})
    pmeta["objects"]["background"] = [{"properties": {"color": solid_color(theme["bg0"]), "transparency": lit("0D")}}]
    pmeta["objects"]["outspace"] = [{"properties": {"color": solid_color(theme["bg1"]), "transparency": lit("0D")}}]
    return pmeta


def apply_dark_chrome_to_existing_visual(v: dict, theme: dict) -> None:
    vis = v.get("visual", {})
    vt = vis.get("visualType")
    if vt == "shape":
        v["position"] = {"x": 0, "y": 0, "z": 0, "height": 112, "width": 1920, "tabOrder": 0}
        vis.setdefault("objects", {})
        vis["objects"]["fill"] = [{"properties": {"show": lit("true"), "fillColor": solid_color(theme["bg0"])}, "selector": {"id": "default"}}]
        vis["objects"]["outline"] = [{"properties": {"show": lit("true"), "lineColor": solid_color(theme["border"]), "weight": lit("1D")}, "selector": {"id": "default"}}]
        vis["visualContainerObjects"] = {"visualHeader": [{"properties": {"show": lit("false")}}]}
        return
    if vt == "textbox":
        v["position"] = {"x": 28, "y": 14, "z": 1000, "height": 86, "width": 780, "tabOrder": 1000}
        vis["objects"]["general"][0]["properties"]["paragraphs"] = [
            {"textRuns": [{"value": theme["header_title"], "textStyle": {"fontFamily": "Segoe UI", "fontWeight": "bold", "fontSize": "24pt", "color": theme["text"]}}]},
            {"textRuns": [{"value": theme["header_sub"], "textStyle": {"fontFamily": "Segoe UI", "fontSize": "12pt", "color": theme["muted"]}}]},
        ]
        vis["visualContainerObjects"] = {
            "background": [{"properties": {"show": lit("false")}}],
            "border": [{"properties": {"show": lit("false")}}],
            "visualHeader": [{"properties": {"show": lit("false")}}],
        }
        return
    if vt == "pageNavigator":
        orig_name = v["name"]
        nav = make_page_navigator(orig_name, theme)
        nav["name"] = orig_name
        v.clear()
        v.update(nav)
        return

    # Cards & Charts
    vco = vis.setdefault("visualContainerObjects", {})
    vco["background"] = [{"properties": {"show": lit("true"), "color": solid_color(theme["card"]), "transparency": lit("0D")}}]
    vco["border"] = [{"properties": {"show": lit("true"), "color": solid_color(theme["border"]), "width": lit("1D"), "radius": lit("10D")}}]
    vco["dropShadow"] = [{"properties": {"show": lit("false")}}]
    is_card = vt == "cardVisual"
    title_list = vco.get("title") or []
    t_val = title_list[0].get("properties", {}).get("text", {}).get("expr", {}).get("Literal", {}).get("Value", "") if title_list else ""
    has_nonempty_title = bool(t_val and t_val != "''")
    if is_card and not has_nonempty_title:
        vco["title"] = [{"properties": {"show": lit("false")}}]
        vco["subTitle"] = [{"properties": {"show": lit("false")}}]
    else:
        if "title" in vco and vco["title"]:
            tprops = vco["title"][0].setdefault("properties", {})
            if not is_card:
                tprops["show"] = lit("true")
                tprops["fontSize"] = lit("'15'")
                tprops["bold"] = lit("true")
                tprops["titleWrap"] = lit("true")
            tprops["fontFamily"] = lit("'Segoe UI'")
            tprops["fontColor"] = solid_color(theme["muted"] if is_card else theme["text"])
        if "subTitle" in vco and vco["subTitle"]:
            sprops = vco["subTitle"][0].setdefault("properties", {})
            sprops["fontFamily"] = lit("'Segoe UI'")
            if not is_card:
                sprops["fontSize"] = lit("12D")
            sprops["fontColor"] = solid_color(theme["muted"])

    objs = vis.setdefault("objects", {})
    if is_card:
        objs.setdefault("value", [{}])
        vp = objs["value"][0].setdefault("properties", {})
        vp["fontFamily"] = lit("'Segoe UI'")
        vp["bold"] = lit("true")
        vp["fontSize"] = lit("30D")
        vp["fontColor"] = solid_color(theme["accent"])
        objs.setdefault("label", [{}])
        if "selector" not in objs["label"][0]:
            objs["label"][0]["selector"] = {"id": "default"}
        lp = objs["label"][0].setdefault("properties", {})
        lp["fontFamily"] = lit("'Segoe UI'")
        lp["fontSize"] = lit("13D")
        lp["fontColor"] = solid_color(theme["muted"])
        objs["fillCustom"] = [{"properties": {"show": lit("true"), "fillColor": solid_color(theme["card"]), "transparency": lit("0D")}, "selector": {"id": "default"}}]
        objs["glowCustom"] = [{"properties": {"show": lit("false")}, "selector": {"id": "default"}}]
        objs["shadowCustom"] = [{"properties": {"show": lit("false")}, "selector": {"id": "default"}}]
        objs["accentBar"] = [{"properties": {"show": lit("true"), "color": solid_color(theme["accent"]), "width": lit("3D"), "position": lit("'Top'")}, "selector": {"id": "default"}}]
        objs["outline"] = [{"properties": {"show": lit("false")}, "selector": {"id": "default"}}]
        if "referenceLabelTitle" in objs and objs["referenceLabelTitle"]:
            objs["referenceLabelTitle"][0].setdefault("properties", {})["titleFontColor"] = solid_color(theme["muted"])
        if "referenceLabelValue" in objs and objs["referenceLabelValue"]:
            objs["referenceLabelValue"][0].setdefault("properties", {})["valueFontColor"] = solid_color(theme["text"])
        if "referenceLabelDetail" in objs and objs["referenceLabelDetail"]:
            rd = objs["referenceLabelDetail"][0].setdefault("properties", {})
            rd["detailFontColor"] = solid_color(theme["muted"])
            rd["detailBackgroundColor"] = solid_color(theme["bg1"])
    elif vt == "pivotTable":
        vco["stylePreset"] = [{"properties": {"name": lit("'None'")}}]
        objs["grid"] = [
            {
                "properties": {
                    "gridHorizontal": lit("true"),
                    "gridHorizontalColor": solid_color(theme["border"]),
                    "outlineColor": solid_color(theme["border"]),
                    "rowPadding": lit("5D"),
                    "textSize": lit("11D"),
                }
            }
        ]
        objs.setdefault("columnHeaders", [{}])
        chp = objs["columnHeaders"][0].setdefault("properties", {})
        chp["columnAdjustment"] = lit("'growToFit'")
        chp["wordWrap"] = lit("true")
        chp["bold"] = lit("true")
        chp["fontSize"] = lit("11D")
        chp["fontColor"] = solid_color(theme["text"])
        chp["backColor"] = solid_color(theme["bg1"])
        chp["fontFamily"] = lit("'Segoe UI'")

        objs.setdefault("rowHeaders", [{}])
        rhp = objs["rowHeaders"][0].setdefault("properties", {})
        rhp["bold"] = lit("true")
        rhp["wordWrap"] = lit("true")
        rhp["fontSize"] = lit("11.5D")
        rhp["fontColor"] = solid_color("#f8fafc")
        rhp["fontColorPrimary"] = solid_color("#f8fafc")
        rhp["fontColorSecondary"] = solid_color("#f8fafc")
        rhp["backColor"] = solid_color(theme["card"])
        rhp["backColorPrimary"] = solid_color(theme["card"])
        rhp["backColorSecondary"] = solid_color(theme["bg1"])
        rhp["fontFamily"] = lit("'Segoe UI'")

        # Update value fontColor & FillRule stops (NO extra 'expr' wrapper inside min/max color!)
        vals = objs.setdefault("values", [])
        for entry in vals:
            props = entry.setdefault("properties", {})
            props["fontSize"] = lit("11.5D")
            props["fontColor"] = solid_color("#f8fafc")
            props["fontColorPrimary"] = solid_color("#f8fafc")
            props["fontColorSecondary"] = solid_color("#f8fafc")
            if "selector" not in entry:
                props["bandedRowHeaders"] = lit("false")
            props["fontFamily"] = lit("'Segoe UI'")
            props["backColorPrimary"] = solid_color(theme["card"])
            props["backColorSecondary"] = solid_color(theme["bg1"])
            bc = props.get("backColor", {}).get("solid", {}).get("color", {}).get("expr", {}).get("FillRule", {}).get("FillRule", {}).get("linearGradient2")
            if bc:
                bc["min"] = {"color": {"Literal": {"Value": "'#182038'"}}}
                max_hex = "#2563eb" if "Sector" in json.dumps(entry.get("selector", {})) else "#be123c"
                bc["max"] = {"color": {"Literal": {"Value": f"'{max_hex}'"}}}
    else:
        if vt in ("lineChart", "clusteredBarChart", "scatterChart", "lineStackedColumnComboChart"):
            objs.setdefault("categoryAxis", [{}])
            cap = objs["categoryAxis"][0].setdefault("properties", {})
            if vt == "clusteredBarChart":
                cap["fontSize"] = lit("11.5D")
                cap["labelColor"] = solid_color(theme["text"])
                cap["maxMarginFactor"] = lit("45L")
            else:
                cap["fontSize"] = lit("11D")
                cap["labelColor"] = solid_color(theme["muted"])
            cap["titleFontSize"] = lit("12D")
            cap["titleColor"] = solid_color(theme["muted"])
            cap["fontFamily"] = lit("'Segoe UI'")
            cap["gridlineColor"] = solid_color(theme["border"])

            objs.setdefault("valueAxis", [{}])
            vap = objs["valueAxis"][0].setdefault("properties", {})
            vap["fontSize"] = lit("11D")
            vap["titleFontSize"] = lit("12D")
            vap["labelColor"] = solid_color(theme["muted"])
            vap["titleColor"] = solid_color(theme["muted"])
            vap["fontFamily"] = lit("'Segoe UI'")
            vap["gridlineColor"] = solid_color(theme["border"])

        if "y2Axis" in objs and objs["y2Axis"]:
            y2p = objs["y2Axis"][0].setdefault("properties", {})
            y2p["fontSize"] = lit("11D")
            y2p["titleFontSize"] = lit("12D")
            y2p["labelColor"] = solid_color("#f59e0b")
            y2p["titleColor"] = solid_color("#f59e0b")
            y2p["fontFamily"] = lit("'Segoe UI'")
        if "legend" in objs and objs["legend"]:
            lp = objs["legend"][0].setdefault("properties", {})
            lp["fontSize"] = lit("12D")
            lp["labelColor"] = solid_color(theme["text"])
            lp["titleColor"] = solid_color(theme["muted"])
            lp["fontFamily"] = lit("'Segoe UI'")
        if "labels" in objs and objs["labels"]:
            lblp = objs["labels"][0].setdefault("properties", {})
            lblp["fontSize"] = lit("12D" if vt == "pieChart" else "11D")
            lblp["color"] = solid_color(theme["text"])
            lblp["fontFamily"] = lit("'Segoe UI'")


EXISTING_LAYOUT: dict[str, dict[str, tuple[int, int, int, int]]] = {
    # Page 1: Global Overview
    "31a061fa36a1b0d382e1": {
        "5db3b0efb02c4e7ac4c2": (28, 128, 452, 136),
        "af37c6c9132bd8875626": (498, 128, 453, 136),
        "00e81b31e1d757acd7eb": (969, 128, 453, 136),
        "aef94de328f54fef35b4": (1440, 128, 452, 136),
        "2f93c5e611af7c1a96a5": (28, 282, 1864, 377),
        "77892c6231ea989ce9e3": (28, 677, 923, 377),
        "d9d7dac276d7bd56b527": (969, 677, 923, 377),
    },
    # Page 2: Emitters
    "74b2d3f92b15ed697590": {
        "70c90a5a08228aa0bc97": (28, 128, 452, 136),
        "f4a010f0b11f4167028a": (498, 128, 453, 136),
        "23c6530f9d573089cf61": (969, 128, 453, 136),
        "4f898ffacbc5d6d6e8fb": (1440, 128, 452, 136),
        "9435f62e44172b5fa2c7": (28, 282, 923, 377),
        "702e33041599328cdfcd": (969, 282, 923, 377),
        "8fa7296e4ddcf2ff093c": (28, 677, 1864, 377),
    },
    # Page 3: Sector & Gas
    "961307d1ff52bc5ab72c": {
        "72def5723e1d29322a76": (28, 128, 452, 136),
        "e3eb9152a617d7198a0e": (498, 128, 453, 136),
        "ac95a7b3540a6d1aca0a": (969, 128, 453, 136),
        "ca54d2fc8ee0c51fc1e1": (1440, 128, 452, 136),
        "4cb403230f4cc266a07e": (28, 282, 1020, 377),
        "6bf9eeef42c26c433b1b": (1066, 282, 826, 377),
        "ef1e0a67b1c6fee68439": (28, 677, 1120, 377),
        "a18b2a1fc96b329b4ea0": (1166, 677, 726, 377),
    },
    # Page 4: Forcing
    "c0632fdaf2581406578d": {
        "e598e63508e91c377c70": (28, 128, 609, 136),
        "53b6464b944c7a0b40b8": (655, 128, 610, 136),
        "6b0c246f95dea8737db9": (1283, 128, 609, 136),
        "8a7e411c96f91cb0bb47": (28, 282, 1044, 772),
        "569564ec2777dd6446be": (1090, 282, 802, 377),
        "14b3d01f244ac0b72fd8": (1090, 677, 802, 377),
    },
}


def repair_existing_pages(rep_def: str) -> None:
    pages_dir = os.path.join(rep_def, "pages")
    page_themes = {
        "31a061fa36a1b0d382e1": ("Global Overview", THEMES["nord"]),
        "74b2d3f92b15ed697590": ("Emitters", THEMES["catppuccin"]),
        "961307d1ff52bc5ab72c": ("Sector & Gas", THEMES["tokyonight"]),
        "c0632fdaf2581406578d": ("Forcing", THEMES["solarized"]),
    }

    for pid, (disp_name, theme) in page_themes.items():
        pdir = os.path.join(pages_dir, pid)
        pj_path = os.path.join(pdir, "page.json")
        pmeta = json.load(open(pj_path, encoding="utf-8"))
        pmeta = restyle_page_canvas(pmeta, theme, disp_name)
        open(pj_path, "w", encoding="utf-8").write(json.dumps(pmeta, indent=2))

        pos_map = EXISTING_LAYOUT.get(pid, {})
        for vf in glob.glob(os.path.join(pdir, "visuals", "*", "visual.json")):
            v = json.load(open(vf, encoding="utf-8"))
            vname = v.get("name", "")
            apply_dark_chrome_to_existing_visual(v, theme)
            if vname in pos_map:
                px, py, pw, ph = pos_map[vname]
                v["position"]["x"] = px
                v["position"]["y"] = py
                v["position"]["width"] = pw
                v["position"]["height"] = ph

            # Page 1 specific fixes
            if pid == "31a061fa36a1b0d382e1":
                if vname == "2f93c5e611af7c1a96a5":
                    v["visual"]["query"]["queryState"]["Category"]["projections"] = [proj_col("dim_year", "year")]
                    v["visual"]["query"]["sortDefinition"] = {
                        "sort": [{"field": field_col("dim_year", "year"), "direction": "Ascending"}]
                    }
                    v["filterConfig"] = {"filters": [filter_year_range(1970, 2025, "dim_year")]}
                    v["visual"]["visualContainerObjects"]["subTitle"] = [
                        {
                            "properties": {
                                "show": lit("true"),
                                "text": lit("'Annual total greenhouse gas emissions across 208 countries (Mt CO₂e)'"),
                                "fontFamily": lit("'Segoe UI'"),
                                "fontSize": lit("12D"),
                                "fontColor": solid_color(theme["muted"]),
                            }
                        }
                    ]
                    v["visual"]["objects"]["valueAxis"][0]["properties"]["gridlineShow"] = lit("true")
                    v["visual"]["objects"].setdefault("lineStyles", [{}])[0].setdefault("properties", {})["strokeWidth"] = lit("3D")
                elif vname == "d9d7dac276d7bd56b527":
                    v["visual"]["query"]["queryState"]["Category"]["projections"] = [proj_col("dim_year", "year")]
                    v["visual"]["query"]["queryState"]["Y"]["projections"] = [
                        proj_measure("Measures_", "Average Temperature Change", "Avg Temp Anomaly (°C)")
                    ]
                    v["visual"]["query"]["sortDefinition"] = {
                        "sort": [{"field": field_col("dim_year", "year"), "direction": "Ascending"}]
                    }
                    v["visual"].get("objects", {}).pop("forecast", None)
                    v["filterConfig"] = {"filters": [filter_year_range(1979, 2025, "dim_year")]}
                    v["visual"]["visualContainerObjects"]["subTitle"] = [
                        {
                            "properties": {
                                "show": lit("true"),
                                "text": lit("'Annual mean global surface temperature anomaly vs. 1951–1980 baseline (°C)'"),
                                "fontFamily": lit("'Segoe UI'"),
                                "fontSize": lit("12D"),
                                "fontColor": solid_color(theme["muted"]),
                            }
                        }
                    ]
                    v["visual"]["objects"].setdefault("labels", [{}])[0].setdefault("properties", {})["show"] = lit("false")
                    v["visual"]["objects"]["valueAxis"][0]["properties"]["gridlineShow"] = lit("true")
                    tp = v["visual"]["objects"].setdefault("trend", [{}])[0].setdefault("properties", {})
                    tp["show"] = lit("true")
                    tp["lineColor"] = solid_color(theme["accent2"])
                elif vname == "77892c6231ea989ce9e3":
                    v["visual"]["query"]["queryState"]["Y"]["projections"] = [
                        proj_measure("Measures_", "Total CO2 Emissions", "CO2"),
                        proj_measure("Measures_", "Total CH4 Emissions", "CH4"),
                        proj_measure("Measures_", "Total N2O Emissions", "N2O"),
                        proj_measure("Measures_", "Total F-Gases Emissions", "F-gases"),
                    ]

            # Page 2 specific fixes
            elif pid == "74b2d3f92b15ed697590":
                if vname == "702e33041599328cdfcd":
                    v["filterConfig"] = {"filters": [filter_measure_lte("Country Historical Rank", 10)]}
                    v["visual"]["query"]["sortDefinition"] = {
                        "sort": [{"field": field_measure("Measures_", "Total GHG Emissions"), "direction": "Descending"}]
                    }
                    v["visual"]["objects"].setdefault("legend", [{}])[0].setdefault("properties", {})["show"] = lit("false")
                elif vname == "9435f62e44172b5fa2c7":
                    v["filterConfig"] = {"filters": [filter_measure_lte("Country Rank Latest Year", 10)]}
                    v["visual"]["objects"].setdefault("legend", [{}])[0].setdefault("properties", {})["show"] = lit("false")
                elif vname == "8fa7296e4ddcf2ff093c":
                    v["filterConfig"] = {
                        "filters": [
                            filter_measure_lte("Country Rank Latest Year", 10),
                            filter_year_range(1970, 2025, "dim_year"),
                        ]
                    }
                    v["visual"]["query"]["sortDefinition"] = {
                        "sort": [{"field": field_col("dim_year", "year"), "direction": "Ascending"}],
                        "isDefaultSort": True,
                    }

            # Page 3 specific fixes
            elif pid == "961307d1ff52bc5ab72c":
                if vname in ("4cb403230f4cc266a07e", "6bf9eeef42c26c433b1b"):
                    v.pop("filterConfig", None)
                if vname == "4cb403230f4cc266a07e":
                    v["visual"]["objects"].setdefault("legend", [{}])[0].setdefault("properties", {})["show"] = lit("false")
                elif vname == "6bf9eeef42c26c433b1b":
                    v["visual"]["query"]["queryState"]["Y"]["projections"] = [
                        proj_measure("Measures_", "Total CO2 Emissions", "CO2"),
                        proj_measure("Measures_", "Total CH4 Emissions", "CH4"),
                        proj_measure("Measures_", "Total N2O Emissions", "N2O"),
                        proj_measure("Measures_", "Total F-Gases Emissions", "F-gases"),
                    ]
                elif vname in ("ef1e0a67b1c6fee68439", "a18b2a1fc96b329b4ea0"):
                    v["visual"]["query"]["sortDefinition"] = {
                        "sort": [{"field": field_col("dim_locations", "location_name"), "direction": "Ascending"}]
                    }

            # Page 4 specific fixes
            elif pid == "c0632fdaf2581406578d":
                if vname == "8a7e411c96f91cb0bb47":
                    v.pop("filterConfig", None)
                    v["visual"]["objects"]["valueAxis"][0]["properties"]["gridlineShow"] = lit("true")
                    for ref in v["visual"].get("objects", {}).get("xAxisReferenceLine", []):
                        ref["properties"]["lineColor"] = solid_color("#38bdf8")
                        ref["properties"]["dataLabelColor"] = solid_color("#38bdf8")
                elif vname in ("569564ec2777dd6446be", "14b3d01f244ac0b72fd8"):
                    v["visual"]["visualContainerObjects"].setdefault("subTitle", [{}])[0].setdefault("properties", {}).update(
                        {
                            "show": lit("true"),
                            "fontFamily": lit("'Segoe UI'"),
                            "fontSize": lit("12D"),
                            "fontColor": solid_color(theme["muted"]),
                        }
                    )
                    cap = v["visual"]["objects"]["categoryAxis"][0]["properties"]
                    cap["showAxisTitle"] = lit("true")
                    cap["titleText"] = lit("'CO₂ Concentration (ppm)'")
                    vap = v["visual"]["objects"]["valueAxis"][0]["properties"]
                    vap["showAxisTitle"] = lit("true")
                    vap["titleText"] = lit("'Temp Anomaly (°C)'")
                    vap["gridlineShow"] = lit("true")
                    v["visual"]["objects"].setdefault("legend", [{}])[0].setdefault("properties", {})["show"] = lit("false")

            open(vf, "w", encoding="utf-8").write(json.dumps(v, indent=2))


def write_new_page(pages_dir: str, page_id: str, display_name: str, theme: dict, visuals: list[dict]) -> None:
    pdir = os.path.join(pages_dir, page_id)
    os.makedirs(os.path.join(pdir, "visuals"), exist_ok=True)
    page_json = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json",
        "name": page_id,
        "displayName": display_name,
        "displayOption": "FitToPage",
        "height": 1080,
        "width": 1920,
        "pageBinding": {"name": uid(f"pb_{page_id}"), "type": "Default", "parameters": []},
        "objects": {
            "background": [{"properties": {"color": solid_color(theme["bg0"]), "transparency": lit("0D")}}],
            "outspace": [{"properties": {"color": solid_color(theme["bg1"]), "transparency": lit("0D")}}],
        },
    }
    open(os.path.join(pdir, "page.json"), "w", encoding="utf-8").write(json.dumps(page_json, indent=2))
    for v in visuals:
        vdir = os.path.join(pdir, "visuals", v["name"])
        os.makedirs(vdir, exist_ok=True)
        open(os.path.join(vdir, "visual.json"), "w", encoding="utf-8").write(json.dumps(v, indent=2))


def build_new_pages(rep_def: str) -> None:
    pages_dir = os.path.join(rep_def, "pages")
    p5_id = uid("page_05_growth_lulucf")
    p6_id = uid("page_06_energy_transition")
    p7_id = uid("page_07_egypt_spotlight")

    # ------------------------------------------------------------------
    # PAGE 5: Growth & LULUCF (Theme: oceanic p8)
    # ------------------------------------------------------------------
    t5 = THEMES["oceanic"]
    p5_visuals = [
        make_header_shape("p5_hdr_bg", t5),
        make_header_textbox("p5_hdr_txt", t5),
        make_page_navigator("p5_nav", t5),
        make_kpi_card("p5_kpi_1", t5, 28, 128, 452, 136, 2000, "Global GDP Latest ($T)", "GLOBAL GDP · LATEST", "2025 real output (countries)", t5["accent"]),
        make_kpi_card("p5_kpi_2", t5, 498, 128, 453, 136, 2100, "Global GHG per Capita Latest", "GHG PER CAPITA · GLOBAL", "t CO2e per person (ratio of sums)", t5["accent2"]),
        make_kpi_card("p5_kpi_3", t5, 969, 128, 453, 136, 2200, "Global Carbon Intensity (kg/$)", "CARBON INTENSITY · GLOBAL", "kg CO2e per $1 real GDP", "#34d399"),
        make_kpi_card("p5_kpi_4", t5, 1440, 128, 452, 136, 2300, "Sinks vs Emitters KPI", "LAND-USE CO2 · 2015–2024", "Net sinks vs net deforestation", "#f5c451", value_size=22),
        make_chart(
            "p5_c1_gdp_ghg", t5, "scatterChart", 28, 282, 923, 377, 3000,
            "Economic scale vs. emissions (latest year)",
            "Each point is a country · GDP ($) vs. Total GHG (Mt)",
            {
                "Category": {"projections": [proj_col("dim_locations", "location_name")]},
                "X": {"projections": [proj_measure("Measures_", "Total GDP", "GDP ($)")]},
                "Y": {"projections": [proj_measure("Measures_", "Economy GHG Emissions", "GHG Emissions (Mt)")]},
            },
            filters=[filter_country_only(), filter_year_range(2025, 2025, "dim_year"), filter_measure_not_blank("Total GDP")],
            objects={"dataPoint": [{"properties": {"fill": solid_color(t5["accent2"])}}]},
            show_legend=False,
            show_x_title=True,
            x_title="Real GDP ($)",
            show_y_title=True,
            y_title="Total GHG Emissions (Mt)",
        ),
        make_chart(
            "p5_c2_percap_top10", t5, "clusteredBarChart", 969, 282, 923, 377, 3100,
            "Highest per-capita emitters · 2025 (Top 10)",
            "t CO2e per person · Ratio-of-sums national metric",
            {
                "Category": {"projections": [proj_col("dim_locations", "location_name")]},
                "Y": {"projections": [proj_measure("Measures_", "Per Capita GHG 2025", "t CO2e / person")]},
            },
            sort_def={"sort": [{"field": field_measure("Measures_", "Per Capita GHG 2025"), "direction": "Descending"}]},
            filters=[filter_country_only(), filter_measure_lte("Per Capita Rank Latest", 10)],
            objects={"dataPoint": [{"properties": {"fill": solid_color("#fbbf24")}}]},
            show_legend=False,
        ),
        make_chart(
            "p5_c3_intensity_trend", t5, "lineChart", 28, 677, 923, 377, 3200,
            "Global carbon intensity of GDP, 1990–2025",
            "kg CO2e per $1 GDP · True ratio of global sums (decoupling slope)",
            {
                "Category": {"projections": [proj_col("dim_year", "year")]},
                "Y": {"projections": [proj_measure("Measures_", "GHG Emissions per GDP", "Carbon Intensity (kg/$)")]},
            },
            sort_def={"sort": [{"field": field_col("dim_year", "year"), "direction": "Ascending"}]},
            filters=[filter_year_range(1990, 2025, "dim_year"), filter_measure_not_blank("GHG Emissions per GDP")],
            objects={
                "lineStyles": [{"properties": {"strokeWidth": lit("3D"), "lineChartType": lit("'linear'")}}],
                "dataPoint": [{"properties": {"fill": solid_color(t5["accent"])}}],
            },
            show_legend=False,
            show_y_title=True,
            y_title="kg CO₂e / $1 GDP",
        ),
        make_chart(
            "p5_c4_lulucf", t5, "clusteredBarChart", 969, 677, 923, 377, 3300,
            "Land-use CO2 balance: Top 8 emitters vs. Top 8 sinks (2015–2024 Avg)",
            "Red = net land-use emitters (Tg C/yr) · Green = net forest sinks (Tg C/yr)",
            {
                "Category": {"projections": [proj_col("dim_locations", "location_name")]},
                "Y": {"projections": [proj_measure("Measures_", "LULUCF Mean 2015-2024 (Tg C)", "Mean LULUCF (Tg C/yr)")]},
            },
            sort_def={"sort": [{"field": field_measure("Measures_", "LULUCF Mean 2015-2024 (Tg C)"), "direction": "Descending"}]},
            filters=[filter_country_only(), filter_measure_eq("LULUCF Top/Bottom 8 Flag", 1)],
            objects={
                "dataPoint": [{"properties": {"fill": {"solid": {"color": {"expr": field_measure("Measures_", "LULUCF Bar Color")}}}}}]
            },
            show_legend=False,
        ),
    ]
    write_new_page(pages_dir, p5_id, "Growth & LULUCF", t5, p5_visuals)

    # ------------------------------------------------------------------
    # PAGE 6: Energy Transition (Theme: onedark p10)
    # ------------------------------------------------------------------
    t6 = THEMES["onedark"]
    p6_visuals = [
        make_header_shape("p6_hdr_bg", t6),
        make_header_textbox("p6_hdr_txt", t6),
        make_page_navigator("p6_nav", t6),
        make_kpi_card("p6_kpi_1", t6, 28, 128, 452, 136, 2000, "World Grid CI 2023", "GRID INTENSITY · 2023", "-8.4% since 2000 (world g CO2/kWh)", t6["accent"]),
        make_kpi_card("p6_kpi_2", t6, 498, 128, 453, 136, 2100, "Clean Tier Gap Ratio", "CLEAN TIER GAP · 2023", "Low-clean vs clean-leader intensity", "#34d399"),
        make_kpi_card("p6_kpi_3", t6, 969, 128, 453, 136, 2200, "World Solar + Wind Share 2023 %", "SOLAR + WIND SHARE · 2023", "Up from 0.2% in 2000", "#34d399"),
        make_kpi_card("p6_kpi_4", t6, 1440, 128, 452, 136, 2300, "World Solar + Wind Multiple vs 2000", "SOLAR + WIND SURGE · 2000–2023", "63.8× growth multiple (Coal Tier Gap: 1.4×)", "#f5c451"),
        make_chart(
            "p6_c1_scatter", t6, "scatterChart", 28, 282, 1120, 377, 3000,
            "Electricity per person vs. grid carbon intensity (2023)",
            "Each dot is a country · Egypt sits at 571.3 g/kWh (+93% demand growth since 2000)",
            {
                "Category": {"projections": [proj_col("dim_locations", "location_name")]},
                "X": {"projections": [proj_measure("Measures_", "Country Elec per Person 2023", "Electricity per Person (kWh)")]},
                "Y": {"projections": [proj_measure("Measures_", "Country Grid CI 2023", "Grid CI (g/kWh)")]},
            },
            filters=[filter_country_only(), filter_measure_not_blank("Country Grid CI 2023")],
            objects={
                "markers": [{"properties": {"transparency": lit("45D")}}],
                "dataPoint": [{"properties": {"fill": solid_color(t6["accent"])}}],
            },
            show_legend=False,
            show_x_title=True,
            x_title="Electricity per Person (kWh)",
            show_y_title=True,
            y_title="Grid Carbon Intensity (g CO₂/kWh)",
        ),
        make_chart(
            "p6_c2_coal_tier", t6, "clusteredBarChart", 1166, 282, 726, 377, 3100,
            "Grid carbon intensity by coal tier, 2023",
            "High-coal grids average 583.5 g/kWh; oil/gas 0%-coal grids keep Low Coal at 416.1",
            {
                "Category": {"projections": [proj_col("fact_country_energy", "coal_tier")]},
                "Y": {"projections": [proj_measure("Measures_", "Tier Grid CI 2023", "Avg Grid CI (g/kWh)")]},
            },
            sort_def={"sort": [{"field": field_measure("Measures_", "Tier Grid CI 2023"), "direction": "Descending"}]},
            filters=[filter_country_only(), filter_col_in("fact_country_energy", "coal_tier", ["High Coal (>30%)", "Moderate Coal (5-30%)", "Low Coal (<5%)"])],
            objects={
                "dataPoint": [
                    scope_datapoint("fact_country_energy", "coal_tier", "High Coal (>30%)", "#f87171"),
                    scope_datapoint("fact_country_energy", "coal_tier", "Moderate Coal (5-30%)", "#e5c07b"),
                    scope_datapoint("fact_country_energy", "coal_tier", "Low Coal (<5%)", "#34d399"),
                ]
            },
            show_legend=False,
        ),
        make_chart(
            "p6_c3_clean_tier", t6, "clusteredBarChart", 28, 677, 620, 377, 3200,
            "Grid carbon intensity by clean-energy tier, 2023",
            "Clean leaders (>50%) average 168.7 vs 667.4 g/kWh for low-clean (<20%)",
            {
                "Category": {"projections": [proj_col("fact_country_energy", "clean_energy_tier")]},
                "Y": {"projections": [proj_measure("Measures_", "Tier Grid CI 2023", "Avg Grid CI (g/kWh)")]},
            },
            sort_def={"sort": [{"field": field_measure("Measures_", "Tier Grid CI 2023"), "direction": "Descending"}]},
            filters=[filter_country_only(), filter_col_in("fact_country_energy", "clean_energy_tier", ["Low Clean (<20%)", "Moderate Clean (20-50%)", "Clean Leader (>50%)"])],
            objects={
                "dataPoint": [
                    scope_datapoint("fact_country_energy", "clean_energy_tier", "Low Clean (<20%)", "#f87171"),
                    scope_datapoint("fact_country_energy", "clean_energy_tier", "Moderate Clean (20-50%)", "#e5c07b"),
                    scope_datapoint("fact_country_energy", "clean_energy_tier", "Clean Leader (>50%)", "#34d399"),
                ]
            },
            show_legend=False,
        ),
        make_chart(
            "p6_c4_world_mix", t6, "lineChart", 666, 677, 1226, 377, 3300,
            "World electricity mix, 2000–2023 (%)",
            "Coal (#f87171) eased from 38% to 35% while Solar + Wind (#34d399) climbed to 13.4%",
            {
                "Category": {"projections": [proj_col("dim_year", "year")]},
                "Y": {
                    "projections": [
                        proj_measure("Measures_", "World Coal Share %", "Coal"),
                        proj_measure("Measures_", "World Gas Share %", "Gas"),
                        proj_measure("Measures_", "World Solar + Wind Share %", "Solar + Wind"),
                        proj_measure("Measures_", "World Nuclear Share %", "Nuclear"),
                    ]
                },
            },
            sort_def={"sort": [{"field": field_col("dim_year", "year"), "direction": "Ascending"}]},
            filters=[filter_year_range(2000, 2023, "dim_year")],
            objects={
                "lineStyles": [{"properties": {"strokeWidth": lit("3D"), "lineChartType": lit("'linear'")}}],
                "seriesLabels": [{"properties": {"show": lit("true"), "fontSize": lit("11D"), "bold": lit("true"), "enableBackground": lit("false"), "fontColor": solid_color(t6["text"])}}],
                "labels": [{"properties": {"show": lit("false")}}],
                "dataPoint": [
                    {"properties": {"fill": solid_color("#f87171")}, "selector": {"metadata": "Measures_.World Coal Share %"}},
                    {"properties": {"fill": solid_color("#e5c07b")}, "selector": {"metadata": "Measures_.World Gas Share %"}},
                    {"properties": {"fill": solid_color("#34d399")}, "selector": {"metadata": "Measures_.World Solar + Wind Share %"}},
                    {"properties": {"fill": solid_color("#56b6c2")}, "selector": {"metadata": "Measures_.World Nuclear Share %"}},
                ],
            },
            show_legend=True,
            show_y_title=True,
            y_title="% of World Electricity",
        ),
    ]
    write_new_page(pages_dir, p6_id, "Energy Transition", t6, p6_visuals)

    # ------------------------------------------------------------------
    # PAGE 7: Egypt Spotlight (Theme: nile p11)
    # ------------------------------------------------------------------
    t7 = THEMES["nile"]
    p7_visuals = [
        make_header_shape("p7_hdr_bg", t7),
        make_header_textbox("p7_hdr_txt", t7),
        make_page_navigator("p7_nav", t7),
        make_kpi_card("p7_kpi_1", t7, 28, 128, 452, 136, 2000, "Egypt GHG 2025 (Mt)", "EGYPT · GHG EMISSIONS · 2025", "+2.24% YoY · 0.72% global total (0.74% nations)", t7["accent"]),
        make_kpi_card("p7_kpi_2", t7, 498, 128, 453, 136, 2100, "Egypt Global Rank 2025", "EGYPT · GLOBAL RANK · 2025", "#2 Africa · #5 MENA · #28 cumulative", t7["accent"]),
        make_kpi_card("p7_kpi_3", t7, 969, 128, 453, 136, 2200, "Egypt Growth Since 1970 %", "EGYPT · GROWTH SINCE 1970", "From 59.05 Mt in 1970 to 390.9 Mt", "#f87171"),
        make_kpi_card("p7_kpi_4", t7, 1440, 128, 452, 136, 2300, "Egypt Grid CI 2023", "EGYPT · POWER GRID CI · 2023", "0% coal · 88.3% fossil vs 483.2 world avg", t7["accent2"]),
        make_chart(
            "p7_c1_sector_share", t7, "clusteredBarChart", 28, 282, 923, 345, 3000,
            "Egypt emissions by sector · 2025 (% share)",
            "Gold = top surging sectors · Sky = mid tier · Emerald = declining sectors",
            {
                "Category": {"projections": [proj_col("Sector Categories", "Sector")]},
                "Y": {"projections": [proj_measure("Measures_", "Egypt Sector Share 2025 %", "2025 Share %")]},
            },
            sort_def={"sort": [{"field": field_measure("Measures_", "Egypt Sector Share 2025 %"), "direction": "Descending"}]},
            objects={
                "dataPoint": [
                    scope_datapoint("Sector Categories", "Sector", "Power Generation", "#f5c451"),
                    scope_datapoint("Sector Categories", "Sector", "Transport", "#f5c451"),
                    scope_datapoint("Sector Categories", "Sector", "Industrial Processes", "#f5c451"),
                    scope_datapoint("Sector Categories", "Sector", "Industry Combustion", "#60a5fa"),
                    scope_datapoint("Sector Categories", "Sector", "Fuel Production", "#60a5fa"),
                    scope_datapoint("Sector Categories", "Sector", "Waste", "#60a5fa"),
                    scope_datapoint("Sector Categories", "Sector", "Agriculture", "#34d399"),
                    scope_datapoint("Sector Categories", "Sector", "Buildings", "#34d399"),
                ]
            },
            show_legend=False,
        ),
        make_chart(
            "p7_c2_sector_growth", t7, "clusteredBarChart", 969, 282, 923, 345, 3100,
            "Sector emissions growth · 2005–2025 (% change)",
            "Transport (+134.0%), Industrial Processes (+80.5%), Power (+69.8%) vs Buildings & Agriculture cuts",
            {
                "Category": {"projections": [proj_col("Sector Categories", "Sector")]},
                "Y": {"projections": [proj_measure("Measures_", "Egypt Sector Growth 2005-2025 %", "2005–2025 Change %")]},
            },
            sort_def={"sort": [{"field": field_measure("Measures_", "Egypt Sector Growth 2005-2025 %"), "direction": "Descending"}]},
            objects={
                "dataPoint": [
                    scope_datapoint("Sector Categories", "Sector", "Transport", "#f87171"),
                    scope_datapoint("Sector Categories", "Sector", "Industrial Processes", "#f87171"),
                    scope_datapoint("Sector Categories", "Sector", "Power Generation", "#f87171"),
                    scope_datapoint("Sector Categories", "Sector", "Industry Combustion", "#f87171"),
                    scope_datapoint("Sector Categories", "Sector", "Waste", "#f87171"),
                    scope_datapoint("Sector Categories", "Sector", "Fuel Production", "#f87171"),
                    scope_datapoint("Sector Categories", "Sector", "Buildings", "#34d399"),
                    scope_datapoint("Sector Categories", "Sector", "Agriculture", "#34d399"),
                ]
            },
            show_legend=False,
        ),
        make_chart(
            "p7_c3_power_mix", t7, "lineStackedColumnComboChart", 28, 645, 1864, 409, 3200,
            "Egypt's electricity mix, 2000–2023 & grid carbon intensity (g CO2/kWh)",
            "Fossil base (Gas #a1823c + Oil #c94a52 = 88.3%) at bottom, clean sources on top, crisp Grid CI line (571.3 vs 483.2 world avg)",
            {
                "Category": {"projections": [proj_col("dim_year", "year")]},
                "Y": {
                    "projections": [
                        proj_measure("Measures_", "Egypt Natural Gas Elec %", "Natural Gas"),
                        proj_measure("Measures_", "Egypt Oil Elec %", "Oil"),
                        proj_measure("Measures_", "Egypt Hydro Elec %", "Hydro"),
                        proj_measure("Measures_", "Egypt Wind Elec %", "Wind"),
                        proj_measure("Measures_", "Egypt Solar Elec %", "Solar"),
                    ]
                },
                "Y2": {"projections": [proj_measure("Measures_", "Egypt Grid CI Trend", "Grid CI (g/kWh)")]},
            },
            sort_def={"sort": [{"field": field_col("dim_year", "year"), "direction": "Ascending"}]},
            filters=[filter_year_range(2000, 2023, "dim_year")],
            objects={
                "labels": [{"properties": {"show": lit("false")}}],
                "valueAxis": [
                    {
                        "properties": {
                            **axis_style(t7, show_title=True, title_text="Electricity Mix Share", gridlines=True),
                            "secShow": lit("true"),
                            "secStart": lit("450D"),
                            "secEnd": lit("610D"),
                            "secLabelColor": solid_color(t7["accent"]),
                            "secShowAxisTitle": lit("true"),
                            "secTitleText": lit("'Grid CI (g CO₂/kWh)'"),
                            "secTitleColor": solid_color(t7["accent"]),
                        }
                    }
                ],
                "lineStyles": [{"properties": {"strokeWidth": lit("3D"), "lineChartType": lit("'linear'"), "showMarker": lit("true")}}],
                "dataPoint": [
                    {"properties": {"fill": solid_color("#a1823c")}, "selector": {"metadata": "Measures_.Egypt Natural Gas Elec %"}},
                    {"properties": {"fill": solid_color("#c94a52")}, "selector": {"metadata": "Measures_.Egypt Oil Elec %"}},
                    {"properties": {"fill": solid_color("#38bdf8")}, "selector": {"metadata": "Measures_.Egypt Hydro Elec %"}},
                    {"properties": {"fill": solid_color("#2dd4bf")}, "selector": {"metadata": "Measures_.Egypt Wind Elec %"}},
                    {"properties": {"fill": solid_color("#34d399")}, "selector": {"metadata": "Measures_.Egypt Solar Elec %"}},
                    {"properties": {"fill": solid_color("#f8fafc")}, "selector": {"metadata": "Measures_.Egypt Grid CI Trend"}},
                ],
            },
            show_legend=True,
        ),
    ]
    write_new_page(pages_dir, p7_id, "Egypt Spotlight", t7, p7_visuals)

    pages_json_path = os.path.join(pages_dir, "pages.json")
    pj = json.load(open(pages_json_path, encoding="utf-8"))
    pj["pageOrder"] = [
        "31a061fa36a1b0d382e1",
        "74b2d3f92b15ed697590",
        "961307d1ff52bc5ab72c",
        "c0632fdaf2581406578d",
        p5_id,
        p6_id,
        p7_id,
    ]
    pj["activePageName"] = "31a061fa36a1b0d382e1"
    open(pages_json_path, "w", encoding="utf-8").write(json.dumps(pj, indent=2))


def main() -> None:
    if os.path.exists(DST_DIR):
        shutil.rmtree(DST_DIR)
    shutil.copytree(SRC_DIR, DST_DIR)

    # Remove stale localSettings / cache.abf copied from source so Power BI builds clean model cache from TMDL
    for stale in (
        os.path.join(DST_DIR, "final2.SemanticModel", ".pbi", "cache.abf"),
        os.path.join(DST_DIR, "final2.SemanticModel", ".pbi", "localSettings.json"),
        os.path.join(DST_DIR, "final2.Report", ".pbi", "localSettings.json"),
    ):
        if os.path.exists(stale):
            os.remove(stale)

    sm_def = os.path.join(DST_DIR, "final2.SemanticModel", "definition")
    rep_root = os.path.join(DST_DIR, "final2.Report")
    rep_def = os.path.join(rep_root, "definition")

    patch_semantic_model(sm_def)
    write_custom_dark_theme(rep_root)
    repair_existing_pages(rep_def)
    build_new_pages(rep_def)
    print("Successfully built 7-page PowerBI_Climate_Observatory at:", DST_DIR)


if __name__ == "__main__":
    main()
