"""
Build AI Concepts Presentation PPTX
Generates a professional PowerPoint from the AI-Concepts-Presentation.md content.
All diagrams use native PPTX shapes — no ASCII art.
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
import os

# ── Color Palette ──────────────────────────────────────────────
DARK_BG        = RGBColor(0x1B, 0x1B, 0x2F)
ACCENT_BLUE    = RGBColor(0x00, 0x7B, 0xC0)
ACCENT_GREEN   = RGBColor(0x2E, 0xCC, 0x71)
ACCENT_ORANGE  = RGBColor(0xF3, 0x9C, 0x12)
ACCENT_RED     = RGBColor(0xE7, 0x4C, 0x3C)
WHITE          = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GRAY     = RGBColor(0xBD, 0xBD, 0xBD)
MID_GRAY       = RGBColor(0x7F, 0x8C, 0x8D)
TITLE_BLUE     = RGBColor(0x00, 0x96, 0xD6)
CODE_BG        = RGBColor(0x2D, 0x2D, 0x3F)
SECTION_PURPLE = RGBColor(0x9B, 0x59, 0xB6)
EXAMPLE_BG     = RGBColor(0x1F, 0x3A, 0x55)
DARK_PANEL     = RGBColor(0x15, 0x30, 0x45)

SLIDE_WIDTH  = Inches(13.333)
SLIDE_HEIGHT = Inches(7.5)

# ── Helpers ────────────────────────────────────────────────────

def set_slide_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_textbox(slide, left, top, width, height, text,
                font_size=18, color=WHITE, bold=False, alignment=PP_ALIGN.LEFT,
                font_name="Segoe UI"):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = alignment
    return tf


def add_paragraph(text_frame, text, font_size=16, color=WHITE, bold=False,
                  alignment=PP_ALIGN.LEFT, space_before=Pt(6), space_after=Pt(2),
                  font_name="Segoe UI", level=0):
    p = text_frame.add_paragraph()
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = alignment
    p.level = level
    p.space_before = space_before
    p.space_after = space_after
    return p


def add_code_box(slide, left, top, width, height, code_text):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = CODE_BG
    shape.line.fill.background()
    shape.shadow.inherit = False
    tf = shape.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.2)
    tf.margin_right = Inches(0.2)
    tf.margin_top = Inches(0.15)
    tf.margin_bottom = Inches(0.15)
    lines = code_text.strip().split("\n")
    for i, line in enumerate(lines):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = line
        p.font.size = Pt(12)
        p.font.color.rgb = ACCENT_GREEN
        p.font.name = "Cascadia Code"
        p.space_before = Pt(1)
        p.space_after = Pt(1)
    return tf


def add_flow_box(slide, left, top, width, height, title, subtitle,
                 fill_color, border_color):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.color.rgb = border_color
    shape.line.width = Pt(2)
    shape.shadow.inherit = False
    tf = shape.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.1)
    tf.margin_right = Inches(0.1)
    tf.margin_top = Inches(0.08)
    tf.margin_bottom = Inches(0.08)
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(14)
    p.font.color.rgb = WHITE
    p.font.bold = True
    p.font.name = "Segoe UI"
    p.alignment = PP_ALIGN.CENTER
    if subtitle:
        p2 = tf.add_paragraph()
        p2.text = subtitle
        p2.font.size = Pt(11)
        p2.font.color.rgb = LIGHT_GRAY
        p2.font.name = "Segoe UI"
        p2.alignment = PP_ALIGN.CENTER
        p2.space_before = Pt(4)
    return shape


def add_arrow(slide, start_left, start_top, end_left, end_top, color=ACCENT_BLUE):
    connector = slide.shapes.add_connector(
        1, start_left, start_top, end_left, end_top
    )
    connector.line.color.rgb = color
    connector.line.width = Pt(2.5)
    line_elem = connector.line._ln
    tail_end = line_elem.makeelement(qn('a:tailEnd'), {})
    tail_end.set('type', 'triangle')
    tail_end.set('w', 'med')
    tail_end.set('len', 'med')
    line_elem.append(tail_end)
    return connector


def add_band(slide, left, top, width, height, text, fill_color, border_color,
             font_size=14, text_color=WHITE, sub_text=None, sub_color=LIGHT_GRAY):
    """Add a horizontal band/stripe shape for architecture stack diagrams."""
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    shape.line.color.rgb = border_color
    shape.line.width = Pt(1.5)
    shape.shadow.inherit = False
    tf = shape.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.15)
    tf.margin_top = Inches(0.05)
    tf.margin_bottom = Inches(0.05)
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = text_color
    p.font.bold = True
    p.font.name = "Segoe UI"
    p.alignment = PP_ALIGN.CENTER
    if sub_text:
        p2 = tf.add_paragraph()
        p2.text = sub_text
        p2.font.size = Pt(11)
        p2.font.color.rgb = sub_color
        p2.font.name = "Segoe UI"
        p2.alignment = PP_ALIGN.CENTER
        p2.space_before = Pt(2)
    return shape


def add_table(slide, left, top, width, row_height, headers, rows, col_widths=None):
    num_rows = len(rows) + 1
    num_cols = len(headers)
    table_shape = slide.shapes.add_table(num_rows, num_cols, left, top, width,
                                          Inches(row_height * num_rows))
    table = table_shape.table
    if col_widths:
        for i, w in enumerate(col_widths):
            table.columns[i].width = Inches(w)
    for i, header in enumerate(headers):
        cell = table.cell(0, i)
        cell.text = header
        cell.fill.solid()
        cell.fill.fore_color.rgb = ACCENT_BLUE
        for paragraph in cell.text_frame.paragraphs:
            paragraph.font.size = Pt(13)
            paragraph.font.color.rgb = WHITE
            paragraph.font.bold = True
            paragraph.font.name = "Segoe UI"
            paragraph.alignment = PP_ALIGN.CENTER
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx + 1, c_idx)
            cell.text = str(val)
            bg = RGBColor(0x23, 0x23, 0x3A) if r_idx % 2 == 0 else RGBColor(0x1B, 0x1B, 0x2F)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            for paragraph in cell.text_frame.paragraphs:
                paragraph.font.size = Pt(12)
                paragraph.font.color.rgb = LIGHT_GRAY
                paragraph.font.name = "Segoe UI"
    return table


def title_slide(prs, title, subtitle):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, DARK_BG)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_WIDTH, Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT_BLUE
    bar.line.fill.background()
    add_textbox(slide, Inches(1), Inches(2.2), Inches(11), Inches(1.5),
                title, font_size=40, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
    add_textbox(slide, Inches(1.5), Inches(3.8), Inches(10), Inches(1),
                subtitle, font_size=22, color=LIGHT_GRAY, alignment=PP_ALIGN.CENTER)
    return slide


def section_divider(prs, part_number, part_title):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, RGBColor(0x0D, 0x0D, 0x1F))
    add_textbox(slide, Inches(1), Inches(1.5), Inches(11), Inches(1.5),
                f"PART {part_number}", font_size=24, color=ACCENT_BLUE, bold=True,
                alignment=PP_ALIGN.CENTER)
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(4), Inches(3.2),
                                   Inches(5), Inches(0.04))
    line.fill.solid()
    line.fill.fore_color.rgb = ACCENT_BLUE
    line.line.fill.background()
    add_textbox(slide, Inches(1), Inches(3.5), Inches(11), Inches(2),
                part_title, font_size=36, color=WHITE, bold=True,
                alignment=PP_ALIGN.CENTER)
    return slide


def content_slide(prs, title_text):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, DARK_BG)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SLIDE_WIDTH, Inches(0.05))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT_BLUE
    bar.line.fill.background()
    add_textbox(slide, Inches(0.6), Inches(0.2), Inches(12), Inches(0.7),
                title_text, font_size=28, color=TITLE_BLUE, bold=True)
    sep = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(0.85),
                                  Inches(12), Inches(0.02))
    sep.fill.solid()
    sep.fill.fore_color.rgb = RGBColor(0x33, 0x33, 0x55)
    sep.line.fill.background()
    return slide


def slide_number(slide, num):
    add_textbox(slide, Inches(12.3), Inches(7.0), Inches(0.8), Inches(0.4),
                str(num), font_size=11, color=MID_GRAY, alignment=PP_ALIGN.RIGHT)


# ── BUILD PRESENTATION ────────────────────────────────────────

def build():
    prs = Presentation()
    prs.slide_width = SLIDE_WIDTH
    prs.slide_height = SLIDE_HEIGHT

    # ═══════════════════════════════════════════════════════════
    # TITLE SLIDE
    # ═══════════════════════════════════════════════════════════
    slide = title_slide(prs,
        "AI Concepts for IT Professionals",
        "From Fundamentals to MCP for NetApp\n\nNetApp PSC  |  Half-Day Workshop")
    add_textbox(slide, Inches(3), Inches(5.8), Inches(7), Inches(0.5),
                "Goal: Build a shared AI vocabulary with the AI Team and learn to write MCP servers for NetApp systems",
                font_size=14, color=MID_GRAY, alignment=PP_ALIGN.CENTER)

    # ═══════════════════════════════════════════════════════════
    # SUMMARY SLIDE 1 — What is AI?
    # ═══════════════════════════════════════════════════════════
    slide = content_slide(prs, "What is AI? — Setting the Stage")
    tf = add_textbox(slide, Inches(0.6), Inches(1.1), Inches(6), Inches(5.8),
                     "For decades, we've been told two very different stories about AI. "
                     "One says it's a magical super-intelligent brain that will outsmart us all. "
                     "The other says it's just a glorified calculator.",
                     font_size=17, color=WHITE)
    add_paragraph(tf, 'Both stories are wrong.',
                  font_size=20, color=ACCENT_ORANGE, bold=True, space_before=Pt(14))
    add_paragraph(tf, 'AI isn\'t magic, and it isn\'t thinking — at least not the way you and I do. '
                      'It turns out the secret isn\'t in complex formulas. It\'s in a simple logic '
                      'puzzle that humans figured out how to automate.',
                  font_size=16, color=LIGHT_GRAY, space_before=Pt(10))
    add_paragraph(tf, 'Traditional Programming vs. Machine Learning',
                  font_size=18, color=TITLE_BLUE, bold=True, space_before=Pt(18))
    add_paragraph(tf, 'Old way: You write rules — "If triangular ears + whiskers + fur → cat." '
                      'This breaks for every exception (Scottish Fold, Sphinx cat).',
                  font_size=14, color=LIGHT_GRAY, space_before=Pt(6))
    add_paragraph(tf, 'New way (ML): Show the computer 1,000 cats and say "cat." '
                      'Show 1,000 dogs and say "not cat." It finds its own patterns.',
                  font_size=14, color=ACCENT_GREEN, space_before=Pt(6))

    # Right column — Neural Networks
    ex_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                       Inches(7), Inches(1.1), Inches(5.8), Inches(5.8))
    ex_shape.fill.solid()
    ex_shape.fill.fore_color.rgb = EXAMPLE_BG
    ex_shape.line.fill.background()
    tf2 = ex_shape.text_frame
    tf2.word_wrap = True
    tf2.margin_left = Inches(0.2)
    tf2.margin_top = Inches(0.15)
    p = tf2.paragraphs[0]
    p.text = "Neural Networks & Deep Learning"
    p.font.size = Pt(18)
    p.font.color.rgb = TITLE_BLUE
    p.font.bold = True
    p.font.name = "Segoe UI"
    add_paragraph(tf2, 'A neural network is like a stack of filters:', font_size=14, color=LIGHT_GRAY, space_before=Pt(8))
    add_paragraph(tf2, 'Layer 1: "Is there a straight line? A curve?"', font_size=13, color=ACCENT_GREEN, space_before=Pt(6))
    add_paragraph(tf2, 'Layer 2: "That curve = circle, that line = stroke"', font_size=13, color=ACCENT_GREEN, space_before=Pt(4))
    add_paragraph(tf2, 'Layer 3: "Circle on top + line below = 9"', font_size=13, color=ACCENT_GREEN, space_before=Pt(4))
    add_paragraph(tf2, 'Deep Learning = many such layers.', font_size=14, color=WHITE, bold=True, space_before=Pt(10))
    add_paragraph(tf2, 'How Does It Learn?', font_size=16, color=ACCENT_ORANGE, bold=True, space_before=Pt(14))
    add_paragraph(tf2, 'Like the game "hot or cold" — when the AI guesses wrong, '
                       'it gets a "cold" signal and tweaks its billions of knobs (parameters) '
                       'slightly. Millions of iterations later, the knobs are tuned perfectly.',
                  font_size=13, color=LIGHT_GRAY, space_before=Pt(6))
    add_paragraph(tf2, 'The AI doesn\'t KNOW what a cat is — it has tuned mathematical '
                       'dials to react to the pixels of a cat.',
                  font_size=13, color=MID_GRAY, space_before=Pt(8))

    # ═══════════════════════════════════════════════════════════
    # SUMMARY SLIDE 2 — Generative AI
    # ═══════════════════════════════════════════════════════════
    slide = content_slide(prs, "Generative AI — The Superpowered Autocomplete")
    tf = add_textbox(slide, Inches(0.6), Inches(1.1), Inches(12), Inches(1),
                     'What about AI that writes essays or creates art? This is generative AI, like ChatGPT.',
                     font_size=18, color=WHITE)

    ex_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                       Inches(0.6), Inches(2.0), Inches(7), Inches(4.5))
    ex_shape.fill.solid()
    ex_shape.fill.fore_color.rgb = EXAMPLE_BG
    ex_shape.line.fill.background()
    tf2 = ex_shape.text_frame
    tf2.word_wrap = True
    tf2.margin_left = Inches(0.2)
    tf2.margin_top = Inches(0.15)
    p = tf2.paragraphs[0]
    p.text = 'How It Works'
    p.font.size = Pt(20)
    p.font.color.rgb = TITLE_BLUE
    p.font.bold = True
    p.font.name = "Segoe UI"
    add_paragraph(tf2, 'Instead of true/false, it plays fill-in-the-blank.',
                  font_size=15, color=LIGHT_GRAY, space_before=Pt(10))
    add_paragraph(tf2, 'Imagine you\'ve read every book in the Library of Congress.',
                  font_size=15, color=LIGHT_GRAY, space_before=Pt(8))
    add_paragraph(tf2, '"The quick brown fox jumps over the ___"',
                  font_size=17, color=ACCENT_GREEN, bold=True, space_before=Pt(10))
    add_paragraph(tf2, 'You know the next word is "lazy" — not because you calculated it, '
                       'but because you\'ve seen those words together thousands of times.',
                  font_size=14, color=LIGHT_GRAY, space_before=Pt(8))
    add_paragraph(tf2, 'Generative AI is a superpowered autocomplete.',
                  font_size=16, color=WHITE, bold=True, space_before=Pt(12))
    add_paragraph(tf2, 'It predicts the most likely word a human would say next. '
                       'It isn\'t sharing facts — it\'s a mirror reflecting our language back at us.',
                  font_size=14, color=LIGHT_GRAY, space_before=Pt(6))

    ex2 = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                  Inches(8), Inches(2.0), Inches(4.8), Inches(4.5))
    ex2.fill.solid()
    ex2.fill.fore_color.rgb = DARK_PANEL
    ex2.line.color.rgb = ACCENT_BLUE
    ex2.line.width = Pt(1.5)
    tf3 = ex2.text_frame
    tf3.word_wrap = True
    tf3.margin_left = Inches(0.2)
    tf3.margin_top = Inches(0.15)
    p = tf3.paragraphs[0]
    p.text = 'The Bottom Line'
    p.font.size = Pt(20)
    p.font.color.rgb = ACCENT_ORANGE
    p.font.bold = True
    p.font.name = "Segoe UI"
    add_paragraph(tf3, 'AI is not an alien intelligence.',
                  font_size=15, color=LIGHT_GRAY, space_before=Pt(10))
    add_paragraph(tf3, 'It is a tool built on:',
                  font_size=15, color=LIGHT_GRAY, space_before=Pt(6))
    add_paragraph(tf3, '• Logic', font_size=15, color=ACCENT_GREEN, space_before=Pt(8))
    add_paragraph(tf3, '• Trial and error', font_size=15, color=ACCENT_GREEN, space_before=Pt(4))
    add_paragraph(tf3, '• Massive amounts of human data', font_size=15, color=ACCENT_GREEN, space_before=Pt(4))
    add_paragraph(tf3, 'It doesn\'t possess wisdom — it possesses experience borrowed from us.',
                  font_size=14, color=WHITE, bold=True, space_before=Pt(14))
    add_paragraph(tf3, 'It is the simple thing that became complex, just by doing it a billion times in a row.',
                  font_size=13, color=MID_GRAY, space_before=Pt(8))

    # ═══════════════════════════════════════════════════════════
    # PART 1 DIVIDER
    # ═══════════════════════════════════════════════════════════
    section_divider(prs, "1", "THE FOUNDATIONS")

    # ═══════════════════════════════════════════════════════════
    # SLIDE: What is AI, Really?
    # ═══════════════════════════════════════════════════════════
    slide = content_slide(prs, "What is AI, Really?")
    tf = add_textbox(slide, Inches(0.6), Inches(1.1), Inches(6), Inches(1.5),
                     "AI is the science of making machines perform tasks that normally require human intelligence.",
                     font_size=18, color=WHITE)
    add_paragraph(tf, "AI is NOT a single technology — it's an umbrella term covering many techniques.",
                  font_size=16, color=LIGHT_GRAY, space_before=Pt(10))

    # ── AI Hierarchy as nested colored boxes (pyramid) ──
    hier_left = Inches(0.6)
    hier_top = Inches(2.6)
    hier_colors = [
        ("Artificial Intelligence", "(broadest)", RGBColor(0x2C, 0x3E, 0x50), ACCENT_BLUE),
        ("Machine Learning", "(learns from data)", RGBColor(0x1A, 0x3C, 0x34), ACCENT_GREEN),
        ("Deep Learning", "(neural networks)", RGBColor(0x3A, 0x28, 0x15), ACCENT_ORANGE),
        ("Generative AI", "(creates content)", RGBColor(0x35, 0x1A, 0x3A), SECTION_PURPLE),
        ("LLMs", "(understands text)", RGBColor(0x3A, 0x15, 0x15), ACCENT_RED),
    ]
    box_w_start = Inches(5.5)
    each_h = Inches(0.5)
    indent_step = Inches(0.35)
    for i, (label, sublabel, fill, border) in enumerate(hier_colors):
        x = hier_left + indent_step * i
        w = box_w_start - indent_step * i * 2
        if w < Inches(1):
            w = Inches(1)
        add_flow_box(slide, x, hier_top + i * (each_h + Inches(0.08)),
                     w, each_h, f"{label}  {sublabel}", None, fill, border)
        if i < len(hier_colors) - 1:
            # small down arrow
            arr_x = x + w / 2
            arr_y_start = hier_top + i * (each_h + Inches(0.08)) + each_h
            arr_y_end = hier_top + (i + 1) * (each_h + Inches(0.08))
            add_arrow(slide, arr_x, arr_y_start, arr_x, arr_y_end, border)

    # Example box on right
    ex_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                       Inches(6.8), Inches(1.1), Inches(5.8), Inches(4.5))
    ex_shape.fill.solid()
    ex_shape.fill.fore_color.rgb = EXAMPLE_BG
    ex_shape.line.fill.background()
    tf2 = ex_shape.text_frame
    tf2.word_wrap = True
    tf2.margin_left = Inches(0.2)
    tf2.margin_top = Inches(0.15)
    p = tf2.paragraphs[0]
    p.text = "💡 NetApp Examples"
    p.font.size = Pt(18)
    p.font.color.rgb = ACCENT_ORANGE
    p.font.bold = True
    p.font.name = "Segoe UI"
    add_paragraph(tf2, "Rule-based AI:", font_size=14, color=ACCENT_GREEN, bold=True, space_before=Pt(12))
    add_paragraph(tf2, '"If volume > 90% full → send alert"', font_size=13, color=LIGHT_GRAY, space_before=Pt(2))
    add_paragraph(tf2, "This is traditional scripting, not learning.", font_size=12, color=MID_GRAY, space_before=Pt(2))
    add_paragraph(tf2, "Machine Learning:", font_size=14, color=ACCENT_GREEN, bold=True, space_before=Pt(14))
    add_paragraph(tf2, "Active IQ analyzes thousands of systems to predict disk failures — it learned patterns from historical data.", font_size=13, color=LIGHT_GRAY, space_before=Pt(2))

    slide_number(slide, 1)

    # ═══════════════════════════════════════════════════════════
    # SLIDE: Machine Learning
    # ═══════════════════════════════════════════════════════════
    slide = content_slide(prs, "Machine Learning — How Machines Learn")
    tf = add_textbox(slide, Inches(0.6), Inches(1.1), Inches(12), Inches(0.6),
                     "Machine Learning: the computer learns patterns from data instead of being explicitly programmed.",
                     font_size=18, color=WHITE)

    add_table(slide, Inches(0.6), Inches(1.9), Inches(12), 0.5,
              ["Type", "How It Works", "Example"],
              [
                  ["Supervised Learning", "Labeled examples (input → answer)", "Spam filter: label emails as spam/not spam"],
                  ["Unsupervised Learning", "Finds hidden patterns, no labels", "Grouping storage users by behavior"],
                  ["Reinforcement Learning", "Trial-and-error with rewards", "Robot learning to walk — points for staying upright"],
              ],
              col_widths=[2.5, 4.5, 5])

    ex_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                       Inches(0.6), Inches(4.3), Inches(12), Inches(2.5))
    ex_shape.fill.solid()
    ex_shape.fill.fore_color.rgb = EXAMPLE_BG
    ex_shape.line.fill.background()
    tf2 = ex_shape.text_frame
    tf2.word_wrap = True
    tf2.margin_left = Inches(0.25)
    tf2.margin_top = Inches(0.15)
    p = tf2.paragraphs[0]
    p.text = "💡 Example — Storage Tiering (Supervised Learning)"
    p.font.size = Pt(17)
    p.font.color.rgb = ACCENT_ORANGE
    p.font.bold = True
    p.font.name = "Segoe UI"
    add_paragraph(tf2, 'Teach a model to decide: SSD vs. HDD tier. Give it millions of examples:', font_size=14, color=LIGHT_GRAY, space_before=Pt(8))
    add_paragraph(tf2, 'file access frequency, file age, file size → correct tier.', font_size=14, color=LIGHT_GRAY, space_before=Pt(2))
    add_paragraph(tf2, 'The model learns: "Files accessed 50+ times/week → SSD."', font_size=14, color=ACCENT_GREEN, space_before=Pt(6))
    add_paragraph(tf2, 'This is conceptually how NetApp FabricPool auto-tiering works.', font_size=14, color=WHITE, bold=True, space_before=Pt(6))

    slide_number(slide, 2)

    # ═══════════════════════════════════════════════════════════
    # SLIDE: Neural Networks & Deep Learning
    # ═══════════════════════════════════════════════════════════
    slide = content_slide(prs, "Neural Networks & Deep Learning")
    tf = add_textbox(slide, Inches(0.6), Inches(1.1), Inches(6), Inches(1),
                     "A neural network is layers of \"neurons\" that transform input step by step. Deep Learning = many layers.",
                     font_size=17, color=WHITE)

    # ── Neural Network diagram using shapes ──
    nn_top = Inches(2.2)
    nn_h = Inches(1.8)
    nn_bw = Inches(1.3)
    nn_gap = Inches(0.5)
    nn_x = Inches(0.6)

    nn_layers = [
        ("Input Layer", "Pixel 1\nPixel 2\nPixel N", RGBColor(0x2C, 0x3E, 0x50), ACCENT_BLUE),
        ("Hidden Layer 1", "Pattern\nDetector", RGBColor(0x1A, 0x3C, 0x34), ACCENT_GREEN),
        ("Hidden Layer 2", "Shape\nCombiner", RGBColor(0x3A, 0x28, 0x15), ACCENT_ORANGE),
        ("Output", 'Result:\n"It\'s a 9"', RGBColor(0x35, 0x1A, 0x3A), SECTION_PURPLE),
    ]
    for i, (title, sub, fill, border) in enumerate(nn_layers):
        bx = nn_x + i * (nn_bw + nn_gap)
        add_flow_box(slide, bx, nn_top, nn_bw, nn_h, title, sub, fill, border)
        if i < len(nn_layers) - 1:
            add_arrow(slide, bx + nn_bw, nn_top + nn_h / 2,
                      bx + nn_bw + nn_gap, nn_top + nn_h / 2, border)

    # Key terms on right
    ex_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                       Inches(7.8), Inches(1.1), Inches(4.9), Inches(3.2))
    ex_shape.fill.solid()
    ex_shape.fill.fore_color.rgb = EXAMPLE_BG
    ex_shape.line.fill.background()
    tf2 = ex_shape.text_frame
    tf2.word_wrap = True
    tf2.margin_left = Inches(0.2)
    tf2.margin_top = Inches(0.15)
    p = tf2.paragraphs[0]
    p.text = "Key Terminology"
    p.font.size = Pt(18)
    p.font.color.rgb = TITLE_BLUE
    p.font.bold = True
    p.font.name = "Segoe UI"
    add_paragraph(tf2, "Weights / Parameters", font_size=14, color=ACCENT_GREEN, bold=True, space_before=Pt(10))
    add_paragraph(tf2, 'The "knobs" the model tunes. GPT-4 has ~1.8 trillion.', font_size=13, color=LIGHT_GRAY, space_before=Pt(2))
    add_paragraph(tf2, "Training", font_size=14, color=ACCENT_GREEN, bold=True, space_before=Pt(10))
    add_paragraph(tf2, "Adjusting weights by showing millions of examples.", font_size=13, color=LIGHT_GRAY, space_before=Pt(2))
    add_paragraph(tf2, "Inference", font_size=14, color=ACCENT_GREEN, bold=True, space_before=Pt(10))
    add_paragraph(tf2, "Using the trained model to make predictions on new data.", font_size=13, color=LIGHT_GRAY, space_before=Pt(2))

    # Example
    ex2 = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                  Inches(0.6), Inches(4.6), Inches(12), Inches(2.2))
    ex2.fill.solid()
    ex2.fill.fore_color.rgb = EXAMPLE_BG
    ex2.line.fill.background()
    tf3 = ex2.text_frame
    tf3.word_wrap = True
    tf3.margin_left = Inches(0.2)
    tf3.margin_top = Inches(0.12)
    p = tf3.paragraphs[0]
    p.text = "💡 Example — Active IQ Disk Failure Prediction"
    p.font.size = Pt(16)
    p.font.color.rgb = ACCENT_ORANGE
    p.font.bold = True
    p.font.name = "Segoe UI"
    add_paragraph(tf3, 'Layer 1: Raw sensor data (temperature, error counts)', font_size=13, color=LIGHT_GRAY, space_before=Pt(6))
    add_paragraph(tf3, 'Layer 2: Combines into risk patterns', font_size=13, color=LIGHT_GRAY, space_before=Pt(3))
    add_paragraph(tf3, 'Layer 3: Output → "87% chance of failure within 30 days"', font_size=13, color=ACCENT_GREEN, space_before=Pt(3))

    slide_number(slide, 3)

    # ═══════════════════════════════════════════════════════════
    # SLIDE: Tokens
    # ═══════════════════════════════════════════════════════════
    slide = content_slide(prs, "Tokens — The Language of AI")
    tf = add_textbox(slide, Inches(0.6), Inches(1.1), Inches(12), Inches(0.6),
                     "AI models don't read words — they read tokens. A token is a chunk of text, roughly 3/4 of a word.",
                     font_size=18, color=WHITE)

    add_table(slide, Inches(0.6), Inches(1.9), Inches(7), 0.45,
              ["Text", "Tokens", "Count"],
              [
                  ['"Hello world"', '["Hello", " world"]', "2"],
                  ['"NetApp ONTAP cluster"', '["Net","App"," ONT","AP"," cluster"]', "5"],
                  ['"snapshot"', '["snap", "shot"]', "2"],
              ],
              col_widths=[2.5, 3, 1.5])

    ex_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                       Inches(8.2), Inches(1.9), Inches(4.6), Inches(2.5))
    ex_shape.fill.solid()
    ex_shape.fill.fore_color.rgb = EXAMPLE_BG
    ex_shape.line.fill.background()
    tf2 = ex_shape.text_frame
    tf2.word_wrap = True
    tf2.margin_left = Inches(0.2)
    tf2.margin_top = Inches(0.15)
    p = tf2.paragraphs[0]
    p.text = "Why Tokens Matter"
    p.font.size = Pt(17)
    p.font.color.rgb = TITLE_BLUE
    p.font.bold = True
    p.font.name = "Segoe UI"
    add_paragraph(tf2, "💰 Cost: APIs charge per token", font_size=14, color=LIGHT_GRAY, space_before=Pt(8))
    add_paragraph(tf2, "🧠 Context Window: max tokens = AI's memory", font_size=14, color=LIGHT_GRAY, space_before=Pt(6))
    add_paragraph(tf2, "⚡ Speed: more tokens = slower response", font_size=14, color=LIGHT_GRAY, space_before=Pt(6))

    ex2 = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                  Inches(0.6), Inches(4.6), Inches(12), Inches(2.2))
    ex2.fill.solid()
    ex2.fill.fore_color.rgb = EXAMPLE_BG
    ex2.line.fill.background()
    tf3 = ex2.text_frame
    tf3.word_wrap = True
    tf3.margin_left = Inches(0.2)
    tf3.margin_top = Inches(0.12)
    p = tf3.paragraphs[0]
    p.text = "💡 Example — NetApp Cost Awareness"
    p.font.size = Pt(16)
    p.font.color.rgb = ACCENT_ORANGE
    p.font.bold = True
    p.font.name = "Segoe UI"
    add_paragraph(tf3, 'A full "vol show" output (5,000 words ≈ 6,700 tokens) sent to GPT-4 costs ~$0.20', font_size=14, color=LIGHT_GRAY, space_before=Pt(8))
    add_paragraph(tf3, 'and uses a significant chunk of the context window.', font_size=14, color=LIGHT_GRAY, space_before=Pt(3))
    add_paragraph(tf3, 'Understanding tokens helps you design efficient AI integrations!', font_size=14, color=ACCENT_GREEN, bold=True, space_before=Pt(8))

    slide_number(slide, 4)

    # ═══════════════════════════════════════════════════════════
    # PART 2 DIVIDER
    # ═══════════════════════════════════════════════════════════
    section_divider(prs, "2", "LARGE LANGUAGE MODELS (LLMs)")

    # ═══════════════════════════════════════════════════════════
    # SLIDE: What is an LLM?
    # ═══════════════════════════════════════════════════════════
    slide = content_slide(prs, "What is an LLM?")
    tf = add_textbox(slide, Inches(0.6), Inches(1.1), Inches(12), Inches(0.8),
                     "A Large Language Model is a deep learning model trained on massive text data to understand and generate human language.",
                     font_size=18, color=WHITE)

    tf2 = add_textbox(slide, Inches(0.6), Inches(1.9), Inches(5.5), Inches(0.4),
                      "How it works under the hood:", font_size=16, color=TITLE_BLUE, bold=True)
    add_paragraph(tf2, '1. Training Data — Billions of pages: books, websites, code, docs', font_size=14, color=LIGHT_GRAY, space_before=Pt(6))
    add_paragraph(tf2, '2. Learning Objective — Predict the next word', font_size=14, color=LIGHT_GRAY, space_before=Pt(4))
    add_paragraph(tf2, '3. Result — A model that generates coherent, context-aware text', font_size=14, color=LIGHT_GRAY, space_before=Pt(4))

    add_table(slide, Inches(0.6), Inches(3.8), Inches(12), 0.42,
              ["Model", "Provider", "Parameters", "Context Window"],
              [
                  ["GPT-4o", "OpenAI", "~1.8T", "128K tokens"],
                  ["Claude 3.5 Sonnet", "Anthropic", "Undisclosed", "200K tokens"],
                  ["Llama 3.1", "Meta (Open Source)", "405B", "128K tokens"],
                  ["Gemini 1.5 Pro", "Google", "Undisclosed", "1M tokens"],
              ],
              col_widths=[3, 3, 3, 3])

    ex_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                       Inches(6.5), Inches(1.9), Inches(6.2), Inches(1.6))
    ex_shape.fill.solid()
    ex_shape.fill.fore_color.rgb = EXAMPLE_BG
    ex_shape.line.fill.background()
    tf3 = ex_shape.text_frame
    tf3.word_wrap = True
    tf3.margin_left = Inches(0.2)
    tf3.margin_top = Inches(0.1)
    p = tf3.paragraphs[0]
    p.text = "💡 Example"
    p.font.size = Pt(15)
    p.font.color.rgb = ACCENT_ORANGE
    p.font.bold = True
    p.font.name = "Segoe UI"
    add_paragraph(tf3, 'Paste an ONTAP EMS error into ChatGPT — it explains it because it was trained on NetApp docs!', font_size=13, color=LIGHT_GRAY, space_before=Pt(4))

    slide_number(slide, 5)

    # ═══════════════════════════════════════════════════════════
    # SLIDE: Context Window
    # ═══════════════════════════════════════════════════════════
    slide = content_slide(prs, "Context Window — The AI's Working Memory")
    tf = add_textbox(slide, Inches(0.6), Inches(1.1), Inches(12), Inches(0.6),
                     "The context window is the total tokens the model can \"see\" at once — your input + its output combined.",
                     font_size=18, color=WHITE)

    # ── Context Window diagram using shapes ──
    # Outer container
    outer = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                    Inches(0.6), Inches(1.9), Inches(8.5), Inches(2.3))
    outer.fill.solid()
    outer.fill.fore_color.rgb = RGBColor(0x15, 0x20, 0x35)
    outer.line.color.rgb = ACCENT_BLUE
    outer.line.width = Pt(2)
    outer.shadow.inherit = False
    tf_outer = outer.text_frame
    tf_outer.word_wrap = True
    tf_outer.margin_left = Inches(0.15)
    tf_outer.margin_top = Inches(0.08)
    p = tf_outer.paragraphs[0]
    p.text = "CONTEXT WINDOW  (128K tokens)"
    p.font.size = Pt(16)
    p.font.color.rgb = ACCENT_BLUE
    p.font.bold = True
    p.font.name = "Segoe UI"
    p.alignment = PP_ALIGN.CENTER

    # Inner boxes: System Prompt, Your Question, AI Response
    cw_top = Inches(2.55)
    cw_h = Inches(1.0)
    cw_items = [
        ("System Prompt", "~2K tokens", RGBColor(0x2C, 0x3E, 0x50), ACCENT_BLUE),
        ("Your Question", "~4K tokens", RGBColor(0x1A, 0x3C, 0x34), ACCENT_GREEN),
        ("AI Response", "~2K tokens", RGBColor(0x3A, 0x28, 0x15), ACCENT_ORANGE),
    ]
    cw_x = Inches(1.0)
    cw_bw = Inches(2.2)
    cw_gap = Inches(0.35)
    for i, (label, sub, fill, border) in enumerate(cw_items):
        bx = cw_x + i * (cw_bw + cw_gap)
        add_flow_box(slide, bx, cw_top, cw_bw, cw_h, label, sub, fill, border)
        if i < len(cw_items) - 1:
            add_textbox(slide, bx + cw_bw, cw_top + cw_h * 0.3, Inches(0.35), Inches(0.4),
                        "+", font_size=22, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)

    # "= 8K used, 120K available" label
    add_textbox(slide, Inches(1.0), Inches(3.65), Inches(7.5), Inches(0.35),
                "= 8K used  •  120K tokens still available for conversation",
                font_size=14, color=ACCENT_GREEN, bold=True, alignment=PP_ALIGN.CENTER)

    # Example
    ex_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                       Inches(0.6), Inches(4.3), Inches(12), Inches(2.5))
    ex_shape.fill.solid()
    ex_shape.fill.fore_color.rgb = EXAMPLE_BG
    ex_shape.line.fill.background()
    tf2 = ex_shape.text_frame
    tf2.word_wrap = True
    tf2.margin_left = Inches(0.2)
    tf2.margin_top = Inches(0.12)
    p = tf2.paragraphs[0]
    p.text = "💡 Example — Analyzing SVM-DR Config"
    p.font.size = Pt(16)
    p.font.color.rgb = ACCENT_ORANGE
    p.font.bold = True
    p.font.name = "Segoe UI"
    add_paragraph(tf2, '• SVM-DR config file: 3K tokens', font_size=14, color=LIGHT_GRAY, space_before=Pt(6))
    add_paragraph(tf2, '• snapmirror show output: 8K tokens', font_size=14, color=LIGHT_GRAY, space_before=Pt(3))
    add_paragraph(tf2, '• network interface show: 5K tokens', font_size=14, color=LIGHT_GRAY, space_before=Pt(3))
    add_paragraph(tf2, '• Total: 16K tokens — fits in 128K window ✅', font_size=14, color=ACCENT_GREEN, bold=True, space_before=Pt(6))
    add_paragraph(tf2, '• But 20 clusters at once? You\'ll overflow the window ❌', font_size=14, color=ACCENT_RED, space_before=Pt(3))

    slide_number(slide, 6)

    # ═══════════════════════════════════════════════════════════
    # SLIDE: Prompt Engineering
    # ═══════════════════════════════════════════════════════════
    slide = content_slide(prs, "Prompts & Prompt Engineering")
    tf = add_textbox(slide, Inches(0.6), Inches(1.1), Inches(12), Inches(0.6),
                     "A prompt is the instruction you give to an LLM. Prompt engineering is writing prompts that produce accurate responses.",
                     font_size=17, color=WHITE)

    add_table(slide, Inches(0.6), Inches(1.8), Inches(12), 0.55,
              ["Level", "Prompt", "Quality"],
              [
                  ["Bad ❌", '"Fix my storage"', "Vague, useless"],
                  ["OK 🔶", '"How do I expand a volume in ONTAP?"', "Generic docs answer"],
                  ["Good ✅", '"FlexVol db_vol1 on SVM prod_svm is 95% full. Aggr has 2TB free. Write CLI to grow by 500GB."', "Precise, actionable"],
              ],
              col_widths=[1.5, 7.5, 3])

    tf2 = add_textbox(slide, Inches(0.6), Inches(3.9), Inches(5.5), Inches(0.4),
                      "Key Techniques:", font_size=16, color=TITLE_BLUE, bold=True)
    add_paragraph(tf2, '1. Role Assignment: "You are a NetApp ONTAP expert..."', font_size=13, color=LIGHT_GRAY, space_before=Pt(6))
    add_paragraph(tf2, '2. Few-Shot Examples: provide 2-3 input/output examples', font_size=13, color=LIGHT_GRAY, space_before=Pt(4))
    add_paragraph(tf2, '3. Chain of Thought: "Think step by step..."', font_size=13, color=LIGHT_GRAY, space_before=Pt(4))
    add_paragraph(tf2, '4. Output Format: "Respond in JSON format..."', font_size=13, color=LIGHT_GRAY, space_before=Pt(4))

    add_code_box(slide, Inches(6.5), Inches(3.9), Inches(6.2), Inches(3),
                 'You are a NetApp ONTAP 9.14 expert.\n'
                 'Given these EMS logs, identify root cause\n'
                 'and provide CLI commands to resolve.\n\n'
                 'Format response as:\n'
                 '1. Root Cause: (one sentence)\n'
                 '2. Severity: (Critical/Warning/Info)\n'
                 '3. Resolution Commands: (ONTAP CLI)\n'
                 '4. Verification: (how to confirm)')

    slide_number(slide, 7)

    # ═══════════════════════════════════════════════════════════
    # SLIDE: Temperature
    # ═══════════════════════════════════════════════════════════
    slide = content_slide(prs, "Temperature & Model Behavior")
    tf = add_textbox(slide, Inches(0.6), Inches(1.1), Inches(12), Inches(0.6),
                     "Temperature controls how \"creative\" vs. \"deterministic\" the AI response is.",
                     font_size=18, color=WHITE)

    add_table(slide, Inches(0.6), Inches(1.9), Inches(12), 0.5,
              ["Temperature", "Behavior", "Use Case"],
              [
                  ["0.0", "Always picks most probable word. Deterministic.", "CLI command generation, config parsing"],
                  ["0.5", "Balanced — mostly predictable, some variation", "Documentation writing, explanations"],
                  ["1.0", "Creative, diverse, sometimes surprising", "Brainstorming, creative writing"],
                  ["1.5+", "Wild, unpredictable, potentially nonsensical", "Rarely useful"],
              ],
              col_widths=[2, 5, 5])

    ex_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                       Inches(0.6), Inches(4.5), Inches(12), Inches(2))
    ex_shape.fill.solid()
    ex_shape.fill.fore_color.rgb = EXAMPLE_BG
    ex_shape.line.fill.background()
    tf2 = ex_shape.text_frame
    tf2.word_wrap = True
    tf2.margin_left = Inches(0.2)
    tf2.margin_top = Inches(0.12)
    p = tf2.paragraphs[0]
    p.text = "💡 Example — NetApp Automation"
    p.font.size = Pt(16)
    p.font.color.rgb = ACCENT_ORANGE
    p.font.bold = True
    p.font.name = "Segoe UI"
    add_paragraph(tf2, 'Generating ONTAP CLI commands → Temperature 0.0 (deterministic, exact command every time)', font_size=14, color=ACCENT_GREEN, space_before=Pt(8))
    add_paragraph(tf2, 'Writing summary report for management → Temperature 0.5 (natural language, still accurate)', font_size=14, color=LIGHT_GRAY, space_before=Pt(6))

    slide_number(slide, 8)

    # ═══════════════════════════════════════════════════════════
    # PART 3 DIVIDER
    # ═══════════════════════════════════════════════════════════
    section_divider(prs, "3", "RAG, VECTOR DB & EMBEDDINGS")

    # ═══════════════════════════════════════════════════════════
    # SLIDE: Why LLMs Alone Aren't Enough
    # ═══════════════════════════════════════════════════════════
    slide = content_slide(prs, "The Problem — Why LLMs Alone Aren't Enough")
    tf = add_textbox(slide, Inches(0.6), Inches(1.1), Inches(12), Inches(0.6),
                     "LLMs have critical limitations that make them unreliable for production use without augmentation:",
                     font_size=18, color=WHITE)

    add_table(slide, Inches(0.6), Inches(1.9), Inches(12), 0.55,
              ["Limitation", "Description", "Example"],
              [
                  ["Knowledge Cutoff", "Training data has a date limit", "GPT-4o doesn't know ONTAP 9.16 features"],
                  ["Hallucination", "Confidently generates wrong info", '"Run vserver dr enable" — doesn\'t exist!'],
                  ["No Private Data", "Never saw your internal docs", 'Cannot answer "What\'s the IP of our prod cluster?"'],
              ],
              col_widths=[2.5, 4.5, 5])

    tf2 = add_textbox(slide, Inches(2), Inches(4.5), Inches(9), Inches(1),
                      "The Solution: Give the AI access to YOUR data at query time.",
                      font_size=26, color=ACCENT_GREEN, bold=True, alignment=PP_ALIGN.CENTER)
    add_paragraph(tf2, "This is called RAG — Retrieval-Augmented Generation",
                  font_size=22, color=TITLE_BLUE, bold=True, alignment=PP_ALIGN.CENTER, space_before=Pt(12))

    slide_number(slide, 9)

    # ═══════════════════════════════════════════════════════════
    # SLIDE: Embeddings
    # ═══════════════════════════════════════════════════════════
    slide = content_slide(prs, "Embeddings — Turning Text into Numbers")
    tf = add_textbox(slide, Inches(0.6), Inches(1.1), Inches(12), Inches(0.6),
                     "Embeddings convert text into a vector (list of numbers) that captures its meaning.",
                     font_size=18, color=WHITE)

    add_code_box(slide, Inches(0.6), Inches(1.9), Inches(8.5), Inches(1.6),
                 '"NetApp volume snapshot" → [0.82, -0.15, 0.43, 0.91, ..., -0.27]\n'
                 '"ONTAP vol snap create"  → [0.80, -0.14, 0.45, 0.89, ..., -0.25]  ← Similar!\n'
                 '"Pizza delivery service" → [0.12, 0.67, -0.83, 0.04, ..., 0.55]  ← Different!')

    ex_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                       Inches(0.6), Inches(3.8), Inches(5.5), Inches(3))
    ex_shape.fill.solid()
    ex_shape.fill.fore_color.rgb = EXAMPLE_BG
    ex_shape.line.fill.background()
    tf2 = ex_shape.text_frame
    tf2.word_wrap = True
    tf2.margin_left = Inches(0.2)
    tf2.margin_top = Inches(0.15)
    p = tf2.paragraphs[0]
    p.text = "Cosine Similarity"
    p.font.size = Pt(17)
    p.font.color.rgb = TITLE_BLUE
    p.font.bold = True
    p.font.name = "Segoe UI"
    add_paragraph(tf2, 'Measures angle between vectors:', font_size=14, color=LIGHT_GRAY, space_before=Pt(8))
    add_paragraph(tf2, '1.0 = identical meaning', font_size=14, color=ACCENT_GREEN, space_before=Pt(4))
    add_paragraph(tf2, '0.0 = completely unrelated', font_size=14, color=ACCENT_RED, space_before=Pt(3))
    add_paragraph(tf2, '"volume snapshot" vs "vol snap create"', font_size=13, color=LIGHT_GRAY, space_before=Pt(10))
    add_paragraph(tf2, '→ 0.94 (very similar!)', font_size=14, color=ACCENT_GREEN, bold=True, space_before=Pt(2))
    add_paragraph(tf2, '"volume snapshot" vs "Pizza delivery"', font_size=13, color=LIGHT_GRAY, space_before=Pt(6))
    add_paragraph(tf2, '→ 0.08 (unrelated)', font_size=14, color=ACCENT_RED, bold=True, space_before=Pt(2))

    ex2 = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                  Inches(6.5), Inches(3.8), Inches(6.2), Inches(3))
    ex2.fill.solid()
    ex2.fill.fore_color.rgb = EXAMPLE_BG
    ex2.line.fill.background()
    tf3 = ex2.text_frame
    tf3.word_wrap = True
    tf3.margin_left = Inches(0.2)
    tf3.margin_top = Inches(0.12)
    p = tf3.paragraphs[0]
    p.text = "💡 Why This Matters"
    p.font.size = Pt(16)
    p.font.color.rgb = ACCENT_ORANGE
    p.font.bold = True
    p.font.name = "Segoe UI"
    add_paragraph(tf3, 'Search: "how to create a snapshot"', font_size=14, color=LIGHT_GRAY, space_before=Pt(8))
    add_paragraph(tf3, 'Traditional search: looks for exact word "snapshot"', font_size=13, color=MID_GRAY, space_before=Pt(4))
    add_paragraph(tf3, 'Vector search: finds docs titled "Creating Point-in-Time Data Protection Copies"', font_size=13, color=ACCENT_GREEN, space_before=Pt(4))
    add_paragraph(tf3, '→ matches MEANING even though no words overlap!', font_size=14, color=WHITE, bold=True, space_before=Pt(8))

    slide_number(slide, 10)

    # ═══════════════════════════════════════════════════════════
    # SLIDE: Vector Database
    # ═══════════════════════════════════════════════════════════
    slide = content_slide(prs, "Vector Database — The AI's Knowledge Library")
    tf = add_textbox(slide, Inches(0.6), Inches(1.1), Inches(12), Inches(0.6),
                     "A Vector Database stores embeddings and enables fast similarity searches across documents.",
                     font_size=18, color=WHITE)

    # ── Traditional vs Vector DB — two shape boxes side by side ──
    # Traditional DB box (limited)
    trad_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                       Inches(0.6), Inches(1.8), Inches(3.5), Inches(1.5))
    trad_box.fill.solid()
    trad_box.fill.fore_color.rgb = RGBColor(0x3A, 0x15, 0x15)
    trad_box.line.color.rgb = ACCENT_RED
    trad_box.line.width = Pt(1.5)
    tf_t = trad_box.text_frame
    tf_t.word_wrap = True
    tf_t.margin_left = Inches(0.15)
    tf_t.margin_top = Inches(0.1)
    p = tf_t.paragraphs[0]
    p.text = "Traditional DB"
    p.font.size = Pt(15)
    p.font.color.rgb = ACCENT_RED
    p.font.bold = True
    p.font.name = "Segoe UI"
    add_paragraph(tf_t, 'WHERE title LIKE "%snapshot%"', font_size=11, color=LIGHT_GRAY,
                  space_before=Pt(6), font_name="Cascadia Code")
    add_paragraph(tf_t, '→ Only exact word matches', font_size=12, color=MID_GRAY, space_before=Pt(4))

    add_textbox(slide, Inches(4.2), Inches(2.2), Inches(0.8), Inches(0.6),
                "vs", font_size=18, color=MID_GRAY, bold=True, alignment=PP_ALIGN.CENTER)

    # Vector DB box (powerful)
    vec_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                      Inches(5.1), Inches(1.8), Inches(3.5), Inches(1.5))
    vec_box.fill.solid()
    vec_box.fill.fore_color.rgb = RGBColor(0x1A, 0x3C, 0x34)
    vec_box.line.color.rgb = ACCENT_GREEN
    vec_box.line.width = Pt(1.5)
    tf_v = vec_box.text_frame
    tf_v.word_wrap = True
    tf_v.margin_left = Inches(0.15)
    tf_v.margin_top = Inches(0.1)
    p = tf_v.paragraphs[0]
    p.text = "Vector DB"
    p.font.size = Pt(15)
    p.font.color.rgb = ACCENT_GREEN
    p.font.bold = True
    p.font.name = "Segoe UI"
    add_paragraph(tf_v, 'Find meaning of "point-in-time copy"', font_size=11, color=LIGHT_GRAY,
                  space_before=Pt(6), font_name="Cascadia Code")
    add_paragraph(tf_v, '→ Snapshots, FlexClones, backups...', font_size=12, color=ACCENT_GREEN, space_before=Pt(4))

    add_table(slide, Inches(0.6), Inches(3.7), Inches(7), 0.42,
              ["Vector DB", "Type", "Best For"],
              [
                  ["Pinecone", "Cloud-managed", "Production SaaS apps"],
                  ["ChromaDB", "Open source, lightweight", "Local dev, prototyping"],
                  ["Weaviate", "Open source, full-featured", "Enterprise self-hosted"],
                  ["FAISS", "Library (Facebook)", "High-performance local search"],
                  ["pgvector", "PostgreSQL extension", "Already using PostgreSQL"],
              ],
              col_widths=[2, 2.5, 2.5])

    # Example pipeline
    ex_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                       Inches(8), Inches(1.8), Inches(4.8), Inches(4.8))
    ex_shape.fill.solid()
    ex_shape.fill.fore_color.rgb = EXAMPLE_BG
    ex_shape.line.fill.background()
    tf2 = ex_shape.text_frame
    tf2.word_wrap = True
    tf2.margin_left = Inches(0.2)
    tf2.margin_top = Inches(0.12)
    p = tf2.paragraphs[0]
    p.text = "💡 Building a NetApp Knowledge Base"
    p.font.size = Pt(15)
    p.font.color.rgb = ACCENT_ORANGE
    p.font.bold = True
    p.font.name = "Segoe UI"
    add_paragraph(tf2, '1. Take all ONTAP docs (10,000+ pages)', font_size=13, color=LIGHT_GRAY, space_before=Pt(8))
    add_paragraph(tf2, '2. Split into ~500 token chunks', font_size=13, color=LIGHT_GRAY, space_before=Pt(4))
    add_paragraph(tf2, '3. Convert each chunk to a vector', font_size=13, color=LIGHT_GRAY, space_before=Pt(4))
    add_paragraph(tf2, '4. Store all vectors in ChromaDB', font_size=13, color=LIGHT_GRAY, space_before=Pt(4))
    add_paragraph(tf2, '5. User asks "How to configure SVM peering?"', font_size=13, color=ACCENT_GREEN, space_before=Pt(8))
    add_paragraph(tf2, '6. Convert question → vector', font_size=13, color=ACCENT_GREEN, space_before=Pt(4))
    add_paragraph(tf2, '7. Search ChromaDB for 5 closest', font_size=13, color=ACCENT_GREEN, space_before=Pt(4))
    add_paragraph(tf2, '8. Return matching doc chunks!', font_size=13, color=WHITE, bold=True, space_before=Pt(4))

    slide_number(slide, 11)

    # ═══════════════════════════════════════════════════════════
    # SLIDE: RAG
    # ═══════════════════════════════════════════════════════════
    slide = content_slide(prs, "RAG — Retrieval-Augmented Generation")
    tf = add_textbox(slide, Inches(0.6), Inches(1.1), Inches(12), Inches(0.6),
                     "RAG = Retrieve relevant docs from vector DB → Augment the LLM prompt with them → Generate grounded answer.",
                     font_size=17, color=WHITE)

    # ── RAG Flow Diagram using shapes ──
    flow_top = Inches(2.0)
    box_h = Inches(1.4)
    box_w = Inches(2.5)
    gap = Inches(0.6)

    b1_left = Inches(0.5)
    add_flow_box(slide, b1_left, flow_top, box_w, box_h,
                 "User Asks", '"How to configure\nSVM-DR?"',
                 RGBColor(0x2C, 0x3E, 0x50), ACCENT_BLUE)
    add_textbox(slide, b1_left, flow_top + box_h + Inches(0.05), box_w, Inches(0.3),
                "QUESTION", font_size=11, color=MID_GRAY, alignment=PP_ALIGN.CENTER)

    add_arrow(slide, b1_left + box_w, flow_top + box_h / 2,
              b1_left + box_w + gap, flow_top + box_h / 2, ACCENT_BLUE)

    b2_left = b1_left + box_w + gap
    add_flow_box(slide, b2_left, flow_top, box_w, box_h,
                 "Vector DB", 'Finds top 5\nmatching doc chunks',
                 RGBColor(0x1A, 0x3C, 0x34), ACCENT_GREEN)
    add_textbox(slide, b2_left, flow_top + box_h + Inches(0.05), box_w, Inches(0.3),
                "RETRIEVAL", font_size=11, color=ACCENT_GREEN, bold=True, alignment=PP_ALIGN.CENTER)

    add_arrow(slide, b2_left + box_w, flow_top + box_h / 2,
              b2_left + box_w + gap, flow_top + box_h / 2, ACCENT_GREEN)

    b3_left = b2_left + box_w + gap
    add_flow_box(slide, b3_left, flow_top, box_w + Inches(0.3), box_h,
                 "LLM Receives", 'User question\n+ 5 relevant doc chunks',
                 RGBColor(0x2C, 0x3E, 0x50), ACCENT_ORANGE)
    add_textbox(slide, b3_left, flow_top + box_h + Inches(0.05), box_w + Inches(0.3), Inches(0.3),
                "AUGMENTATION", font_size=11, color=ACCENT_ORANGE, bold=True, alignment=PP_ALIGN.CENTER)

    add_arrow(slide, b3_left + box_w + Inches(0.3), flow_top + box_h / 2,
              b3_left + box_w + Inches(0.3) + gap, flow_top + box_h / 2, ACCENT_ORANGE)

    b4_left = b3_left + box_w + Inches(0.3) + gap
    add_flow_box(slide, b4_left, flow_top, box_w, box_h,
                 "Response", 'Accurate, grounded\ncited answer',
                 RGBColor(0x1A, 0x3C, 0x34), ACCENT_GREEN)
    add_textbox(slide, b4_left, flow_top + box_h + Inches(0.05), box_w, Inches(0.3),
                "GENERATION", font_size=11, color=ACCENT_GREEN, bold=True, alignment=PP_ALIGN.CENTER)

    # Why RAG
    tf2 = add_textbox(slide, Inches(0.6), Inches(3.9), Inches(5), Inches(0.4),
                      "Why RAG is Critical:", font_size=16, color=TITLE_BLUE, bold=True)
    add_paragraph(tf2, '✅ Accuracy: answers based on YOUR actual docs', font_size=14, color=LIGHT_GRAY, space_before=Pt(6))
    add_paragraph(tf2, '✅ Up-to-date: just update the vector DB, no retraining', font_size=14, color=LIGHT_GRAY, space_before=Pt(4))
    add_paragraph(tf2, '✅ Verifiable: includes source references', font_size=14, color=LIGHT_GRAY, space_before=Pt(4))
    add_paragraph(tf2, '✅ Cost-effective: much cheaper than fine-tuning', font_size=14, color=LIGHT_GRAY, space_before=Pt(4))

    ex_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                       Inches(6), Inches(3.9), Inches(6.8), Inches(3.2))
    ex_shape.fill.solid()
    ex_shape.fill.fore_color.rgb = EXAMPLE_BG
    ex_shape.line.fill.background()
    tf3 = ex_shape.text_frame
    tf3.word_wrap = True
    tf3.margin_left = Inches(0.2)
    tf3.margin_top = Inches(0.12)
    p = tf3.paragraphs[0]
    p.text = "💡 Example — Max SVM-DR Relationships"
    p.font.size = Pt(15)
    p.font.color.rgb = ACCENT_ORANGE
    p.font.bold = True
    p.font.name = "Segoe UI"
    add_paragraph(tf3, 'User: "Max SVM-DR relationships in ONTAP 9.14?"', font_size=13, color=LIGHT_GRAY, space_before=Pt(6))
    add_paragraph(tf3, 'Vector DB returns: "Max SVM-DR: 128 per cluster"', font_size=13, color=ACCENT_GREEN, space_before=Pt(4))
    add_paragraph(tf3, 'LLM responds with grounded, cited answer.', font_size=13, color=WHITE, space_before=Pt(4))
    add_paragraph(tf3, 'Without RAG: might hallucinate "256" or "64"', font_size=13, color=ACCENT_RED, space_before=Pt(6))
    add_paragraph(tf3, 'With RAG: grounded in the actual document ✅', font_size=13, color=ACCENT_GREEN, bold=True, space_before=Pt(3))

    slide_number(slide, 12)

    # ═══════════════════════════════════════════════════════════
    # PART 4 DIVIDER
    # ═══════════════════════════════════════════════════════════
    section_divider(prs, "4", "AGENTS, SKILLS, PLUGINS & CONNECTORS")

    # ═══════════════════════════════════════════════════════════
    # SLIDE: AI Agents
    # ═══════════════════════════════════════════════════════════
    slide = content_slide(prs, "AI Agents — The Brain That Takes Actions")
    tf = add_textbox(slide, Inches(0.6), Inches(1.1), Inches(12), Inches(0.8),
                     "An Agent is an LLM that autonomously decides actions, executes them, observes results, and iterates. Chatbot = text answer. Agent = goals → actions → results.",
                     font_size=17, color=WHITE)

    # ── Agent Loop as shape-based flow ──
    agent_steps = [
        ("THINK", '"Check volume space"', RGBColor(0x2C, 0x3E, 0x50), ACCENT_BLUE),
        ("ACT", 'vol show -fields size,used', RGBColor(0x1A, 0x3C, 0x34), ACCENT_GREEN),
        ("OBSERVE", '"vol1 is 95% full"', RGBColor(0x3A, 0x28, 0x15), ACCENT_ORANGE),
        ("THINK", '"Check aggregate space"', RGBColor(0x2C, 0x3E, 0x50), ACCENT_BLUE),
        ("ACT", 'aggr show -fields availsize', RGBColor(0x1A, 0x3C, 0x34), ACCENT_GREEN),
        ("OBSERVE", '"aggr1 has 2TB free"', RGBColor(0x3A, 0x28, 0x15), ACCENT_ORANGE),
        ("ACT", 'vol modify -size +500G', RGBColor(0x1A, 0x3C, 0x34), ACCENT_GREEN),
        ("RESPOND", '"Volume expanded +500GB"', RGBColor(0x35, 0x1A, 0x3A), SECTION_PURPLE),
    ]
    al_left = Inches(0.6)
    al_top = Inches(2.1)
    al_bw = Inches(1.2)
    al_bh = Inches(0.55)
    al_sub_w = Inches(2.5)
    for i, (step_type, step_desc, fill, border) in enumerate(agent_steps):
        y = al_top + i * (al_bh + Inches(0.05))
        # Step type badge
        badge = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, al_left, y, al_bw, al_bh)
        badge.fill.solid()
        badge.fill.fore_color.rgb = fill
        badge.line.color.rgb = border
        badge.line.width = Pt(1.5)
        badge.shadow.inherit = False
        btf = badge.text_frame
        btf.margin_left = Inches(0.05)
        btf.margin_top = Inches(0.02)
        p = btf.paragraphs[0]
        p.text = step_type
        p.font.size = Pt(11)
        p.font.color.rgb = border
        p.font.bold = True
        p.font.name = "Segoe UI"
        p.alignment = PP_ALIGN.CENTER
        # Description
        add_textbox(slide, al_left + al_bw + Inches(0.1), y, al_sub_w, al_bh,
                    step_desc, font_size=11, color=LIGHT_GRAY, font_name="Cascadia Code")
        # Down arrow
        if i < len(agent_steps) - 1:
            add_arrow(slide, al_left + al_bw / 2, y + al_bh,
                      al_left + al_bw / 2, y + al_bh + Inches(0.05), border)

    # Example on right
    ex_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                       Inches(5.0), Inches(2.1), Inches(7.8), Inches(4.6))
    ex_shape.fill.solid()
    ex_shape.fill.fore_color.rgb = EXAMPLE_BG
    ex_shape.line.fill.background()
    tf2 = ex_shape.text_frame
    tf2.word_wrap = True
    tf2.margin_left = Inches(0.2)
    tf2.margin_top = Inches(0.12)
    p = tf2.paragraphs[0]
    p.text = "💡 NetApp Operations Agent"
    p.font.size = Pt(16)
    p.font.color.rgb = ACCENT_ORANGE
    p.font.bold = True
    p.font.name = "Segoe UI"
    add_paragraph(tf2, 'Input: "Ensure all production volumes have 20%+ free space"', font_size=13, color=LIGHT_GRAY, space_before=Pt(8))
    add_paragraph(tf2, 'Agent autonomously:', font_size=13, color=TITLE_BLUE, bold=True, space_before=Pt(8))
    add_paragraph(tf2, '1. Lists all "production" volumes', font_size=12, color=LIGHT_GRAY, space_before=Pt(4))
    add_paragraph(tf2, '2. Checks space on each', font_size=12, color=LIGHT_GRAY, space_before=Pt(3))
    add_paragraph(tf2, '3. Finds vol3 at 88% used', font_size=12, color=LIGHT_GRAY, space_before=Pt(3))
    add_paragraph(tf2, '4. Checks aggregate has space', font_size=12, color=LIGHT_GRAY, space_before=Pt(3))
    add_paragraph(tf2, '5. Grows vol3 by 200GB', font_size=12, color=ACCENT_GREEN, space_before=Pt(3))
    add_paragraph(tf2, '6. Reports: "1/15 was below threshold. Expanded vol3 1TB→1.2TB"', font_size=12, color=WHITE, bold=True, space_before=Pt(6))

    slide_number(slide, 13)

    # ═══════════════════════════════════════════════════════════
    # SLIDE: Skills / Tools
    # ═══════════════════════════════════════════════════════════
    slide = content_slide(prs, "Skills / Tools — What the AI Can Do")
    tf = add_textbox(slide, Inches(0.6), Inches(1.1), Inches(12), Inches(0.6),
                     "A Skill (or Tool/Function) is a specific, reusable capability the agent can invoke.",
                     font_size=18, color=WHITE)

    add_table(slide, Inches(0.6), Inches(1.8), Inches(12), 0.42,
              ["Skill Name", "Input", "Output", "Description"],
              [
                  ["get_volume_info", "volume, SVM name", "Volume details JSON", "Queries ONTAP REST API"],
                  ["create_snapshot", "volume, snap name", "Success/failure", "Creates snapshot via REST"],
                  ["check_cluster_health", "cluster IP", "Health report", "Runs health checks"],
                  ["send_teams_alert", "message, channel", "Confirmation", "Posts to MS Teams"],
              ],
              col_widths=[2.5, 2.5, 2.5, 4.5])

    # ── How Agent uses Skills — shape-based flow ──
    sk_top = Inches(4.1)
    sk_h = Inches(0.9)
    sk_w = Inches(2.6)
    sk_gap = Inches(0.4)
    sk_x = Inches(0.6)

    sk_steps = [
        ("LLM Thinks", '"I need volume info"', RGBColor(0x2C, 0x3E, 0x50), ACCENT_BLUE),
        ("LLM Outputs", '{"skill":"get_volume_info"\n"params":{"vol":"vol1"}}', RGBColor(0x3A, 0x28, 0x15), ACCENT_ORANGE),
        ("Framework", 'Executes actual\nAPI call', RGBColor(0x1A, 0x3C, 0x34), ACCENT_GREEN),
        ("LLM Reads", 'Result JSON →\ncontinues reasoning', RGBColor(0x35, 0x1A, 0x3A), SECTION_PURPLE),
    ]
    for i, (title, sub, fill, border) in enumerate(sk_steps):
        bx = sk_x + i * (sk_w + sk_gap)
        add_flow_box(slide, bx, sk_top, sk_w, sk_h, title, sub, fill, border)
        if i < len(sk_steps) - 1:
            add_arrow(slide, bx + sk_w, sk_top + sk_h / 2,
                      bx + sk_w + sk_gap, sk_top + sk_h / 2, border)

    add_code_box(slide, Inches(0.6), Inches(5.2), Inches(12), Inches(1.6),
                 '# Python Skill Example\n'
                 'def get_volume_info(volume_name: str, svm_name: str) -> dict:\n'
                 '    """Get ONTAP volume details."""\n'
                 '    resp = requests.get(f"https://{CLUSTER}/api/storage/volumes",\n'
                 '                        params={"name": volume_name, "svm.name": svm_name})\n'
                 '    return resp.json()')

    slide_number(slide, 14)

    # ═══════════════════════════════════════════════════════════
    # SLIDE: Plugins & Connectors
    # ═══════════════════════════════════════════════════════════
    slide = content_slide(prs, "Plugins & Connectors")

    # ── Plugin as a shape with skill sub-boxes ──
    tf = add_textbox(slide, Inches(0.6), Inches(1.05), Inches(5.5), Inches(0.35),
                     "Plugin = Bundle of Related Skills", font_size=18, color=TITLE_BLUE, bold=True)

    # Plugin outer box
    plugin_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                         Inches(0.6), Inches(1.5), Inches(5.5), Inches(3.3))
    plugin_box.fill.solid()
    plugin_box.fill.fore_color.rgb = DARK_PANEL
    plugin_box.line.color.rgb = ACCENT_BLUE
    plugin_box.line.width = Pt(2)
    ptf = plugin_box.text_frame
    ptf.word_wrap = True
    ptf.margin_left = Inches(0.15)
    ptf.margin_top = Inches(0.08)
    p = ptf.paragraphs[0]
    p.text = "NetApp ONTAP Plugin"
    p.font.size = Pt(16)
    p.font.color.rgb = ACCENT_BLUE
    p.font.bold = True
    p.font.name = "Segoe UI"
    p.alignment = PP_ALIGN.CENTER

    # Skill mini-boxes inside plugin
    skill_names = ["get_volume_info", "create_snapshot", "resize_volume",
                   "check_snapmirror", "manage_export_policies"]
    sk_mini_top = Inches(2.0)
    sk_mini_h = Inches(0.38)
    sk_mini_w = Inches(2.3)
    cols = 2
    for i, skill in enumerate(skill_names):
        col = i % cols
        row = i // cols
        sx = Inches(0.9) + col * (sk_mini_w + Inches(0.3))
        sy = sk_mini_top + row * (sk_mini_h + Inches(0.12))
        sbx = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, sx, sy, sk_mini_w, sk_mini_h)
        sbx.fill.solid()
        sbx.fill.fore_color.rgb = RGBColor(0x1A, 0x3C, 0x34)
        sbx.line.color.rgb = ACCENT_GREEN
        sbx.line.width = Pt(1)
        sbx.shadow.inherit = False
        stf = sbx.text_frame
        stf.margin_left = Inches(0.08)
        stf.margin_top = Inches(0.02)
        p = stf.paragraphs[0]
        p.text = f"🔧 {skill}"
        p.font.size = Pt(11)
        p.font.color.rgb = ACCENT_GREEN
        p.font.name = "Cascadia Code"
        p.alignment = PP_ALIGN.CENTER

    # Config label
    add_textbox(slide, Inches(0.9), Inches(3.7), Inches(4.8), Inches(0.3),
                "Config: cluster_ip, credentials, cert_path",
                font_size=11, color=MID_GRAY, font_name="Cascadia Code")

    # ── Connector flow using shapes ──
    tf2 = add_textbox(slide, Inches(6.8), Inches(1.05), Inches(6), Inches(0.35),
                      "Connector = Wiring to External Systems", font_size=18, color=TITLE_BLUE, bold=True)

    cn_top = Inches(1.7)
    cn_h = Inches(1.1)
    cn_w = Inches(1.7)
    cn_gap = Inches(0.35)
    cn_x = Inches(6.8)
    cn_items = [
        ("AI Agent", "Sends\nrequests", RGBColor(0x2C, 0x3E, 0x50), ACCENT_BLUE),
        ("Connector", "Auth\nTransform\nRetry", RGBColor(0x3A, 0x28, 0x15), ACCENT_ORANGE),
        ("External\nSystem", "ONTAP\nTeams\nJIRA", RGBColor(0x1A, 0x3C, 0x34), ACCENT_GREEN),
    ]
    for i, (title, sub, fill, border) in enumerate(cn_items):
        bx = cn_x + i * (cn_w + cn_gap)
        add_flow_box(slide, bx, cn_top, cn_w, cn_h, title, sub, fill, border)
        if i < len(cn_items) - 1:
            add_arrow(slide, bx + cn_w, cn_top + cn_h / 2,
                      bx + cn_w + cn_gap, cn_top + cn_h / 2, border)

    add_table(slide, Inches(6.8), Inches(3.1), Inches(5.8), 0.4,
              ["Connector Type", "Connects To", "Example"],
              [
                  ["API Connector", "REST/GraphQL APIs", "ONTAP REST API"],
                  ["Database", "SQL/NoSQL DBs", "PostgreSQL, MongoDB"],
                  ["File", "File systems, blob", "SharePoint, S3"],
                  ["Message", "Messaging", "Teams, Slack, email"],
              ],
              col_widths=[1.8, 1.8, 2.2])

    # Function Calling box at bottom
    ex_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                       Inches(0.6), Inches(5.0), Inches(12), Inches(1.8))
    ex_shape.fill.solid()
    ex_shape.fill.fore_color.rgb = EXAMPLE_BG
    ex_shape.line.fill.background()
    tf3 = ex_shape.text_frame
    tf3.word_wrap = True
    tf3.margin_left = Inches(0.2)
    tf3.margin_top = Inches(0.1)
    p = tf3.paragraphs[0]
    p.text = "Function Calling — How LLMs Use Tools"
    p.font.size = Pt(16)
    p.font.color.rgb = ACCENT_ORANGE
    p.font.bold = True
    p.font.name = "Segoe UI"
    add_paragraph(tf3, 'The LLM doesn\'t run code — it outputs a structured request, the app executes it:', font_size=13, color=LIGHT_GRAY, space_before=Pt(4))
    add_paragraph(tf3, 'User: "Check space on vol_prod" → LLM outputs: { "function": "get_volume_info", "args": {"volume": "vol_prod"} }', font_size=12, color=ACCENT_GREEN, space_before=Pt(4))
    add_paragraph(tf3, '→ App executes API call → Returns result to LLM → LLM: "vol_prod is 90% full (1.8TB/2TB). Consider expanding."', font_size=12, color=WHITE, space_before=Pt(3))

    slide_number(slide, 15)

    # ═══════════════════════════════════════════════════════════
    # PART 5 DIVIDER
    # ═══════════════════════════════════════════════════════════
    section_divider(prs, "5", "MCP — MODEL CONTEXT PROTOCOL")

    # ═══════════════════════════════════════════════════════════
    # SLIDE: The Problem MCP Solves — shapes version
    # ═══════════════════════════════════════════════════════════
    slide = content_slide(prs, 'The Problem MCP Solves — "USB-C for AI"')

    # ── BEFORE MCP: N×M problem ──
    add_textbox(slide, Inches(0.3), Inches(1.05), Inches(6), Inches(0.35),
                "BEFORE MCP (N×M Problem)", font_size=16, color=ACCENT_RED, bold=True)

    # 3 AI app boxes at top
    bm_top = Inches(1.5)
    bm_h = Inches(1.0)
    bm_w = Inches(1.6)
    bm_gap = Inches(0.3)
    bm_x = Inches(0.5)
    ai_apps = ["ChatGPT", "Claude", "Copilot"]
    for i, app in enumerate(ai_apps):
        bx = bm_x + i * (bm_w + bm_gap)
        add_flow_box(slide, bx, bm_top, bm_w, bm_h, app,
                     "Custom ONTAP\nCustom Teams",
                     RGBColor(0x3A, 0x15, 0x15), ACCENT_RED)

    # Bottom: 2 tool boxes
    bm_bot_top = Inches(3.0)
    tool_items = [("ONTAP", "Plugin"), ("Teams", "Plugin")]
    for i, (name, sub) in enumerate(tool_items):
        bx = bm_x + Inches(0.8) + i * (bm_w + Inches(0.6))
        add_flow_box(slide, bx, bm_bot_top, bm_w, Inches(0.7), name, sub,
                     RGBColor(0x3A, 0x15, 0x15), ACCENT_RED)

    # Crossing lines (6 integrations)
    for i in range(3):
        app_x = bm_x + i * (bm_w + bm_gap) + bm_w / 2
        for j in range(2):
            tool_x = bm_x + Inches(0.8) + j * (bm_w + Inches(0.6)) + bm_w / 2
            add_arrow(slide, app_x, bm_top + bm_h, tool_x, bm_bot_top,
                      RGBColor(0x80, 0x30, 0x30))

    add_textbox(slide, Inches(0.3), Inches(3.85), Inches(6), Inches(0.35),
                "= 3 AI × 2 tools = 6 custom integrations 😱",
                font_size=14, color=ACCENT_RED, bold=True, alignment=PP_ALIGN.CENTER)

    # ── AFTER MCP: Universal Protocol ──
    add_textbox(slide, Inches(6.7), Inches(1.05), Inches(6.3), Inches(0.35),
                "AFTER MCP (Universal Protocol)", font_size=16, color=ACCENT_GREEN, bold=True)

    am_x = Inches(7.0)
    am_top = Inches(1.5)
    am_w = Inches(1.6)
    am_gap = Inches(0.3)
    for i, app in enumerate(ai_apps):
        bx = am_x + i * (am_w + am_gap)
        add_flow_box(slide, bx, am_top, am_w, Inches(0.7), app, None,
                     RGBColor(0x2C, 0x3E, 0x50), ACCENT_BLUE)

    # MCP Protocol box in the middle
    mcp_left = am_x + Inches(0.5)
    mcp_top = Inches(2.7)
    mcp_w = Inches(4.6)
    mcp_h = Inches(0.65)
    add_flow_box(slide, mcp_left, mcp_top, mcp_w, mcp_h,
                 "MCP Protocol", "Universal Standard",
                 RGBColor(0x15, 0x30, 0x45), ACCENT_GREEN)

    # Arrows from AI apps down to MCP
    for i in range(3):
        app_cx = am_x + i * (am_w + am_gap) + am_w / 2
        add_arrow(slide, app_cx, am_top + Inches(0.7),
                  app_cx, mcp_top, ACCENT_BLUE)

    # 3 MCP server boxes at bottom
    am_bot_top = Inches(3.8)
    servers = [("ONTAP\nMCP Server", ACCENT_BLUE), ("Teams\nMCP Server", ACCENT_GREEN),
               ("JIRA\nMCP Server", ACCENT_ORANGE)]
    for i, (name, border) in enumerate(servers):
        bx = am_x + i * (am_w + am_gap)
        add_flow_box(slide, bx, am_bot_top, am_w, Inches(0.8), name, None,
                     RGBColor(0x1A, 0x3C, 0x34), border)
        # Arrow from MCP down
        app_cx = bx + am_w / 2
        add_arrow(slide, app_cx, mcp_top + mcp_h,
                  app_cx, am_bot_top, ACCENT_GREEN)

    add_textbox(slide, Inches(6.7), Inches(4.75), Inches(6.3), Inches(0.35),
                "= 3 MCP servers. ALL apps use ALL tools! 🎉",
                font_size=14, color=ACCENT_GREEN, bold=True, alignment=PP_ALIGN.CENTER)

    # Bottom banner
    tf = add_textbox(slide, Inches(1), Inches(5.3), Inches(11), Inches(0.8),
                     'MCP is "USB-C for AI" — one universal standard connecting any AI app to any tool.',
                     font_size=24, color=ACCENT_GREEN, bold=True, alignment=PP_ALIGN.CENTER)
    tf2 = add_textbox(slide, Inches(1), Inches(6.2), Inches(11), Inches(0.6),
                      "Write ONE MCP server for ONTAP → it works with VS Code Copilot, Claude, Cursor, and any future MCP host",
                      font_size=16, color=LIGHT_GRAY, alignment=PP_ALIGN.CENTER)

    slide_number(slide, 16)

    # ═══════════════════════════════════════════════════════════
    # SLIDE: What is MCP?
    # ═══════════════════════════════════════════════════════════
    slide = content_slide(prs, "What is MCP?")
    tf = add_textbox(slide, Inches(0.6), Inches(1.1), Inches(12), Inches(0.6),
                     "MCP (Model Context Protocol) — open standard by Anthropic for AI ↔ tool communication.",
                     font_size=18, color=WHITE)

    # ── MCP Architecture as 3 flow boxes ──
    mcp_arch_top = Inches(1.9)
    mcp_arch_h = Inches(1.4)
    mcp_arch_w = Inches(3.2)
    mcp_arch_gap = Inches(0.8)
    mcp_arch_x = Inches(0.6)

    mcp_components = [
        ("MCP HOST", "The AI application\n(VS Code, Claude Desktop)", RGBColor(0x2C, 0x3E, 0x50), ACCENT_BLUE),
        ("MCP CLIENT", "Protocol handler\n(built into host)", RGBColor(0x3A, 0x28, 0x15), ACCENT_ORANGE),
        ("MCP SERVER", "Exposes tools & resources\n(your code!)", RGBColor(0x1A, 0x3C, 0x34), ACCENT_GREEN),
    ]
    for i, (title, sub, fill, border) in enumerate(mcp_components):
        bx = mcp_arch_x + i * (mcp_arch_w + mcp_arch_gap)
        add_flow_box(slide, bx, mcp_arch_top, mcp_arch_w, mcp_arch_h,
                     title, sub, fill, border)
        if i < len(mcp_components) - 1:
            # Arrow label
            arr_start = bx + mcp_arch_w
            arr_end = bx + mcp_arch_w + mcp_arch_gap
            add_arrow(slide, arr_start, mcp_arch_top + mcp_arch_h / 2,
                      arr_end, mcp_arch_top + mcp_arch_h / 2, border)
            label = "contains" if i == 0 else "JSON-RPC"
            add_textbox(slide, arr_start, mcp_arch_top - Inches(0.25),
                        mcp_arch_gap, Inches(0.25),
                        label, font_size=10, color=MID_GRAY, alignment=PP_ALIGN.CENTER)

    add_table(slide, Inches(0.6), Inches(3.5), Inches(12), 0.5,
              ["Component", "Role", "Example"],
              [
                  ["MCP Host", "AI app the user interacts with", "VS Code + Copilot, Claude Desktop, Cursor"],
                  ["MCP Client", "Protocol handler inside the host", "Built into VS Code / Claude Desktop"],
                  ["MCP Server", "Your program that wraps a tool/API", "Your NetApp ONTAP MCP server"],
              ],
              col_widths=[2.5, 4, 5.5])

    ex_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                       Inches(0.6), Inches(5.4), Inches(12), Inches(1.5))
    ex_shape.fill.solid()
    ex_shape.fill.fore_color.rgb = EXAMPLE_BG
    ex_shape.line.fill.background()
    tf2 = ex_shape.text_frame
    tf2.word_wrap = True
    tf2.margin_left = Inches(0.2)
    tf2.margin_top = Inches(0.12)
    p = tf2.paragraphs[0]
    p.text = "Key Properties"
    p.font.size = Pt(16)
    p.font.color.rgb = TITLE_BLUE
    p.font.bold = True
    p.font.name = "Segoe UI"
    add_paragraph(tf2, 'Protocol: JSON-RPC 2.0 over stdio or HTTP+SSE  |  Transport: Local (stdio) or Remote (HTTP/SSE)  |  Discovery: Auto-advertised capabilities', font_size=13, color=LIGHT_GRAY, space_before=Pt(6))

    slide_number(slide, 17)

    # ═══════════════════════════════════════════════════════════
    # SLIDE: MCP Three Primitives
    # ═══════════════════════════════════════════════════════════
    slide = content_slide(prs, "MCP — The Three Primitives")

    # Tool box
    box1 = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                   Inches(0.4), Inches(1.1), Inches(4), Inches(5.8))
    box1.fill.solid()
    box1.fill.fore_color.rgb = DARK_PANEL
    box1.line.color.rgb = ACCENT_BLUE
    box1.line.width = Pt(1.5)
    tf = box1.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.15)
    tf.margin_top = Inches(0.1)
    p = tf.paragraphs[0]
    p.text = "1. Tools"
    p.font.size = Pt(22)
    p.font.color.rgb = ACCENT_BLUE
    p.font.bold = True
    p.font.name = "Segoe UI"
    add_paragraph(tf, "Model-Controlled", font_size=14, color=ACCENT_GREEN, bold=True, space_before=Pt(4))
    add_paragraph(tf, "Functions the AI can call to take actions. The MODEL decides when to use them.", font_size=13, color=LIGHT_GRAY, space_before=Pt(6))
    add_paragraph(tf, 'Example tool definition:', font_size=12, color=MID_GRAY, space_before=Pt(10))
    add_paragraph(tf, '  name: "ontap_get_volumes"', font_size=11, color=ACCENT_GREEN, space_before=Pt(4), font_name="Cascadia Code")
    add_paragraph(tf, '  description: "List volumes"', font_size=11, color=ACCENT_GREEN, space_before=Pt(2), font_name="Cascadia Code")
    add_paragraph(tf, '  input: { svm_name: string }', font_size=11, color=ACCENT_GREEN, space_before=Pt(2), font_name="Cascadia Code")
    add_paragraph(tf, '💡 User: "Show me full volumes"', font_size=12, color=ACCENT_ORANGE, space_before=Pt(10))
    add_paragraph(tf, '→ AI calls ontap_get_volumes', font_size=12, color=WHITE, space_before=Pt(3))
    add_paragraph(tf, '→ Returns human-readable summary', font_size=12, color=WHITE, space_before=Pt(2))

    # Resources box
    box2 = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                   Inches(4.6), Inches(1.1), Inches(4), Inches(5.8))
    box2.fill.solid()
    box2.fill.fore_color.rgb = DARK_PANEL
    box2.line.color.rgb = ACCENT_GREEN
    box2.line.width = Pt(1.5)
    tf2 = box2.text_frame
    tf2.word_wrap = True
    tf2.margin_left = Inches(0.15)
    tf2.margin_top = Inches(0.1)
    p = tf2.paragraphs[0]
    p.text = "2. Resources"
    p.font.size = Pt(22)
    p.font.color.rgb = ACCENT_GREEN
    p.font.bold = True
    p.font.name = "Segoe UI"
    add_paragraph(tf2, "Application-Controlled", font_size=14, color=ACCENT_BLUE, bold=True, space_before=Pt(4))
    add_paragraph(tf2, "Data the client app can read — files, DB records, API responses. The APP decides when to fetch.", font_size=13, color=LIGHT_GRAY, space_before=Pt(6))
    add_paragraph(tf2, 'Example resource:', font_size=12, color=MID_GRAY, space_before=Pt(10))
    add_paragraph(tf2, '  uri: "ontap://cluster1/"', font_size=11, color=ACCENT_GREEN, space_before=Pt(4), font_name="Cascadia Code")
    add_paragraph(tf2, '       "volumes/vol_prod"', font_size=11, color=ACCENT_GREEN, space_before=Pt(2), font_name="Cascadia Code")
    add_paragraph(tf2, '  mimeType: "application/json"', font_size=11, color=ACCENT_GREEN, space_before=Pt(2), font_name="Cascadia Code")
    add_paragraph(tf2, '💡 IDE auto-loads cluster config', font_size=12, color=ACCENT_ORANGE, space_before=Pt(10))
    add_paragraph(tf2, 'as context when opening a', font_size=12, color=WHITE, space_before=Pt(3))
    add_paragraph(tf2, 'NetApp-related project', font_size=12, color=WHITE, space_before=Pt(2))

    # Prompts box
    box3 = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                   Inches(8.8), Inches(1.1), Inches(4), Inches(5.8))
    box3.fill.solid()
    box3.fill.fore_color.rgb = DARK_PANEL
    box3.line.color.rgb = ACCENT_ORANGE
    box3.line.width = Pt(1.5)
    tf3 = box3.text_frame
    tf3.word_wrap = True
    tf3.margin_left = Inches(0.15)
    tf3.margin_top = Inches(0.1)
    p = tf3.paragraphs[0]
    p.text = "3. Prompts"
    p.font.size = Pt(22)
    p.font.color.rgb = ACCENT_ORANGE
    p.font.bold = True
    p.font.name = "Segoe UI"
    add_paragraph(tf3, "User-Controlled", font_size=14, color=SECTION_PURPLE, bold=True, space_before=Pt(4))
    add_paragraph(tf3, "Pre-built prompt templates the user explicitly selects from a menu.", font_size=13, color=LIGHT_GRAY, space_before=Pt(6))
    add_paragraph(tf3, 'Example prompt:', font_size=12, color=MID_GRAY, space_before=Pt(10))
    add_paragraph(tf3, '  name: "troubleshoot_volume"', font_size=11, color=ACCENT_GREEN, space_before=Pt(4), font_name="Cascadia Code")
    add_paragraph(tf3, '  args: [volume_name,', font_size=11, color=ACCENT_GREEN, space_before=Pt(2), font_name="Cascadia Code")
    add_paragraph(tf3, '         symptom]', font_size=11, color=ACCENT_GREEN, space_before=Pt(2), font_name="Cascadia Code")
    add_paragraph(tf3, '💡 User selects "Troubleshoot"', font_size=12, color=ACCENT_ORANGE, space_before=Pt(10))
    add_paragraph(tf3, 'from menu → fills in vol_prod +', font_size=12, color=WHITE, space_before=Pt(3))
    add_paragraph(tf3, '"space full" → gets workflow', font_size=12, color=WHITE, space_before=Pt(2))

    slide_number(slide, 18)

    # ═══════════════════════════════════════════════════════════
    # SLIDE: Building an MCP Server
    # ═══════════════════════════════════════════════════════════
    slide = content_slide(prs, "Building a NetApp MCP Server — Python")

    add_code_box(slide, Inches(0.3), Inches(1.0), Inches(6.3), Inches(6.2),
                 'from mcp.server.fastmcp import FastMCP\n\n'
                 '# Step 1: Create the server\n'
                 'mcp = FastMCP("NetApp ONTAP Manager")\n\n'
                 '# Step 2: Add Tools\n'
                 '@mcp.tool()\n'
                 'def get_volumes(svm_name: str = None) -> str:\n'
                 '    """List volumes, optionally by SVM."""\n'
                 '    params = {}\n'
                 '    if svm_name:\n'
                 '        params["svm.name"] = svm_name\n'
                 '    resp = requests.get(\n'
                 '        f"https://{CLUSTER}/api/storage/volumes",\n'
                 '        auth=(USER, PASS), params=params)\n'
                 '    volumes = resp.json()["records"]\n'
                 '    return "\\n".join(\n'
                 '        f"{v[\'name\']}: {v[\'space\'][\'used\']}"\n'
                 '        for v in volumes)\n\n'
                 '@mcp.tool()\n'
                 'def create_snapshot(volume: str, svm: str,\n'
                 '                    snap_name: str) -> str:\n'
                 '    """Create a snapshot of a volume."""\n'
                 '    # Get volume UUID, then POST snapshot\n'
                 '    ...\n\n'
                 '# Step 3: Run\n'
                 'if __name__ == "__main__":\n'
                 '    mcp.run(transport="stdio")')

    add_code_box(slide, Inches(6.8), Inches(1.0), Inches(6.2), Inches(2.2),
                 '# Add Resources\n'
                 '@mcp.resource("ontap://cluster/health")\n'
                 'def get_cluster_health() -> str:\n'
                 '    """Current cluster health summary."""\n'
                 '    resp = requests.get(\n'
                 '        f"https://{CLUSTER}/api/cluster",\n'
                 '        auth=(USER, PASS))\n'
                 '    return json.dumps(resp.json(), indent=2)')

    add_code_box(slide, Inches(6.8), Inches(3.4), Inches(6.2), Inches(1.8),
                 '# Add Prompts\n'
                 '@mcp.prompt()\n'
                 'def troubleshoot_space(volume_name: str):\n'
                 '    """Guided troubleshooting for space."""\n'
                 '    return f"""You are an ONTAP expert.\n'
                 '    Check volume {volume_name} space,\n'
                 '    snapshots, aggregate, recommend fix."""')

    ex_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                       Inches(6.8), Inches(5.4), Inches(6.2), Inches(1.6))
    ex_shape.fill.solid()
    ex_shape.fill.fore_color.rgb = EXAMPLE_BG
    ex_shape.line.fill.background()
    tf2 = ex_shape.text_frame
    tf2.word_wrap = True
    tf2.margin_left = Inches(0.15)
    tf2.margin_top = Inches(0.1)
    p = tf2.paragraphs[0]
    p.text = "pip install mcp"
    p.font.size = Pt(16)
    p.font.color.rgb = ACCENT_GREEN
    p.font.bold = True
    p.font.name = "Cascadia Code"
    add_paragraph(tf2, 'That\'s it! One file, one pip install, full MCP server.', font_size=14, color=WHITE, space_before=Pt(8))
    add_paragraph(tf2, 'The AI discovers tools automatically at startup.', font_size=13, color=LIGHT_GRAY, space_before=Pt(4))

    slide_number(slide, 19)

    # ═══════════════════════════════════════════════════════════
    # SLIDE: Configuring MCP Clients
    # ═══════════════════════════════════════════════════════════
    slide = content_slide(prs, "Configuring MCP Clients")

    tf = add_textbox(slide, Inches(0.6), Inches(1.0), Inches(5.5), Inches(0.4),
                     "VS Code (GitHub Copilot) — .vscode/mcp.json", font_size=16, color=TITLE_BLUE, bold=True)

    add_code_box(slide, Inches(0.6), Inches(1.5), Inches(5.5), Inches(2.5),
                 '{\n'
                 '  "servers": {\n'
                 '    "netapp-ontap": {\n'
                 '      "command": "python",\n'
                 '      "args": ["path/to/ontap_mcp.py"],\n'
                 '      "env": {\n'
                 '        "ONTAP_CLUSTER_IP": "10.0.0.1",\n'
                 '        "ONTAP_USERNAME": "admin",\n'
                 '        "ONTAP_PASSWORD": "secret"\n'
                 '      }\n'
                 '    }\n'
                 '  }\n'
                 '}')

    tf2 = add_textbox(slide, Inches(6.8), Inches(1.0), Inches(6), Inches(0.4),
                      "Claude Desktop — claude_desktop_config.json", font_size=16, color=TITLE_BLUE, bold=True)

    add_code_box(slide, Inches(6.8), Inches(1.5), Inches(5.8), Inches(2.5),
                 '{\n'
                 '  "mcpServers": {\n'
                 '    "netapp-ontap": {\n'
                 '      "command": "python",\n'
                 '      "args": ["path/to/ontap_mcp.py"],\n'
                 '      "env": {\n'
                 '        "ONTAP_CLUSTER_IP": "10.0.0.1",\n'
                 '        "ONTAP_USERNAME": "admin"\n'
                 '      }\n'
                 '    }\n'
                 '  }\n'
                 '}')

    ex_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                       Inches(0.6), Inches(4.3), Inches(12), Inches(2.8))
    ex_shape.fill.solid()
    ex_shape.fill.fore_color.rgb = EXAMPLE_BG
    ex_shape.line.fill.background()
    tf3 = ex_shape.text_frame
    tf3.word_wrap = True
    tf3.margin_left = Inches(0.2)
    tf3.margin_top = Inches(0.12)
    p = tf3.paragraphs[0]
    p.text = "💡 Once Configured — What You Can Do"
    p.font.size = Pt(18)
    p.font.color.rgb = ACCENT_ORANGE
    p.font.bold = True
    p.font.name = "Segoe UI"
    add_paragraph(tf3, 'Open VS Code Copilot Chat and type:', font_size=15, color=LIGHT_GRAY, space_before=Pt(8))
    add_paragraph(tf3, '"Show me all volumes on svm_prod that are over 80% full and create snapshots for each one"', font_size=15, color=ACCENT_GREEN, bold=True, space_before=Pt(6))
    add_paragraph(tf3, 'The AI uses your MCP server\'s tools to:', font_size=14, color=LIGHT_GRAY, space_before=Pt(10))
    add_paragraph(tf3, '1. Call get_volumes(svm="svm_prod")  →  2. Filter >80%  →  3. Call create_snapshot() for each', font_size=14, color=WHITE, space_before=Pt(4))

    slide_number(slide, 20)

    # ═══════════════════════════════════════════════════════════
    # SLIDE: MCP vs Others Comparison
    # ═══════════════════════════════════════════════════════════
    slide = content_slide(prs, "MCP vs. Other Approaches")

    add_table(slide, Inches(0.6), Inches(1.1), Inches(12), 0.48,
              ["Feature", "Custom API Integration", "OpenAI Plugins", "MCP"],
              [
                  ["Standard", "No (proprietary per app)", "OpenAI only", "Open standard (any AI app)"],
                  ["Works with", "One specific AI app", "ChatGPT only", "VS Code, Claude, Cursor, any host"],
                  ["Transport", "Varies", "HTTP only", "stdio + HTTP/SSE"],
                  ["Discovery", "Manual docs", "OpenAPI spec", "Auto-discovery via protocol"],
                  ["Bidirectional", "Usually not", "No", "Yes"],
                  ["Effort to add tool", "New code per AI app", "One plugin", "One server → ALL apps"],
              ],
              col_widths=[2.5, 3.2, 3, 3.3])

    ex_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                       Inches(0.6), Inches(4.6), Inches(12), Inches(2.4))
    ex_shape.fill.solid()
    ex_shape.fill.fore_color.rgb = DARK_PANEL
    ex_shape.line.color.rgb = ACCENT_GREEN
    ex_shape.line.width = Pt(1.5)
    tf2 = ex_shape.text_frame
    tf2.word_wrap = True
    tf2.margin_left = Inches(0.2)
    tf2.margin_top = Inches(0.12)
    p = tf2.paragraphs[0]
    p.text = "Why MCP Wins for NetApp PSC"
    p.font.size = Pt(18)
    p.font.color.rgb = ACCENT_GREEN
    p.font.bold = True
    p.font.name = "Segoe UI"
    add_paragraph(tf2, '1. Write once, use everywhere — one ONTAP MCP server → use in VS Code, Claude, Cursor, and future tools', font_size=14, color=LIGHT_GRAY, space_before=Pt(6))
    add_paragraph(tf2, '2. Team alignment — AI Team and IT Team share the same tool definitions', font_size=14, color=LIGHT_GRAY, space_before=Pt(4))
    add_paragraph(tf2, '3. Incremental — start with 2-3 tools, add more over time', font_size=14, color=LIGHT_GRAY, space_before=Pt(4))
    add_paragraph(tf2, '4. Secure — server runs locally; no data sent to third parties besides the LLM prompt', font_size=14, color=LIGHT_GRAY, space_before=Pt(4))

    slide_number(slide, 21)

    # ═══════════════════════════════════════════════════════════
    # PART 6 DIVIDER
    # ═══════════════════════════════════════════════════════════
    section_divider(prs, "6", "PUTTING IT ALL TOGETHER")

    # ═══════════════════════════════════════════════════════════
    # SLIDE: Full Architecture Stack — shapes version
    # ═══════════════════════════════════════════════════════════
    slide = content_slide(prs, "The Full AI Architecture Stack")

    stack_left = Inches(0.8)
    stack_w = Inches(11.5)
    band_h = Inches(0.65)
    band_gap = Inches(0.08)
    stack_top = Inches(1.1)

    # Band 1: User Interface
    add_band(slide, stack_left, stack_top, stack_w, band_h,
             "USER INTERFACE", ACCENT_BLUE, ACCENT_BLUE,
             font_size=15, sub_text="VS Code  /  Claude Desktop  /  Web App")

    # Band 2: MCP Host + Client
    y2 = stack_top + band_h + band_gap
    add_band(slide, stack_left, y2, stack_w, band_h,
             "MCP HOST + CLIENT", RGBColor(0x2C, 0x3E, 0x50), ACCENT_BLUE,
             font_size=14, sub_text="Manages connections to MCP servers")

    # Band 3: MCP Servers (4 side-by-side boxes)
    y3 = y2 + band_h + band_gap
    srv_w = stack_w / 4 - Inches(0.06)
    srv_h = Inches(1.5)
    mcp_servers = [
        ("ONTAP", "volumes\nsnapshots\nsnapmirror", ACCENT_BLUE),
        ("Active IQ", "risks\nalerts\nrecommend", ACCENT_GREEN),
        ("Teams", "send msg\nchannels\nsearch", ACCENT_ORANGE),
        ("JIRA", "create ticket\nupdate status\nsearch", SECTION_PURPLE),
    ]
    for i, (name, tools, border) in enumerate(mcp_servers):
        sx = stack_left + i * (srv_w + Inches(0.08))
        srv_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, sx, y3, srv_w, srv_h)
        srv_box.fill.solid()
        srv_box.fill.fore_color.rgb = DARK_PANEL
        srv_box.line.color.rgb = border
        srv_box.line.width = Pt(1.5)
        srv_box.shadow.inherit = False
        stf = srv_box.text_frame
        stf.word_wrap = True
        stf.margin_left = Inches(0.08)
        stf.margin_top = Inches(0.05)
        p = stf.paragraphs[0]
        p.text = f"MCP Server: {name}"
        p.font.size = Pt(12)
        p.font.color.rgb = border
        p.font.bold = True
        p.font.name = "Segoe UI"
        p.alignment = PP_ALIGN.CENTER
        for tool_line in tools.split("\n"):
            add_paragraph(stf, f"• {tool_line}", font_size=10, color=LIGHT_GRAY,
                          space_before=Pt(2), space_after=Pt(0), alignment=PP_ALIGN.CENTER)

    # Band 4: LLM
    y4 = y3 + srv_h + band_gap
    add_band(slide, stack_left, y4, stack_w, band_h,
             "LLM (GPT-4o / Claude / Llama)", RGBColor(0x3A, 0x28, 0x15), ACCENT_ORANGE,
             font_size=14, sub_text="Reasons about user request, selects tools")

    # Band 5: RAG Layer
    y5 = y4 + band_h + band_gap
    add_band(slide, stack_left, y5, stack_w, band_h,
             "RAG Layer (Vector DB + Embeddings)", RGBColor(0x1A, 0x3C, 0x34), ACCENT_GREEN,
             font_size=14, sub_text="NetApp docs, KB articles, runbooks indexed")

    # Band 6: External Systems
    y6 = y5 + band_h + band_gap
    add_band(slide, stack_left, y6, stack_w, band_h,
             "EXTERNAL SYSTEMS", RGBColor(0x2C, 0x3E, 0x50), ACCENT_BLUE,
             font_size=14, sub_text="ONTAP Clusters / Active IQ / Teams / JIRA / Email")

    slide_number(slide, 22)

    # ═══════════════════════════════════════════════════════════
    # SLIDE: Real-World Scenario
    # ═══════════════════════════════════════════════════════════
    slide = content_slide(prs, "Real-World Scenario: 2AM Volume Alert")
    tf = add_textbox(slide, Inches(0.6), Inches(1.1), Inches(12), Inches(0.5),
                     'Alert: "Volume db_prod on SVM finance_svm is 95% full"',
                     font_size=18, color=ACCENT_RED, bold=True)

    # Without AI - left
    box1 = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                   Inches(0.4), Inches(1.8), Inches(6), Inches(5.2))
    box1.fill.solid()
    box1.fill.fore_color.rgb = RGBColor(0x3A, 0x15, 0x15)
    box1.line.color.rgb = ACCENT_RED
    box1.line.width = Pt(1.5)
    tf = box1.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.2)
    tf.margin_top = Inches(0.1)
    p = tf.paragraphs[0]
    p.text = "❌ Without AI (Today)"
    p.font.size = Pt(20)
    p.font.color.rgb = ACCENT_RED
    p.font.bold = True
    p.font.name = "Segoe UI"
    steps_without = [
        "1. On-call engineer gets paged",
        "2. SSHes into cluster",
        "3. Runs vol show db_prod -fields size,used...",
        "4. Runs snapshot show -volume db_prod",
        "5. Checks aggregate: aggr show",
        "6. Decides to grow the volume",
        "7. Runs vol modify -volume db_prod -size +500G",
        "8. Updates the JIRA ticket manually",
    ]
    for step in steps_without:
        add_paragraph(tf, step, font_size=13, color=LIGHT_GRAY, space_before=Pt(5))
    add_paragraph(tf, "⏱️ Time: 30-45 minutes", font_size=16, color=ACCENT_RED, bold=True, space_before=Pt(12))

    # With AI - right
    box2 = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                   Inches(6.8), Inches(1.8), Inches(6), Inches(5.2))
    box2.fill.solid()
    box2.fill.fore_color.rgb = RGBColor(0x15, 0x3A, 0x20)
    box2.line.color.rgb = ACCENT_GREEN
    box2.line.width = Pt(1.5)
    tf2 = box2.text_frame
    tf2.word_wrap = True
    tf2.margin_left = Inches(0.2)
    tf2.margin_top = Inches(0.1)
    p = tf2.paragraphs[0]
    p.text = "✅ With AI + MCP (Future)"
    p.font.size = Pt(20)
    p.font.color.rgb = ACCENT_GREEN
    p.font.bold = True
    p.font.name = "Segoe UI"
    steps_with = [
        "1. Alert triggers the AI agent",
        "2. get_volumes(vol='db_prod') via MCP",
        "3. check_aggr_space(aggr='aggr1') via MCP",
        "4. Agent: 'Aggr has 3TB free, safe to expand'",
        "5. resize_volume(vol='db_prod', +500G) via MCP",
        "6. create_jira_ticket(summary=...) via MCP",
        "7. send_teams_msg(channel=...) via MCP",
    ]
    for step in steps_with:
        add_paragraph(tf2, step, font_size=13, color=LIGHT_GRAY, space_before=Pt(5))
    add_paragraph(tf2, "⏱️ Time: 30 seconds", font_size=16, color=ACCENT_GREEN, bold=True, space_before=Pt(16))

    slide_number(slide, 23)

    # ═══════════════════════════════════════════════════════════
    # SLIDE: Glossary
    # ═══════════════════════════════════════════════════════════
    slide = content_slide(prs, "Glossary — Quick Reference")

    glossary_items = [
        ["AI", "Machines performing tasks requiring human intelligence"],
        ["ML / Deep Learning", "Learning from data / Neural nets with many layers"],
        ["LLM", "Large Language Model — understands & generates text"],
        ["Token", "Chunk of text (~3/4 word) — the unit LLMs process"],
        ["Context Window", "Max tokens an LLM can process at once"],
        ["Prompt Engineering", "Writing effective instructions for LLMs"],
        ["Temperature", "Controls randomness: 0=deterministic, 1=creative"],
        ["Embedding", "Vector representing the meaning of text"],
        ["Vector DB", "Database for storing/searching embeddings"],
        ["RAG", "Retrieval-Augmented Generation — feeding docs to LLM"],
        ["Agent", "AI that plans, decides, and executes autonomously"],
        ["Skill / Tool", "Specific function an agent can call"],
        ["Plugin", "Bundle of related skills for a domain"],
        ["Connector", "Integration layer to external systems"],
        ["Function Calling", "How LLMs request function execution"],
        ["MCP", "Model Context Protocol — universal AI-tool standard"],
        ["MCP Host/Client/Server", "App / Protocol handler / Your code"],
        ["Hallucination", "AI confidently generating wrong information"],
    ]

    add_table(slide, Inches(0.6), Inches(1.0), Inches(12), 0.33,
              ["Term", "Definition"],
              glossary_items,
              col_widths=[3, 9])

    slide_number(slide, 24)

    # ═══════════════════════════════════════════════════════════
    # SLIDE: Next Steps
    # ═══════════════════════════════════════════════════════════
    slide = content_slide(prs, "Next Steps — Your MCP Journey")

    phases = [
        ("Phase 1: Learn  ✅", ACCENT_GREEN, [
            "Understand AI fundamentals, LLMs, RAG, MCP",
            "Speak the same language as the AI Team",
        ]),
        ("Phase 2: Build Your First MCP Server", ACCENT_BLUE, [
            "Install Python + pip install mcp",
            "Write 3 tools: get_volumes, get_aggregates, create_snapshot",
            "Test with Claude Desktop or VS Code Copilot",
            "Estimated time: 4 hours",
        ]),
        ("Phase 3: Expand", ACCENT_ORANGE, [
            "Add tools: SnapMirror, SVM-DR, export policies",
            "Add Resources: cluster config, health dashboards",
            "Add Prompts: troubleshooting workflows, health checks",
        ]),
        ("Phase 4: Production", SECTION_PURPLE, [
            "Authentication & security",
            "Deploy as HTTP/SSE server for team-wide access",
            "Integrate with RAG for NetApp doc search",
            "Automated runbooks & dashboards",
        ]),
    ]

    y_pos = Inches(1.2)
    for phase_title, color, items in phases:
        box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE,
                                      Inches(0.6), y_pos, Inches(12), Inches(1.3))
        box.fill.solid()
        box.fill.fore_color.rgb = DARK_PANEL
        box.line.color.rgb = color
        box.line.width = Pt(1.5)
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = Inches(0.2)
        tf.margin_top = Inches(0.08)
        p = tf.paragraphs[0]
        p.text = phase_title
        p.font.size = Pt(16)
        p.font.color.rgb = color
        p.font.bold = True
        p.font.name = "Segoe UI"
        for item in items:
            add_paragraph(tf, f"• {item}", font_size=12, color=LIGHT_GRAY, space_before=Pt(2))
        y_pos += Inches(1.45)

    tf2 = add_textbox(slide, Inches(0.6), Inches(7.0), Inches(12), Inches(0.4),
                      "Resources: modelcontextprotocol.io  |  github.com/modelcontextprotocol  |  docs.netapp.com/ontap-automation",
                      font_size=12, color=MID_GRAY, alignment=PP_ALIGN.CENTER)

    slide_number(slide, 25)

    # ═══════════════════════════════════════════════════════════
    # CLOSING SLIDE
    # ═══════════════════════════════════════════════════════════
    slide = title_slide(prs,
        "Thank You",
        "Let's Build the Bridge Between\nIT Operations and AI")
    add_textbox(slide, Inches(2), Inches(5.2), Inches(9), Inches(0.5),
                "Questions?", font_size=28, color=ACCENT_BLUE, bold=True, alignment=PP_ALIGN.CENTER)
    add_textbox(slide, Inches(2), Inches(6.0), Inches(9), Inches(0.5),
                "NetApp PSC — AI Concepts Workshop", font_size=14, color=MID_GRAY, alignment=PP_ALIGN.CENTER)

    # ── SAVE ───────────────────────────────────────────────────
    output_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(output_dir, "AI-Concepts-Presentation.pptx")
    prs.save(output_path)
    print(f"✅ Presentation saved to: {output_path}")
    print(f"   Total slides: {len(prs.slides)}")


if __name__ == "__main__":
    build()
