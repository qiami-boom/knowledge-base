# -*- coding: utf-8 -*-
"""生成期末路演 PPT（17 页 / 16:9），按课程要求的 10 个部分组织。"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from lxml import etree

BASE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(BASE, "ppt-assets")
ICON = os.path.join(BASE, "icon", "wengu-icon-512-alpha.png")
OUT = os.path.join(BASE, "温故-期末路演（修改版2）.pptx")

W, H = 13.333, 7.5
TOTAL = 16
INK = RGBColor(0x11, 0x18, 0x27)
SUB = RGBColor(0x6B, 0x72, 0x80)
MUTED = RGBColor(0x9C, 0xA3, 0xAF)
LINE = RGBColor(0xE5, 0xE7, 0xEB)
SOFT = RGBColor(0xF5, 0xF7, 0xFB)
BRAND = RGBColor(0x3B, 0x6E, 0xF5)
BRAND_DARK = RGBColor(0x0E, 0x1A, 0x2B)
NAVY_2 = RGBColor(0x1E, 0x29, 0x3B)
GREEN = RGBColor(0x10, 0xB9, 0x81)
WARM = RGBColor(0xF5, 0xA6, 0x23)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
PALE_BLUE = RGBColor(0xEE, 0xF3, 0xFF)
FONT = "Microsoft YaHei"

prs = Presentation()
prs.slide_width = Inches(W)
prs.slide_height = Inches(H)
BLANK = prs.slide_layouts[6]


# ---------------- 基础工具 ----------------
def set_run(run, size=16, bold=False, color=INK, font=FONT):
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    ea = rPr.find(qn("a:ea"))
    if ea is None:
        ea = etree.SubElement(rPr, qn("a:ea"))
    ea.set("typeface", font)


def text(slide, x, y, w, h, s, size=16, bold=False, color=INK,
         align=PP_ALIGN.LEFT, spacing=1.25, anchor=MSO_ANCHOR.TOP, space_after=4):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    lines = s.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        p.space_after = Pt(space_after)
        r = p.add_run()
        r.text = line
        set_run(r, size, bold, color)
    return box


def rect(slide, x, y, w, h, fill=None, line=None, radius=0.06, line_w=1.0,
         shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    sp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            sp.adjustments[0] = radius
        except Exception:
            pass
    if fill is None:
        sp.fill.background()
    else:
        sp.fill.solid()
        sp.fill.fore_color.rgb = fill
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line
        sp.line.width = Pt(line_w)
    sp.shadow.inherit = False
    sp.text_frame.word_wrap = True
    return sp


def header(slide, kicker, title, subtitle=None, title_size=28):
    rect(slide, 0.72, 0.78, 0.09, 0.46, fill=BRAND, radius=0.4)
    text(slide, 0.95, 0.72, 11.4, 0.3, kicker, size=11, bold=True, color=BRAND)
    text(slide, 0.95, 1.02, 11.6, 0.62, title, size=title_size, bold=True, color=INK)
    if subtitle:
        text(slide, 0.95, 1.66, 11.5, 0.4, subtitle, size=13.5, color=SUB)


def footer(slide, page, dark=False):
    c = MUTED if not dark else RGBColor(0x94, 0xA3, 0xB8)
    text(slide, 0.72, 7.02, 6.5, 0.26, "温故 · 会安排复习的对话式知识库", size=9.5, color=c)
    text(slide, 11.3, 7.02, 1.3, 0.26, f"{page:02d} / {TOTAL}", size=9.5, color=c, align=PP_ALIGN.RIGHT)


def pic(slide, name, x, y, w, h=None, border=True):
    if h is None:
        h = w / 1.6
    p = slide.shapes.add_picture(os.path.join(ASSETS, name), Inches(x), Inches(y), Inches(w), Inches(h))
    if border:
        p.line.color.rgb = RGBColor(0xDD, 0xE1, 0xE6)
        p.line.width = Pt(0.75)
    return p


def bullets(slide, x, y, w, items, size=13, gap=8, dot_color=BRAND, title_color=INK, desc_color=SUB):
    """每项 (标题, 说明)；标题加粗，说明跟在后面。gap 单位是磅。"""
    yy = y
    for head, desc in items:
        rect(slide, x, yy + 0.09, 0.08, 0.08, fill=dot_color, radius=0.5, shape=MSO_SHAPE.OVAL)
        text(slide, x + 0.24, yy, w - 0.24, 0.3, head, size=size, bold=True, color=title_color)
        if desc:
            lines = max(1, -(-len(desc) // 20))
            body_h = 0.27 * lines
            text(slide, x + 0.24, yy + 0.32, w - 0.24, body_h + 0.1, desc,
                 size=size - 2, color=desc_color, spacing=1.3)
            yy += 0.34 + body_h + gap / 72.0
        else:
            yy += 0.4 + gap / 72.0
    return yy


# =====================================================================
# 01 封面
# =====================================================================
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, W, H, fill=BRAND_DARK, radius=0)
rect(s, 0, 0, 0.16, H, fill=BRAND, radius=0)
text(s, 1.1, 1.25, 8.5, 0.34, "期末路演 · 创新产品展示", size=13, bold=True, color=RGBColor(0x93, 0xC5, 0xFD))
text(s, 1.05, 1.62, 9, 1.5, "温故", size=84, bold=True, color=WHITE)
text(s, 1.1, 3.42, 10, 0.6, "会安排复习的对话式知识库", size=32, bold=True, color=WHITE)
text(s, 1.1, 4.2, 9.2, 0.95,
     "把「收藏」变成「记住」——上传一段对话、笔记或网页，\n它替你拆知识点、出题，并在你快要忘记时把题送到面前。",
     size=16, color=RGBColor(0xCB, 0xD5, 0xE1), spacing=1.5)
rect(s, 1.1, 5.5, 5.2, 0.02, fill=RGBColor(0x33, 0x41, 0x55), radius=0)
text(s, 1.1, 5.72, 8, 0.3, "汇报人：陈梓豪　|　南昌交通学院　|　2026.12", size=13, color=RGBColor(0x93, 0xC5, 0xFD))
text(s, 1.1, 6.12, 8, 0.3, "在线演示   http://47.242.7.45", size=12, color=RGBColor(0x64, 0x74, 0x8B))
text(s, 10.3, 6.9, 2.4, 0.3, "2026.12", size=12, color=RGBColor(0x64, 0x74, 0x8B), align=PP_ALIGN.RIGHT)

# =====================================================================
# 02 历史背景（1 页）
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "01 · 历史背景", "从「记下来」到「记得住」：学习工具的三次迁移",
       "信息越来越多，但「记住」这件事，一直没被真正解决")
cards = [
    ("2000s", "纸质笔记 → 数字笔记", "把内容存进电脑，解决「找得到」；\n但记什么、怎么复习，仍靠人。"),
    ("2010s", "云笔记与收藏夹", "一键收藏链接、截图、文章，\n解决「存得下」；但收藏夹越堆越厚，\n真正回看的不到 5%。"),
    ("2023—", "AI 对话", "随时问答、总结、改写，解决「聊得动」；\n但会话一关，结论就散了。"),
]
for i, (year, t, d) in enumerate(cards):
    x = 0.72 + i * 4.05
    rect(s, x, 2.15, 3.82, 2.55, fill=WHITE, line=LINE)
    rect(s, x, 2.15, 3.82, 0.07, fill=BRAND, radius=0)
    text(s, x + 0.3, 2.42, 3.2, 0.35, year, size=13, bold=True, color=BRAND)
    text(s, x + 0.3, 2.85, 3.25, 0.45, t, size=17, bold=True, color=INK)
    text(s, x + 0.3, 3.42, 3.25, 1.1, d, size=12, color=SUB, spacing=1.5)
rect(s, 0.72, 5.0, 11.9, 1.62, fill=SOFT, line=LINE)
rect(s, 0.72, 5.0, 0.09, 1.62, fill=BRAND, radius=0.4)
text(s, 1.05, 5.2, 11.2, 0.45, "三代工具都在解决「输入」，没人解决「输出」", size=19, bold=True, color=INK)
text(s, 1.05, 5.75, 11.2, 0.75,
     "艾宾浩斯遗忘曲线（1885）与 SM-2 间隔重复算法（1987）早已证明：决定记忆的是主动回忆与间隔重复；"
     "Anki（记忆卡工具，2006）验证了它有效，但要求用户手工制卡，成本太高。",
     size=11.5, color=SUB, spacing=1.45)
footer(s, 2)

# =====================================================================
# 03 行业现状（1 页）
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "02 · 行业现状", "AI 学习工具爆发，但「学完就忘」仍是行业空白",
       "供给端很热，需求端最痛的一环——复习——还没有被 AI 接住")
trends = [
    ("01", "生成式 AI 成为新入口", "ChatGPT / DeepSeek / 豆包让「遇事问 AI」成为习惯，对话里沉淀了大量可复用结论。"),
    ("02", "知识管理工具成熟", "Notion / Obsidian / Flomo 解决了「存得下、找得到」，但不会主动提醒你复习。"),
    ("03", "间隔重复被反复验证", "Anki 等工具证明「主动回忆 + 间隔重复」有效，但要求用户手工制卡。"),
]
for i, (num, t, d) in enumerate(trends):
    y = 2.15 + i * 1.4
    rect(s, 0.72, y, 6.1, 1.22, fill=WHITE, line=LINE)
    text(s, 0.95, y + 0.16, 0.55, 0.35, num, size=15, bold=True, color=BRAND)
    text(s, 1.55, y + 0.14, 5.0, 0.35, t, size=14.5, bold=True, color=INK)
    text(s, 1.55, y + 0.54, 5.0, 0.6, d, size=11, color=SUB, spacing=1.35)
rect(s, 7.1, 2.15, 5.5, 4.2, fill=SOFT, line=LINE)
text(s, 7.4, 2.38, 4.9, 0.35, "行业缺口", size=12, bold=True, color=BRAND)
text(s, 7.4, 2.78, 4.9, 1.25,
     "AI 负责「回答」，复习工具负责「记住」，\n中间缺一个「自动抽取 + 自动排期」的角色。",
     size=16, bold=True, color=INK, spacing=1.45)
gap_items = [
    ("内容碎片化", "对话、文档、网页，来源不统一"),
    ("复习靠自律", "没人提醒，第三天就断"),
    ("制卡成本高", "从内容到问题这一步没人做"),
]
yy = 4.35
for h1, d1 in gap_items:
    rect(s, 7.4, yy + 0.1, 0.08, 0.08, fill=BRAND, radius=0.5, shape=MSO_SHAPE.OVAL)
    text(s, 7.62, yy, 4.7, 0.3, h1, size=12.5, bold=True, color=INK)
    text(s, 7.62, yy + 0.3, 4.7, 0.3, d1, size=10.5, color=SUB)
    yy += 0.66
text(s, 0.72, 6.55, 11.9, 0.35,
     "市场信号：学习类 AI 正从「辅助写作」走向「辅助学习闭环」；大学生是高频、刚需、可验证的首批用户。",
     size=12, bold=True, color=BRAND)
footer(s, 3)

# =====================================================================
# 04 行业痛点（1 页）
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "03 · 行业痛点", "三个断点，让大多数收藏停在收藏夹里",
       "不是不想学，是每一步都太贵、太麻烦、看不到反馈")
pains = [
    ("聊完就散", "与 AI 的对话里沉淀了报错根因、\n设计取舍，会话一关就找不到；\n下次遇到同一个问题只能重问一遍。"),
    ("只存不练", "笔记软件解决了「存得下」，\n却没解决「今天该看哪一条」；\n重读带来「眼熟」的错觉，\n考试时却调不出来。"),
    ("制卡太重", "一份笔记拆成十几张卡，半小时起步；\nAnki（记忆卡工具）好用，\n但多数人第三天就弃坑，\n因为从内容到问题这一步太贵。"),
]
for i, (t, d) in enumerate(pains):
    x = 0.72 + i * 4.0
    rect(s, x, 2.1, 3.72, 2.75, fill=SOFT, line=LINE)
    text(s, x + 0.34, 2.38, 3.0, 0.4, f"0{i+1}", size=13, bold=True, color=BRAND)
    text(s, x + 0.34, 2.8, 3.05, 0.4, t, size=18, bold=True, color=INK)
    text(s, x + 0.34, 3.35, 3.05, 1.35, d, size=12, color=SUB, spacing=1.45)
rect(s, 0.72, 5.1, 0.09, 1.55, fill=BRAND, radius=0.4)
text(s, 1.05, 5.1, 11.3, 0.5, "缺的从来不是输入工具，而是输出的节奏。", size=21, bold=True, color=INK)
text(s, 1.05, 5.68, 11.3, 0.4, "把「我读过」变成「我被问过、我答上来过」。", size=13.5, color=SUB)
text(s, 1.05, 6.15, 11.3, 0.4,
     "真实数据：演示账号 113 条知识中 49 条仍是草稿（43%）——「确认」本身就是一道门槛。",
     size=11.5, bold=True, color=BRAND)
footer(s, 4)

# =====================================================================
# 05 项目内容①：三路输入 + 七步链路
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "04 · 项目内容 ①", "温故：把一段内容变成明天会被问到的问题",
       "三路输入 → 七步链路 → 一个会自动安排复习的学习 Agent")
inputs = [
    ("粘贴对话", "把和 AI 的问答直接丢进来"),
    ("上传文件", ".md / .docx / .jsonl"),
    ("输入网址", "单页抓取，自动转正文"),
]
for i, (t, d) in enumerate(inputs):
    x = 0.72 + i * 4.0
    rect(s, x, 2.12, 3.72, 0.78, fill=PALE_BLUE, line=RGBColor(0xD5, 0xDF, 0xF5))
    text(s, x + 0.22, 2.22, 1.5, 0.3, t, size=12.5, bold=True, color=BRAND_DARK)
    text(s, x + 1.55, 2.24, 2.05, 0.3, d, size=10, color=SUB, align=PP_ALIGN.RIGHT)
steps = [
    ("1", "输入", "粘贴 / 上传 / URL"),
    ("2", "解析", "按标题段落切块"),
    ("3", "抽取", "标题·摘要·标签·要点"),
    ("4", "评分", "why / general 两问"),
    ("5", "草稿", "DRAFT 待确认"),
    ("6", "入库", "ACTIVE + 建卡"),
    ("7", "复习", "七阶间隔调度"),
]
x0 = 0.72
gap = 0.18
bw = (11.9 - 6 * gap) / 7
for i, (n, t, d) in enumerate(steps):
    x = x0 + i * (bw + gap)
    fill = PALE_BLUE if i in (4, 6) else WHITE
    rect(s, x, 3.1, bw, 1.32, fill=fill, line=LINE)
    text(s, x + 0.14, 3.2, 0.3, 0.25, n, size=10, bold=True, color=BRAND)
    text(s, x + 0.14, 3.46, bw - 0.24, 0.32, t, size=13, bold=True, color=INK)
    text(s, x + 0.14, 3.82, bw - 0.22, 0.5, d, size=9, color=SUB, spacing=1.2)
    if i < 6:
        text(s, x + bw - 0.04, 3.55, 0.22, 0.35, "›", size=16, bold=True, color=RGBColor(0xC7, 0xCE, 0xD9))
bottom = [
    ("草稿闸门", "AI 抽完先落 DRAFT；未确认不进检索，Agent 也读不到。"),
    ("两问定分", "模型只答两个是非题，分数由后端算（5/4/3/2），可复现。"),
    ("七阶调度", "1/2/4/7/15/30/60 天；记住升阶、模糊原地、忘记回 1 阶。"),
]
for i, (t, d) in enumerate(bottom):
    x = 0.72 + i * 4.0
    rect(s, x, 4.72, 3.72, 1.85, fill=SOFT, line=LINE)
    text(s, x + 0.28, 4.92, 3.1, 0.35, t, size=14.5, bold=True, color=BRAND)
    text(s, x + 0.28, 5.35, 3.15, 1.05, d, size=11.5, color=SUB, spacing=1.45)
footer(s, 5)

# =====================================================================
# 06 项目内容②：对话即操控 + 7 个工具
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "04 · 项目内容 ②", "核心能力：对话即操控，复习即反馈",
       "检索是 RAG 标配；改写、建卡、排复习才是差异")
text(s, 0.72, 2.08, 6.0, 0.35, "7 个工具，模型自己选", size=13.5, bold=True, color=BRAND)
tools = [
    "search_knowledge", "read_knowledge", "edit_knowledge",
    "create_review_cards", "extract_knowledge", "list_due_cards", "list_reviewed_cards",
]
for i, t in enumerate(tools):
    col = i % 2
    row = i // 2
    x = 0.72 + col * 3.12
    y = 2.5 + row * 0.62
    rect(s, x, y, 2.95, 0.5, fill=WHITE, line=LINE)
    text(s, x + 0.16, y + 0.13, 2.7, 0.28, t, size=10.5, bold=True, color=BRAND_DARK)
text(s, 0.72, 5.15, 6.0, 0.75,
     "最多自主调用 5 轮；每一步工具调用都露在气泡下方，\n用户能看到它「查了什么、改了什么」。",
     size=11, color=SUB, spacing=1.4)
rect(s, 7.1, 2.08, 5.5, 3.05, fill=SOFT, line=LINE)
text(s, 7.35, 2.28, 5.0, 0.35, "一句话里发生什么", size=13.5, bold=True, color=BRAND)
flow = [
    ("用户", "「搜一下我记过的 SQLite，再告诉我今天该复习什么」"),
    ("模型", "读工具清单，自己决定调用哪两个"),
    ("工具", "search_knowledge + list_due_cards"),
    ("回答", "结果回灌后组织语言，给出建议"),
]
yy = 2.75
for i, (k, v) in enumerate(flow):
    rect(s, 7.35, yy + 0.05, 0.5, 0.32, fill=BRAND, radius=0.3)
    text(s, 7.35, yy + 0.1, 0.5, 0.25, k, size=9.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    text(s, 7.98, yy + 0.04, 4.4, 0.45, v, size=10.5, color=INK, spacing=1.3)
    yy += 0.56
rect(s, 7.1, 5.35, 5.5, 1.3, fill=WHITE, line=LINE)
text(s, 7.35, 5.52, 5.0, 0.3, "三个工程约束", size=12, bold=True, color=BRAND)
text(s, 7.35, 5.88, 5.0, 0.7,
     "工具轨迹可见　·　循环上限 5 轮　·　失败降级为文本",
     size=11.5, bold=True, color=INK)
footer(s, 6)

# =====================================================================
# 07 项目内容③：界面与演示
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "04 · 项目内容 ③", "产品界面：左边做事，右边核对",
       "对话工作台 + 知识面板 + 复习卡，三个页面跑通完整闭环")
pic(s, "04-chat-home_2880x1800.png", 0.72, 2.08, 5.75, 3.59)
pic(s, "12-review-card_2880x1800.png", 6.87, 2.08, 5.75, 3.59)
text(s, 0.72, 5.72, 5.75, 0.3, "① 对话工作台：左侧对话，右侧知识面板（评分 + 7 格进度）", size=10.5, bold=True, color=BRAND_DARK)
text(s, 6.87, 5.72, 5.75, 0.3, "② 复习卡：先提问，翻面对照，再自评", size=10.5, bold=True, color=BRAND_DARK)
text(s, 0.72, 6.18, 11.9, 0.62,
     "演示路径：① 今天该复习什么？→ list_due_cards　② 搜一下我记过的 SQLite → search_knowledge\n"
     "③ 整理这段并告诉我今天该复习什么 → extract_knowledge + list_due_cards 并行",
     size=10.5, color=SUB, spacing=1.4)
footer(s, 7)

# =====================================================================
# 08 项目核心优势（1 页）
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "05 · 项目核心优势", "四个优势：闭环、可控、可解释、数据自主",
       "不是单点功能强，而是把「输入—整理—复习」接成了一条链")
adv = [
    ("闭环完整", "ChatGPT（通用对话）不沉淀、\nNotion（笔记工具）不复习、\nAnki（记忆卡工具）制卡重；温故把三段接上。"),
    ("成本可控", "部署轻量，按需调用模型；\n不依赖重型基础设施，成本随使用量增长。"),
    ("可解释", "两问定分可复现；工具调用轨迹可见；\n七阶复习进度可预期，不靠黑盒打分。"),
    ("数据自主", "私有档案按 userId 隔离，越权返回 404；\n草稿不进检索，模型也读不到未确认内容。"),
]
for i, (t, d) in enumerate(adv):
    col = i % 2
    row = i // 2
    x = 0.72 + col * 6.1
    y = 2.12 + row * 1.92
    rect(s, x, y, 5.8, 1.72, fill=SOFT if row == 0 else WHITE, line=LINE)
    rect(s, x, y, 0.07, 1.72, fill=BRAND, radius=0.4)
    text(s, x + 0.3, y + 0.2, 5.2, 0.35, t, size=15.5, bold=True, color=INK)
    text(s, x + 0.3, y + 0.68, 5.2, 0.85, d, size=11.5, color=SUB, spacing=1.45)
text(s, 0.72, 6.25, 11.9, 0.55,
     "实践验证：线上已部署 http://47.242.7.45；演示账号 113 条知识 / 64 条入库 / 32 张复习卡；"
     "获全国人工智能应用创新大赛省赛一等奖并晋级国赛。",
     size=11, bold=True, color=BRAND, spacing=1.3)
footer(s, 8)

# =====================================================================
# 09 项目成员（1 页）
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "06 · 项目成员", "项目成员：两个人，把闭环跑通",
       "分工明确，按模块交付")
members = [
    ("陈", "陈梓豪", "项目负责人 / 全栈开发", [
        ("产品与需求", "场景调研、功能边界、验收标准"),
        ("后端与 Agent", "Spring Boot 4、7 个工具、调度器"),
        ("前端与界面", "Vue 3、对话工作台、复习页"),
    ]),
    ("王", "王天航", "登录注册 / 部署上线 / 自动标签", [
        ("登录注册", "账号注册、登录、会话保持"),
        ("部署上线", "服务器环境、应用部署、域名与访问"),
        ("自动标签", "自动给知识打标签、分类整理"),
    ]),
]
for i, (ch, name, role, items) in enumerate(members):
    x = 0.72 + i * 6.1
    rect(s, x, 2.1, 5.8, 2.85, fill=SOFT if i == 0 else WHITE, line=LINE)
    rect(s, x + 0.3, 2.3, 0.8, 0.8, fill=BRAND, radius=0.5, shape=MSO_SHAPE.OVAL)
    text(s, x + 0.3, 2.46, 0.8, 0.45, ch, size=20, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    text(s, x + 1.3, 2.34, 4.2, 0.45, name, size=22, bold=True, color=INK)
    text(s, x + 1.3, 2.8, 4.2, 0.35, role, size=12, bold=True, color=BRAND)
    yy = 3.32
    for h1, d1 in items:
        rect(s, x + 0.32, yy + 0.09, 0.08, 0.08, fill=BRAND, radius=0.5, shape=MSO_SHAPE.OVAL)
        text(s, x + 0.55, yy, 4.9, 0.3, h1, size=12, bold=True, color=INK)
        text(s, x + 0.55, yy + 0.28, 4.9, 0.28, d1, size=10.5, color=SUB)
        yy += 0.52
rect(s, 0.72, 5.12, 11.9, 1.42, fill=WHITE, line=LINE)
text(s, 1.0, 5.3, 11.3, 0.35, "协作方式", size=13.5, bold=True, color=BRAND)
text(s, 1.0, 5.7, 11.3, 0.7,
     "Git 版本管理（56 次提交）· 分层架构 Controller → Service → Agent → Mapper\n"
     "11 条端到端验收用例 · 线上演示 http://47.242.7.45",
     size=11.5, color=SUB, spacing=1.45)
footer(s, 9)

# =====================================================================
# 10 技术壁垒（1 页）
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "07 · 技术壁垒", "技术壁垒：把学习机制写进工程约束",
       "核心壁垒来自可验证的实现细节与数据闭环", title_size=26)
barriers = [
    ("草稿闸门（数据层约束）", "DRAFT 不进检索，Agent 也读不到；约束不在提示词，在 SQL 与状态机。"),
    ("两问定分（可复现评分）", "模型只答 why / general，后端算 5/4/3/2；同一内容重复评分一致。"),
    ("七阶调度器（纯函数）", "当前阶数 + 自评 → 新阶数 + 下次日期；可单测、可替换。"),
    ("做题即复习（同一套回写）", "选择题答对 = 记住，答错 = 忘记；与手动自评走同一套调度逻辑。"),
]
yy = 2.12
for i, (t, d) in enumerate(barriers):
    rect(s, 0.72, yy, 7.0, 0.98, fill=SOFT if i % 2 == 0 else WHITE, line=LINE)
    text(s, 0.98, yy + 0.14, 6.5, 0.3, t, size=12.5, bold=True, color=INK)
    text(s, 0.98, yy + 0.5, 6.5, 0.4, d, size=10.5, color=SUB, spacing=1.3)
    yy += 1.08
rect(s, 8.0, 2.12, 4.6, 4.25, fill=PALE_BLUE, line=RGBColor(0xD5, 0xDF, 0xF5))
text(s, 8.28, 2.34, 4.1, 0.35, "技术沉淀与规划", size=13, bold=True, color=BRAND)
ip_items = [
    "软件著作权：准备申请",
    "技术文档：设计决策与评测数据持续沉淀",
    "开源策略：核心算法开源，数据与部署闭源",
    "以上壁垒均可在代码与线上演示中验证",
]
yy = 2.82
for it in ip_items:
    text(s, 8.28, yy, 4.05, 0.8, "· " + it, size=11, color=INK, spacing=1.4)
    yy += 0.82
footer(s, 10)

# =====================================================================
# 12 竞品分析（1 页）
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "08 · 竞品分析", "竞品分析：三类工具各缺一段，温故把它们接上",
       "不是替代谁，而是把「对话 → 知识 → 复习」接成一条链")
data = [
    ("能力", "Anki（记忆卡工具）", "Notion AI（笔记软件）", "ChatGPT（对话 AI）", "温故"),
    ("自动从原文制卡", "✕ 手工", "✕", "✕", "✓"),
    ("对话式检索知识库", "✕", "部分", "✕ 无沉淀", "✓"),
    ("间隔重复调度", "✓ 强", "✕", "✕", "✓"),
    ("数据在自己手里", "✓", "✕", "✕", "✓"),
    ("开箱即用成本", "中", "订阅", "订阅", "免费使用"),
]
x0, y0 = 0.72, 2.1
col_w = [3.3, 2.1, 2.1, 2.1, 2.3]
row_h = 0.66
for r, row in enumerate(data):
    x = x0
    for c, cell in enumerate(row):
        fill = SOFT if r == 0 else (PALE_BLUE if c == 4 else WHITE)
        rect(s, x, y0 + r * row_h, col_w[c], row_h, fill=fill, line=LINE, radius=0.03)
        color = BRAND_DARK if r == 0 else (BRAND if c == 4 else INK)
        bold = (r == 0) or (c == 4)
        size = 11 if (r == 0 and c > 0) else (11.5 if c else 12)
        text(s, x + 0.16, y0 + r * row_h + 0.2, col_w[c] - 0.3, 0.32, cell, size=size, bold=bold, color=color)
        x += col_w[c]
text(s, 0.72, 6.2, 11.9, 0.5,
     "竞争定位：Anki（记忆卡）强在复习但制卡重，Notion（笔记）强在沉淀但不复习，ChatGPT 强在问答但不沉淀；温故把三者接上。",
     size=11.5, bold=True, color=BRAND)
footer(s, 11)

# =====================================================================
# 12 商业模式（1 页）
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "09 · 商业模式", "商业模式：先卖「省时间」，再卖「长期记忆」",
       "个人订阅 + 校园 / 团队采购，成本随使用量线性增长")
cols = [
    ("谁会用", ["考研 / 四六级 / 职业考证", "自学编程与转行人群", "需要长期积累的从业者"],
     "共同点：内容自己产，复习没人管"),
    ("怎么收费", ["免费版：200 张卡 + 每月 50 次 AI", "会员版：9.9 元 / 月，AI 不设限", "校园 / 团队版：按席位，共享语料库"],
     "先卖「省时间」，不卖「AI」"),
    ("成本在哪", ["抽取一次 ≈ 2k 输入 + 500 输出", "三层控制：摘要先行 / 按需展开 / 5 轮上限", "轻量存储，支撑万级条目"],
     "成本随使用量线性增长，不随用户数爆炸"),
]
for i, (t, items, note) in enumerate(cols):
    x = 0.72 + i * 4.0
    rect(s, x, 2.1, 3.72, 3.25, fill=WHITE, line=LINE)
    text(s, x + 0.28, 2.32, 3.1, 0.4, t, size=15, bold=True, color=BRAND)
    yy = 2.85
    for it in items:
        text(s, x + 0.28, yy, 3.15, 0.5, "· " + it, size=11, color=INK, spacing=1.35)
        yy += 0.48
    text(s, x + 0.28, 4.62, 3.15, 0.6, note, size=10, color=SUB, spacing=1.3)
text(s, 0.72, 5.62, 11.9, 0.35, "规模化路径", size=13, bold=True, color=BRAND)
path = ["个人版（现在）", "校园版", "团队版 SaaS", "学科垂直模板"]
for i, p in enumerate(path):
    x = 0.72 + i * 3.02
    rect(s, x, 6.02, 2.78, 0.62, fill=SOFT, line=LINE)
    text(s, x + 0.12, 6.19, 2.55, 0.3, p, size=10.5, bold=True, color=BRAND_DARK, align=PP_ALIGN.CENTER)
    if i < 3:
        text(s, x + 2.8, 6.13, 0.24, 0.35, "›", size=15, bold=True, color=RGBColor(0xC7, 0xCE, 0xD9))
footer(s, 12)

# =====================================================================
# 13 发展规划（1 页）
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "10 · 发展规划与商业营销 ①", "发展规划：三步走，从「能用」到「好用」再到「规模化」",
       "先把一个人的学习闭环做到可量化，再谈增长", title_size=25)
phases = [
    ("1 个月内", "打磨", ["同步评分判据，重跑数据并更新图表", "Agent 评测面板：20 条用例 + 工具命中率", "检索效果对比；调度器补充单元测试"]),
    ("1–3 个月", "扩展", ["移动端「每日一题」推送", "导出到 Anki（记忆卡工具）", "多轮记忆与个性化讲解风格"]),
    ("3–6 个月", "规模化", ["校园试点 3–5 所，验证真实留存", "多用户版本与云端同步", "学科模板：考研 / 编程 / 英语"]),
]
for i, (time, title, items) in enumerate(phases):
    x = 0.72 + i * 4.0
    rect(s, x, 2.1, 3.72, 3.35, fill=SOFT if i == 0 else WHITE, line=LINE)
    rect(s, x, 2.1, 3.72, 0.07, fill=BRAND, radius=0)
    text(s, x + 0.3, 2.35, 3.1, 0.3, time, size=12, bold=True, color=BRAND)
    text(s, x + 0.3, 2.75, 3.1, 0.4, title, size=19, bold=True, color=INK)
    yy = 3.4
    for it in items:
        text(s, x + 0.3, yy, 3.15, 0.7, "· " + it, size=11, color=SUB, spacing=1.4)
        yy += 0.62
text(s, 0.72, 5.85, 11.9, 0.45,
     "关键原则：先把「一个人的学习闭环」做到可量化，再谈增长。",
     size=15, bold=True, color=BRAND)
footer(s, 13)

# =====================================================================
# 14 商业营销（1 页）
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "10 · 发展规划与商业营销 ②", "商业营销：从校园种子用户，到开源社区口碑",
       "不烧钱投流，用「真实使用数据 + 内容」获客")
channels = [
    ("校园社群", "学习群 / 社团 / 考研自习室：\n免费试用 + 校园大使，先让 100 个人用起来。"),
    ("内容营销", "B 站 / 小红书 / 公众号：发布「一周复习实验」的真实记录与前后对比。"),
    ("开源社区", "GitHub / V2EX / 少数派：拆解两问定分、七阶调度、Agent 工具链。"),
    ("赛事曝光", "创新创业大赛、AI 应用比赛：获取首批种子用户与公开反馈。"),
]
for i, (t, d) in enumerate(channels):
    col = i % 2
    row = i // 2
    x = 0.72 + col * 6.1
    y = 2.12 + row * 1.85
    rect(s, x, y, 5.8, 1.65, fill=WHITE, line=LINE)
    rect(s, x, y, 0.07, 1.65, fill=BRAND, radius=0.4)
    text(s, x + 0.3, y + 0.2, 5.2, 0.35, t, size=15, bold=True, color=INK)
    text(s, x + 0.3, y + 0.66, 5.2, 0.8, d, size=11.5, color=SUB, spacing=1.45)
text(s, 0.72, 6.05, 11.9, 0.65,
     "转化路径：免费体验 → 7 天复习挑战 → 会员订阅 / 校园采购\n"
     "核心指标：7 日留存 · 复习完成率 · 草稿确认率",
     size=11.5, bold=True, color=BRAND, spacing=1.4)
footer(s, 14)

# =====================================================================
# 15 里程碑与目标（1 页）
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "10 · 发展规划与商业营销 ③", "里程碑与目标：用四个指标验收",
       "每一阶段都有可量化的验收标准，不靠感觉判断")
rows = [
    ("阶段", "时间", "目标"),
    ("种子期", "1 个月内", "100 名真实用户；复习完成率 ≥ 60%；草稿确认率 ≥ 80%"),
    ("成长期", "3 个月内", "1,000 名用户；付费转化 ≥ 5%；校园试点 3 所"),
    ("规模期", "6 个月内", "10,000 名用户；多用户版本上线；学科模板 3 套"),
]
col_w = [2.2, 2.2, 7.5]
row_h = 0.85
y0 = 2.1
for r, row in enumerate(rows):
    x = 0.72
    for c, cell in enumerate(row):
        fill = SOFT if r == 0 else WHITE
        rect(s, x, y0 + r * row_h, col_w[c], row_h, fill=fill, line=LINE, radius=0.03)
        color = BRAND_DARK if r == 0 else INK
        bold = (r == 0) or (c == 0)
        size = 12 if c < 2 else 11.5
        text(s, x + 0.2, y0 + r * row_h + 0.26, col_w[c] - 0.35, 0.35, cell, size=size, bold=bold, color=color)
        x += col_w[c]
rect(s, 0.72, 5.7, 11.9, 1.0, fill=PALE_BLUE, line=RGBColor(0xD5, 0xDF, 0xF5))
text(s, 1.0, 5.88, 11.3, 0.35,
     "当前基线（演示账号）：113 条知识 · 64 条入库 · 32 张复习卡 · 7 张今日到期",
     size=12, bold=True, color=BRAND_DARK)
text(s, 1.0, 6.26, 11.3, 0.35,
     "草稿积压 43% → 目标降到 20% 以下；复习卡覆盖 50% → 目标提升到 80%。",
     size=11, color=SUB)
footer(s, 15)

# =====================================================================
# 16 结尾
# =====================================================================
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, W, H, fill=BRAND_DARK, radius=0)
rect(s, 0, 0, 0.16, H, fill=BRAND, radius=0)
text(s, 1.05, 1.35, 10, 0.4, "温故 · 会安排复习的对话式知识库", size=14, bold=True, color=RGBColor(0x93, 0xC5, 0xFD))
text(s, 1.05, 1.95, 11, 1.3, "让每一份笔记，\n都变成明天会被问到的问题。", size=34, bold=True, color=WHITE, spacing=1.35)
text(s, 1.05, 4.15, 10, 0.4, "谢谢观看", size=20, bold=True, color=RGBColor(0xCB, 0xD5, 0xE1))
rect(s, 1.05, 4.95, 5.4, 0.02, fill=RGBColor(0x33, 0x41, 0x55), radius=0)
text(s, 1.05, 5.2, 9, 0.3, "在线演示   http://47.242.7.45", size=13, color=RGBColor(0x93, 0xC5, 0xFD))
text(s, 1.05, 5.6, 9, 0.3, "演示账号   demonstration / 12345678", size=13, color=RGBColor(0x93, 0xC5, 0xFD))
text(s, 9.3, 6.9, 3.4, 0.3, "2026.12", size=12, color=RGBColor(0x64, 0x74, 0x8B), align=PP_ALIGN.RIGHT)

prs.save(OUT)
print("saved:", OUT, "slides:", len(prs.slides))
