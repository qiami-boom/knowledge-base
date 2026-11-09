# -*- coding: utf-8 -*-
"""生成答辩演示文稿（20 页 / 16:9）。"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
from lxml import etree

BASE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(BASE, "ppt-assets")
OUT = os.path.join(BASE, "温故-对话式知识库-演示文稿.pptx")

W, H = 13.333, 7.5
INK = RGBColor(0x11, 0x18, 0x27)
SUB = RGBColor(0x6B, 0x72, 0x80)
MUTED = RGBColor(0x9C, 0xA3, 0xAF)
LINE = RGBColor(0xE5, 0xE7, 0xEB)
SOFT = RGBColor(0xF5, 0xF7, 0xFB)
BRAND = RGBColor(0x3B, 0x6E, 0xF5)
BRAND_DARK = RGBColor(0x1E, 0x29, 0x3B)
GREEN = RGBColor(0x10, 0xB9, 0x81)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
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


def rect(slide, x, y, w, h, fill=None, line=None, radius=0.06, line_w=1.0, shape=MSO_SHAPE.ROUNDED_RECTANGLE):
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


def header(slide, kicker, title, subtitle=None):
    rect(slide, 0.72, 0.78, 0.09, 0.46, fill=BRAND, radius=0.4)
    text(slide, 0.95, 0.72, 11.4, 0.3, kicker, size=11, bold=True, color=BRAND)
    text(slide, 0.95, 1.02, 11.5, 0.62, title, size=29, bold=True, color=INK)
    if subtitle:
        text(slide, 0.95, 1.66, 11.4, 0.4, subtitle, size=13.5, color=SUB)


def footer(slide, page, dark=False):
    c = MUTED if not dark else RGBColor(0x94, 0xA3, 0xB8)
    text(slide, 0.72, 7.02, 6, 0.26, "温故 · 对话式个人知识库", size=9.5, color=c)
    text(slide, 11.6, 7.02, 1.0, 0.26, f"{page:02d} / 20", size=9.5, color=c, align=PP_ALIGN.RIGHT)


def pic(slide, name, x, y, w, h, border=True):
    p = slide.shapes.add_picture(os.path.join(ASSETS, name), Inches(x), Inches(y), Inches(w), Inches(h))
    if border:
        p.line.color.rgb = RGBColor(0xDD, 0xE1, 0xE6)
        p.line.width = Pt(0.75)
    return p


def bullets(slide, x, y, w, items, size=14, gap=10, dot_color=BRAND, title_color=INK):
    """每项 (标题, 说明)；标题加粗，说明跟在后面。gap 单位是磅。"""
    yy = y
    for head, desc in items:
        rect(slide, x, yy + 0.09, 0.08, 0.08, fill=dot_color, radius=0.5, shape=MSO_SHAPE.OVAL)
        text(slide, x + 0.24, yy, w - 0.24, 0.3, head, size=size, bold=True, color=title_color)
        if desc:
            # 中文按每行约 20 字估算行数，避免说明文字压到下一项
            lines = max(1, -(-len(desc) // 20))
            body_h = 0.27 * lines
            text(slide, x + 0.24, yy + 0.32, w - 0.24, body_h + 0.1, desc,
                 size=size - 2, color=SUB, spacing=1.3)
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
text(s, 1.1, 1.35, 8, 0.34, "智能体应用赛道 · 教育领域", size=13, bold=True, color=RGBColor(0x93, 0xC5, 0xFD))
text(s, 1.05, 1.72, 9, 1.5, "温故", size=84, bold=True, color=WHITE)
text(s, 1.1, 3.52, 10, 0.6, "会安排复习的对话式知识库", size=32, bold=True, color=WHITE)
text(s, 1.1, 4.3, 9.6, 0.9,
     "把「收藏」变成「记住」——上传一份笔记，\n它替你拆知识点、出题，并在你快要忘记时把题送到面前。",
     size=16, color=RGBColor(0xCB, 0xD5, 0xE1), spacing=1.5)
rect(s, 1.1, 5.55, 5.2, 0.02, fill=RGBColor(0x33, 0x41, 0x55), radius=0)
text(s, 1.1, 5.78, 7, 0.3, "在线演示   http://47.242.7.45", size=13, color=RGBColor(0x93, 0xC5, 0xFD))
text(s, 1.1, 6.14, 7, 0.3, "演示账号   demonstration / 12345678", size=13, color=RGBColor(0x93, 0xC5, 0xFD))
text(s, 9.3, 6.9, 3.4, 0.3, "2026.11", size=12, color=RGBColor(0x64, 0x74, 0x8B), align=PP_ALIGN.RIGHT)

# =====================================================================
# 02 痛点
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "问题", "学过的知识，三天后只剩「眼熟」", "不是没学过，是没在忘掉之前被问过一次")
cards = [
    ("收藏夹在吃灰", "截图、链接、整段对话存了几百条，\n真正回看的不到 5%"),
    ("重读带来错觉", "看着眼熟就以为记住了，\n考试时却调不出来"),
    ("手工制卡太贵", "一份笔记拆成十几张卡，\n半小时起步，多数人第三天弃坑"),
]
for i, (t, d) in enumerate(cards):
    x = 0.72 + i * 4.0
    rect(s, x, 2.25, 3.72, 2.5, fill=SOFT, line=LINE)
    text(s, x + 0.34, 2.55, 3.0, 0.4, f"0{i+1}", size=13, bold=True, color=BRAND)
    text(s, x + 0.34, 2.95, 3.05, 0.4, t, size=17, bold=True)
    text(s, x + 0.34, 3.45, 3.05, 1.05, d, size=12.5, color=SUB, spacing=1.5)
text(s, 1.05, 5.15, 11.4, 1.0,
     "缺的从来不是「输入工具」，而是「输出的节奏」——\n"
     "把「我读过」变成「我被问过、我答上来过」。",
     size=20, bold=True, color=INK, spacing=1.5)
rect(s, 0.72, 5.05, 0.09, 1.25, fill=BRAND, radius=0.4)
footer(s, 2)

# =====================================================================
# 03 现有工具的断点
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "竞品与断点", "三类工具，各缺一段", "它们分别解决了「聊」「存」「背」，但没有一个把整条链子接上")
rows = [
    ("ChatGPT 类", "问答很强", "聊完就散：对话结束，知识没有沉淀，下次还得重讲"),
    ("Notion / 笔记类", "沉淀很好", "只存不练：写得再整齐，也不会主动问你一句"),
    ("Anki 类", "复习科学", "制卡太重：要自己拆问答对，弃坑率极高"),
]
y = 2.2
for name, good, gap in rows:
    rect(s, 0.72, y, 11.9, 1.18, fill=WHITE, line=LINE)
    text(s, 1.0, y + 0.18, 2.4, 0.4, name, size=15, bold=True)
    text(s, 1.0, y + 0.62, 2.4, 0.35, good, size=11.5, color=GREEN, bold=True)
    text(s, 3.55, y + 0.2, 8.7, 0.8, gap, size=13, color=SUB, spacing=1.35)
    y += 1.36
rect(s, 0.72, 6.28, 11.9, 0.02, fill=LINE, radius=0)
text(s, 0.72, 6.45, 11.9, 0.4,
     "断点都在同一个地方：从「一段内容」到「一个问题」——这一步必须由 AI 来做，否则用户不会做。",
     size=14, bold=True, color=BRAND)
footer(s, 3)

# =====================================================================
# 04 一句话方案
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "解决方案", "不用自己整理，也不用自己制卡", "你只管把东西丢进来，剩下的它替你排")
text(s, 0.72, 2.15, 11.9, 1.1,
     "一个会自己决定「下一步做什么」的 Agent：\n检索、抽取、出题、排复习，都由它发起。",
     size=24, bold=True, spacing=1.45)
three = [
    ("存得进", "md / docx / 粘贴 / 网址\n自动拆知识点、生成摘要与标签"),
    ("找得到", "对话即检索\n先看摘要、按需展开全文"),
    ("记得住", "问答卡 + 七阶间隔重复\n答错回炉，答对拉长间隔"),
]
for i, (t, d) in enumerate(three):
    x = 0.72 + i * 4.0
    rect(s, x, 3.85, 3.72, 2.32, fill=SOFT, line=LINE)
    rect(s, x, 3.85, 3.72, 0.07, fill=BRAND, radius=0)
    text(s, x + 0.32, 4.12, 3.0, 0.45, t, size=20, bold=True)
    text(s, x + 0.32, 4.75, 3.05, 1.1, d, size=12.5, color=SUB, spacing=1.5)
footer(s, 4)

# =====================================================================
# 05 完整动线
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "产品动线", "一次使用，五个动作", "AI 参与每一步，但每一步都留了人的闸门")
steps = [
    ("上传", "md / docx\n或直接粘贴"),
    ("抽取", "一次调用\n出标题·摘要·标签·要点"),
    ("确认", "草稿卡片\n入库 / 丢弃"),
    ("入库", "打标签\n按知识点建卡"),
    ("复习", "到期提醒\n自评调度"),
]
for i, (t, d) in enumerate(steps):
    x = 0.72 + i * 2.42
    rect(s, x, 2.4, 2.05, 1.85, fill=WHITE, line=LINE)
    rect(s, x + 0.22, 2.62, 0.34, 0.34, fill=BRAND, radius=0.5, shape=MSO_SHAPE.OVAL)
    text(s, x + 0.22, 2.66, 0.34, 0.28, str(i + 1), size=11, bold=True,
         color=WHITE, align=PP_ALIGN.CENTER)
    text(s, x + 0.22, 3.08, 1.65, 0.35, t, size=16, bold=True)
    text(s, x + 0.22, 3.48, 1.7, 0.7, d, size=10.5, color=SUB, spacing=1.35)
    if i < 4:
        text(s, x + 2.06, 3.1, 0.36, 0.4, "›", size=26, bold=True, color=RGBColor(0xC7, 0xCE, 0xD9))
text(s, 0.72, 4.7, 11.9, 0.5, "关键设计：AI 不自作主张", size=15, bold=True, color=BRAND)
bullets(s, 0.72, 5.15, 5.6, [
    ("草稿态隔离", "未确认的内容进不了 Agent 的检索范围"),
    ("可回退", "丢弃即物理删除，不污染知识库"),
], size=12, gap=4)
bullets(s, 6.9, 5.15, 5.6, [
    ("按用户隔离", "所有查询带 user_id，越权一律 404"),
    ("失败不中断", "工具报错回灌文本，Agent 继续答"),
], size=12, gap=4)
footer(s, 5)

# =====================================================================
# 06 演示① 对话入口
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "产品演示 ①", "打开就能用，不用想「能干什么」", "示例提示词常驻输入框上方，降低冷启动成本")
pic(s, "04-chat-home_2880x1800.png", 0.72, 2.12, 7.5, 4.69)
x = 8.55
text(s, x, 2.05, 3.7, 0.35, "首屏三件事", size=14, bold=True, color=BRAND)
bullets(s, x, 2.45, 3.7, [
    ("会话自动保存", "刷新不丢，按账号隔离"),
    ("右侧知识面板", "左侧色条＝AI 评级，七格＝复习到第几阶"),
    ("风格可切换", "讲解 / 考试 / 苏格拉底 / 自定义"),
], size=12, gap=6)
footer(s, 6)

# =====================================================================
# 07 演示② 一句话检索
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "产品演示 ②", "一句话检索：先看摘要，再决定展开", "「我以前记过 SQLite 吗」——它真的会去库里找")
pic(s, "08-tool-search_2880x1800.png", 0.72, 2.12, 7.5, 4.69)
x = 8.55
text(s, x, 2.05, 3.7, 0.35, "为什么不是 RAG", size=14, bold=True, color=BRAND)
bullets(s, x, 2.45, 3.7, [
    ("两级检索", "search 只回标题+摘要，read 才读全文"),
    ("可控展开", "单次对话最多展开 3 条，防止上下文被灌满"),
    ("可解释", "每步工具调用都露在气泡下方"),
], size=12, gap=6)
text(s, x, 5.35, 3.7, 1.2,
     "几百条笔记的量级，关键词匹配 + 摘要足够；\n向量库是过度设计。",
     size=11, color=SUB, spacing=1.4)
footer(s, 7)

# =====================================================================
# 08 演示③ 思考过程可见
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "产品演示 ③", "把 Agent 的「思考过程」摊开给你看", "评委看的不是回答有多长，而是它自己决定了调什么")
pic(s, "07-tool-due_2880x1800.png", 0.72, 2.12, 7.5, 4.69)
x = 8.55
text(s, x, 2.05, 3.7, 0.35, "一次「今天该复习什么」", size=14, bold=True, color=BRAND)
bullets(s, x, 2.45, 3.7, [
    ("自主选工具", "模型读到工具清单，自己决定调 list_due_cards"),
    ("结果回灌", "工具结果作为 tool 消息回喂，模型再组织语言"),
    ("上限 5 轮", "防死循环烧 token，超限强制收尾"),
], size=12, gap=6)
text(s, x, 5.35, 3.7, 1.2,
     "回答里连「先复习哪一张」都给出了建议——\n这是它读到 6 张卡的阶数和标签之后的判断。",
     size=11, color=SUB, spacing=1.4)
footer(s, 8)

# =====================================================================
# 09 演示④ 抽取
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "产品演示 ④", "粘贴一段，自动拆成可复习的知识点", "标题、摘要、标签、要点，一次调用出齐")
pic(s, "10-draft-cards_2880x1800.png", 0.72, 2.12, 7.5, 4.69)
x = 8.55
text(s, x, 2.05, 3.7, 0.35, "抽取的四件套", size=14, bold=True, color=BRAND)
bullets(s, x, 2.45, 3.7, [
    ("title", "24 字内说清讲了什么"),
    ("summary", "一句话，给模型判断「要不要展开」"),
    ("tags", "自动打标，支持别名归一"),
    ("points", "拆成卡片，而不是整段存"),
], size=12, gap=6)
footer(s, 9)

# =====================================================================
# 10 演示⑤ 人在环上
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "产品演示 ⑤", "AI 写的东西，要你点头才算数", "草稿态（DRAFT）是整套系统的安全阀")
pic(s, "09-combo_2880x1800.png", 0.72, 2.12, 7.5, 4.69)
x = 8.55
text(s, x, 2.05, 3.7, 0.35, "为什么要有这一步", size=14, bold=True, color=BRAND)
bullets(s, x, 2.45, 3.7, [
    ("防错误扩散", "标题错了，会连带污染标签、卡片、检索结果"),
    ("随时可退", "丢弃是物理删除，不留垃圾"),
    ("AI 不可见", "草稿不进 Agent 的检索范围"),
], size=12, gap=6)
text(s, x, 5.35, 3.7, 1.2,
     "工业界的说法：human-in-the-loop。\n我们说人话：你说了算。",
     size=11.5, color=SUB, spacing=1.4)
footer(s, 10)

# =====================================================================
# 11 演示⑥ 详情页
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "产品演示 ⑥", "存下来的东西，还能继续加工", "AI 摘要、重写标签、一键精简，都在详情页完成")
pic(s, "11-detail_2880x1800.png", 0.72, 2.12, 7.5, 4.69)
x = 8.55
text(s, x, 2.05, 3.7, 0.35, "二次加工", size=14, bold=True, color=BRAND)
bullets(s, x, 2.45, 3.7, [
    ("AI 摘要", "置顶展示，检索时优先读它"),
    ("AI 重写标签", "内容变了，标签跟着变"),
    ("AI 精简", "长文压短，原文可保留"),
], size=12, gap=6)
text(s, x, 5.35, 3.7, 1.2,
     "注意摘要的定位：\n它不是「读后感」，是给模型看的判别特征。",
     size=11, color=SUB, spacing=1.4)
footer(s, 11)

# =====================================================================
# 12 演示⑦ 今日复习
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "产品演示 ⑦", "今日复习：它记得你哪天该背哪张", "不是「再读一遍」，是「先答一遍」")
pic(s, "12-review-card_2880x1800.png", 0.72, 2.05, 5.85, 3.66)
pic(s, "13-review-answer_2880x1800.png", 6.85, 2.05, 5.85, 3.66)
text(s, 0.72, 5.95, 12, 0.4, "看问题 → 心里作答 → 翻面对照 → 自评（忘记 / 模糊 / 记住）", size=14, bold=True)
text(s, 0.72, 6.4, 12, 0.4,
     "自评结果直接喂回调度器：记住升一阶，模糊原地，忘记回第一阶。",
     size=12, color=SUB)
footer(s, 12)

# =====================================================================
# 13 演示⑧ 选择题
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "产品演示 ⑧", "从回忆到判别：同一张卡，两种考法", "选择题由 AI 实时生成，答完立刻影响下次复习时间")
pic(s, "14-quiz_2880x1800.png", 0.72, 2.05, 5.85, 3.66)
pic(s, "15-quiz-result_2880x1800.png", 6.85, 2.05, 5.85, 3.66)
text(s, 0.72, 5.95, 12, 0.4, "答对 → 升阶；答错 → 回炉第 1 阶，并给出解析", size=14, bold=True)
text(s, 0.72, 6.4, 12, 0.4,
     "同一份内容，既能出问答题（练回忆），也能出选择题（练辨析）。",
     size=12, color=SUB)
footer(s, 13)

# =====================================================================
# 14 技术架构
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "技术架构", "一台 2C2G 的机器就能跑完整个闭环", "没有 Redis、没有向量库、没有微服务——这是刻意的")
layers = [
    ("浏览器", "Vue 3 + Vite｜对话 / 知识库 / 复习三页", RGBColor(0xEE, 0xF3, 0xFF)),
    ("Web 层", "nginx 托管静态 + 反代 /api｜Session 鉴权", RGBColor(0xEE, 0xF3, 0xFF)),
    ("应用层", "Spring Boot 4｜Controller → Service → Agent 循环 → 7 个工具", RGBColor(0xE8, 0xEF, 0xFF)),
    ("数据层", "MyBatis + SQLite｜knowledge / review_card / user / tag", RGBColor(0xE1, 0xE9, 0xFF)),
    ("模型层", "DeepSeek API｜抽取、摘要、出题、对话", RGBColor(0xE1, 0xE9, 0xFF)),
]
y = 2.05
for name, desc, color in layers:
    rect(s, 0.72, y, 8.3, 0.78, fill=color, line=RGBColor(0xD5, 0xDF, 0xF5))
    text(s, 0.98, y + 0.19, 1.45, 0.4, name, size=13, bold=True, color=BRAND_DARK)
    text(s, 2.45, y + 0.21, 6.3, 0.4, desc, size=11.5, color=SUB)
    y += 0.9
box_stats = [("264 MB", "线上运行内存"), ("7.9 s", "冷启动到可用"), ("3–5 s", "一轮对话耗时")]
for i, (v, k) in enumerate(box_stats):
    yy = 2.05 + i * 1.22
    rect(s, 9.35, yy, 3.25, 1.05, fill=SOFT, line=LINE)
    text(s, 9.55, yy + 0.14, 2.9, 0.45, v, size=19, bold=True, color=BRAND)
    text(s, 9.55, yy + 0.62, 2.9, 0.3, k, size=10.5, color=SUB)
text(s, 9.35, 5.95, 3.25, 0.9,
     "单机 SQLite 的取舍：\n少一层运维，就少一个崩点。",
     size=10.5, color=SUB, spacing=1.35)
footer(s, 14)

# =====================================================================
# 15 Agent 内核
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "Agent 内核", "七个工具，一个循环，三道边界", "这是全项目唯一一处「编排由模型做」的地方")
tools = ["search_knowledge", "read_knowledge", "extract_knowledge", "edit_knowledge",
         "create_review_cards", "list_due_cards", "list_reviewed_cards"]
for i, t in enumerate(tools):
    col, row = i % 4, i // 4
    x = 0.72 + col * 2.62
    y = 2.15 + row * 0.72
    rect(s, x, y, 2.42, 0.55, fill=RGBColor(0xEE, 0xF3, 0xFF), line=RGBColor(0xD5, 0xDF, 0xF5))
    text(s, x + 0.14, y + 0.14, 2.2, 0.3, t, size=11, bold=True, color=BRAND_DARK)

# 循环示意
cy = 3.95
loop = [("模型", 0.72), ("tool_calls", 2.85), ("执行", 4.98), ("回灌", 7.11)]
for name, x in loop:
    rect(s, x, cy, 1.95, 0.72, fill=WHITE, line=BRAND, line_w=1.2)
    text(s, x, cy + 0.2, 1.95, 0.35, name, size=12.5, bold=True, align=PP_ALIGN.CENTER)
for x in (2.7, 4.83, 6.96):
    text(s, x, cy + 0.14, 0.3, 0.4, "→", size=17, bold=True, color=BRAND)
text(s, 9.35, cy + 0.2, 3.4, 0.5, "最多 5 轮，超限强制收尾", size=11.5, color=SUB)
text(s, 0.72, cy + 0.92, 12, 0.32, "循环驱动权在模型：它决定调不调、调哪个、什么时候停。", size=11.5, color=SUB)

text(s, 0.72, 5.5, 6, 0.35, "三道边界", size=14, bold=True, color=BRAND)
bounds = [("归属", "每个工具都带 userId，越权即 404"),
          ("草稿", "DRAFT 不进检索，read 也读不到"),
          ("上下文", "单轮最多展开 3 条全文，防灌爆")]
for i, (t, d) in enumerate(bounds):
    x = 0.72 + i * 4.0
    text(s, x, 5.9, 3.7, 0.3, t, size=12.5, bold=True)
    text(s, x, 6.2, 3.7, 0.55, d, size=10.5, color=SUB, spacing=1.3)
footer(s, 15)

# =====================================================================
# 16 数据与调度
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "数据与算法", "两张表，撑起「存 → 练」的闭环", "知识条目 ≠ 复习卡：一条知识可以拆出多张卡")
# 表 1
rect(s, 0.72, 2.1, 5.55, 3.0, fill=WHITE, line=LINE)
text(s, 0.95, 2.25, 5.0, 0.35, "knowledge", size=14, bold=True, color=BRAND)
kn = ["id / user_id / status", "title / content", "summary ← 检索只读它", "tags / ai_score", "batch_id / 时间戳"]
yy = 2.68
for i, k in enumerate(kn):
    text(s, 0.95, yy, 5.0, 0.3, k, size=11, color=SUB if i else INK)
    yy += 0.44
# 表 2
rect(s, 6.55, 2.1, 6.05, 3.0, fill=WHITE, line=LINE)
text(s, 6.78, 2.25, 5.5, 0.35, "review_card", size=14, bold=True, color=BRAND)
rc = ["id / knowledge_id", "question / answer（自包含）", "stage 1–7", "next_review_at（索引键）", "last_reviewed_at"]
yy = 2.68
for i, k in enumerate(rc):
    text(s, 6.78, yy, 5.5, 0.3, k, size=11, color=SUB if i else INK)
    yy += 0.44
# 阶梯
text(s, 0.72, 5.35, 6, 0.35, "固定阶梯调度", size=13, bold=True, color=BRAND)
ladder = ["1d", "2d", "4d", "7d", "15d", "30d", "60d"]
for i, d in enumerate(ladder):
    x = 0.72 + i * 0.95
    rect(s, x, 5.72, 0.82, 0.55, fill=RGBColor(0xEE, 0xF3, 0xFF), line=RGBColor(0xD5, 0xDF, 0xF5))
    text(s, x, 5.86, 0.82, 0.3, d, size=11, bold=True, color=BRAND, align=PP_ALIGN.CENTER)
text(s, 7.5, 5.55, 5.1, 0.9,
     "记住 → 升一阶｜模糊 → 原地｜忘记 → 回第 1 阶\n算法藏在接口后面，换 SM-2 / FSRS 只换实现类。",
     size=10.5, color=SUB, spacing=1.4)
footer(s, 16)

# =====================================================================
# 17 教学法依据
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "方法论", "为什么这么做：三条被验证过的结论", "产品形态比算法更重要")
items = [
    ("检索练习 > 重读", "主动回忆一次，胜过重读三遍。\n记忆在「提取」时被强化，而不是在「输入」时。", "Roediger & Karpicke, 2006"),
    ("间隔效应", "同样的复习次数，分散到多天，\n长期留存显著高于集中突击。", "Cepeda et al., 2006"),
    ("必要难度", "回忆稍微吃力时，记忆增益最大；\n太容易＝间隔太短，答不出＝间隔太长。", "Bjork, 2011"),
]
for i, (t, d, cite) in enumerate(items):
    x = 0.72 + i * 4.0
    rect(s, x, 2.15, 3.72, 3.35, fill=WHITE, line=LINE)
    rect(s, x, 2.15, 3.72, 0.07, fill=BRAND, radius=0)
    text(s, x + 0.3, 2.45, 3.1, 0.55, t, size=16, bold=True)
    text(s, x + 0.3, 3.15, 3.1, 1.4, d, size=11.5, color=SUB, spacing=1.5)
    text(s, x + 0.3, 4.95, 3.1, 0.3, cite, size=9.5, color=MUTED)
text(s, 0.72, 5.85, 11.9, 0.9,
     "所以卡片必须是「一个问题 + 一个答案」；\n"
     "「一段正文 + 已读按钮」在认知科学上等于没复习。",
     size=15, bold=True, spacing=1.4)
footer(s, 17)

# =====================================================================
# 18 对比
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "差异化", "和现成工具比，我们多做了什么", "不是功能堆叠，是把断掉的那一段接上")
data = [
    ("能力", "Anki", "Notion AI", "ChatGPT", "温故"),
    ("自动从原文制卡", "✕ 手工", "✕", "✕", "✓"),
    ("对话式检索知识库", "✕", "部分", "✕ 无沉淀", "✓"),
    ("间隔重复调度", "✓ 强", "✕", "✕", "✓"),
    ("数据在自己机器上", "✓", "✕", "✕", "✓"),
    ("开箱即用成本", "中", "订阅", "订阅", "单机免费"),
]
x0, y0 = 0.72, 2.05
col_w = [3.0, 2.2, 2.2, 2.3, 2.2]
row_h = 0.72
for r, row in enumerate(data):
    x = x0
    for c, cell in enumerate(row):
        fill = SOFT if r == 0 else (RGBColor(0xEE, 0xF3, 0xFF) if c == 4 else WHITE)
        rect(s, x, y0 + r * row_h, col_w[c], row_h, fill=fill, line=LINE, radius=0.03)
        color = BRAND_DARK if r == 0 else (BRAND if c == 4 else INK)
        bold = (r == 0) or (c == 4)
        size = 11.5 if c else 12
        text(s, x + 0.16, y0 + r * row_h + 0.22, col_w[c] - 0.3, 0.35, cell, size=size, bold=bold, color=color)
        x += col_w[c]
footer(s, 18)

# =====================================================================
# 19 商业化与规模化
# =====================================================================
s = prs.slides.add_slide(BLANK)
header(s, "商业化与规模化", "先做「一个人的学习闭环」，再谈规模", "可行性建立在两件事上：成本可控、迁移成本低")
cols = [
    ("谁会用", ["考研 / 四六级 / 职业考证", "自学编程与转行人群", "需要长期积累的从业者"],
     "共同点：内容自己产，复习没人管"),
    ("怎么收费", ["免费版：200 张卡 + 每月 50 次 AI", "会员版：9.9 元/月，AI 不设限", "团队版：按席位，共享语料库"],
     "先卖「省时间」，不卖「AI」"),
    ("成本在哪", ["抽取一次 ≈ 2k 输入 + 500 输出", "三层控制：摘要先行／按需展开／5 轮上限", "单机 SQLite 支撑到万级条目"],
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
path = ["单机版（现在）", "PostgreSQL + 对象存储", "多租户 SaaS", "按学科做垂直模板"]
for i, p in enumerate(path):
    x = 0.72 + i * 3.02
    rect(s, x, 6.02, 2.78, 0.62, fill=SOFT, line=LINE)
    text(s, x + 0.12, 6.19, 2.55, 0.3, p, size=10.5, bold=True, color=BRAND_DARK, align=PP_ALIGN.CENTER)
    if i < 3:
        text(s, x + 2.8, 6.13, 0.24, 0.35, "›", size=15, bold=True, color=RGBColor(0xC7, 0xCE, 0xD9))
footer(s, 19)

# =====================================================================
# 20 收尾
# =====================================================================
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, W, H, fill=BRAND_DARK, radius=0)
rect(s, 0, 0, 0.16, H, fill=BRAND, radius=0)
text(s, 1.05, 1.15, 10, 0.4, "现在能用的", size=12, bold=True, color=RGBColor(0x93, 0xC5, 0xFD))
text(s, 1.05, 1.55, 11, 0.7, "已经跑在线上，不是原型", size=32, bold=True, color=WHITE)
text(s, 1.05, 2.35, 10.8, 1.0,
     "上传 → 抽取 → 确认 → 入库 → 复习 → 调度，全链路可用；"
     "7 个工具、5 轮循环、多用户隔离、单机部署。",
     size=14, color=RGBColor(0xCB, 0xD5, 0xE1), spacing=1.5)
text(s, 1.05, 3.35, 6, 0.4, "下一步", size=12, bold=True, color=RGBColor(0x93, 0xC5, 0xFD))
nxt = ["SM-2 自适应调度替换固定阶梯", "导出 Anki .apkg，白嫖成熟复习体验", "移动端「每日一题」推送"]
yy = 3.75
for n in nxt:
    text(s, 1.05, yy, 8.5, 0.35, "·  " + n, size=13, color=RGBColor(0xE2, 0xE8, 0xF0))
    yy += 0.46
text(s, 1.05, 5.55, 11, 0.55, "让每一份笔记，都变成明天会被问到的问题。", size=22, bold=True, color=WHITE)
rect(s, 1.05, 6.35, 5.4, 0.02, fill=RGBColor(0x33, 0x41, 0x55), radius=0)
text(s, 1.05, 6.5, 8, 0.3, "演示   http://47.242.7.45    账号 demonstration / 12345678",
     size=12, color=RGBColor(0x93, 0xC5, 0xFD))
text(s, 9.3, 6.9, 3.4, 0.3, "谢谢", size=12, color=RGBColor(0x64, 0x74, 0x8B), align=PP_ALIGN.RIGHT)

prs.save(OUT)
print("saved:", OUT, "slides:", len(prs.slides))
