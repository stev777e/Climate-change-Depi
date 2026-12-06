"""Build the improved 30-slide 16:9 DEPI Graduation Project presentation."""

import os
from PIL import Image
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

WORKSPACE = r"c:\Users\Steven\Desktop\Full_Project\Full Project"
ASSETS_DIR = os.path.join(WORKSPACE, "slide_assets")
PPTX_OUT = os.path.join(WORKSPACE, "DEPI_Climate_Analytics_Presentation.pptx")
STATIC_DASH_PNG = os.path.join(WORKSPACE, "Climate_Change_Static_Dashboard.png")

SLIDE_W_IN = 13.333
SLIDE_H_IN = 7.5

# Executive Light + Deep Sapphire DEPI Palette
C_BG = RGBColor(0xF8, 0xFA, 0xFC)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C_SOFT = RGBColor(0xF1, 0xF5, 0xF9)
C_NAVY = RGBColor(0x0B, 0x16, 0x2C)
C_NAVY_MID = RGBColor(0x13, 0x23, 0x45)
C_DARK_FRAME = RGBColor(0x0F, 0x17, 0x2A)
C_INK = RGBColor(0x0F, 0x17, 0x2A)
C_BODY = RGBColor(0x33, 0x41, 0x55)
C_MUTED = RGBColor(0x64, 0x74, 0x8B)
C_MUTED_LIGHT = RGBColor(0x94, 0xA3, 0xB8)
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

C_AMBER = RGBColor(0xF5, 0x9E, 0x0B)
C_EGY_ROW = RGBColor(0xFE, 0xF3, 0xC7)

FONT_MAIN = "Segoe UI"
FONT_CODE = "Consolas"
TOTAL_SLIDES = 27

# Crop boxes for clean canvas-only exports (originals remain untouched)
PBI_CANVAS_CROP = (130, 222, 2373, 1481)     # 2560x1600 -> 2243x1259 (16:9 canvas)
TABLEAU_WA_CROP = (0, 0, 1600, 871)          # 1600x900 -> 1600x871 (strips bottom tab bar)

CROPPED_SPECS = [
    ("game1796578617.png", "pbi_01_overview.png", PBI_CANVAS_CROP),
    ("game1796578621.png", "pbi_02_emitters.png", PBI_CANVAS_CROP),
    ("game1796578627.png", "pbi_03_sector_gas.png", PBI_CANVAS_CROP),
    ("game1796578632.png", "pbi_04_forcing.png", PBI_CANVAS_CROP),
    ("game1796578636.png", "pbi_05_growth_lulucf.png", PBI_CANVAS_CROP),
    ("game1796578645.png", "pbi_06_energy_transition.png", PBI_CANVAS_CROP),
    ("game1796578655.png", "pbi_07_egypt_spotlight.png", PBI_CANVAS_CROP),
    ("WhatsApp Image 2026-12-04 at 4.01.56 PM.jpeg", "tableau_what_hd.png", TABLEAU_WA_CROP),
    ("WhatsApp Image 2026-12-04 at 4.01.57 PM.jpeg", "tableau_growth.png", TABLEAU_WA_CROP),
    ("WhatsApp Image 2026-12-06 at 12.06.03 AM.jpeg", "tableau_egypt.png", TABLEAU_WA_CROP),
]


def prepare_cropped_assets() -> None:
    """Crop raw Power BI and Tableau screenshots into clean canvas-only PNGs."""
    for src_name, dst_name, crop_box in CROPPED_SPECS:
        src_path = os.path.join(ASSETS_DIR, src_name)
        dst_path = os.path.join(ASSETS_DIR, dst_name)
        if os.path.exists(src_path):
            with Image.open(src_path) as im:
                im.convert("RGB").crop(crop_box).save(dst_path, format="PNG")


def load_assets() -> dict:
    """Crop new screenshots if available and load all visual assets and sizes."""
    prepare_cropped_assets()
    paths = {
        "slide1_hero": os.path.join(ASSETS_DIR, "slide1_hero.png"),
        "python_globe": os.path.join(ASSETS_DIR, "python_globe.png"),
        "python_egypt": os.path.join(ASSETS_DIR, "python_egypt.png"),
        "sql_eer": os.path.join(ASSETS_DIR, "sql_eer.png"),
        "tableau_who": os.path.join(ASSETS_DIR, "tableau_who.png"),
        "tableau_what": os.path.join(ASSETS_DIR, "tableau_what.png"),
        "tableau_what_hd": os.path.join(ASSETS_DIR, "tableau_what_hd.png"),
        "tableau_growth": os.path.join(ASSETS_DIR, "tableau_growth.png"),
        "tableau_egypt": os.path.join(ASSETS_DIR, "tableau_egypt.png"),
        "pbi_01_overview": os.path.join(ASSETS_DIR, "pbi_01_overview.png"),
        "pbi_02_emitters": os.path.join(ASSETS_DIR, "pbi_02_emitters.png"),
        "pbi_03_sector_gas": os.path.join(ASSETS_DIR, "pbi_03_sector_gas.png"),
        "pbi_04_forcing": os.path.join(ASSETS_DIR, "pbi_04_forcing.png"),
        "pbi_05_growth_lulucf": os.path.join(ASSETS_DIR, "pbi_05_growth_lulucf.png"),
        "pbi_06_energy_transition": os.path.join(ASSETS_DIR, "pbi_06_energy_transition.png"),
        "pbi_07_egypt_spotlight": os.path.join(ASSETS_DIR, "pbi_07_egypt_spotlight.png"),
        "static_dash": STATIC_DASH_PNG,
    }
    loaded = {}
    for k, p in paths.items():
        if os.path.exists(p):
            with Image.open(p) as im:
                loaded[k] = (p, im.size)
    return loaded


def set_bg(slide, color=C_BG):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_notes(slide, text: str):
    slide.notes_slide.notes_text_frame.text = text.strip()


def add_rect(
    slide, x, y, w, h, fill_color=C_WHITE, line_color=C_LINE,
    line_pt=1.2, rounded=True, corner_adj=0.06, dashed=False
):
    st = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(st, Inches(x), Inches(y), Inches(w), Inches(h))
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


def add_oval(slide, x, y, w, h, fill_color=C_BLUE_SOFT, line_color=C_BLUE, line_pt=1.5):
    shp = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.shadow.inherit = False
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
    return shp


def add_textbox(
    slide, x, y, w, h, text="", font_size=14, bold=False, color=C_INK,
    align=PP_ALIGN.LEFT, font_name=FONT_MAIN, anchor=MSO_ANCHOR.TOP, hyperlink=None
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


def add_badge_pill(slide, x, y, w, h, text, fill_c, text_c, line_c=None, font_size=10.5):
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


def add_chrome(slide, slide_num, kicker, title, accent=C_BLUE):
    """Consistent Executive Light header & compact footer."""
    set_bg(slide, C_BG)
    add_rect(slide, 0, 0, SLIDE_W_IN, 0.06, fill_color=accent, line_color=None, rounded=False)
    add_badge_pill(slide, 10.12, 0.24, 2.75, 0.34, "DEPI · Round 5 · Team 4", C_BLUE_SOFT, C_BLUE, C_BLUE_BD, font_size=10)
    add_textbox(slide, 0.55, 0.18, 9.2, 0.24, kicker.upper(), font_size=10, bold=True, color=accent)
    add_textbox(slide, 0.55, 0.42, 9.4, 0.48, title, font_size=24, bold=True, color=C_INK)
    add_rect(slide, 0.55, 0.96, 12.32, 0.02, fill_color=C_LINE, line_color=None, rounded=False)

    add_textbox(
        slide, 0.55, 7.14, 9.8, 0.26,
        "Global Climate Change & Energy Transition Analytics Observatory  |  Supervised by Dr. Amal Mahmoud",
        font_size=9.5, color=C_MUTED
    )
    add_textbox(
        slide, 11.4, 7.14, 1.48, 0.26,
        f"{slide_num} / {TOTAL_SLIDES}", font_size=10, bold=True, color=C_MUTED, align=PP_ALIGN.RIGHT
    )


def fit_image_framed(
    slide, img_path, img_size, box_x, box_y, box_w, box_h,
    frame_color=C_DARK_FRAME, border_color=C_LINE, pad=0.08, caption=None
):
    add_rect(
        slide, box_x, box_y, box_w, box_h, fill_color=frame_color,
        line_color=border_color, line_pt=1.3, rounded=True, corner_adj=0.03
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
        cap_color = RGBColor(0xCB, 0xD5, 0xE1) if frame_color in (C_DARK_FRAME, C_NAVY) else C_MUTED
        add_textbox(
            slide, box_x + 0.14, box_y + box_h - 0.30, box_w - 0.28, 0.24,
            caption, font_size=9.5, color=cap_color, align=PP_ALIGN.CENTER
        )


def build_agenda_slide(prs, slide_num, active_from, status_sub, notes_txt):
    """Split deep-sapphire sidebar + 5-step numbered executive agenda."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, C_BG)

    # Left Dark Sapphire Panel
    add_rect(slide, 0, 0, 4.35, SLIDE_H_IN, fill_color=C_NAVY, line_color=None, rounded=False)
    add_rect(slide, 0, 0, SLIDE_W_IN, 0.06, fill_color=C_CYAN, line_color=None, rounded=False)
    add_badge_pill(slide, 0.55, 0.45, 2.35, 0.34, "DEPI · ROUND 5 · TEAM 4", C_NAVY_MID, RGBColor(0x93, 0xC5, 0xFD), C_CYAN, font_size=10)

    add_textbox(slide, 0.55, 2.65, 3.40, 0.85, "Agenda", font_size=42, bold=True, color=C_WHITE)
    add_rect(slide, 0.55, 3.58, 1.15, 0.06, fill_color=C_CYAN, line_color=None, rounded=False)
    add_textbox(slide, 0.55, 3.84, 3.35, 0.90, status_sub, font_size=15, color=RGBColor(0xCB, 0xD5, 0xE1))

    add_textbox(slide, 0.55, 6.85, 3.40, 0.36, "Climate & Energy Analytics Observatory", font_size=10.5, bold=True, color=RGBColor(0x64, 0x74, 0x8B))
    add_textbox(slide, 11.4, 7.12, 1.48, 0.26, f"{slide_num} / {TOTAL_SLIDES}", font_size=10, bold=True, color=C_MUTED, align=PP_ALIGN.RIGHT)

    sections = [
        ("01", "Introduction", "Global climate challenge & the four analytical lenses"),
        ("02", "Challenges", "Multi-grain hazards, fan-out traps & double-counting"),
        ("03", "Methodology", "4-track data sources, schema glossary & QA pipeline"),
        ("04", "Tools", "Python, MySQL 8.0 Galaxy DB, Tableau & Power BI"),
        ("05", "Insights & Recommendations", "5 quantitative findings, Egypt paradox & policy actions"),
    ]
    for i, (num, sec_title, sec_sub) in enumerate(sections, 1):
        ry = 1.05 + (i - 1) * 1.18
        if i == active_from:
            row_fill, row_line = C_BLUE_SOFT, C_BLUE_BD
            circ_fill, circ_txt = C_BLUE, C_WHITE
            t_col, s_col = C_INK, C_BODY
        elif i > active_from:
            row_fill, row_line = C_WHITE, C_LINE
            circ_fill, circ_txt = C_CYAN, C_WHITE
            t_col, s_col = C_INK, C_BODY
        else:
            row_fill, row_line = C_SOFT, C_LINE
            circ_fill, circ_txt = RGBColor(0xCB, 0xD5, 0xE1), C_MUTED
            t_col, s_col = C_MUTED, C_MUTED_LIGHT

        add_rect(slide, 4.85, ry, 7.90, 0.96, fill_color=row_fill, line_color=row_line, line_pt=1.2, corner_adj=0.14)
        add_oval(slide, 5.12, ry + 0.16, 0.64, 0.64, fill_color=circ_fill, line_color=None)
        add_textbox(slide, 5.12, ry + 0.28, 0.64, 0.38, num, font_size=15, bold=True, color=circ_txt, align=PP_ALIGN.CENTER)
        add_textbox(slide, 5.98, ry + 0.14, 6.45, 0.34, sec_title, font_size=16.5, bold=True, color=t_col)
        add_textbox(slide, 5.98, ry + 0.50, 6.45, 0.32, sec_sub, font_size=12, color=s_col)

    add_notes(slide, notes_txt)
    return slide


def build_pbi_pair_slide(
    prs, slide_num, kicker, title, subtitle, left_item, right_item, notes_txt
):
    """Side-by-side layout for two full-canvas Power BI dashboard views + takeaway cards."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(slide, slide_num, kicker, title, C_ORANGE)
    add_textbox(slide, 0.55, 1.06, 12.25, 0.36, subtitle, font_size=12.5, color=C_BODY)

    items = [
        (0.55, left_item),
        (6.80, right_item),
    ]
    for bx, (img_tuple, cap_txt, card_title, card_body, accent_c) in items:
        if img_tuple:
            ip, isize = img_tuple
            fit_image_framed(
                slide, ip, isize, bx, 1.50, 6.00, 3.94,
                frame_color=C_DARK_FRAME, border_color=accent_c, pad=0.08,
                caption=cap_txt
            )
        add_rect(slide, bx, 5.60, 6.00, 1.26, fill_color=C_WHITE, line_color=C_LINE, line_pt=1.2, corner_adj=0.08)
        add_rect(slide, bx, 5.60, 0.08, 1.26, fill_color=accent_c, line_color=None, rounded=False)
        add_textbox(slide, bx + 0.22, 5.68, 5.64, 0.30, card_title, font_size=13.5, bold=True, color=accent_c)
        add_textbox(slide, bx + 0.22, 6.00, 5.64, 0.78, card_body, font_size=11.5, color=C_BODY)

    add_notes(slide, notes_txt)
    return slide


def build_insight_visual_slide(
    prs, slide_num, kicker_title, stat_str, stat_color, headline_txt, rec_txt,
    img_tuple, img_caption, proof_pills, notes_txt
):
    """Unified high-impact layout for Insights 1-5: Big Number + Recommendation + Complementary Dashboard."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(slide, slide_num, "05 · Insights & Recommendations", kicker_title, stat_color)

    # Left Column (x=0.55, w=4.90, spans y=1.24..6.70)
    add_textbox(slide, 0.55, 1.24, 4.90, 1.05, stat_str, font_size=46, bold=True, color=stat_color)
    add_textbox(slide, 0.55, 2.38, 4.90, 1.72, headline_txt, font_size=14.5, color=C_BODY)

    add_rect(slide, 0.55, 4.26, 4.90, 2.44, fill_color=C_NAVY, line_color=stat_color, line_pt=1.5, corner_adj=0.07)
    add_textbox(slide, 0.80, 4.46, 4.40, 0.28, "WHAT WE RECOMMEND", font_size=11, bold=True, color=RGBColor(0x38, 0xBD, 0xF8))
    add_textbox(slide, 0.80, 4.82, 4.40, 1.70, rec_txt, font_size=13.5, color=C_WHITE)

    # Right Column (x=5.70, w=7.10, spans y=1.28..6.70)
    if img_tuple:
        ip, isize = img_tuple
        fit_image_framed(
            slide, ip, isize, 5.70, 1.28, 7.10, 4.44,
            frame_color=C_DARK_FRAME, border_color=stat_color, pad=0.08,
            caption=img_caption
        )

    for idx, (pval, plbl) in enumerate(proof_pills):
        px = 5.70 + idx * 2.42
        add_rect(slide, px, 5.86, 2.26, 0.84, fill_color=C_WHITE, line_color=C_LINE, line_pt=1.2, corner_adj=0.12)
        add_rect(slide, px, 5.86, 2.26, 0.05, fill_color=stat_color, line_color=None, rounded=False)
        add_textbox(slide, px + 0.08, 5.96, 2.10, 0.34, pval, font_size=14, bold=True, color=stat_color, align=PP_ALIGN.CENTER)
        add_textbox(slide, px + 0.08, 6.34, 2.10, 0.28, plbl, font_size=9.5, color=C_MUTED, align=PP_ALIGN.CENTER)

    add_notes(slide, notes_txt)
    return slide


def build_insight_base(
    prs, slide_num, kicker_title, stat_str, stat_color, headline_txt, rec_txt, notes_txt
):
    """Unified left-column Insight + Recommendation layout paired with a right-side chart."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_chrome(slide, slide_num, "05 · Insights & Recommendations", kicker_title, stat_color)

    add_textbox(slide, 0.55, 1.24, 5.55, 1.05, stat_str, font_size=46, bold=True, color=stat_color)
    add_textbox(slide, 0.55, 2.38, 5.55, 1.72, headline_txt, font_size=14.5, color=C_BODY)

    add_rect(slide, 0.55, 4.26, 5.55, 2.44, fill_color=C_NAVY, line_color=stat_color, line_pt=1.5, corner_adj=0.07)
    add_textbox(slide, 0.80, 4.46, 5.05, 0.28, "WHAT WE RECOMMEND", font_size=11, bold=True, color=RGBColor(0x38, 0xBD, 0xF8))
    add_textbox(slide, 0.80, 4.82, 5.05, 1.70, rec_txt, font_size=13.5, color=C_WHITE)

    add_notes(slide, notes_txt)
    return slide


def build_deck():
    assets = load_assets()
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W_IN)
    prs.slide_height = Inches(SLIDE_H_IN)
    blank = prs.slide_layouts[6]

    # ==================================================================
    # SLIDE 1: TITLE SLIDE (DARK DEEP-SAPPHIRE KEYNOTE COVER)
    # ==================================================================
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, C_NAVY)
    add_rect(s1, 0, 0, SLIDE_W_IN, 0.08, fill_color=C_CYAN, line_color=None, rounded=False)

    add_badge_pill(s1, 0.60, 0.40, 3.60, 0.38, "DIGITAL EGYPT PIONEERS INITIATIVE (DEPI)", C_NAVY_MID, RGBColor(0x38, 0xBD, 0xF8), C_CYAN, font_size=10)
    add_badge_pill(s1, 4.35, 0.40, 2.65, 0.38, "Track: Professional Data Analytics", C_NAVY_MID, RGBColor(0xE2, 0xE8, 0xF0), C_BLUE, font_size=10)
    add_badge_pill(s1, 9.65, 0.40, 3.10, 0.38, "Supervisor: Dr. Amal Mahmoud", C_NAVY_MID, RGBColor(0xC4, 0xB5, 0xFD), C_PURPLE, font_size=10.5)

    add_textbox(
        s1, 0.60, 1.50, 6.35, 2.45,
        "Global Climate Change &\nEnergy Transition\nAnalytics Observatory",
        font_size=34, bold=True, color=C_WHITE
    )
    add_rect(s1, 0.60, 4.18, 1.60, 0.06, fill_color=C_CYAN, line_color=None, rounded=False)
    add_textbox(
        s1, 0.60, 4.44, 6.10, 1.05,
        "Tracking 176 Years of Global Emissions, Atmospheric Warming & Clean Power Grids — with a Dedicated Egypt (EGY) Spotlight",
        font_size=15.5, color=RGBColor(0xCB, 0xD5, 0xE1)
    )
    add_textbox(
        s1, 0.60, 6.32, 6.10, 0.42,
        "DEPI  |  Round 5  |  Team 4  |  2026",
        font_size=13.5, bold=True, color=RGBColor(0x38, 0xBD, 0xF8)
    )

    if "slide1_hero" in assets:
        hp, hs = assets["slide1_hero"]
        fit_image_framed(
            s1, hp, hs, 7.00, 1.38, 5.75, 4.68,
            frame_color=C_NAVY, border_color=C_NAVY_MID, pad=0.06,
            caption="Global Climate Telemetry · Clean Energy Transition · Warehouse Intelligence"
        )

    add_notes(s1, """Good [morning/afternoon] everyone, and thank you to our supervisor, Dr. Amal Mahmoud, and the DEPI evaluation panel. We are Team 4 from the Professional Data Analytics track, and today we present our graduation project: the Global Climate Change & Energy Transition Analytics Observatory—integrating 176 years of emissions, atmospheric warming, macroeconomics, and electricity grid data with a deep dive on Egypt.""")

    # ==================================================================
    # SLIDE 2: MEET THE TEAM (NO PHOTO PLACEHOLDERS + BALANCED CARDS)
    # ==================================================================
    s2 = prs.slides.add_slide(blank)
    set_bg(s2, C_BG)
    add_rect(s2, 0, 0, SLIDE_W_IN, 0.06, fill_color=C_BLUE, line_color=None, rounded=False)
    add_textbox(s2, 0.55, 0.24, 6.5, 0.26, "THE PEOPLE BEHIND THE DATA", font_size=11, bold=True, color=C_BLUE)
    add_textbox(s2, 0.55, 0.50, 7.5, 0.54, "Meet the Team", font_size=30, bold=True, color=C_INK)
    add_badge_pill(s2, 10.12, 0.34, 2.75, 0.36, "DEPI · Round 5 · Team 4", C_BLUE_SOFT, C_BLUE, C_BLUE_BD, font_size=10)

    members = [
        ("Steven Maged Kassed", "Track A · Atmospheric & 3D Observatory", "Atmospheric forcing, 3D Web Observatory & pipeline lead", "stev777e", "https://github.com/stev777e", C_BLUE, C_BLUE_SOFT),
        ("Amr Ahmed Mahmoud", "Track 2 · EDGAR GHG Inventory ETL", "EDGAR 2026 GHG ingestion, sector & gas inventory ETL", "amrabdelgyd", "https://github.com/amrabdelgyd", C_PURPLE, C_PURPLE_SOFT),
        ("Mahmoud Hafez Abdel Fattah", "Track B · Macro, LULUCF & Tableau", "Macroeconomic decoupling, BLUE LULUCF & Tableau", "Astroz8", "https://github.com/Astroz8", C_CYAN, C_CYAN_SOFT),
        ("Ahmed Mahmoud Ahmed", "Track 4 · OWID Energy & ML Models", "OWID clean energy transition, grid CI & ML models", "ahmedmahmoudalkomya", "https://github.com/ahmedmahmoudalkomya", C_GREEN, C_GREEN_SOFT),
    ]
    for i, (name, track, role_desc, user, url, col, soft) in enumerate(members):
        cx = 0.55 + i * 3.12
        add_rect(s2, cx, 1.38, 2.94, 4.46, fill_color=C_WHITE, line_color=C_LINE, line_pt=1.3, corner_adj=0.06)
        add_rect(s2, cx, 1.38, 2.94, 0.10, fill_color=col, line_color=None, rounded=False)

        add_textbox(s2, cx + 0.14, 1.60, 2.66, 0.28, f"MEMBER 0{i + 1}", font_size=10, bold=True, color=col, align=PP_ALIGN.CENTER)
        add_textbox(s2, cx + 0.14, 1.94, 2.66, 0.72, name, font_size=16.5, bold=True, color=C_INK, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_badge_pill(s2, cx + 0.16, 2.76, 2.62, 0.38, track, soft, col, font_size=9.5)
        add_textbox(s2, cx + 0.18, 3.26, 2.58, 0.80, role_desc, font_size=11.5, color=C_BODY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

        add_rect(s2, cx + 0.16, 4.20, 2.62, 1.44, fill_color=C_SOFT, line_color=C_LINE, line_pt=1.0, corner_adj=0.12)
        add_textbox(s2, cx + 0.20, 4.34, 2.54, 0.26, "GitHub Profile", font_size=10.5, bold=True, color=C_MUTED, align=PP_ALIGN.CENTER)
        add_textbox(s2, cx + 0.16, 4.68, 2.62, 0.76, f"github.com/\n{user}", font_size=11.5, bold=True, color=col, align=PP_ALIGN.CENTER, hyperlink=url)

    repo_url = "https://github.com/stev777e/Climate-change-Depi"
    add_rect(s2, 0.55, 6.08, 12.25, 0.60, fill_color=C_BLUE_SOFT, line_color=C_BLUE_BD, line_pt=1.2, corner_adj=0.18)
    add_textbox(
        s2, 0.75, 6.18, 11.85, 0.40,
        f"Team Project GitHub:  {repo_url}   ·   Supervised by Dr. Amal Mahmoud · DEPI Round 5",
        font_size=12.5, bold=True, color=C_BLUE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, hyperlink=repo_url
    )
    add_textbox(s2, 11.4, 7.14, 1.48, 0.26, f"2 / {TOTAL_SLIDES}", font_size=10, bold=True, color=C_MUTED, align=PP_ALIGN.RIGHT)

    add_notes(s2, """Here is Team 4 behind this work, supervised by Dr. Amal Mahmoud. Steven Maged Kassed led Track A atmospheric forcing and our interactive 3D observatory; Amr Ahmed Mahmoud handled Track 2 EDGAR greenhouse gas ingestion; Mahmoud Hafez Abdel Fattah led Track B macroeconomic decoupling and LULUCF land use; and Ahmed Mahmoud Ahmed built Track 4 OWID clean energy analysis and ML models. Every member's clickable GitHub profile and our unified repository are linked right on the slide.""")

    # ==================================================================
    # SLIDE 3: AGENDA (0 OF 5)
    # ==================================================================
    build_agenda_slide(
        prs, 3, active_from=1,
        status_sub="What we will cover today",
        notes_txt="Our presentation follows five structured stages: why global climate warming and Egypt's emissions matter, the four data engineering challenges we solved, our multi-track methodology and data warehouse contract, the four tools in our analytics stack, and five core findings with concrete recommendations."
    )

    # ==================================================================
    # SLIDE 4: 01 · INTRODUCTION
    # ==================================================================
    s4 = prs.slides.add_slide(blank)
    add_chrome(s4, 4, "01 · Introduction", "Who Drives Warming — and Where Does Egypt Stand?", C_BLUE)

    add_textbox(
        s4, 0.55, 1.15, 12.25, 0.78,
        "Global GHG emissions reached 54.1 Gt CO₂e in 2025 while decadal warming doubled to +0.298 °C/decade. National totals hide stark sector, fossil-grid, and economic decoupling gaps — we unite 176 years of global records to uncover the real drivers and benchmark Egypt.",
        font_size=14.5, color=C_BODY
    )

    intro_stats = [
        ("1850–2026", "176 years across 4 tracks", C_BLUE),
        ("208+ / 4", "Nations & global macro benchmarks", C_PURPLE),
        ("61,787", "Normalized warehouse records", C_CYAN),
    ]
    for i, (val, lbl, col) in enumerate(intro_stats):
        ix = 0.55 + i * 4.18
        add_rect(s4, ix, 2.15, 3.92, 1.72, fill_color=C_WHITE, line_color=C_LINE, line_pt=1.3, corner_adj=0.08)
        add_rect(s4, ix, 2.15, 3.92, 0.08, fill_color=col, line_color=None, rounded=False)
        add_textbox(s4, ix + 0.15, 2.46, 3.62, 0.65, val, font_size=34, bold=True, color=col, align=PP_ALIGN.CENTER)
        add_textbox(s4, ix + 0.15, 3.22, 3.62, 0.40, lbl, font_size=13.5, bold=True, color=C_MUTED, align=PP_ALIGN.CENTER)

    add_textbox(s4, 0.55, 4.22, 6.0, 0.36, "Four Analytical Lenses on the Same Question", font_size=16, bold=True, color=C_INK)
    lenses = [
        ("01", "Atmospheric Forcing", "Temp anomalies, CO₂, CH₄, N₂O & CFC-12 (1979–2026)", C_BLUE, C_BLUE_SOFT),
        ("02", "Emitters & Sectors", "208 countries, 8 sectors, 4 gases & bunkers (1970–2025)", C_PURPLE, C_PURPLE_SOFT),
        ("03", "GDP Decoupling & Sinks", "Real GDP, population & BLUE LULUCF (1850–2025)", C_GREEN, C_GREEN_SOFT),
        ("04", "Power Grids & Egypt", "Grid CI, coal tiers, clean mix & EGY spotlight", C_ORANGE, C_ORANGE_SOFT),
    ]
    for i, (badge, ltitle, lsub, col, soft) in enumerate(lenses):
        lx = 0.55 + i * 3.12
        add_rect(s4, lx, 4.72, 2.94, 2.05, fill_color=C_WHITE, line_color=C_LINE, line_pt=1.3, corner_adj=0.08)
        add_oval(s4, lx + 0.22, 4.96, 0.54, 0.54, fill_color=soft, line_color=col, line_pt=1.4)
        add_textbox(s4, lx + 0.22, 5.06, 0.54, 0.34, badge, font_size=13, bold=True, color=col, align=PP_ALIGN.CENTER)
        add_textbox(s4, lx + 0.88, 5.02, 1.92, 0.44, ltitle, font_size=14, bold=True, color=C_INK)
        add_textbox(s4, lx + 0.22, 5.66, 2.50, 0.92, lsub, font_size=12, color=C_BODY)

    add_notes(s4, """To frame our study: global emissions hit 54.1 gigatons in 2025, and warming has accelerated to nearly +0.3 degrees per decade. Rather than looking at carbon in isolation, we examine climate change through four linked lenses spanning 176 years, over 208 nations, and nearly 62,000 warehouse records: atmospheric forcing, national sector and gas inventories, economic decoupling with land-use carbon sinks, and electricity grid decarbonization—with Egypt as our local benchmark.""")

    # ==================================================================
    # SLIDE 5: AGENDA CHECKPOINT (COVERED 1 OF 5)
    # ==================================================================
    build_agenda_slide(
        prs, 5, active_from=2,
        status_sub="Covered 1 of 5.\nUp next: Challenges",
        notes_txt="With the question framed, let us look at the four engineering challenges that broke naive approaches to these climate datasets."
    )

    # ==================================================================
    # SLIDE 6: 02 · CHALLENGES WE FACED
    # ==================================================================
    s6 = prs.slides.add_slide(blank)
    add_chrome(s6, 6, "02 · Challenges We Faced", "Challenges We Ran Into Along the Way", C_RED)

    chals = [
        ("01 · HETEROGENEOUS FORMATS", "4 Tracks, 14+ Scattered Source Files",
         "Monthly CSVs, wide 56-year EDGAR Excel sheets, multi-century GDP/BLUE tables & energy mixes arrived in conflicting layouts — unified via Python ETL into 6 clean tables.", C_BLUE, C_BLUE_SOFT),
        ("02 · GRANULARITY MISMATCH", "Multi-Grain Joins Trigger 26× Fan-Out",
         "Benchmark rows carry up to 26 sector/gas rows per country-year; joining them directly onto GDP inflates economic totals by 26× — solved by isolating grain-specific facts.", C_ORANGE, C_ORANGE_SOFT),
        ("03 · ENTITY CONTAMINATION", "World Totals Double-Count Nations (~2.0×)",
         "GLOBAL TOTAL (54.1 Gt), EU27, AIR, SEA & WLD sit alongside 208 countries in raw data — solved via explicit location_type classification and separate macro tables.", C_RED, C_RED_SOFT),
        ("04 · STATISTICAL ACCURACY", "Averaged Ratios & 64%–87% NULL Bloat",
         "Averaging country intensities equal-weights tiny islands with China, while forcing 1850–2026 into one flat table leaves 87% NULLs — solved via Ratio-of-Sums DAX & Galaxy modeling.", C_PURPLE, C_PURPLE_SOFT),
    ]
    for i, (tag, ctitle, cdesc, col, soft) in enumerate(chals):
        col_i, row_i = i % 2, i // 2
        cx = 0.55 + col_i * 6.26
        cy = 1.24 + row_i * 2.86
        add_rect(s6, cx, cy, 6.00, 2.66, fill_color=C_WHITE, line_color=C_LINE, line_pt=1.3, corner_adj=0.06)
        add_rect(s6, cx, cy, 6.00, 0.08, fill_color=col, line_color=None, rounded=False)
        add_badge_pill(s6, cx + 0.28, cy + 0.28, 2.75, 0.34, tag, soft, col, font_size=10)
        add_textbox(s6, cx + 0.28, cy + 0.74, 5.44, 0.40, ctitle, font_size=17, bold=True, color=C_INK)
        add_textbox(s6, cx + 0.28, cy + 1.24, 5.44, 1.22, cdesc, font_size=13, color=C_BODY)

    add_notes(s6, """We hit four major engineering traps while inspecting the raw sources. First, 14+ source files used completely incompatible wide vs. long formats. Second, joining multi-sector benchmark tables directly onto GDP creates a 26-times fan-out error. Third, world aggregates like GLOBAL TOTAL and international aviation sit right inside the raw country lists, which would double world emissions. Fourth, global carbon intensity must always be calculated as SUM over SUM—not AVERAGE of country ratios—and keeping mismatched years separate prevents 64% to 87% NULL bloat.""")

    # ==================================================================
    # SLIDE 7: AGENDA CHECKPOINT (COVERED 2 OF 5)
    # ==================================================================
    build_agenda_slide(
        prs, 7, active_from=3,
        status_sub="Covered 2 of 5.\nUp next: Methodology",
        notes_txt="Next, let us walk through our Methodology: the datasets we unified, the warehouse schema, column definitions, and our quality validation pipeline."
    )

    # ==================================================================
    # SLIDE 8: 03 · THE DATASET
    # ==================================================================
    s8 = prs.slides.add_slide(blank)
    add_chrome(s8, 8, "03 · Methodology", "The Dataset & Integrated Sources", C_CYAN)

    ds_tiles = [
        ("61,787", "Normalized Rows", C_BLUE),
        ("6", "Galaxy Tables", C_PURPLE),
        ("176", "Years (1850–2026)", C_CYAN),
        ("208+", "Sovereign Nations", C_GREEN),
        ("4", "Data Tracks", C_ORANGE),
        ("10", "SQL Views", C_BLUE),
    ]
    for i, (v, l, col) in enumerate(ds_tiles):
        tx = 0.55 + i * 2.08
        add_rect(s8, tx, 1.22, 1.92, 1.48, fill_color=C_WHITE, line_color=C_LINE, line_pt=1.3, corner_adj=0.10)
        add_rect(s8, tx, 1.22, 1.92, 0.07, fill_color=col, line_color=None, rounded=False)
        add_textbox(s8, tx + 0.08, 1.48, 1.76, 0.56, v, font_size=26, bold=True, color=col, align=PP_ALIGN.CENTER)
        add_textbox(s8, tx + 0.08, 2.12, 1.76, 0.40, l, font_size=11, bold=True, color=C_MUTED, align=PP_ALIGN.CENTER)

    # Bottom Left Dark Source Card
    add_rect(s8, 0.55, 3.00, 4.45, 3.85, fill_color=C_NAVY, line_color=C_CYAN, line_pt=1.3, corner_adj=0.06)
    add_badge_pill(s8, 0.82, 3.28, 1.85, 0.34, "DATA PROVENANCE", C_NAVY_MID, RGBColor(0x38, 0xBD, 0xF8), C_CYAN, font_size=10)
    add_textbox(s8, 0.82, 3.74, 3.90, 0.42, "4 Authoritative Global Tracks", font_size=19, bold=True, color=C_WHITE)
    add_textbox(
        s8, 0.82, 4.24, 3.90, 2.38,
        "• Atmospheric & Global Temp (NOAA / GISS Monthly)\n"
        "• EDGAR 2026 GHG Booklet (EU JRC / IEA)\n"
        "• Global Carbon Budget BLUE LULUCF, GDP & Population\n"
        "• Our World in Data (OWID) Electricity & Energy Mix",
        font_size=13, color=RGBColor(0xE2, 0xE8, 0xF0)
    )

    # Bottom Right Coverage Cards
    tracks = [
        ("Track A · Global Climate", "1979–2026 (573 monthly rows)", "track_a_monthly_global_climate_1979_2026.csv · ch4_mm_gl.csv", C_BLUE),
        ("Track 2 · EDGAR 2026 GHG", "1970–2025 (11,648 nation + 3,528 macro)", "EDGAR_2026_GHG_booklet_2026.xlsx · person2_edgar_clean.csv", C_PURPLE),
        ("Track B · Economy & LULUCF", "1850–2025 (40,492 country-year rows)", "GDP · POPULATION · CO2 EMMISIONS BLUE · TOTAL EMISSIONS", C_GREEN),
        ("Track 4 · OWID Energy Mix", "2000–2023 (5,260 grid & clean rows)", "owid-energy-data.csv · cleaned_data.csv", C_ORANGE),
    ]
    for i, (tt, tspan, tfiles, col) in enumerate(tracks):
        ty = 3.00 + i * 0.99
        add_rect(s8, 5.24, ty, 7.56, 0.88, fill_color=C_WHITE, line_color=C_LINE, line_pt=1.2, corner_adj=0.12)
        add_rect(s8, 5.24, ty, 0.10, 0.88, fill_color=col, line_color=None, rounded=False)
        add_textbox(s8, 5.50, ty + 0.10, 3.25, 0.30, tt, font_size=13.5, bold=True, color=col)
        add_textbox(s8, 8.85, ty + 0.10, 3.75, 0.30, tspan, font_size=11.5, bold=True, color=C_MUTED, align=PP_ALIGN.RIGHT)
        add_textbox(s8, 5.50, ty + 0.44, 7.10, 0.32, tfiles, font_size=10.5, color=C_BODY, font_name=FONT_CODE)

    add_notes(s8, """Our unified warehouse contains 61,787 normalized rows organized into 6 tables and 10 SQL views across 176 years and 208+ sovereign nations. On the left are our four primary sources: monthly atmospheric observations, the 2026 EDGAR emissions inventory, historical GDP/population/BLUE land-use data, and Our World in Data's electricity mix dataset.""")

    # ==================================================================
    # SLIDE 9: 03 · DATA PREVIEW (NATIVE POWERPOINT TABLE)
    # ==================================================================
    s9 = prs.slides.add_slide(blank)
    add_chrome(s9, 9, "03 · Methodology", "Data Preview (fact_country_emissions · 2025 Sample)", C_BLUE)

    headers = ["year", "location_code", "location_name", "total_ghg_mt", "power_gen", "transport", "co2_mt", "methane_ch4_mt"]
    rows_data = [
        ["2025", "CHN", "China", "15,981.0", "6,634.1", "1,119.8", "13,057.1", "1,480.9"],
        ["2025", "USA", "United States", "6,018.3", "1,573.5", "1,750.0", "4,739.1", "850.7"],
        ["2025", "IND", "India", "4,508.0", "1,571.7", "381.7", "3,209.6", "883.4"],
        ["2025", "RUS", "Russia", "2,574.4", "892.2", "284.1", "2,010.3", "426.9"],
        ["2025", "DEU", "Germany", "660.4", "180.2", "138.4", "567.8", "53.7"],
        ["2025", "EGY", "Egypt", "390.9", "88.4", "74.6", "295.8", "57.1"],
    ]
    tbl_shape = s9.shapes.add_table(7, 8, Inches(0.55), Inches(1.22), Inches(12.25), Inches(3.82))
    tbl = tbl_shape.table
    col_widths = [0.85, 1.45, 1.75, 1.65, 1.55, 1.55, 1.65, 1.80]
    for ci, w in enumerate(col_widths):
        tbl.columns[ci].width = Inches(w)

    for ci, htxt in enumerate(headers):
        cell = tbl.cell(0, ci)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_NAVY
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER if ci < 2 else (PP_ALIGN.LEFT if ci == 2 else PP_ALIGN.RIGHT)
        r = p.add_run()
        r.text = htxt
        r.font.name = FONT_CODE
        r.font.size = Pt(11)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

    for ri, rvals in enumerate(rows_data, 1):
        is_egy = rvals[1] == "EGY"
        bg = C_EGY_ROW if is_egy else (C_WHITE if ri % 2 == 1 else C_SOFT)
        for ci, val in enumerate(rvals):
            cell = tbl.cell(ri, ci)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if ci < 2 else (PP_ALIGN.LEFT if ci == 2 else PP_ALIGN.RIGHT)
            r = p.add_run()
            r.text = val
            r.font.name = FONT_MAIN if ci == 2 else FONT_CODE
            r.font.size = Pt(11.5)
            r.font.bold = is_egy or ci == 1
            r.font.color.rgb = C_INK

    # Bottom 2 Cards: Dimensions & Measures
    add_rect(s9, 0.55, 5.26, 6.00, 1.58, fill_color=C_WHITE, line_color=C_LINE, line_pt=1.3, corner_adj=0.08)
    add_rect(s9, 0.55, 5.26, 6.00, 0.07, fill_color=C_BLUE, line_color=None, rounded=False)
    add_textbox(s9, 0.80, 5.44, 5.50, 0.34, "Conformed & Grain Dimensions", font_size=15, bold=True, color=C_BLUE)
    add_textbox(s9, 0.80, 5.82, 5.50, 0.88, "location_code (ISO-3 / macro), location_name, location_type, year, record_date (monthly), gas_type, sector, coal_tier, clean_energy_tier", font_size=12.5, color=C_BODY)

    add_rect(s9, 6.80, 5.26, 6.00, 1.58, fill_color=C_WHITE, line_color=C_LINE, line_pt=1.3, corner_adj=0.08)
    add_rect(s9, 6.80, 5.26, 6.00, 0.07, fill_color=C_GREEN, line_color=None, rounded=False)
    add_textbox(s9, 7.05, 5.44, 5.50, 0.34, "Core Quantitative Measures", font_size=15, bold=True, color=C_GREEN)
    add_textbox(s9, 7.05, 5.82, 5.50, 0.88, "total_ghg_mt, 8 sector columns, 4 gas columns, temp_change_c, co2_ppm, real_gdp_usd, population, land_use_co2_tgc, grid_carbon_intensity_g_kwh", font_size=12.5, color=C_BODY)

    add_notes(s9, """Here is an actual live sample of our normalized 2025 emissions table—with China at nearly 16 gigatons down to Egypt highlighted at 390.9 megatons. Below the preview, every column in our warehouse falls cleanly into conformed dimensions like ISO-3 country code and location type, or typed quantitative measures across GHG, climate forcing, GDP, and electricity intensity.""")

    # ==================================================================
    # SLIDE 10: 03 · WHAT EACH KEY COLUMN MEANS (2×5 GLOSSARY)
    # ==================================================================
    s10 = prs.slides.add_slide(blank)
    add_chrome(s10, 10, "03 · Methodology", "What Each Key Column Means", C_BLUE)

    cols_glossary = [
        ("location_code", "ISO-3 key (EGY, CHN, USA) or macro ID (GLOBAL TOTAL, EU27, AIR, SEA)", True),
        ("location_type", "Governance filter: country vs macro_region vs aggregate — stops 2× totals", True),
        ("year & record_date", "Annual grain (1850–2026) & monthly observation date (1979–2026)", True),
        ("sector & gas_type", "8 EDGAR sectors (Power, Transport, etc.) & 4 gases (CO₂, CH₄, N₂O, F-gas)", True),
        ("total_ghg_mt", "Total greenhouse gas emissions in Mt CO₂-equivalent", False),
        ("temp_change_c & co2_ppm", "Global surface temperature anomaly (°C) & atmospheric CO₂ concentration", False),
        ("real_gdp_usd & population", "Real GDP (USD) & headcount for decoupling & Ratio-of-Sums intensities", False),
        ("land_use_co2_tgc", "BLUE land-use net flux (Tg C/yr): negative = carbon sink, positive = emitter", False),
        ("grid_carbon_intensity_g_kwh", "Power grid emissions intensity (gCO₂ per kWh generated, 2000–2023)", False),
        ("coal_tier & clean_energy_tier", "Categorical transition tiers used in Welch ANOVA & clean-grid benchmarks", False),
    ]
    for i, (cname, cdesc, is_dim) in enumerate(cols_glossary):
        ci, ri = i % 2, i // 2
        gx = 0.55 + ci * 6.25
        gy = 1.18 + ri * 1.14
        fill_c = C_WHITE if is_dim else C_BLUE_SOFT
        border_c = C_LINE if is_dim else C_BLUE_BD
        title_c = C_INK if is_dim else C_BLUE
        add_rect(s10, gx, gy, 6.00, 1.00, fill_color=fill_c, line_color=border_c, line_pt=1.2, corner_adj=0.14)
        add_textbox(s10, gx + 0.24, gy + 0.12, 5.52, 0.30, cname, font_size=13.5, bold=True, color=title_c, font_name=FONT_CODE)
        add_textbox(s10, gx + 0.24, gy + 0.46, 5.52, 0.44, cdesc, font_size=11.8, color=C_BODY)

    add_notes(s10, """This schema dictionary documents the ten most critical columns across our six normalized tables—separating white governance dimensions at the top from blue quantitative measures and transition tiers below, so any SQL query, DAX measure, or Tableau formula behaves consistently.""")

    # ==================================================================
    # SLIDE 11: 03 · DATA PROCESSING PIPELINE & QA
    # ==================================================================
    s11 = prs.slides.add_slide(blank)
    add_chrome(s11, 11, "03 · Methodology", "Data Processing Pipeline & Quality Checks", C_GREEN)

    pipe_steps = [
        ("01", "4 Raw Tracks", "14+ CSV/XLSX files\n1850–2026", C_DARK_FRAME, C_WHITE),
        ("02", "Melt & Type", "Unpivot 56 EDGAR yrs\n& ISO-3 unify", C_DARK_FRAME, C_WHITE),
        ("03", "Isolate Macros", "Separate GLOBAL,\nEU27, AIR, SEA", C_DARK_FRAME, C_WHITE),
        ("04", "QA Assertions", "PK uniqueness &\nsubtotal match", C_DARK_FRAME, C_WHITE),
        ("05", "6 Galaxy Tables", "61,787 clean\nwarehouse rows", C_GREEN, C_GREEN_SOFT),
    ]
    for i, (num, stitle, ssub, ico_c, card_bg) in enumerate(pipe_steps):
        px = 0.55 + i * 2.50
        bd = C_GREEN if i == 4 else C_LINE
        add_rect(s11, px, 1.38, 2.26, 2.34, fill_color=card_bg, line_color=bd, line_pt=1.4, corner_adj=0.09)
        add_oval(s11, px + 0.78, 1.60, 0.70, 0.70, fill_color=ico_c, line_color=None)
        add_textbox(s11, px + 0.78, 1.77, 0.70, 0.36, num, font_size=16, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
        add_textbox(s11, px + 0.12, 2.44, 2.02, 0.36, stitle, font_size=15, bold=True, color=C_INK, align=PP_ALIGN.CENTER)
        add_textbox(s11, px + 0.12, 2.86, 2.02, 0.68, ssub, font_size=12, color=C_BODY, align=PP_ALIGN.CENTER)
        if i < 4:
            add_textbox(s11, px + 2.26, 2.34, 0.24, 0.42, "›", font_size=24, bold=True, color=C_MUTED, align=PP_ALIGN.CENTER)

    add_rect(s11, 0.55, 4.04, 12.25, 2.74, fill_color=C_WHITE, line_color=C_LINE, line_pt=1.3, corner_adj=0.06)
    add_textbox(s11, 0.85, 4.24, 11.65, 0.38, "Automated Quality Checks on the Normalized Warehouse", font_size=17, bold=True, color=C_INK)
    qa_checks = [
        "0 duplicate (location_code, year) or (record_date) primary keys",
        "GLOBAL TOTAL, EU27, AIR, SEA & WLD isolated from nation sums",
        "SUM(8 sectors) and SUM(4 gases) reconciled to total_ghg_mt",
        "True historical windows preserved (no synthetic 0s in 1850–1999)",
    ]
    for i, qtxt in enumerate(qa_checks):
        ci, ri = i % 2, i // 2
        qx = 0.85 + ci * 5.85
        qy = 4.86 + ri * 0.86
        add_oval(s11, qx, qy + 0.04, 0.42, 0.42, fill_color=C_GREEN, line_color=None)
        add_textbox(s11, qx, qy + 0.08, 0.42, 0.34, "✓", font_size=15, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
        add_textbox(s11, qx + 0.56, qy + 0.04, 5.10, 0.48, qtxt, font_size=13, bold=True, color=C_BODY, anchor=MSO_ANCHOR.MIDDLE)

    add_notes(s11, """Our ETL pipeline transforms over 14 raw files through five controlled steps into six normalized Galaxy tables totaling 61,787 rows. Every export passes four automated checks: zero duplicate primary keys, strict macro entity isolation, exact sector and gas subtotal reconciliation, and zero fake zero-padding on missing historical energy years.""")

    # ==================================================================
    # SLIDE 12: AGENDA CHECKPOINT (COVERED 3 OF 5)
    # ==================================================================
    build_agenda_slide(
        prs, 12, active_from=4,
        status_sub="Covered 3 of 5.\nUp next: Tools",
        notes_txt="With our clean warehouse in place, let us examine Section 4—the four tools powering our analysis, relational modeling, and visual delivery."
    )

    # ==================================================================
    # SLIDE 13: 04 · TOOLS WE USED
    # ==================================================================
    s13 = prs.slides.add_slide(blank)
    add_chrome(s13, 13, "04 · Tools & Stack", "Tools We Used Across the Pipeline", C_PURPLE)

    tools = [
        ("Python", "Pandas · NumPy · SciPy · Plotly", "ETL cleaning, statistical/ML modeling, 3D Web Observatory & static charts.", C_BLUE, C_BLUE_SOFT, "PY"),
        ("SQL (MySQL 8.0)", "InnoDB · MySQL Workbench", "Kimball Galaxy schema (6 tables, 10 views), FKs & analytical SQL queries.", C_CYAN, C_CYAN_SOFT, "SQL"),
        ("Tableau", "Desktop · Custom .tps Theme", "6-dashboard interactive workbook with logical noodle relationships & filters.", C_PURPLE, C_PURPLE_SOFT, "TB"),
        ("Power BI", "Desktop · 24-Calc DAX Core", "Conformed DimYear model, Ratio-of-Sums DAX & custom .json theme.", C_ORANGE, C_ORANGE_SOFT, "PBI"),
    ]
    for i, (tname, tstack, tuse, col, soft, abbr) in enumerate(tools):
        tx = 0.55 + i * 3.12
        add_rect(s13, tx, 1.32, 2.94, 5.38, fill_color=C_WHITE, line_color=C_LINE, line_pt=1.3, corner_adj=0.06)
        add_rect(s13, tx, 1.32, 2.94, 0.08, fill_color=col, line_color=None, rounded=False)
        add_oval(s13, tx + 0.77, 1.72, 1.40, 1.40, fill_color=soft, line_color=col, line_pt=2.0)
        add_textbox(s13, tx + 0.77, 2.18, 1.40, 0.48, abbr, font_size=24, bold=True, color=col, align=PP_ALIGN.CENTER)
        add_textbox(s13, tx + 0.16, 3.36, 2.62, 0.40, tname, font_size=19, bold=True, color=C_INK, align=PP_ALIGN.CENTER)
        add_textbox(s13, tx + 0.16, 3.80, 2.62, 0.36, tstack, font_size=11, bold=True, color=col, align=PP_ALIGN.CENTER)
        add_textbox(s13, tx + 0.22, 4.42, 2.50, 0.28, "USED FOR", font_size=10, bold=True, color=C_GREEN, align=PP_ALIGN.CENTER)
        add_textbox(s13, tx + 0.22, 4.74, 2.50, 1.50, tuse, font_size=12.5, color=C_BODY, align=PP_ALIGN.CENTER)

    add_notes(s13, """Our pipeline rests on four industry-standard tools: Python with Pandas, NumPy, SciPy, and Plotly.js for ETL, ML modeling, and our custom 3D observatory; MySQL 8.0 for the relational Galaxy Warehouse; Tableau for multi-page visual storytelling; and Power BI for Ratio-of-Sums DAX modeling.""")

    # ==================================================================
    # SLIDE 14: 04 · PYTHON: ANALYSIS & STATIC VISUALIZATION
    # ==================================================================
    s14 = prs.slides.add_slide(blank)
    add_chrome(s14, 14, "04 · Tools · Python", "Python: Analysis & Static Visualization", C_BLUE)

    py_callouts = [
        ("01", "Cleaning & QA", "Unpivoted wide files, standardized ISO-3 codes & audited missingness across 240 notebook cells.", C_DARK_FRAME),
        ("02", "Statistical & ML Core", "Multi-gas OLS (CO₂–Temp r = +0.939), EKC decoupling, Welch ANOVA & NumPy Grid CI model.", C_GREEN),
        ("03", "Visualization", "Executive static Matplotlib dashboard plus an 11-page standalone 3D web observatory.", C_BLUE),
    ]
    for i, (num, h, d, bcol) in enumerate(py_callouts):
        cy = 1.40 + i * 1.78
        add_oval(s14, 0.55, cy + 0.08, 0.72, 0.72, fill_color=bcol, line_color=None)
        add_textbox(s14, 0.55, cy + 0.24, 0.72, 0.38, num, font_size=16, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
        add_textbox(s14, 1.44, cy + 0.04, 3.65, 0.34, h, font_size=16.5, bold=True, color=C_INK)
        add_textbox(s14, 1.44, cy + 0.42, 3.65, 1.05, d, font_size=12.5, color=C_BODY)

    if "static_dash" in assets:
        sp, ss = assets["static_dash"]
        fit_image_framed(
            s14, sp, ss, 6.00, 1.24, 6.05, 5.58,
            frame_color=C_WHITE, border_color=C_LINE, pad=0.08,
            caption="Climate_Change_Static_Dashboard.png — Executive Multi-Track Statistical Summary"
        )

    add_notes(s14, """In Python, our 240-cell master notebook executes end-to-end preprocessing, statistical hypothesis testing—including multi-gas OLS regressions, Kuznets Curve decoupling, Welch ANOVA across coal tiers, and a NumPy Grid Carbon Intensity model—and outputs both this static executive summary dashboard and our interactive 3D web platform.""")

    # ==================================================================
    # SLIDE 15: 04 · PYTHON INTERACTIVE OBSERVATORY (2 CHOSEN LARGE DASHBOARDS)
    # ==================================================================
    s15 = prs.slides.add_slide(blank)
    add_chrome(s15, 15, "04 · Tools · Python Web Observatory", "Python: 11-Page Interactive Observatory (2 Key Views)", C_BLUE)

    if "python_globe" in assets:
        gp, gs = assets["python_globe"]
        fit_image_framed(
            s15, gp, gs, 0.55, 1.24, 6.00, 4.95,
            frame_color=C_DARK_FRAME, border_color=C_BLUE, pad=0.08,
            caption="Page 01 / 11 · 3D Orthographic Globe (222 Nations · 8 Switchable Metrics)"
        )
    if "python_egypt" in assets:
        ep, es = assets["python_egypt"]
        fit_image_framed(
            s15, ep, es, 6.80, 1.24, 6.00, 4.95,
            frame_color=C_DARK_FRAME, border_color=C_GREEN, pad=0.08,
            caption="Page 11 / 11 · Egypt (EGY) Nile Spotlight & Power Paradox"
        )

    add_rect(s15, 0.55, 6.32, 12.25, 0.54, fill_color=C_BLUE_SOFT, line_color=C_BLUE_BD, line_pt=1.0, corner_adj=0.22)
    add_textbox(
        s15, 0.75, 6.38, 11.85, 0.40,
        "100% Offline Plotly.js + HTML5 Observatory  ·  Calibrated Log10 & Diverging Scales  ·  On-Demand Color Key  ·  11 Synchronized Pages",
        font_size=12, bold=True, color=C_BLUE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE
    )

    add_notes(s15, """From that Python core, we generated an 11-page standalone interactive web observatory. Here are our two flagship pages sized cleanly for readability: Page 1 features a 3D orthographic globe with log-scaled color contrast and an on-demand Color Key covering 222 nations, while Page 11 zooms directly into Egypt's 390.9 megaton emissions, 0.34 decoupling elasticity, and 0%-coal fossil power paradox.""")

    # ==================================================================
    # SLIDE 16: 04 · SQL: DATA MODELING & ANALYSIS
    # ==================================================================
    s16 = prs.slides.add_slide(blank)
    add_chrome(s16, 16, "04 · Tools · MySQL 8.0 Warehouse", "SQL: Data Modeling & Kimball Galaxy Architecture", C_PURPLE)

    sql_left = [
        ("01", "Kimball Galaxy Schema", "1 conformed dim (dim_locations) + 5 grain-isolated facts totaling 61,787 rows.", C_PURPLE),
        ("02", "FK Grain Protection", "Strict foreign keys eliminate 26× GDP fan-out & ~2.0× world double-counting.", C_GREEN),
        ("03", "10 Pre-Built Views", "SQL views power rankings, decadal warming, LULUCF sinks & grid transitions.", C_BLUE),
    ]
    for i, (num, sh, sd, col) in enumerate(sql_left):
        cy = 1.24 + i * 1.44
        add_oval(s16, 0.55, cy + 0.06, 0.64, 0.64, fill_color=col, line_color=None)
        add_textbox(s16, 0.55, cy + 0.19, 0.64, 0.36, num, font_size=14, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
        add_textbox(s16, 1.32, cy + 0.02, 3.45, 0.32, sh, font_size=15, bold=True, color=C_INK)
        add_textbox(s16, 1.32, cy + 0.36, 3.45, 0.90, sd, font_size=12, color=C_BODY)

    add_rect(s16, 0.55, 5.62, 4.25, 1.20, fill_color=C_SOFT, line_color=C_PURPLE, line_pt=1.4, corner_adj=0.10, dashed=True)
    add_textbox(s16, 0.70, 5.76, 3.95, 0.28, "[Optional Drop-In: SQL Query Result]", font_size=11, bold=True, color=C_PURPLE, align=PP_ALIGN.CENTER)
    add_textbox(s16, 0.70, 6.08, 3.95, 0.58, "Leave empty or paste a MySQL SELECT screenshot (e.g., view_top_emitters_2025).", font_size=10, color=C_MUTED, align=PP_ALIGN.CENTER)

    if "sql_eer" in assets:
        sp, ss = assets["sql_eer"]
        fit_image_framed(
            s16, sp, ss, 5.02, 1.22, 7.78, 5.60,
            frame_color=C_WHITE, border_color=C_PURPLE, pad=0.08,
            caption="MySQL Workbench EER Diagram — climate_change_analysis (6 Normalized Tables & 10 Views)"
        )

    add_notes(s16, """In MySQL 8.0, we modeled the warehouse as a Kimball Galaxy constellation—visible here in our MySQL Workbench EER Diagram. Separating monthly climate and macro benchmarks from our three national fact tables anchored to dim_locations gives us rock-solid referential integrity and powers 10 pre-built analytical SQL views.""")

    # ==================================================================
    # SLIDE 17: 04 · TABLEAU (1/2) — MODEL & WHO EMITS? (02/06)
    # ==================================================================
    s17 = prs.slides.add_slide(blank)
    add_chrome(s17, 17, "04 · Tools · Tableau (1/2)", "Tableau: Data Modeling & Who Emits? (02 / 06)", C_CYAN)

    tb_left = [
        ("01", "Logical Noodles", "dim_locations relates cleanly to 3 country facts; macro benchmarks & global climate stay standalone.", C_DARK_FRAME),
        ("02", "Global Emitters Story", "2025 national GHG hit 52.8 Gt; China, USA & India emit 50.2%, while EU27 fell -31.7% since 1970.", C_CYAN),
        ("03", "Egypt Rank Trajectory", "Bump chart highlights Egypt rising from cumulative #28 to #21 in 2025 rankings.", C_GREEN),
    ]
    for i, (num, th, td, col) in enumerate(tb_left):
        cy = 1.38 + i * 1.78
        add_oval(s17, 0.55, cy + 0.08, 0.68, 0.68, fill_color=col, line_color=None)
        add_textbox(s17, 0.55, cy + 0.22, 0.68, 0.36, num, font_size=15, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
        add_textbox(s17, 1.38, cy + 0.04, 3.30, 0.32, th, font_size=15.5, bold=True, color=C_INK)
        add_textbox(s17, 1.38, cy + 0.40, 3.30, 1.10, td, font_size=12, color=C_BODY)

    if "tableau_who" in assets:
        twp, tws = assets["tableau_who"]
        fit_image_framed(
            s17, twp, tws, 4.86, 1.22, 7.94, 5.62,
            frame_color=C_DARK_FRAME, border_color=C_CYAN, pad=0.08,
            caption="Tableau Dashboard 02/06 — Who Emits?: Choropleth, Pareto Top 5, Rank Bump Chart & EU27 vs Global Index"
        )

    add_notes(s17, """Inside Tableau, we connected dim_locations to our three national fact tables via logical relationships rather than flattening them, and added global climate and macro benchmarks as separate data sources. This view—Who Emits?—shows 52.8 gigatons of national emissions, isolates 1.39 gigatons of aviation and shipping cleanly, and tracks Egypt rising on the rank bump chart in gold.""")

    # ==================================================================
    # SLIDE 18: 04 · TABLEAU (2/2) — WHAT'S EMITTING? (03/06)
    # ==================================================================
    s18 = prs.slides.add_slide(blank)
    add_chrome(s18, 18, "04 · Tools · Tableau (2/2)", "Tableau: Sector Mix, Non-CO₂ Gases & LULUCF (03 / 06)", C_CYAN)

    if "tableau_what" in assets:
        t2p, t2s = assets["tableau_what"]
        fit_image_framed(
            s18, t2p, t2s, 1.55, 1.12, 10.22, 5.15,
            frame_color=C_DARK_FRAME, border_color=C_CYAN, pad=0.08
        )
    add_rect(s18, 0.55, 6.38, 12.25, 0.54, fill_color=C_CYAN_SOFT, line_color=C_CYAN, line_pt=1.0, corner_adj=0.22)
    add_textbox(
        s18, 0.75, 6.44, 11.85, 0.40,
        "Power Generation 30.0% (#1 Sector)  ·  Non-CO₂ Gases 26.8%  ·  53 Sinks vs 135 Land-Use Emitters  ·  Egypt: +0.65 Tg C/yr & 3.5 t/Capita",
        font_size=12, bold=True, color=C_CYAN, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE
    )

    add_notes(s18, """Here is our second Tableau view—What's Emitting?—given maximum screen space so every chart stays crystal clear. Power generation leads at 30.0% followed by transport at 14.1%; non-CO2 gases drive 26.8%; the BLUE land-use map contrasts 53 net forest sinks against 135 emitters; and Egypt's 3.5 tons per capita stands cleanly beside high-intensity peers.""")

    # ==================================================================
    # SLIDE 19: 04 · POWER BI (EMPTY DROP-ZONE FOR LATER EDITING)
    # ==================================================================
    s19 = prs.slides.add_slide(blank)
    add_chrome(s19, 19, "04 · Tools · Power BI", "Power BI: Data Visualization & DAX Layer", C_ORANGE)

    pbi_left = [
        ("01", "Galaxy Model & DimYear", "6 normalized CSVs wired to dim_locations + generated DimYear (1850–2026) with 1→* filters.", C_DARK_FRAME),
        ("02", "24-Calc Core DAX", "Enforces SUM/SUM Ratio-of-Sums intensities, YOY growth, EKC decoupling & custom .json theme.", C_ORANGE),
    ]
    for i, (num, ph, pd, col) in enumerate(pbi_left):
        cy = 1.65 + i * 2.15
        add_oval(s19, 0.55, cy + 0.08, 0.72, 0.72, fill_color=col, line_color=None)
        add_textbox(s19, 0.55, cy + 0.24, 0.72, 0.38, num, font_size=16, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
        add_textbox(s19, 1.44, cy + 0.02, 3.45, 0.34, ph, font_size=16.5, bold=True, color=C_INK)
        add_textbox(s19, 1.44, cy + 0.42, 3.45, 1.35, pd, font_size=13, color=C_BODY)

    if "pbi_01_overview" in assets:
        pp, ps = assets["pbi_01_overview"]
        fit_image_framed(
            s19, pp, ps, 5.08, 1.24, 7.72, 5.58,
            frame_color=C_DARK_FRAME, border_color=C_ORANGE, pad=0.08,
            caption="Power BI Desktop — Page 01 / 07: Global Climate Overview (52.8K Mt GHG · +0.82 °C · 427.6 ppm CO₂)"
        )

    add_notes(s19, """Our fourth tool is Power BI Desktop, backed by the same normalized Galaxy CSVs, a conformed DimYear table, our 24-calculation Ratio-of-Sums DAX core, and our custom Power BI JSON theme. Here is Page 1 of our 7-page Power BI report—Global Climate Overview—displaying 52.8K Mt total GHG, 38.6K Mt CO2, +0.82 degrees Celsius temperature anomaly, and 427.6 ppm atmospheric CO2.""")

    # ==================================================================
    # SLIDE 20: AGENDA CHECKPOINT (COVERED 4 OF 5)
    # ==================================================================
    build_agenda_slide(
        prs, 20, active_from=5,
        status_sub="Covered 4 of 5.\nUp next: Insights &\nRecommendations",
        notes_txt="Now let us move to our fifth and most important section: five quantitative insights uncovered by our warehouse and models, paired with concrete policy actions."
    )

    # ==================================================================
    # SLIDE 21: 05 · INSIGHT 1 — WARMING ACCELERATION (NATIVE COLUMN CHART)
    # ==================================================================
    s21 = build_insight_base(
        prs, 21, "Atmospheric Forcing", "+0.298 °C/dec", C_RED,
        "2020s warming step (+0.297 °C/dec) is 2.2× faster than the 1990s (+0.133 °C/dec), tightly coupled with CO₂ (r = +0.939).",
        "Treat global policy wins as proof: Montreal Protocol cut CFC-12 by −12.2% vs peak — apply binding multi-gas treaties to CO₂ & CH₄.",
        "First, atmospheric warming is accelerating—more than doubling from +0.133 degrees per decade in the 1990s to +0.297 in the 2020s, tracking rising CO2 at a 0.939 annual correlation. Yet policy works: CFC-12 fell 12.2% after the Montreal Protocol, proving rapid global turnarounds are possible."
    )
    cd21 = CategoryChartData()
    cd21.categories = ["1990s", "2000s", "2010s", "2020s"]
    cd21.add_series("Warming (°C/dec)", (0.133, 0.198, 0.234, 0.297))
    ch21 = s21.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(6.45), Inches(1.38), Inches(6.30), Inches(5.15), cd21).chart
    ch21.has_legend = False
    ch21.has_title = True
    ch21.chart_title.text_frame.text = "Decadal Surface Warming Step (°C per Decade)"
    ch21.chart_title.text_frame.paragraphs[0].font.size = Pt(14)
    ch21.chart_title.text_frame.paragraphs[0].font.bold = True
    ch21.chart_title.text_frame.paragraphs[0].font.color.rgb = C_INK
    p21 = ch21.plots[0]
    p21.has_data_labels = True
    p21.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    p21.data_labels.number_format = "0.000"
    p21.data_labels.font.size = Pt(12)
    p21.data_labels.font.bold = True
    cols21 = [C_BLUE, C_CYAN, C_ORANGE, C_RED]
    for idx, pt in enumerate(p21.series[0].points):
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = cols21[idx]
    ch21.value_axis.maximum_scale = 0.35
    ch21.value_axis.minimum_scale = 0.0
    ch21.value_axis.has_major_gridlines = True
    ch21.value_axis.major_gridlines.format.line.color.rgb = C_LINE
    ch21.value_axis.tick_labels.font.size = Pt(10.5)
    ch21.category_axis.tick_labels.font.size = Pt(12)
    ch21.category_axis.tick_labels.font.bold = True

    # ==================================================================
    # SLIDE 22: 05 · INSIGHT 2 — EMITTER CONCENTRATION (NATIVE BAR CHART)
    # ==================================================================
    s22 = build_insight_base(
        prs, 22, "National Emitters", "50.2%", C_BLUE,
        "Just 3 nations — China (15.98 Gt), USA (6.02 Gt) & India (4.51 Gt) — generate half of 52.8 Gt global national GHG.",
        "Focus industrial decarbonization & carbon pricing on Top 5 emitters plus international aviation & shipping (1.39 Gt bunkers).",
        "Second, global emissions are heavily concentrated. China, the United States, and India produce 50.2% of national greenhouse gases, while international aviation and shipping add another 1.39 gigatons outside national borders."
    )
    cd22 = CategoryChartData()
    cd22.categories = ["China", "United States", "India", "Russia", "Indonesia"]
    cd22.add_series("2025 GHG (Gt CO₂e)", (15.98, 6.02, 4.51, 2.57, 1.36))
    ch22 = s22.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(6.45), Inches(1.38), Inches(6.30), Inches(5.15), cd22).chart
    ch22.has_legend = False
    ch22.has_title = True
    ch22.chart_title.text_frame.text = "Top 5 National GHG Emitters — 2025 (Gt CO₂e)"
    ch22.chart_title.text_frame.paragraphs[0].font.size = Pt(14)
    ch22.chart_title.text_frame.paragraphs[0].font.bold = True
    ch22.chart_title.text_frame.paragraphs[0].font.color.rgb = C_INK
    ch22.category_axis.reverse_order = True
    ch22.category_axis.tick_labels.font.size = Pt(12)
    ch22.category_axis.tick_labels.font.bold = True
    ch22.value_axis.minimum_scale = 0.0
    ch22.value_axis.maximum_scale = 20.0
    ch22.value_axis.major_unit = 5.0
    ch22.value_axis.has_major_gridlines = True
    ch22.value_axis.major_gridlines.format.line.color.rgb = C_LINE
    ch22.value_axis.tick_labels.font.size = Pt(10.5)
    p22 = ch22.plots[0]
    p22.has_data_labels = True
    p22.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    p22.data_labels.number_format = "0.00"
    p22.data_labels.font.size = Pt(12)
    p22.data_labels.font.bold = True
    cols22 = [C_RED, C_ORANGE, C_ORANGE, C_BLUE, C_CYAN]
    for idx, pt in enumerate(p22.series[0].points):
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = cols22[idx]

    # ==================================================================
    # SLIDE 23: 05 · INSIGHT 3 — POWER GRID GAP (NATIVE COLUMN CHART)
    # ==================================================================
    s23 = build_insight_base(
        prs, 23, "Power Grid Transition", "4.0×", C_ORANGE,
        "Clean-Leader grids emit 168.7 gCO₂/kWh — 4.0× cleaner than Low-Clean grids (667.4 g/kWh); clean share vs CI r = −0.930.",
        "Accelerate solar, wind, hydro & nuclear buildout to drive grid carbon intensity below 200 g/kWh across emerging economies.",
        "Third, electricity is the single largest emitting sector at 30%, and clean-power tiers create a four-fold emissions gap: clean leaders generate electricity at 168.7 grams per kilowatt-hour compared to 667.4 in fossil-locked grids."
    )
    cd23 = CategoryChartData()
    cd23.categories = ["Clean Leaders", "World Avg", "Low-Clean Grids"]
    cd23.add_series("Grid CI (gCO₂/kWh)", (168.7, 483.0, 667.4))
    ch23 = s23.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(6.45), Inches(1.38), Inches(6.30), Inches(5.15), cd23).chart
    ch23.has_legend = False
    ch23.has_title = True
    ch23.chart_title.text_frame.text = "Electricity Grid Carbon Intensity by Clean Tier (gCO₂/kWh)"
    ch23.chart_title.text_frame.paragraphs[0].font.size = Pt(13.5)
    ch23.chart_title.text_frame.paragraphs[0].font.bold = True
    ch23.chart_title.text_frame.paragraphs[0].font.color.rgb = C_INK
    ch23.value_axis.maximum_scale = 800.0
    ch23.value_axis.minimum_scale = 0.0
    ch23.value_axis.has_major_gridlines = True
    ch23.value_axis.major_gridlines.format.line.color.rgb = C_LINE
    ch23.category_axis.tick_labels.font.size = Pt(12)
    ch23.category_axis.tick_labels.font.bold = True
    p23 = ch23.plots[0]
    p23.has_data_labels = True
    p23.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    p23.data_labels.number_format = "0.0"
    p23.data_labels.font.size = Pt(12.5)
    p23.data_labels.font.bold = True
    for idx, col in enumerate([C_GREEN, C_BLUE, C_RED]):
        p23.series[0].points[idx].format.fill.solid()
        p23.series[0].points[idx].format.fill.fore_color.rgb = col

    # ==================================================================
    # SLIDE 24: 05 · INSIGHT 4 — ECONOMIC DECOUPLING (NATIVE DOUGHNUT)
    # ==================================================================
    s24 = build_insight_base(
        prs, 24, "Economic Decoupling", "25.1%", C_GREEN,
        "44 of 175 nations achieved absolute decoupling — growing real GDP while cutting GHG (EU27 cut −31.7% since 1970).",
        "Scale green industrial policy and carbon-efficiency incentives so GDP expansion no longer forces proportional emissions growth.",
        "Fourth, economic growth no longer requires rising emissions everywhere: 44 out of 175 countries—25.1%—achieved absolute decoupling, led by the EU27 cutting emissions by 31.7% since 1970 while expanding GDP."
    )
    cd24 = CategoryChartData()
    cd24.categories = ["Absolute Decouplers (44 nations)", "Relative / Coupled (131 nations)"]
    cd24.add_series("Share", (25.1, 74.9))
    ch24 = s24.shapes.add_chart(XL_CHART_TYPE.DOUGHNUT, Inches(6.55), Inches(1.42), Inches(6.15), Inches(5.05), cd24).chart
    ch24.has_legend = True
    ch24.legend.position = XL_LEGEND_POSITION.BOTTOM
    ch24.legend.font.size = Pt(11.5)
    ch24.has_title = True
    ch24.chart_title.text_frame.text = "Global Economic Decoupling Cohorts (N = 175 Nations)"
    ch24.chart_title.text_frame.paragraphs[0].font.size = Pt(14)
    ch24.chart_title.text_frame.paragraphs[0].font.bold = True
    ch24.chart_title.text_frame.paragraphs[0].font.color.rgb = C_INK
    p24 = ch24.plots[0]
    p24.has_data_labels = False
    p24.series[0].points[0].format.fill.solid()
    p24.series[0].points[0].format.fill.fore_color.rgb = C_GREEN
    p24.series[0].points[1].format.fill.solid()
    p24.series[0].points[1].format.fill.fore_color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
    add_textbox(s24, 8.20, 3.25, 2.85, 1.15, "25.1%\n44 / 175", font_size=26, bold=True, color=C_GREEN, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # ==================================================================
    # SLIDE 25: 05 · INSIGHT 5 — EGYPT POWER PARADOX (NATIVE BENCHMARK TRACK)
    # ==================================================================
    s25 = build_insight_base(
        prs, 25, "Egypt (EGY) Spotlight", "571.3 g/kWh", C_AMBER,
        "Egypt emits 390.9 Mt (#21) with strong 0.34 decoupling & 0% coal — yet 88.3% gas/oil fossil reliance keeps grid CI above World Avg (483 g).",
        "Accelerate Egypt's Benban solar & wind capacity to displace gas/oil baseload and curb rapid Transport (+134%) & Industrial (+81%) growth.",
        "Finally, our Egypt spotlight uncovers a critical Power Paradox. Egypt burns zero coal and achieved a strong 0.34 economic decoupling elasticity—yet relying on gas and oil for 88.3% of generation keeps Egypt's grid carbon intensity at 571.3 grams per kilowatt-hour, above the 483-gram global average."
    )
    # Clean Visual Benchmark Track on Right
    add_rect(s25, 6.45, 1.48, 6.30, 5.02, fill_color=C_WHITE, line_color=C_LINE, line_pt=1.3, corner_adj=0.06)
    add_textbox(s25, 6.75, 1.74, 5.70, 0.38, "Grid Carbon Intensity Comparison (gCO₂/kWh, 2023)", font_size=15, bold=True, color=C_INK, align=PP_ALIGN.CENTER)

    # Track bar (x = 7.05 to 12.15 => width 5.10 for 0..700 g/kWh)
    bx0, bw = 7.05, 5.10
    by = 4.25
    add_rect(s25, bx0, by, bw, 0.24, fill_color=C_SOFT, line_color=C_LINE, line_pt=1.0, corner_adj=0.45)
    add_rect(s25, bx0, by, bw * (571.3 / 700.0), 0.24, fill_color=C_AMBER, line_color=None, corner_adj=0.45)

    markers = [
        (168.7, "Clean Leaders\n168.7", C_GREEN, True),
        (483.0, "World Avg\n483.0", C_BLUE, False),
        (571.3, "Egypt 2023\n571.3", C_ORANGE, True),
        (667.4, "Low-Clean Grids\n667.4", C_RED, False),
    ]
    for val, lbl, col, above in markers:
        mx = bx0 + bw * (val / 700.0)
        add_oval(s25, mx - 0.17, by - 0.05, 0.34, 0.34, fill_color=col, line_color=C_WHITE, line_pt=1.8)
        ly = (by - 0.85) if above else (by + 0.45)
        add_textbox(s25, mx - 0.78, ly, 1.56, 0.72, lbl, font_size=11.0, bold=True, color=col, align=PP_ALIGN.CENTER)

    for tick in [0, 175, 350, 525, 700]:
        tx = bx0 + bw * (tick / 700.0)
        add_textbox(s25, tx - 0.35, by + 1.32, 0.70, 0.28, f"{tick}", font_size=10.5, color=C_MUTED, align=PP_ALIGN.CENTER)
    add_textbox(s25, 6.65, 6.02, 5.90, 0.30, "Egypt Mix: 80.8% Gas · 7.5% Oil · 0% Coal · 4.9% Solar+Wind (2017 Peak: 594.7)", font_size=11.0, bold=True, color=C_BODY, align=PP_ALIGN.CENTER)

    # ==================================================================
    # SLIDE 26: 05 · FIVE NUMBERS, FIVE ACTIONS
    # ==================================================================
    s26 = prs.slides.add_slide(blank)
    add_chrome(s26, 26, "05 · Insights & Recommendations", "Five Numbers, Five Actions", C_BLUE)

    five_cards = [
        ("+0.298", "°C/dec warming, 2020s", "Enforce binding CO₂ + CH₄ treaties modeled on Montreal Protocol", C_RED, False),
        ("50.2%", "Top 3 national share, 2025", "Target Top 5 emitters & 1.39 Gt international bunkers", C_BLUE, False),
        ("4.0×", "Clean vs Low-Clean grid CI", "Scale wind, solar & hydro to push grids below 200 g/kWh", C_ORANGE, False),
        ("25.1%", "Absolute decouplers (44/175)", "Link green finance & industrial efficiency to GDP growth", C_GREEN, False),
        ("571.3", "Egypt gCO₂/kWh (0% coal)", "Displace 88.3% gas/oil power & curb +134% transport surge", C_AMBER, True),
    ]
    for i, (num, sub, act, col, is_dark) in enumerate(five_cards):
        fx = 0.55 + i * 2.50
        bg = C_NAVY if is_dark else C_WHITE
        bd = C_AMBER if is_dark else C_LINE
        sub_c = RGBColor(0xCB, 0xD5, 0xE1) if is_dark else C_MUTED
        act_c = C_WHITE if is_dark else C_INK
        add_rect(s26, fx, 1.48, 2.30, 5.15, fill_color=bg, line_color=bd, line_pt=1.4, corner_adj=0.07)
        if not is_dark:
            add_rect(s26, fx, 1.48, 2.30, 0.08, fill_color=col, line_color=None, rounded=False)
        add_textbox(s26, fx + 0.14, 1.88, 2.02, 0.72, num, font_size=30, bold=True, color=col, align=PP_ALIGN.CENTER)
        add_textbox(s26, fx + 0.14, 2.66, 2.02, 0.60, sub, font_size=12, color=sub_c, align=PP_ALIGN.CENTER)
        add_textbox(s26, fx + 0.18, 3.62, 1.94, 0.28, "ACTION", font_size=10.5, bold=True, color=C_CYAN if is_dark else C_MUTED, align=PP_ALIGN.CENTER)
        add_textbox(s26, fx + 0.18, 3.98, 1.94, 2.20, act, font_size=13, bold=True, color=act_c, align=PP_ALIGN.CENTER)

    add_notes(s26, """To bring all five insights together: warming has accelerated to +0.298 degrees per decade, three nations drive 50.2% of emissions, clean grids outperform fossil grids fourfold, 25.1% of economies are proving absolute decoupling works, and Egypt stands poised to break its gas/oil power paradox through solar, wind, and cleaner transport.""")

    # ==================================================================
    # SLIDE 27: THANK YOU (DARK DEEP-SAPPHIRE CLOSING COVER)
    # ==================================================================
    s27 = prs.slides.add_slide(blank)
    set_bg(s27, C_NAVY)
    add_rect(s27, 0, 0, SLIDE_W_IN, 0.08, fill_color=C_CYAN, line_color=None, rounded=False)

    add_badge_pill(s27, 0.65, 0.45, 3.10, 0.36, "DEPI  |  ROUND 5  |  TEAM 4  |  2026", C_NAVY_MID, RGBColor(0x38, 0xBD, 0xF8), C_CYAN, font_size=10.5)
    add_textbox(s27, 0.65, 2.05, 6.20, 1.15, "Thank You", font_size=52, bold=True, color=C_WHITE)
    add_textbox(
        s27, 0.65, 3.30, 6.00, 0.90,
        "Global Climate Change & Energy Transition Analytics Observatory\nSupervised by Dr. Amal Mahmoud",
        font_size=17, color=RGBColor(0xCB, 0xD5, 0xE1)
    )
    add_rect(s27, 0.65, 4.38, 1.50, 0.05, fill_color=C_CYAN, line_color=None, rounded=False)
    add_rect(s27, 0.65, 4.64, 5.95, 0.46, fill_color=C_BLUE_SOFT, line_color=C_CYAN, line_pt=1.2, corner_adj=0.25)
    add_textbox(
        s27, 0.80, 4.69, 5.65, 0.36,
        f"GitHub: {repo_url}",
        font_size=12.5, bold=True, color=C_BLUE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, hyperlink=repo_url
    )
    add_textbox(s27, 0.65, 6.50, 6.10, 0.38, "Questions & Discussion Welcome", font_size=14, color=RGBColor(0x94, 0xA3, 0xB8))

    if "slide1_hero" in assets:
        hp, hs = assets["slide1_hero"]
        fit_image_framed(
            s27, hp, hs, 7.05, 1.48, 5.70, 4.55,
            frame_color=C_NAVY, border_color=C_NAVY_MID, pad=0.06
        )
    add_textbox(s27, 11.4, 7.12, 1.48, 0.26, f"27 / {TOTAL_SLIDES}", font_size=10, bold=True, color=RGBColor(0x94, 0xA3, 0xB8), align=PP_ALIGN.RIGHT)

    add_notes(s27, """Thank you once again to Dr. Amal Mahmoud and the DEPI committee for your guidance and time today. Our notebooks, MySQL Galaxy SQL script, Tableau workbook, Power BI themes, and interactive 3D observatory are all live on our Team 4 GitHub repository. We welcome your questions!""")

    prs.save(PPTX_OUT)
    return prs, assets


def verify_deck(prs):
    assert len(prs.slides) == TOTAL_SLIDES, f"Expected {TOTAL_SLIDES}, got {len(prs.slides)}"
    max_w = Inches(SLIDE_W_IN) + 5000
    max_h = Inches(SLIDE_H_IN) + 5000
    missing_notes, oob = [], []
    links = []
    for idx, s in enumerate(prs.slides, 1):
        if not s.notes_slide.notes_text_frame.text.strip():
            missing_notes.append(idx)
        for shp in s.shapes:
            if shp.left < -5000 or shp.top < -5000 or (shp.left + shp.width) > max_w or (shp.top + shp.height) > max_h:
                oob.append((idx, shp.name))
            if shp.has_text_frame:
                for p in shp.text_frame.paragraphs:
                    for r in p.runs:
                        if r.hyperlink.address:
                            links.append((idx, r.hyperlink.address))
    print(f"VERIFIED SLIDES: {len(prs.slides)}")
    print(f"MISSING NOTES: {missing_notes}")
    print(f"OUT OF BOUNDS: {oob}")
    print(f"HYPERLINKS ({len(links)}): {links}")
    print(f"PPTX BYTES: {os.path.getsize(PPTX_OUT)}")


if __name__ == "__main__":
    deck, _ = build_deck()
    verify_deck(deck)
