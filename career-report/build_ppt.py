# -*- coding: utf-8 -*-
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image

FONT = "Noto Sans CJK SC"
DARK = RGBColor(0x1F, 0x4E, 0x79)
ACC = RGBColor(0xC0, 0x50, 0x4D)
TEXT = RGBColor(0x33, 0x33, 0x33)
MUTED = RGBColor(0x77, 0x77, 0x77)
LINE = RGBColor(0xDD, 0xDD, 0xDD)
LIGHT = RGBColor(0xF2, 0xF5, 0xF9)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

W = 13.333
H = 7.5
M = 0.85  # margin


def tb(slide, l, t, w, h, wrap=True):
    box = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = wrap
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    return tf


def para(tf, text, size=18, bold=False, color=TEXT, space_before=0, space_after=6,
         align=PP_ALIGN.LEFT, first=False, line=1.25):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.space_before = Pt(space_before)
    p.space_after = Pt(space_after)
    p.line_spacing = line
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    r.font._rPr.set("altLang", "zh-CN")
    return p


def rect(slide, l, t, w, h, color, line_color=None, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(l), Inches(t), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = color
    if line_color is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line_color
        s.line.width = Pt(1)
    s.shadow.inherit = False
    return s


def add_bg(slide, color=WHITE):
    rect(slide, 0, 0, W, H, color)


def header(slide, title, kicker=None):
    if kicker:
        tf = tb(slide, M, 0.52, W - 2 * M, 0.4)
        para(tf, kicker, 13, True, ACC, first=True, space_after=0)
        ty = 0.92
    else:
        ty = 0.6
    tf = tb(slide, M, ty, W - 2 * M, 0.75)
    para(tf, title, 30, True, DARK, first=True, space_after=0)
    rect(slide, M, ty + 0.78, 1.05, 0.055, ACC)


def footer(slide, idx, total):
    tf = tb(slide, M, H - 0.55, 6.0, 0.3)
    para(tf, "生涯发展展示 · 陈梓豪", 10, False, MUTED, first=True, space_after=0)
    tf2 = tb(slide, W - M - 1.2, H - 0.55, 1.2, 0.3)
    para(tf2, f"{idx} / {total}", 10, False, MUTED, first=True, space_after=0, align=PP_ALIGN.RIGHT)


def pic_fit(slide, path, left, top, max_w, max_h):
    iw, ih = Image.open(path).size
    ratio = min(max_w / iw, max_h / ih)
    w, h = iw * ratio, ih * ratio
    l = left + (max_w - w) / 2
    t = top + (max_h - h) / 2
    slide.shapes.add_picture(path, Inches(l), Inches(t), Inches(w), Inches(h))


TOTAL = 9

# ---------------- 1 封面 ----------------
s = prs.slides.add_slide(BLANK)
add_bg(s)
rect(s, 0, 0, 0.28, H, DARK)
rect(s, 0.28, 0, 0.07, H, ACC)

tf = tb(s, 1.35, 1.85, 10.6, 0.45)
para(tf, "生涯发展展示", 15, True, ACC, first=True, space_after=0)

tf = tb(s, 1.35, 2.35, 10.8, 1.9)
para(tf, "从「会调用」", 50, True, DARK, first=True, space_after=2, line=1.15)
para(tf, "到「能落地」", 50, True, DARK, space_after=0, line=1.15)

tf = tb(s, 1.35, 4.55, 10.2, 0.6)
para(tf, "一名软件工程学生的 AI 应用开发成长路径", 20, False, MUTED, first=True, space_after=0)

rect(s, 1.35, 5.45, 7.6, 0.02, LINE)

tf = tb(s, 1.35, 5.72, 10.6, 0.9)
para(tf, "人工智能学院 · 软件工程 · 2025 级 · 软工八班", 13, False, TEXT, first=True, space_after=4)
para(tf, "陈梓豪　20250210260826", 13, False, MUTED, space_after=0)

# ---------------- 2 职业目标 ----------------
s = prs.slides.add_slide(BLANK)
add_bg(s)
header(s, "我的职业目标", "01 / 职业目标")

tf = tb(s, M, 2.05, 11.6, 0.8)
para(tf, "成为一名 AI 应用开发工程师", 34, True, DARK, first=True, space_after=6)
para(tf, "方向：垂类智能体　|　地域：长三角　|　节奏：2027 暑期实习 → 2028 秋招", 15, False, MUTED, space_after=0)

cards = [
    ("为什么是这一行", "大模型能力正在快速商品化，“会调 API”不再稀缺。真正稀缺的，是能把模型能力落到具体业务、并解决成本、可靠性与数据隔离的人。"),
    ("为什么是我", "动手型学习者，能从日常需求里挖出可做的产品；已有 Java 全栈底子，能独立完成从数据摄入到前端交互的完整链路。"),
    ("我要补什么", "算法与数据结构、工程规范与协作、行业认知——这三项最需要时间积累，也最不能突击。"),
]
cw = 3.72
gap = 0.32
for i, (h, b) in enumerate(cards):
    l = M + i * (cw + gap)
    rect(s, l, 3.35, cw, 2.55, LIGHT)
    rect(s, l, 3.35, cw, 0.06, ACC if i == 2 else DARK)
    tf = tb(s, l + 0.3, 3.6, cw - 0.6, 0.4)
    para(tf, h, 15, True, DARK, first=True, space_after=0)
    tf = tb(s, l + 0.3, 4.08, cw - 0.6, 1.7)
    para(tf, b, 12.5, False, TEXT, first=True, space_after=0, line=1.4)
footer(s, 2, TOTAL)

# ---------------- 3 排除法 ----------------
s = prs.slides.add_slide(BLANK)
add_bg(s)
header(s, "目标不是选出来的，是排除出来的", "01 / 职业目标")

tf = tb(s, M, 2.0, 11.6, 0.5)
para(tf, "2026 年 7 月至 11 月，我认真评估了六个方向，逐一放弃——每一次放弃都有具体理由，而不是“听说不好”。",
     14, False, MUTED, first=True, space_after=0)

pic_fit(s, "/workspace/career-report/img/fig1_timeline.png", M, 2.6, 11.65, 3.6)

tf = tb(s, M, 6.35, 11.6, 0.6)
para(tf, "结论：AI 应用开发是唯一同时满足「兴趣匹配 · 能力可迁移 · 地域可行 · 成长空间」的方向。",
     15, True, DARK, first=True, space_after=0)
footer(s, 3, TOTAL)

# ---------------- 4 差距 ----------------
s = prs.slides.add_slide(BLANK)
add_bg(s)
header(s, "我与目标岗位的差距", "02 / 学习实践行动")

pic_fit(s, "/workspace/career-report/img/fig2_radar.png", 0.55, 1.9, 6.0, 4.85)

items = [
    ("算法与数据结构", "最大短板。目标 8 分，当前 3.5 分。这也是笔试的唯一门槛。"),
    ("工程规范与协作", "一个人写代码惯了，缺少评审与协作经验，已在两人小组中补。"),
    ("行业与岗位认知", "JD 能看懂，但不了解真实工作流，需要一次真正的实习。"),
]
top = 2.15
for i, (h, b) in enumerate(items):
    rect(s, 6.95, top, 0.06, 1.15, ACC)
    tf = tb(s, 7.25, top, 5.2, 0.4)
    para(tf, h, 17, True, DARK, first=True, space_after=2)
    tf = tb(s, 7.25, top + 0.42, 5.2, 0.8)
    para(tf, b, 12.5, False, TEXT, first=True, space_after=0, line=1.35)
    top += 1.5

tf = tb(s, 6.95, 6.45, 5.6, 0.4)
para(tf, "数据为本人自评（10 分制），对照招聘 JD 反推的目标岗位要求。", 10.5, False, MUTED,
     first=True, space_after=0)
footer(s, 4, TOTAL)

# ---------------- 5 行动路线 ----------------
s = prs.slides.add_slide(BLANK)
add_bg(s)
header(s, "四阶段行动路线", "02 / 学习实践行动")

tf = tb(s, M, 2.0, 11.6, 0.45)
para(tf, "时间配比：算法 30%　·　计算机基础 35%　·　项目 35%", 15, True, ACC, first=True, space_after=0)

pic_fit(s, "/workspace/career-report/img/fig3_plan.png", M, 2.55, 11.65, 3.1)

cols = [
    ("打地基", "2026.11 – 2027.03"),
    ("作品化", "2027 寒假"),
    ("投递", "2027.03 – 05"),
    ("实习", "2027 暑假"),
]
cw = 2.75
gap = 0.25
for i, (h, b) in enumerate(cols):
    l = M + i * (cw + gap)
    tf = tb(s, l, 5.95, cw, 0.4)
    para(tf, h, 15, True, DARK, first=True, space_after=0)
    tf = tb(s, l, 6.35, cw, 0.35)
    para(tf, b, 11.5, False, MUTED, first=True, space_after=0)
footer(s, 5, TOTAL)

# ---------------- 6 项目 ----------------
s = prs.slides.add_slide(BLANK)
add_bg(s)
header(s, "核心实践：个人知识管理系统", "02 / 学习实践行动")

tf = tb(s, M, 2.0, 11.6, 0.9)
para(tf, "解决的问题是「学完就忘」：把 AI 对话记录与笔记，变成会按遗忘规律提醒的复习卡。",
     17, False, TEXT, first=True, space_after=0, line=1.4)

steps = [("摄入", "md / jsonl 导入"), ("筛选", "AI 星级评估"), ("沉淀", "自动打标入库"),
         ("复习", "固定阶梯调度")]
bw = 2.55
gap = 0.42
for i, (h, b) in enumerate(steps):
    l = M + i * (bw + gap)
    rect(s, l, 3.15, bw, 1.15, LIGHT)
    tf = tb(s, l + 0.2, 3.35, bw - 0.4, 0.4)
    para(tf, h, 16, True, DARK, first=True, space_after=0)
    tf = tb(s, l + 0.2, 3.78, bw - 0.4, 0.35)
    para(tf, b, 11.5, False, MUTED, first=True, space_after=0)
    if i < 3:
        tf = tb(s, l + bw + 0.06, 3.5, 0.32, 0.4)
        para(tf, "→", 20, True, ACC, first=True, space_after=0, align=PP_ALIGN.CENTER)

tf = tb(s, M, 4.85, 5.6, 0.4)
para(tf, "技术栈与规模", 15, True, DARK, first=True, space_after=0)
tf = tb(s, M, 5.28, 5.8, 1.5)
para(tf, "后端　Spring Boot 4 + MyBatis + SQLite", 13, False, TEXT, first=True, space_after=3)
para(tf, "前端　Vue 3 + Vite", 13, False, TEXT, space_after=3)
para(tf, "AI　OkHttp 直连 DeepSeek，JSON 模式约束输出", 13, False, TEXT, space_after=0)

stats = [("5", "张数据表"), ("9", "个 REST 接口"), ("2700", "行自研代码"), ("已上线", "云服务器部署")]
for i, (n, b) in enumerate(stats):
    l = 6.85 + (i % 2) * 2.95
    t = 4.85 + (i // 2) * 1.05
    tf = tb(s, l, t, 2.8, 0.55)
    para(tf, n, 26, True, ACC, first=True, space_after=0)
    tf = tb(s, l, t + 0.55, 2.8, 0.3)
    para(tf, b, 11.5, False, MUTED, first=True, space_after=0)
footer(s, 6, TOTAL)

# ---------------- 7 调整 ----------------
s = prs.slides.add_slide(BLANK)
add_bg(s)
header(s, "两次关键调整", "03 / 优化改进")

blocks = [
    ("技术删减", "从「技术越全越好」到「够用就好」",
     "曾计划引入 MySQL、Redis、向量库与微服务，用「删掉它，项目会死吗」逐条检验，最终只留 SQLite——千条量级的数据，单文件数据库足够，还省掉一整套运维。",
     "收获：技术选型要匹配规模，不是匹配简历。"),
    ("方向排除", "从「哪个专业好」到「哪个方向可行」",
     "嵌入式、游戏开发、纯数据库、电气、自动化、交通运输，逐一评估、逐一放弃。理由分别是学习方式冲突、岗位少、行业收缩、地域与院校出身受限。",
     "收获：用排除法把决策一次做完，而不是反复焦虑。"),
]
top = 2.05
for i, (tag, sub, body_txt, gain) in enumerate(blocks):
    rect(s, M, top, 0.07, 2.2, ACC if i else DARK)
    tf = tb(s, M + 0.38, top - 0.02, 3.0, 0.4)
    para(tf, tag, 20, True, DARK, first=True, space_after=0)
    tf = tb(s, M + 0.38, top + 0.45, 10.6, 0.35)
    para(tf, sub, 13, False, ACC, first=True, space_after=0)
    tf = tb(s, M + 0.38, top + 0.85, 11.0, 0.95)
    para(tf, body_txt, 13, False, TEXT, first=True, space_after=0, line=1.4)
    tf = tb(s, M + 0.38, top + 1.72, 11.0, 0.35)
    para(tf, gain, 12.5, True, MUTED, first=True, space_after=0)
    top += 2.45
footer(s, 7, TOTAL)

# ---------------- 8 反思 ----------------
s = prs.slides.add_slide(BLANK)
add_bg(s)
header(s, "反思：我最大的改变", "03 / 优化改进")

tf = tb(s, M, 2.0, 11.2, 1.5)
para(tf, "“我前期花在写方案上的时间，远多于写代码。", 25, True, DARK, first=True, space_after=6, line=1.35)
para(tf, "那是虚假的进度感。”", 25, True, DARK, space_after=0, line=1.35)

rect(s, M, 3.5, 0.07, 1.25, ACC)
tf = tb(s, M + 0.4, 3.5, 11.0, 1.3)
para(tf, "此后我给自己定了一条规则", 13, False, MUTED, first=True, space_after=6)
para(tf, "每周必须有一个可运行的产物。", 24, True, ACC, space_after=0)

rows = [
    ("过去", "反复规划、反复纠结、反复怀疑学历"),
    ("现在", "把视野缩到“本周让哪个功能跑起来”"),
    ("变化", "焦虑没有消失，但它不再替我做决定"),
]
top = 5.1
for i, (k, v) in enumerate(rows):
    tf = tb(s, M + 0.02, top, 1.2, 0.4)
    para(tf, k, 13, True, DARK, first=True, space_after=0)
    tf = tb(s, M + 1.35, top, 10.3, 0.4)
    para(tf, v, 13.5, False, TEXT, first=True, space_after=0)
    top += 0.58
footer(s, 8, TOTAL)

# ---------------- 9 下一步 ----------------
s = prs.slides.add_slide(BLANK)
add_bg(s)
header(s, "下一步：双路径推进", "03 / 优化改进")

tf = tb(s, M, 2.0, 11.6, 0.45)
para(tf, "以 2027 年暑期实习的结果，作为下一轮调整的依据。", 15, False, MUTED, first=True, space_after=0)

paths = [
    ("路径 A｜进展顺利", "沿应用开发继续深耕",
     "2027 暑期：长三角中小厂 / 外企 / 国企 IT 实习\n2028 秋招：以实习经历与项目深度竞争 AI 应用岗位", DARK),
    ("路径 B｜不及预期", "启动第二路径",
     "考取上海高校研究生，用学历与项目双线提升竞争力\n同时保持算法与项目不断线，保留就业选项", ACC),
]
cw = 5.6
for i, (tag, title, body_txt, color) in enumerate(paths):
    l = M + i * (cw + 0.45)
    rect(s, l, 2.75, cw, 2.6, LIGHT)
    rect(s, l, 2.75, cw, 0.07, color)
    tf = tb(s, l + 0.35, 3.0, cw - 0.7, 0.35)
    para(tf, tag, 12, True, color, first=True, space_after=0)
    tf = tb(s, l + 0.35, 3.42, cw - 0.7, 0.5)
    para(tf, title, 21, True, DARK, first=True, space_after=0)
    tf = tb(s, l + 0.35, 4.05, cw - 0.7, 1.4)
    para(tf, body_txt, 12.5, False, TEXT, first=True, space_after=0, line=1.55)

tf = tb(s, M, 6.0, 11.6, 0.5)
para(tf, "无论走哪条路，这条不变：把“能落地的 AI 应用”做出来，并且能讲清每一个取舍。",
     15, True, DARK, first=True, space_after=0)
footer(s, 9, TOTAL)

out = "/workspace/人工智能学院2025级软工八班20250210260826陈梓豪生涯发展展示.pptx"
prs.save(out)
print("saved", out, os.path.getsize(out) // 1024, "KB")
