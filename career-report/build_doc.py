# -*- coding: utf-8 -*-
import re
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

SERIF = "Noto Serif CJK SC"
SANS = "Noto Sans CJK SC"
MAIN = RGBColor(0x1F, 0x4E, 0x79)
GRAY = RGBColor(0x59, 0x59, 0x59)
LIGHT = RGBColor(0x80, 0x80, 0x80)


def set_run(run, font=SERIF, size=10.5, bold=False, color=None):
    run.font.name = font
    run.font.size = Pt(size)
    run.bold = bold
    if color is not None:
        run.font.color.rgb = color
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font)


def body(doc, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.first_line_indent = Pt(21)
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = 1.45
    pf.space_before = Pt(0)
    pf.space_after = Pt(4)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    set_run(p.add_run(text), SERIF, 10.5)
    return p


def h1(doc, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(14)
    pf.space_after = Pt(6)
    pf.keep_with_next = True
    set_run(p.add_run(text), SANS, 13, True, MAIN)
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "3")
    bottom.set(qn("w:color"), "1F4E79")
    pbdr.append(bottom)
    pPr.append(pbdr)
    return p


def figure(doc, path, width_cm, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=Cm(width_cm))
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.space_after = Pt(10)
    set_run(c.add_run(caption), SANS, 9, False, LIGHT)


doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.2)
sec.bottom_margin = Cm(2.2)
sec.left_margin = Cm(2.5)
sec.right_margin = Cm(2.5)

# 标题
t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
t.paragraph_format.space_before = Pt(6)
t.paragraph_format.space_after = Pt(2)
set_run(t.add_run("生涯发展报告"), SANS, 21, True, MAIN)

st = doc.add_paragraph()
st.alignment = WD_ALIGN_PARAGRAPH.CENTER
st.paragraph_format.space_after = Pt(4)
set_run(st.add_run("从“会调用”到“能落地”——一名软件工程学生的 AI 应用开发成长路径"), SERIF, 11.5, False, GRAY)

meta = doc.add_paragraph()
meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
meta.paragraph_format.space_after = Pt(14)
set_run(meta.add_run("学院：＿＿＿＿＿　专业：软件工程　年级：2025 级　姓名：＿＿＿　学号：＿＿＿＿＿"), SANS, 9, False, LIGHT)

h1(doc, "一、职业目标：我要成为什么样的人")

body(doc, "我的职业目标，是成为一名 AI 应用开发工程师，方向为垂类智能体，长期立足长三角。")
body(doc, "我是典型的“动手型”学习者：能从日常需求里发现值得做的事，对“做出来的东西真的有人用”有强烈满足感。能力上以 Java 后端为主——熟悉 Spring Boot、MyBatis 与关系型数据库设计，能独立完成 Vue 3 前端，也能直接调用大模型接口并约束其结构化输出。短板同样清楚：民办本科出身、算法基础薄弱、尚无企业实习经历。")
body(doc, "行业判断来自多个渠道：我逐条拆解了招聘平台的相关岗位 JD，对照了行业报告与从业者的说法，也在学科竞赛中实际做了一遍。判断是——大模型能力正在快速商品化，“会调 API”不再稀缺；真正稀缺的，是能把模型能力落到具体业务、并解决成本、可靠性、数据隔离等工程问题的人。国家“人工智能+”行动与产业数字化转型，需求正集中在应用层，这正是我可以切入的位置。")
body(doc, "目标不是一次定下来的，而是排除出来的。我曾认真考虑并逐一放弃：嵌入式与单片机，兴趣匹配但学习方式与我冲突；游戏开发，岗位少、技术栈不通用，只留作爱好；纯数据库开发，岗位在收缩、重复性高；电气、自动化与交通运输，岗位高度依赖院校出身与地域，与我要在长三角发展的规划直接冲突。最终，AI 应用开发是唯一同时满足兴趣匹配、能力可迁移、地域可行与成长空间的方向。")

h1(doc, "二、学习实践行动：差距、计划与成果")

body(doc, "对照目标岗位的能力模型，我从六个维度做了自评（图 1）。差距最大的是算法与数据结构、工程规范与协作、行业认知——而这三项恰好最需要时间积累，也最不能突击。")

body(doc, "据此我制定了四阶段计划（图 2）：2026 年 11 月至 12 月打地基，算法每日一题、补齐计算机基础、完成一次笔试摸底；期末阶段课业优先，但算法不断线；2027 年寒假集中产出，把已有项目打磨成可展示的作品，并手写一个小型基础组件；开学后进入投递准备。时间配比为算法 30%、计算机基础 35%、项目 35%。")

figure(doc, "/workspace/career-report/img/fig2_radar.png", 10.6, "图 1　目标岗位能力要求与当前自评对比（自评，10 分制）")
figure(doc, "/workspace/career-report/img/fig3_plan.png", 15.6, "图 2　四阶段学习实践路线")

body(doc, "资源上，我使用了学校的专业课程与实验室、就业指导中心的资源，也用竞赛平台、开源社区和学长内推，补齐学校给不了的部分。还有一个现实条件：家人常驻上海，异地实习的住宿成本因此大幅降低，“去长三角实习”从愿望变成了可执行的计划。")

body(doc, "过程中我克服了几个真实的困难。其一是学习方式：我曾因被动听课效率低而误判自己“不适合做技术”，后来改为“先做出来、再补原理”，效率明显提升。其二是学历短板：我不回避它，应对方式是把重心放在笔试与可验证的作品上——笔试是招聘流程中唯一不带学历滤镜的环节。其三是单人开发的低效：我与室友组成两人小组，分工协作、互相评审。其四是情绪内耗：我曾反复纠结是否转专业，最后用排除法和数据把决策一次做完，把注意力收回到“本周能让哪个功能跑起来”。")

body(doc, "阶段性成果有三项：独立完成个人知识库系统并部署上线，支持 md / jsonl 文档导入、AI 星级筛选、AI 自动打标与复习卡生成，后端为 Spring Boot 4 + MyBatis + SQLite，前端为 Vue 3 + Vite，共 5 张数据表、9 个 REST 接口、约 2700 行自研代码；复习调度采用固定阶梯（1/2/4/7/15/30/60 天）与三档自评，AI 出题失败时兜底降级、已有卡片不重复生成，保证系统可用；并以此作品参加 AI Agent 应用创新大赛。")

h1(doc, "三、优化改进：三次真实的调整")

body(doc, "第一次是目标收敛。我最初想做实时爬虫式的情报聚合系统，评估后发现秒级抓取会逼出 7×24 常驻进程、反爬与频控，复杂度翻三倍而收益为零，于是改为定时批量；再往后发现“采集”并不是真正的瓶颈，“留存与复习”才是，于是把重心从情报聚合收敛到知识沉淀与复习闭环。")
body(doc, "第二次是技术删减。我曾计划引入 MySQL、Redis、向量库与微服务，后来用“删掉它，项目会死吗”逐条检验，最终只留下 SQLite——个人数据在千条量级，单文件数据库足够用，还省掉了一整套运维。这让我第一次真正理解“技术选型要匹配规模”。")
body(doc, "第三次是方向排除（图 3）。嵌入式、游戏开发、纯数据库、电气、自动化、交通运输，逐一评估、逐一放弃，最终锁定 AI 应用开发。")
figure(doc, "/workspace/career-report/img/fig1_timeline.png", 15.6, "图 3　职业方向的探索与收敛（2026.07—2026.11）")

body(doc, "反思下来，我前期花在写方案上的时间远多于写代码，得到的是“虚假的进度感”。此后我给自己定了一条规则：每周必须有一个可运行的产物。这是我这一年最重要的改变。")

body(doc, "后续我会以暑期实习的结果作为下一轮调整的依据：进展顺利，就沿应用开发路线继续深耕；若不理想，则启动“考取上海高校研究生”的第二路径，用学历与项目双线提升竞争力。")

out = "/workspace/career-report/report.docx"
doc.save(out)

# 字数统计（不含空白与标点符号外的字符，按中文习惯统计）
texts = []
for p in doc.paragraphs:
    texts.append(p.text)
full = "".join(texts)
no_space = re.sub(r"\s", "", full)
cn = len(re.findall(r"[\u4e00-\u9fff]", full))
print("总字符(含标点,不含空白):", len(no_space))
print("中文字数:", cn)
print("saved:", out)
