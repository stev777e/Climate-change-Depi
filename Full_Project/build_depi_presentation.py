"""Build the 12-slide 16:9 DEPI Graduation Project PowerPoint presentation."""

import os
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

WORKSPACE = r"c:\Users\Steven\Desktop\Full_Project\Full Project"
UPLOAD_DIR = (
    r"C:\Users\Steven\.gemini\antigravity\brain"
    r"\037dd4dc-7ce3-41c9-ba55-665fb5801e57\.user_uploaded"
)
ASSETS_DIR = os.path.join(WORKSPACE, "slide_assets")
PPTX_OUT = os.path.join(WORKSPACE, "DEPI_Climate_Analytics_Presentation.pptx")
ROADMAP_PNG = os.path.join(WORKSPACE, "DEPI_Climate_Analytics_Roadmap_16x9.png")

SLIDE_W_IN = 13.333
SLIDE_H_IN = 7.5

# Executive Light DEPI Color Palette
C_BG = RGBColor(0xF8, 0xFA, 0xFC)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_SOFT = RGBColor(0xF1, 0xF5, 0xF9)
C_DARK_FRAME = RGBColor(0x0F, 0x17, 0x2A)
C_CODE_BG = RGBColor(0x11, 0x18, 0x27)
C_INK = RGBColor(0x0F, 0x17, 0x2A)
C_BODY = RGBColor(0x33, 0x41, 0x55)
C_MUTED = RGBColor(0x64, 0x74, 0x8B)
C_LINE = RGBColor(0xE2, 0xE8, 0xF0)

C_BLUE = RGBColor(0x1D, 0x4E, 0xD8)
C_BLUE_SOFT = RGBColor(0xEF, 0xF6, 0xFF)
C_BLUE_BD = RGBColor(0xBF, 0xDB, 0xFE)

C_PURPLE = RGBColor(0x7C, 0x3A, 0xED)
C_PURPLE_SOFT = RGBColor(0xF5, 0xF3, 0xFF)

C_CYAN = RGBColor(0x08, 0x91, 0xB2)
C_CYAN_SOFT = RGBColor(0xEC, 0xFE, 0xFF)

C_ORANGE = RGBColor(0xEA, 0x58, 0x0C)
C_ORANGE_SOFT = RGBColor(0xFF, 0xF7, 0xED)

C_GREEN = RGBColor(0x05, 0x96, 0x69)
C_GREEN_SOFT = RGBColor(0xEC, 0xFD, 0xF5)

C_RED = RGBColor(0xDC, 0x26, 0x26)
C_RED_SOFT = RGBColor(0xFE, 0xF2, 0xF2)

FONT_MAIN = "Segoe UI"
FONT_CODE = "Consolas"


def crop_screenshots() -> dict:
    """Crop browser chrome, worksheet tabs, and Workbench sidebars cleanly."""
    os.makedirs(ASSETS_DIR, exist_ok=True)
    specs = {
        "sql_eer": ("media_1795978307361_314464f1.jpg", (36, 106, 825, 608)),
        "tableau_who": ("media_1795978213039_5a947475.jpg", (0, 0, 1024, 554)),
        "tableau_what": ("media_1795978213037_f791ebe4.jpg", (0, 0, 1024, 554)),
        "python_globe": ("media_1795978301075_f1172e84.jpg", (0, 92, 1024, 640)),
        "python_egypt": ("media_1795978345410_3e658e51.jpg", (0, 92, 1024, 640)),
    }
    out_paths = {}
    for key, (fname, box) in specs.items():
        src = os.path.join(UPLOAD_DIR, fname)
        dst = os.path.join(ASSETS_DIR, f"{key}.png")
        with Image.open(src) as im:
            cropped = im.crop(box)
            if key == "sql_eer":
                clean_grid = cropped.crop((670, 360, 789, 422))
                cropped.paste(clean_grid, (670, 440))
            cropped.save(dst, format="PNG")
            out_paths[key] = (dst, cropped.size)
    hero_path = os.path.join(ASSETS_DIR, "slide1_hero.png")
    if os.path.exists(hero_path):
        with Image.open(hero_path) as im:
            out_paths["slide1_hero"] = (hero_path, im.size)
    if os.path.exists(ROADMAP_PNG):
        with Image.open(ROADMAP_PNG) as im:
            out_paths["roadmap"] = (ROADMAP_PNG, im.size)
    return out_paths


def set_slide_bg(slide, color=C_BG):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_notes(slide, text: str):
    notes = slide.notes_slide
    tf = notes.notes_text_frame
    tf.text = text.strip()


def add_rect(
    slide, x, y, w, h, fill_color=C_WHITE, line_color=C_LINE,
    line_pt=1.2, rounded=True, corner_adj=0.06, dashed=False
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.shadow.inherit = False
    if rounded and hasattr(shp, "adjustments") and len(shp.adjustments) > 0:
        shp.adjustments[0] = corner_adj
    if fill_color is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill_color
    if line_color is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line_color
        shp.line.width = Pt(line_pt)
        if dashed:
            shp.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    return shp


def add_textbox(
    slide, x, y, w, h, text="", font_size=14, bold=False, color=C_INK,
    align=PP_ALIGN.LEFT, font_name=FONT_MAIN, anchor=MSO_ANCHOR.TOP,
    hyperlink=None
):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = font_name
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    if hyperlink:
        run.hyperlink.address = hyperlink
    return tb


def add_bullets(
    slide, x, y, w, h, items, font_size=13.5, space_after=8, text_color=C_BODY
):
    """Add formatted bold-lead bullets inside a text box."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.18
        r_dot = p.add_run()
        r_dot.text = "▪  "
        r_dot.font.name = FONT_MAIN
        r_dot.font.size = Pt(font_size)
        r_dot.font.bold = True
        r_dot.font.color.rgb = C_BLUE

        if lead:
            r_lead = p.add_run()
            r_lead.text = lead + " "
            r_lead.font.name = FONT_MAIN
            r_lead.font.size = Pt(font_size)
            r_lead.font.bold = True
            r_lead.font.color.rgb = C_INK

        r_body = p.add_run()
        r_body.text = body
        r_body.font.name = FONT_MAIN
        r_body.font.size = Pt(font_size)
        r_body.font.bold = False
        r_body.font.color.rgb = text_color
    return tb


def add_chrome(slide, slide_num, total_slides, kicker, title, accent=C_BLUE):
    """Consistent conference slide header & compact footer."""
    set_slide_bg(slide, C_BG)
    # Top 4px color accent strip
    add_rect(slide, 0, 0, SLIDE_W_IN, 0.06, fill_color=accent, line_color=None, rounded=False)

    # DEPI top-right pill
    pill = add_rect(
        slide, 10.15, 0.24, 2.72, 0.36, fill_color=C_BLUE_SOFT,
        line_color=C_BLUE_BD, line_pt=1.0, corner_adj=0.45
    )
    pill.text_frame.word_wrap = False
    p = pill.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = "DEPI · Professional Data Analytics"
    r.font.name = FONT_MAIN
    r.font.size = Pt(10.5)
    r.font.bold = True
    r.font.color.rgb = C_BLUE

    add_textbox(slide, 0.55, 0.20, 8.8, 0.26, kicker.upper(), font_size=10.5, bold=True, color=accent)
    add_textbox(slide, 0.55, 0.44, 9.4, 0.48, title, font_size=24, bold=True, color=C_INK)
    add_rect(slide, 0.55, 0.96, 12.32, 0.02, fill_color=C_LINE, line_color=None, rounded=False)

    # Footer
    add_textbox(
        slide, 0.55, 7.14, 9.5, 0.26,
        "Global Climate Change & Energy Transition Analytics Observatory  |  Instructor: Dr. Amal Mahmoud",
        font_size=9.5, bold=False, color=C_MUTED
    )
    add_textbox(
        slide, 11.4, 7.14, 1.48, 0.26,
        f"{slide_num} / {total_slides}", font_size=10, bold=True, color=C_MUTED, align=PP_ALIGN.RIGHT
    )


def fit_image_framed(
    slide, img_path, img_size, box_x, box_y, box_w, box_h,
    frame_color=C_DARK_FRAME, border_color=C_LINE, pad=0.08, caption=None
):
    """Place an image inside a rounded card preserving exact aspect ratio."""
    add_rect(
        slide, box_x, box_y, box_w, box_h, fill_color=frame_color,
        line_color=border_color, line_pt=1.4, rounded=True, corner_adj=0.03
    )
    cap_h = 0.28 if caption else 0.0
    avail_w = box_w - 2 * pad
    avail_h = box_h - 2 * pad - cap_h
    iw, ih = img_size
    scale = min(avail_w / iw, avail_h / ih)
    draw_w = iw * scale
    draw_h = ih * scale
    draw_x = box_x + (box_w - draw_w) / 2.0
    draw_y = box_y + pad + (avail_h - draw_h) / 2.0
    slide.shapes.add_picture(img_path, Inches(draw_x), Inches(draw_y), Inches(draw_w), Inches(draw_h))
    if caption:
        cap_color = RGBColor(0xCB, 0xD5, 0xE1) if frame_color == C_DARK_FRAME else C_MUTED
        add_textbox(
            slide, box_x + 0.14, box_y + box_h - 0.30, box_w - 0.28, 0.24,
            caption, font_size=9.5, bold=False, color=cap_color, align=PP_ALIGN.CENTER
        )


def add_badge_pill(slide, x, y, w, h, text, fill_c, text_c, line_c=None, font_size=11):
    shp = add_rect(slide, x, y, w, h, fill_color=fill_c, line_color=line_c, line_pt=1.0, corner_adj=0.45)
    tf = shp.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT_MAIN
    r.font.size = Pt(font_size)
    r.font.bold = True
    r.font.color.rgb = text_c
    return shp


def build_deck(assets: dict):
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W_IN)
    prs.slide_height = Inches(SLIDE_H_IN)
    blank = prs.slide_layouts[6]
    total_slides = 12

    # ------------------------------------------------------------------
    # SLIDE 1: TITLE SLIDE
    # ------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, C_BG)
    add_rect(s1, 0, 0, SLIDE_W_IN, 0.08, fill_color=C_BLUE, line_color=None, rounded=False)

    # DEPI Header Strip (~8% slide height)
    add_rect(s1, 0.55, 0.26, 0.62, 0.56, fill_color=C_BLUE_SOFT, line_color=C_BLUE_BD, line_pt=1.5, corner_adj=0.22)
    add_textbox(s1, 0.55, 0.34, 0.62, 0.40, "DEPI", font_size=14, bold=True, color=C_BLUE, align=PP_ALIGN.CENTER)
    add_textbox(s1, 1.30, 0.26, 4.8, 0.28, "Digital Egypt Pioneers Initiative (DEPI)", font_size=14, bold=True, color=C_INK)
    add_textbox(s1, 1.30, 0.53, 4.8, 0.24, "Track: Professional Data Analytics  ·  Graduation Project", font_size=11.5, bold=True, color=C_BLUE)
    add_badge_pill(s1, 9.55, 0.34, 3.25, 0.40, "Instructor: Dr. Amal Mahmoud", C_PURPLE_SOFT, C_PURPLE, C_PURPLE, font_size=12)

    # Left Hero Copy
    add_badge_pill(s1, 0.55, 1.35, 3.25, 0.36, "CLIMATE & ENERGY OBSERVATORY", C_CYAN_SOFT, C_CYAN, C_CYAN, font_size=10.5)
    add_textbox(
        s1, 0.55, 1.85, 6.35, 1.85,
        "Global Climate Change &\nEnergy Transition\nAnalytics Observatory",
        font_size=36, bold=True, color=C_INK
    )
    add_textbox(
        s1, 0.55, 3.82, 6.25, 0.90,
        "End-to-End 4-Track Climate Data Pipeline, Kimball Galaxy Warehouse (MySQL 8.0) & Multi-Platform BI Suite with an Egypt (EGY) Deep Dive.",
        font_size=15, bold=False, color=C_BODY
    )

    # 4 KPI Summary Tiles
    kpis = [
        ("1850–2026", "Time Horizon", C_BLUE),
        ("61,787", "Warehouse Rows", C_PURPLE),
        ("208+", "Nations Tracked", C_CYAN),
        ("Egypt", "EGY Spotlight", C_GREEN),
    ]
    for i, (val, lbl, col) in enumerate(kpis):
        kx = 0.55 + i * 1.58
        add_rect(s1, kx, 5.05, 1.46, 1.05, fill_color=C_WHITE, line_color=C_LINE, line_pt=1.3, corner_adj=0.12)
        add_rect(s1, kx, 5.05, 1.46, 0.06, fill_color=col, line_color=None, rounded=False)
        add_textbox(s1, kx + 0.06, 5.24, 1.34, 0.38, val, font_size=17, bold=True, color=col, align=PP_ALIGN.CENTER)
        add_textbox(s1, kx + 0.06, 5.66, 1.34, 0.30, lbl, font_size=10.5, bold=True, color=C_MUTED, align=PP_ALIGN.CENTER)

    add_textbox(
        s1, 0.55, 6.58, 6.35, 0.34,
        "Stack: Python (Pandas · NumPy · SciPy)  ·  MySQL 8.0  ·  Tableau  ·  Power BI",
        font_size=11.0, bold=True, color=C_MUTED
    )

    # Right Hero Visual (Executive 3D Keynote Illustration)
    hero_key = "slide1_hero" if "slide1_hero" in assets else "python_globe"
    h_path, h_size = assets[hero_key]
    fit_image_framed(
        s1, h_path, h_size, 7.05, 1.48, 5.75, 4.66,
        frame_color=RGBColor(0x0B, 0x16, 0x2C), border_color=C_BLUE_BD, pad=0.08,
        caption="Global Climate Telemetry · Clean Energy Transition · Warehouse Intelligence"
    )

    add_notes(s1, """Good [morning/afternoon] everyone, and thank you to our supervisor, Dr. Amal Mahmoud, and the Digital Egypt Pioneers Initiative committee for being here today. We are excited to present our Team 4 graduation project: the Global Climate Change & Energy Transition Analytics Observatory. Over the past few weeks, our team built a complete end-to-end analytics pipeline—from cleaning four raw, multi-century climate and energy datasets in Python, to engineering a normalized Kimball Galaxy Data Warehouse in MySQL 8.0, all the way to executive BI dashboards in Tableau, Power BI, and an interactive 11-page 3D web observatory—including a dedicated deep dive into Egypt's emissions and power grid transition.""")

    # ------------------------------------------------------------------
    # SLIDE 2: MEET THE TEAM (ENTIRE SLIDE FOR TEAM NAMES & GITHUB LINKS)
    # ------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    add_chrome(s2, 2, total_slides, "Team 4 · Contributors & GitHub", "Meet the Team", C_PURPLE)

    team_slots = [
        ("01", "Steven Maged Kassed", "Track A · Climate & Forcing", "stev777e", "https://github.com/stev777e", C_BLUE, C_BLUE_SOFT),
        ("02", "Amr Ahmed Mahmoud", "Track 2 · EDGAR Inventory", "amrabdelgyd", "https://github.com/amrabdelgyd", C_PURPLE, C_PURPLE_SOFT),
        ("03", "Mahmoud Hafez Abdel Fattah", "Track B · Macro & LULUCF", "Astroz8", "https://github.com/Astroz8", C_CYAN, C_CYAN_SOFT),
        ("04", "Ahmed Mahmoud Ahmed", "Track 4 · OWID Energy Mix", "ahmedmahmoudalkomya", "https://github.com/ahmedmahmoudalkomya", C_GREEN, C_GREEN_SOFT),
    ]
    for i, (num, full_name, role_lbl, gh_user, gh_url, col, soft) in enumerate(team_slots):
        cx = 0.55 + i * 3.12
        add_rect(s2, cx, 1.28, 2.94, 4.62, fill_color=C_WHITE, line_color=C_LINE, line_pt=1.3, corner_adj=0.06)
        add_rect(s2, cx, 1.28, 2.94, 0.08, fill_color=col, line_color=None, rounded=False)

        av = s2.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx + 0.92), Inches(1.56), Inches(1.10), Inches(1.10))
        av.shadow.inherit = False
        av.fill.solid()
        av.fill.fore_color.rgb = soft
        av.line.color.rgb = col
        av.line.width = Pt(2)
        add_textbox(s2, cx + 0.92, 1.88, 1.10, 0.44, num, font_size=22, bold=True, color=col, align=PP_ALIGN.CENTER)

        add_textbox(s2, cx + 0.14, 2.82, 2.66, 0.62, full_name, font_size=14.8, bold=True, color=C_INK, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_badge_pill(s2, cx + 0.20, 3.54, 2.54, 0.36, role_lbl, soft, col, font_size=10.5)

        add_rect(s2, cx + 0.16, 4.18, 2.62, 1.44, fill_color=C_SOFT, line_color=C_LINE, line_pt=1.0, corner_adj=0.12)
        add_textbox(s2, cx + 0.20, 4.30, 2.54, 0.26, "GitHub Profile", font_size=10.5, bold=True, color=C_MUTED, align=PP_ALIGN.CENTER)
        add_textbox(
            s2, cx + 0.18, 4.66, 2.58, 0.72,
            f"github.com/\n{gh_user}", font_size=11.0, bold=True, color=col, align=PP_ALIGN.CENTER,
            hyperlink=gh_url
        )

    main_repo = "https://github.com/stev777e/Climate-change-Depi"
    add_rect(s2, 0.55, 6.14, 12.25, 0.70, fill_color=C_BLUE_SOFT, line_color=C_BLUE_BD, line_pt=1.2, corner_adj=0.18)
    add_textbox(
        s2, 0.75, 6.26, 11.85, 0.44,
        f"Main Project Repository:  {main_repo}   ·   Team 4 (DEPI)",
        font_size=13.0, bold=True, color=C_BLUE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
        hyperlink=main_repo
    )

    add_notes(s2, """Behind this project is Team 4 of the Digital Egypt Pioneers Initiative, supervised by Dr. Amal Mahmoud. Starting from the left, Steven Maged Kassed led Track A global climate forcing and dashboard engineering; Amr Ahmed Mahmoud engineered Track 2 EDGAR greenhouse gas pipelines; Mahmoud Hafez Abdel Fattah built Track B macroeconomic decoupling and LULUCF integration; and Ahmed Mahmoud Ahmed developed Track 4 OWID clean electricity modeling. Each member's clickable GitHub profile and our unified repository—Climate-change-Depi—are linked directly on this slide.""")

    # ------------------------------------------------------------------
    # SLIDE 3: MAIN OBJECTIVES
    # ------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    add_chrome(s3, 3, total_slides, "Project Scope & Problem Statement", "Main Objectives & Analytical Challenges", C_BLUE)

    # Left Column: The Problem
    add_rect(s3, 0.55, 1.22, 4.95, 5.65, fill_color=C_WHITE, line_color=C_LINE, line_pt=1.3, corner_adj=0.05)
    add_rect(s3, 0.55, 1.22, 4.95, 0.08, fill_color=C_RED, line_color=None, rounded=False)
    add_badge_pill(s3, 0.80, 1.48, 2.25, 0.34, "THE ANALYTICAL PROBLEM", C_RED_SOFT, C_RED, font_size=10.5)
    add_textbox(s3, 0.80, 1.94, 4.45, 0.42, "Why Raw Climate Data Breaks BI", font_size=19, bold=True, color=C_INK)

    probs = [
        ("4 Incompatible Grains:", "Monthly global forcing, annual national GDP (from 1850), sector-gas inventories & post-2000 electricity mix cannot live in one flat table."),
        ("26× GDP Fan-Out Trap:", "Joining sector-level benchmark rows onto annual GDP inflates economic totals by up to 26×."),
        ("~2.0× Double-Counting:", "GLOBAL TOTAL (54.1 Gt) and 208 individual nations (52.8 Gt) sit in the same raw source files."),
        ("64%–87% Sparse NULL Bloat:", "Forcing 1850–2025 tables onto 2000–2023 grid metrics creates massive blank gaps in Power BI & Tableau."),
    ]
    add_bullets(s3, 0.80, 2.48, 4.45, 4.15, probs, font_size=13, space_after=14)

    # Right Column: 2x2 Objective Cards
    objs = [
        ("01 · UNIFY", "Unify 4 Multi-Century Tracks",
         "Consolidate atmospheric, EDGAR GHG, macroeconomic/LULUCF & OWID grid datasets spanning 1850–2026 under ISO-3 governance.",
         C_BLUE, C_BLUE_SOFT),
        ("02 · ENGINEER", "Build a Grain-Safe Galaxy DB",
         "Separate 1 conformed dimension from 5 native-grain fact tables in MySQL 8.0 to eliminate fan-out & double-counting permanently.",
         C_PURPLE, C_PURPLE_SOFT),
        ("03 · QUANTIFY", "Model Warming & Grid Drivers",
         "Measure multi-gas OLS sensitivity (CO₂–Temp r = +0.939), EKC economic decoupling & statistical coal-tier gaps.",
         C_ORANGE, C_ORANGE_SOFT),
        ("04 · DELIVER", "Empower Global & Egypt BI",
         "Ship governed Tableau, Power BI & 11-page 3D Globe dashboards with a 24-calc DAX/Tableau core and Egypt spotlight.",
         C_GREEN, C_GREEN_SOFT),
    ]
    for i, (tag, otitle, obody, col, soft) in enumerate(objs):
        col_i = i % 2
        row_i = i // 2
        ox = 5.78 + col_i * 3.58
        oy = 1.22 + row_i * 2.90
        add_rect(s3, ox, oy, 3.42, 2.74, fill_color=C_WHITE, line_color=C_LINE, line_pt=1.3, corner_adj=0.07)
        add_rect(s3, ox, oy, 3.42, 0.08, fill_color=col, line_color=None, rounded=False)
        add_badge_pill(s3, ox + 0.22, oy + 0.26, 1.55, 0.32, tag, soft, col, font_size=10.5)
        add_textbox(s3, ox + 0.22, oy + 0.72, 2.98, 0.40, otitle, font_size=14.8, bold=True, color=C_INK)
        add_textbox(s3, ox + 0.22, oy + 1.20, 2.98, 1.34, obody, font_size=12.5, color=C_BODY)

    add_notes(s3, """Before writing a single query, we defined the core analytical problem. Public climate data is notoriously fragmented across completely different grains and time windows: monthly global atmospheric readings, country-by-year GDP back to 1850, sector-by-gas inventories, and electricity data starting in 2000. If an analyst naively merges these into one flat spreadsheet, world aggregates double-count national totals, multi-sector rows cause up to 26-times fan-out on GDP, and mismatched years create up to 87% blank NULL cells. Our objective was fourfold: unify all four tracks cleanly, engineer a grain-safe warehouse that eliminates those traps by design, quantify the statistical drivers of warming and grid decarbonization, and turn those insights into executive BI dashboards—including a dedicated spotlight on Egypt.""")

    # ------------------------------------------------------------------
    # SLIDE 4: AGENDA & RESOURCES
    # ------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    add_chrome(s4, 4, total_slides, "Execution Plan & Inputs", "Pipeline Agenda & Data Resources", C_CYAN)

    # Top Section: 4-Phase Pipeline Agenda
    add_textbox(s4, 0.55, 1.12, 6.0, 0.32, "4-Phase Analytics & Warehouse Pipeline", font_size=15, bold=True, color=C_INK)
    phases = [
        ("PHASE 01", "Python", "Wide-to-long ETL, QA audits, statistical & ML modeling (240 cells)", C_BLUE, C_BLUE_SOFT),
        ("PHASE 02", "SQL (MySQL 8.0)", "Kimball Galaxy schema: 1 dim, 5 facts (61,787 rows) & 10 views", C_PURPLE, C_PURPLE_SOFT),
        ("PHASE 03", "Tableau", "Logical relationships, custom .tps theme & 6-story dashboards", C_CYAN, C_CYAN_SOFT),
        ("PHASE 04", "Power BI", "Conformed DimYear model, 24-calc DAX core & .json theme", C_ORANGE, C_ORANGE_SOFT),
    ]
    for i, (ph, pname, pdesc, col, soft) in enumerate(phases):
        px = 0.55 + i * 3.12
        add_rect(s4, px, 1.50, 2.90, 2.15, fill_color=C_WHITE, line_color=C_LINE, line_pt=1.3, corner_adj=0.08)
        add_rect(s4, px, 1.50, 2.90, 0.08, fill_color=col, line_color=None, rounded=False)
        add_badge_pill(s4, px + 0.20, 1.72, 1.15, 0.30, ph, soft, col, font_size=10)
        add_textbox(s4, px + 0.20, 2.12, 2.50, 0.36, pname, font_size=18, bold=True, color=C_INK)
        add_textbox(s4, px + 0.20, 2.54, 2.50, 0.96, pdesc, font_size=12, color=C_BODY)
        if i < 3:
            add_textbox(s4, px + 2.90, 2.35, 0.24, 0.40, "→", font_size=18, bold=True, color=C_MUTED, align=PP_ALIGN.CENTER)

    # Bottom Section: 4 Data Resource Cards
    add_textbox(s4, 0.55, 3.85, 6.0, 0.32, "Raw Data Resources Integrated (1850–2026)", font_size=15, bold=True, color=C_INK)
    sources = [
        ("Track A · Atmospheric", "1979–2026 (573 mos)",
         "track_a_monthly_global_\n  climate_1979_2026.csv\nch4_mm_gl.csv",
         "Global temp anomaly, CO₂ ppm, CH₄ ppb, N₂O ppb & CFC-12 ppt.", C_BLUE),
        ("Track 2 · EDGAR 2026", "1970–2025 (208 nations)",
         "EDGAR_2026_GHG_booklet_\n  2026.xlsx\nperson2_edgar_clean.csv",
         "Total GHG across 8 sectors & 4 gases plus GLOBAL, EU27, AIR & SEA.", C_PURPLE),
        ("Track B · Macro & LULUCF", "1850–2025 (40,492 rows)",
         "GDP / POPULATION.csv\nCO2 EMMISIONS BLUE.csv\nTOTAL EMISSIONS (*.csv)",
         "Real GDP (USD), population, per-capita / per-GDP intensity & BLUE sinks.", C_GREEN),
        ("Track 4 · OWID Energy", "2000–2023 (5,260 rows)",
         "owid-energy-data.csv\ncleaned_data.csv",
         "Electricity mix (coal, gas, oil, solar, wind, hydro, nuclear) & Grid CI.", C_ORANGE),
    ]
    for i, (stitle, sspan, sfiles, sdesc, col) in enumerate(sources):
        sx = 0.55 + i * 3.12
        add_rect(s4, sx, 4.24, 2.90, 2.66, fill_color=C_WHITE, line_color=C_LINE, line_pt=1.3, corner_adj=0.07)
        add_rect(s4, sx, 4.24, 2.90, 0.08, fill_color=col, line_color=None, rounded=False)
        add_textbox(s4, sx + 0.18, 4.40, 2.54, 0.30, stitle, font_size=14, bold=True, color=col)
        add_textbox(s4, sx + 0.18, 4.70, 2.54, 0.24, sspan, font_size=10.8, bold=True, color=C_MUTED)
        add_rect(s4, sx + 0.18, 5.00, 2.54, 0.86, fill_color=C_SOFT, line_color=C_LINE, line_pt=0.8, corner_adj=0.10)
        add_textbox(s4, sx + 0.24, 5.06, 2.42, 0.74, sfiles, font_size=8.6, bold=True, color=C_INK, font_name=FONT_CODE)
        add_textbox(s4, sx + 0.18, 5.96, 2.54, 0.84, sdesc, font_size=11.3, color=C_BODY)

    add_notes(s4, """Here is our roadmap for today's presentation. We will walk you through all four phases of our analytics lifecycle: starting with data cleaning and preprocessing in Python, moving into relational warehouse engineering in MySQL, and finishing with interactive visual analytics in Tableau and Power BI. At the bottom, you can see the four real-world data tracks powering this project—combining monthly global atmospheric records, the 2026 EDGAR greenhouse gas booklet across 208 countries, multi-century GDP, population, and BLUE land-use datasets, and Our World in Data's global electricity grid dataset.""")

    # ------------------------------------------------------------------
    # SLIDE 5: PHASE 1 — PYTHON (DATA CLEANING & PREPROCESSING)
    # ------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    add_chrome(s5, 5, total_slides, "Phase 1 · Python ETL & QA", "Python: Data Cleaning, Reshaping & Validation", C_BLUE)

    # Left Card: Cleaning & QA Summary
    add_rect(s5, 0.55, 1.20, 5.35, 5.70, fill_color=C_WHITE, line_color=C_LINE, line_pt=1.3, corner_adj=0.05)
    add_textbox(s5, 0.80, 1.38, 4.85, 0.36, "Core Preprocessing & Validation Pipeline", font_size=17, bold=True, color=C_INK)
    py_items = [
        ("Wide-to-Long Reshaping:", "Unpivoted 56 year columns (1970–2025) from EDGAR Excel into tidy (location_code, year) records."),
        ("Macro Entity Separation:", "Extracted GLOBAL TOTAL, EU27, AIR, SEA & WLD out of country tables so national rankings stay uncontaminated."),
        ("ISO-3 Standardization:", "Harmonized location codes across 4 tracks & audited gas/sector/year missingness without zero-padding false blanks."),
        ("Automated Integrity Checks:", "Verified 0 duplicate primary keys and reconciled SUM(8 sectors) = SUM(4 gases) = total_ghg_mt."),
    ]
    add_bullets(s5, 0.80, 1.85, 4.85, 3.85, py_items, font_size=13, space_after=12)

    # QA Badges
    add_badge_pill(s5, 0.80, 5.88, 1.50, 0.68, "0\nDuplicate PKs", C_GREEN_SOFT, C_GREEN, font_size=11)
    add_badge_pill(s5, 2.46, 5.88, 1.50, 0.68, "208\nISO-3 Nations", C_BLUE_SOFT, C_BLUE, font_size=11)
    add_badge_pill(s5, 4.12, 5.88, 1.50, 0.68, "240 Cells\nEDA + ML", C_PURPLE_SOFT, C_PURPLE, font_size=11)

    # Right Top: Clean Code Snippet Visual (Grounded in master_climate_change_analysis_fixed.ipynb)
    add_rect(s5, 6.12, 1.20, 6.68, 3.40, fill_color=C_CODE_BG, line_color=C_BLUE_BD, line_pt=1.3, corner_adj=0.05)
    add_textbox(s5, 6.32, 1.32, 6.28, 0.26, "master_climate_change_analysis_fixed.ipynb  |  Python ETL & QA", font_size=9.8, bold=True, color=RGBColor(0x93, 0xC5, 0xFD), font_name=FONT_CODE)
    code_txt = (
        "# 1. Melt wide year matrix (1970-2025) into tidy long format\n"
        "df_long = df_raw.melt(id_vars=meta, var_name='year', value_name='mt')\n"
        "df_long['year'] = pd.to_numeric(df_long['year'], errors='coerce')\n\n"
        "# 2. Isolate macro benchmarks from the 208 sovereign nations\n"
        "macro_codes = ['GLOBAL TOTAL', 'EU27', 'AIR', 'SEA']\n"
        "df_macro = df_long[df_long['location_code'].isin(macro_codes)].copy()\n"
        "df_nat = df_long[~df_long['location_code'].isin(macro_codes)].pivot(...)\n\n"
        "# 3. Validate primary key uniqueness & subtotal reconciliation\n"
        "assert not df_nat.duplicated(['location_code', 'year']).any()\n"
        "assert np.allclose(df_nat[sectors].sum(1), df_nat['total_ghg_mt'], 1e-2)"
    )
    add_textbox(s5, 6.32, 1.66, 6.28, 2.84, code_txt, font_size=9.3, bold=False, color=RGBColor(0xE2, 0xE8, 0xF0), font_name=FONT_CODE)

    # Right Bottom: Before -> After DataFrame Transformation Card
    add_rect(s5, 6.12, 4.78, 6.68, 2.12, fill_color=C_WHITE, line_color=C_LINE, line_pt=1.3, corner_adj=0.06)
    add_textbox(s5, 6.34, 4.92, 6.24, 0.28, "Before vs. After DataFrame Transformation", font_size=13, bold=True, color=C_INK)

    add_rect(s5, 6.34, 5.28, 2.82, 1.44, fill_color=C_RED_SOFT, line_color=RGBColor(0xFE, 0xCA, 0xCA), line_pt=1.0, corner_adj=0.08)
    add_textbox(s5, 6.46, 5.36, 2.58, 0.26, "BEFORE (Raw EDGAR Excel)", font_size=10.5, bold=True, color=C_RED)
    add_textbox(s5, 6.46, 5.66, 2.58, 0.96, "• 56 separate year columns\n• Mixed nations + GLOBAL/AIR/SEA\n• Sparse blanks & unverified types", font_size=11, color=C_BODY)

    add_textbox(s5, 9.20, 5.75, 0.52, 0.42, "→", font_size=22, bold=True, color=C_BLUE, align=PP_ALIGN.CENTER)

    add_rect(s5, 9.76, 5.28, 2.82, 1.44, fill_color=C_GREEN_SOFT, line_color=RGBColor(0xA7, 0xF3, 0xD0), line_pt=1.0, corner_adj=0.08)
    add_textbox(s5, 9.88, 5.36, 2.58, 0.26, "AFTER (Clean Fact Grain)", font_size=10.5, bold=True, color=C_GREEN)
    add_textbox(s5, 9.88, 5.66, 2.58, 0.96, "• 11,648 tidy (ISO3, year) rows\n• 8 sectors + 4 gases pivoted\n• Zero double-counting & PK verified", font_size=11, color=C_BODY)

    add_notes(s5, """In Phase 1, we used Python—specifically Pandas, NumPy, and SciPy—to turn raw, inconsistent files into analytics-ready tables. One of our biggest engineering challenges was the EDGAR inventory workbook, which arrived in a wide matrix with separate columns for every year since 1970 and mixed global totals, international aviation, and shipping right alongside individual countries. As shown in the code on the right, we melted the wide columns into tidy long format, explicitly separated macro benchmarks like GLOBAL TOTAL, EU27, AIR, and SEA into their own table, and standardized every sovereign nation to ISO-3 codes. Before exporting, we ran an automated validation suite confirming zero duplicate primary keys and reconciling sector and gas subtotals against national totals.""")

    # ------------------------------------------------------------------
    # SLIDE 6: PHASE 2 — SQL (DATABASE ARCHITECTURE & ENGINEERING)
    # ------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    add_chrome(s6, 6, total_slides, "Phase 2 · MySQL 8.0 Data Warehouse", "SQL: Kimball Galaxy Architecture & EER Diagram", C_PURPLE)

    # Left Column (~37%): Architecture bullets + optional SQL output drop-zone
    add_rect(s6, 0.55, 1.20, 4.65, 4.35, fill_color=C_WHITE, line_color=C_LINE, line_pt=1.3, corner_adj=0.05)
    add_textbox(s6, 0.78, 1.36, 4.20, 0.34, "MySQL 8.0 (InnoDB) Galaxy Schema", font_size=16.5, bold=True, color=C_PURPLE)
    sql_items = [
        ("1 Conformed Dimension:", "dim_locations (286 rows, PK location_code) separates country, macro_region & aggregate."),
        ("5 Grain-Isolated Facts:", "country_emissions (11.6K), country_economy (40.5K), country_energy (5.3K), global_climate (573) & benchmarks (3.5K)."),
        ("Referential Integrity:", "Strict FKs prevent 26× GDP fan-out & 2× global emission double-counting across 61,787 rows."),
        ("10 Pre-Built SQL Views:", "Encapsulate decadal warming, 2025 top emitters, GDP decoupling & 2023 grid rankings."),
    ]
    add_bullets(s6, 0.78, 1.80, 4.20, 3.60, sql_items, font_size=12.5, space_after=10)

    # Compact Optional SQL Query Result Placeholder
    ph_sql = add_rect(s6, 0.55, 5.70, 4.65, 1.20, fill_color=C_SOFT, line_color=C_PURPLE, line_pt=1.5, corner_adj=0.10, dashed=True)
    add_textbox(s6, 0.75, 5.82, 4.25, 0.28, "[Optional Drop-In: SQL View Query Result]", font_size=11.5, bold=True, color=C_PURPLE, align=PP_ALIGN.CENTER)
    add_textbox(s6, 0.75, 6.14, 4.25, 0.62, "Space reserved if you wish to paste a MySQL Workbench SELECT output screenshot (e.g., view_top_emitters_2025).", font_size=10.5, color=C_MUTED, align=PP_ALIGN.CENTER)

    # Right Main Frame: Uploaded SQL EER Diagram (Cropped cleanly)
    eer_path, eer_size = assets["sql_eer"]
    fit_image_framed(
        s6, eer_path, eer_size, 5.42, 1.20, 7.38, 5.70,
        frame_color=C_WHITE, border_color=C_PURPLE, pad=0.10,
        caption="MySQL Workbench EER Diagram — climate_change_analysis (6 Normalized Tables & Analytical Views)"
    )

    add_notes(s6, """In Phase 2, we engineered our database in MySQL 8.0 using a Kimball Galaxy—or Fact Constellation—architecture, as shown in our MySQL Workbench EER Diagram on the right. Rather than forcing all 61,787 rows into one flat table, we anchored our three national fact tables to one conformed dim_locations dimension while keeping global monthly climate and macro benchmarks isolated at their native grains. This relational design eliminates 26-times GDP fan-out and global double-counting by construction, and our 10 pre-built SQL analytical views serve clean, governed tables straight to Tableau and Power BI.""")

    # ------------------------------------------------------------------
    # SLIDE 7: PHASE 3 — TABLEAU SHOWCASE (1/2) WHO EMITS?
    # ------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    add_chrome(s7, 7, total_slides, "Phase 3 · Tableau Visual Analytics (1/2)", "Tableau: Global Emitters, Bunkers & Rank Shifts", C_CYAN)

    add_rect(s7, 0.55, 1.20, 3.85, 5.70, fill_color=C_WHITE, line_color=C_LINE, line_pt=1.3, corner_adj=0.05)
    add_badge_pill(s7, 0.78, 1.40, 2.05, 0.32, "DASHBOARD 02 / 06", C_CYAN_SOFT, C_CYAN, font_size=10.5)
    add_textbox(s7, 0.78, 1.82, 3.40, 0.40, "Who Emits? (2025)", font_size=19, bold=True, color=C_INK)
    t1_items = [
        ("52.8 Gt National GHG:", "+0.64% YoY; China, USA & India alone drive 50.2% of national emissions."),
        ("1,387.3 Mt Bunkers:", "International aviation & shipping tracked cleanly in macro benchmarks without country distortion."),
        ("EU27 -31.7% vs 1970:", "Indexed trajectories show Europe dropping to 68.3 while the global index climbs to 233.9."),
        ("Egypt Rank Rise:", "Highlighted in gold on the bump chart, rising steadily across cumulative vs 2025 rankings."),
    ]
    add_bullets(s7, 0.78, 2.34, 3.40, 4.35, t1_items, font_size=12.5, space_after=14)

    tw_path, tw_size = assets["tableau_who"]
    fit_image_framed(
        s7, tw_path, tw_size, 4.58, 1.20, 8.22, 5.70,
        frame_color=C_DARK_FRAME, border_color=C_CYAN, pad=0.08,
        caption="Tableau Workbook — Who Emits? (02 / 06): Choropleth Tiers, Pareto Top 5, Rank Bump Chart & EU27 vs Global Index"
    )

    add_notes(s7, """Moving into Phase 3, here is our first Tableau showcase dashboard—Who Emits? At a single glance, decision-makers see that 2025 national emissions reached 52.8 gigatons, with China, the United States, and India accounting for just over 50% of all national emissions. Notice how our Galaxy warehouse separation pays off here: international aviation and shipping's 1,387 megatons are visualized cleanly in the bottom-center stacked area chart without distorting any country bar, while the bottom-right index chart contrasts EU27's 31.7% reduction since 1970 against the global rise. Egypt is highlighted in gold on the rank-shift bump chart on the bottom left.""")

    # ------------------------------------------------------------------
    # SLIDE 8: PHASE 3 — TABLEAU SHOWCASE (2/2) WHAT'S EMITTING?
    # ------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    add_chrome(s8, 8, total_slides, "Phase 3 · Tableau Visual Analytics (2/2)", "Tableau: Sector Mix, Non-CO₂ Gases & LULUCF Sinks", C_CYAN)

    add_rect(s8, 0.55, 1.20, 3.85, 5.70, fill_color=C_WHITE, line_color=C_LINE, line_pt=1.3, corner_adj=0.05)
    add_badge_pill(s8, 0.78, 1.40, 2.05, 0.32, "DASHBOARD 03 / 06", C_CYAN_SOFT, C_CYAN, font_size=10.5)
    add_textbox(s8, 0.78, 1.82, 3.40, 0.40, "What's Emitting?", font_size=19, bold=True, color=C_INK)
    t2_items = [
        ("Power Leads at 30.0%:", "Power generation is the #1 sector globally, followed by Transport (14.1%) & Agriculture (12.0%)."),
        ("Gas Breakdown:", "CO₂ drives 73.2% of warming burden, while non-CO₂ gases (CH₄ 18.1%, N₂O 5.4%, F-gases 3.4%) reach 26.8%."),
        ("53 Sinks vs 135 Emitters:", "Diverging map reveals tropical deforestation sources (red) vs net forest sinks like China (green)."),
        ("Egypt Context:", "Near-neutral LULUCF (+0.65 Tg C/yr) & modest 3.5 t per-capita intensity vs 54.8 t top peers."),
    ]
    add_bullets(s8, 0.78, 2.34, 3.40, 4.35, t2_items, font_size=12.5, space_after=14)

    tw2_path, tw2_size = assets["tableau_what"]
    fit_image_framed(
        s8, tw2_path, tw2_size, 4.58, 1.20, 8.22, 5.70,
        frame_color=C_DARK_FRAME, border_color=C_CYAN, pad=0.08,
        caption="Tableau Workbook — What's Emitting? (03 / 06): LULUCF Map, 8-Sector Breakdown, Gas Donut & Per-Capita Peers"
    )

    add_notes(s8, """Our second Tableau view answers What's Emitting? Power generation dominates globally at 30.0% of emissions, followed by transport at 14.1%, while non-CO2 gases—led by methane at 18.1%—make up nearly 27% of total forcing. On the left map, we leveraged our BLUE land-use track to contrast 53 net carbon-sink nations in green against 135 net land-use emitters in red. And on the bottom right, highlighting Egypt in gold places its 3.5 tons per capita in clear perspective beside the world's highest per-capita emitters.""")

    # ------------------------------------------------------------------
    # SLIDE 9: PHASE 4 — POWER BI (MISSING PLACEHOLDER + DATA CONTRACT)
    # ------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    add_chrome(s9, 9, total_slides, "Phase 4 · Power BI Implementation", "Power BI: Galaxy DAX Model & Report Placeholders", C_ORANGE)

    # Top Model Contract Strip
    add_rect(s9, 0.55, 1.18, 12.25, 0.96, fill_color=C_WHITE, line_color=C_ORANGE, line_pt=1.3, corner_adj=0.10)
    add_textbox(s9, 0.78, 1.26, 11.80, 0.28, "Ready-to-Bind Power BI Architecture (Already Governed in Workspace)", font_size=13.5, bold=True, color=C_ORANGE)
    add_textbox(
        s9, 0.78, 1.56, 11.80, 0.48,
        "Model: 6 Normalized CSVs + DimYear = GENERATESERIES(1850, 2026, 1)\nMeasures: 24-Calc Core DAX Library (Ratio-of-Sums Safe)   |   Theme: ClimateObservatory_PowerBI_Theme.json",
        font_size=11.3, bold=False, color=C_BODY
    )

    # Left Power BI Screenshot Drop-Zone
    add_rect(s9, 0.55, 2.34, 6.00, 4.56, fill_color=C_ORANGE_SOFT, line_color=C_ORANGE, line_pt=1.8, corner_adj=0.05, dashed=True)
    add_badge_pill(s9, 2.05, 2.70, 3.00, 0.36, "POWER BI DROP-ZONE 1", C_WHITE, C_ORANGE, C_ORANGE, font_size=11)
    add_textbox(s9, 0.90, 3.35, 5.30, 0.65, "[Insert Power BI Executive\nOverview Screenshot Here]", font_size=20, bold=True, color=C_INK, align=PP_ALIGN.CENTER)
    add_textbox(
        s9, 0.95, 4.25, 5.20, 1.85,
        "Suggested Visuals to Capture:\n• National GHG KPI Cards & Choropleth Map\n• Decoupling Quadrant (GDP vs GHG Growth)\n• Electricity Grid Carbon Intensity & Clean Tiers\n• Applied ClimateObservatory_PowerBI_Theme.json",
        font_size=12.5, color=C_BODY, align=PP_ALIGN.CENTER
    )

    # Right Power BI Screenshot Drop-Zone
    add_rect(s9, 6.80, 2.34, 6.00, 4.56, fill_color=C_SOFT, line_color=C_BLUE, line_pt=1.8, corner_adj=0.05, dashed=True)
    add_badge_pill(s9, 8.30, 2.70, 3.00, 0.36, "POWER BI DROP-ZONE 2", C_WHITE, C_BLUE, C_BLUE, font_size=11)
    add_textbox(s9, 7.15, 3.35, 5.30, 0.65, "[Insert Power BI Model View\nor Egypt Deep-Dive Screenshot]", font_size=20, bold=True, color=C_INK, align=PP_ALIGN.CENTER)
    add_textbox(
        s9, 7.20, 4.25, 5.20, 1.85,
        "Suggested Visuals to Capture:\n• Power BI Model View showing 1→* Galaxy links\n  (dim_locations + DimYear → 5 Fact Tables)\n• OR Egypt (EGY) KPI & Sector Shift Report Page",
        font_size=12.5, color=C_BODY, align=PP_ALIGN.CENTER
    )

    add_notes(s9, """In Phase 4, we mirror the exact same Kimball Galaxy rules inside Power BI Desktop using our six normalized CSV exports, a generated DimYear table spanning 1850 to 2026, our 24-calculation core DAX library—strictly using ratio-of-sums for global intensities—and our custom ClimateObservatory JSON theme. [Note to Presenter: Drop your final Power BI report and Model View screenshots into these two placeholder frames before your rehearsal.]""")

    # ------------------------------------------------------------------
    # SLIDE 10: PYTHON OBSERVATORY (1/2) — 3D CLIMATE GLOBE
    # ------------------------------------------------------------------
    s10 = prs.slides.add_slide(blank)
    add_chrome(s10, 10, total_slides, "Python Custom BI Platform (1/2)", "Interactive 3D Climate Globe (222 Nations · 8 Metrics)", C_BLUE)

    add_rect(s10, 0.55, 1.20, 3.85, 5.70, fill_color=C_WHITE, line_color=C_LINE, line_pt=1.3, corner_adj=0.05)
    add_badge_pill(s10, 0.78, 1.40, 2.15, 0.32, "PAGE 01 / 11 · ORBITAL", C_BLUE_SOFT, C_BLUE, font_size=10.5)
    add_textbox(s10, 0.78, 1.82, 3.40, 0.44, "Plotly.js 3D Globe", font_size=19, bold=True, color=C_INK)
    p1_items = [
        ("222 Countries Indexed:", "Smooth interactive orthographic rotation, zoom & hover tooltips in one 100% offline HTML file."),
        ("8 Switchable Metrics:", "2025 GHG, Cumulative, Per Capita, 20-Yr Change, LULUCF Sinks, Grid CI, Low-Carbon % & Coal %."),
        ("Contrast-Safe Color Scales:", "Log10 scaling prevents extreme peaks from washing out mid-tier nations; diverging scales lock 0 at slate."),
        ("Zero-Clutter Color Key:", "On-demand frosted Color Key popover explains scales without blocking the globe."),
    ]
    add_bullets(s10, 0.78, 2.38, 3.40, 4.35, p1_items, font_size=12.5, space_after=13)

    g_path, g_size = assets["python_globe"]
    fit_image_framed(
        s10, g_path, g_size, 4.58, 1.20, 8.22, 5.70,
        frame_color=C_DARK_FRAME, border_color=C_BLUE, pad=0.08,
        caption="Python Interactive Observatory — Page 1: 3D Orthographic Globe & Calibrated Color Key Popover"
    )

    add_notes(s10, """Beyond Tableau and Power BI, we built an 11-page standalone interactive web observatory generated directly from Python and Plotly.js. Page 1 opens with a 3D orthographic climate globe covering 222 nations across 8 selectable metrics. Notice a subtle engineering detail in the bottom-left Color Key: because giant emitters like China would normally compress every mid-sized economy into a single flat color, we applied log-scaled and outlier-clamped color ramps so regional contrasts remain vivid and readable.""")

    # ------------------------------------------------------------------
    # SLIDE 11: PYTHON OBSERVATORY (2/2) — EGYPT (EGY) SPOTLIGHT
    # ------------------------------------------------------------------
    s11 = prs.slides.add_slide(blank)
    add_chrome(s11, 11, total_slides, "Python Custom BI Platform (2/2) · DEPI Local Context", "Egypt (EGY) Deep Dive: Decoupling & Power Paradox", C_GREEN)

    add_rect(s11, 0.55, 1.20, 3.85, 5.70, fill_color=C_WHITE, line_color=C_LINE, line_pt=1.3, corner_adj=0.05)
    add_badge_pill(s11, 0.78, 1.40, 2.15, 0.32, "PAGE 11 / 11 · NILE THEME", C_GREEN_SOFT, C_GREEN, font_size=10.5)
    add_textbox(s11, 0.78, 1.82, 3.40, 0.44, "Egypt Spotlight (2025)", font_size=19, bold=True, color=C_INK)
    p2_items = [
        ("390.89 Mt (#21 Global):", "+2.24% YoY; #2 in Africa & #5 in MENA, climbing from 59 Mt in 1970 (+561.9%)."),
        ("0.34 Relative Decoupling:", "From 2005–2025, Egypt's GDP grew +135.5% while GHG rose +45.7% (3.30 t per capita)."),
        ("Transport & Industry Surge:", "Transport jumped +134% and Industrial Processes +81% (20 yrs), while Agriculture dropped \u221227%."),
        ("The 0% Coal Power Paradox:", "Zero coal electricity, yet 88.3% gas & oil fossil reliance yields 571.3 g/kWh (above 483 g world avg)."),
    ]
    add_bullets(s11, 0.78, 2.38, 3.40, 4.35, p2_items, font_size=12.5, space_after=12)

    eg_path, eg_size = assets["python_egypt"]
    fit_image_framed(
        s11, eg_path, eg_size, 4.58, 1.20, 8.22, 5.70,
        frame_color=C_DARK_FRAME, border_color=C_GREEN, pad=0.08,
        caption="Python Interactive Observatory — Page 11: Egypt (EGY) Emissions Trajectory, Sector Shifts & Power Paradox"
    )

    add_notes(s11, """Because this is a DEPI graduation project, we dedicated Page 11 specifically to Egypt. In 2025, Egypt emitted 390.89 megatons—ranking 21st globally and 2nd in Africa—yet achieved strong relative economic decoupling of 0.34 elasticity, growing GDP by 135.5% over two decades while emissions grew 45.7%. On the far right, our chart exposes Egypt's 'Power Paradox': Egypt burns zero coal for electricity, yet 88.3% reliance on natural gas and oil keeps grid carbon intensity at 571.3 grams per kilowatt-hour—above the 483-gram global average—highlighting solar and wind expansion as Egypt's highest-leverage decarbonization opportunity.""")

    # ------------------------------------------------------------------
    # SLIDE 12: EXECUTIVE SUMMARY ROADMAP, OUTCOMES & Q&A
    # ------------------------------------------------------------------
    s12 = prs.slides.add_slide(blank)
    add_chrome(s12, 12, total_slides, "Project Outcomes & Summary", "Complete DEPI Project Roadmap & Deliverables", C_GREEN)

    if "roadmap" in assets:
        rm_path, rm_size = assets["roadmap"]
        fit_image_framed(
            s12, rm_path, rm_size, 0.55, 1.08, 12.25, 5.38,
            frame_color=C_WHITE, border_color=C_LINE, pad=0.05
        )
    else:
        add_rect(s12, 0.55, 1.08, 12.25, 5.38, fill_color=C_SOFT, line_color=C_LINE)

    # Bottom Thank You / Q&A Bar
    add_rect(s12, 0.55, 6.56, 12.25, 0.48, fill_color=C_BLUE_SOFT, line_color=C_BLUE_BD, line_pt=1.2, corner_adj=0.22)
    add_textbox(
        s12, 0.75, 6.62, 11.85, 0.36,
        "Thank You!  Questions & Discussion   ·   DEPI (Professional Data Analytics)   ·   Instructor: Dr. Amal Mahmoud",
        font_size=12.0, bold=True, color=C_BLUE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE
    )

    add_notes(s12, """To summarize, Team 4 delivered an end-to-end, fully documented Climate Change Analytics ecosystem: reproducible Python ETL and statistical ML modeling across 240 notebook cells, a 61,787-row MySQL 8.0 Kimball Galaxy warehouse with 10 analytical views, a governed Tableau and Power BI suite backed by a 24-calculation KPI playbook, and an interactive 11-page 3D web observatory featuring Egypt's energy transition. Thank you again to Dr. Amal Mahmoud and the DEPI evaluation panel—we welcome your questions.""")

    prs.save(PPTX_OUT)
    return prs, assets


def verify_deck(prs, assets):
    assert len(prs.slides) == 12, f"Expected 12 slides, got {len(prs.slides)}"
    max_w = Inches(SLIDE_W_IN) + 5000
    max_h = Inches(SLIDE_H_IN) + 5000
    notes_missing = []
    out_of_bounds = []
    for idx, s in enumerate(prs.slides, 1):
        nt = s.notes_slide.notes_text_frame.text.strip()
        if not nt:
            notes_missing.append(idx)
        for shp in s.shapes:
            if shp.left < -5000 or shp.top < -5000 or (shp.left + shp.width) > max_w or (shp.top + shp.height) > max_h:
                out_of_bounds.append((idx, shp.name, shp.left / 914400, shp.top / 914400, (shp.left + shp.width) / 914400, (shp.top + shp.height) / 914400))
    print(f"VERIFIED SLIDES: {len(prs.slides)}")
    print(f"NOTES MISSING: {notes_missing}")
    print(f"OUT OF BOUNDS: {out_of_bounds}")
    print(f"PPTX BYTES: {os.path.getsize(PPTX_OUT)}")
    for k, (p, sz) in assets.items():
        print(f"ASSET {k}: {sz} -> {os.path.basename(p)}")


if __name__ == "__main__":
    cropped = crop_screenshots()
    prs, assets = build_deck(cropped)
    verify_deck(prs, assets)
