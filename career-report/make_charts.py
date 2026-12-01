# -*- coding: utf-8 -*-
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import date
import numpy as np
import os

os.makedirs("/workspace/career-report/img", exist_ok=True)

plt.rcParams["font.sans-serif"] = ["Noto Sans CJK SC", "Noto Sans CJK JP", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

C_MAIN = "#1F4E79"
C_ACC = "#C0504D"
C_GRAY = "#9E9E9E"
C_LIGHT = "#DCE6F1"

# ---------------- 图1：职业方向探索与收敛 ----------------
fig, ax = plt.subplots(figsize=(11.2, 3.4))
ax.set_xlim(-0.95, 6.0)
ax.set_ylim(-1.55, 1.55)
ax.axis("off")

ax.plot([-0.25, 5.25], [0, 0], color=C_LIGHT, lw=7, solid_capstyle="round", zorder=1)

events = [
    ("2026.07", "嵌入式 / 单片机", "兴趣匹配，但学习方式冲突", False),
    ("2026.08", "工业软件 · 游戏开发", "岗位少、技术栈不通用", False),
    ("2026.09", "纯数据库开发", "DBA 收缩、重复性高", False),
    ("2026.10", "全栈 + AI 应用（初定）", "智慧校园问答项目启动", True),
    ("2026.11", "电气 / 自动化 / 交通运输", "地域与院校出身双重受限", False),
    ("2026.11", "AI 应用开发（锁定）", "兴趣·能力·地域·成长 四项匹配", True),
]

for i, (t, name, why, keep) in enumerate(events):
    color = C_MAIN if keep else C_GRAY
    ax.scatter(i, 0, s=210, color=color, zorder=3, edgecolor="white", linewidth=2)
    ax.text(i, 0.17, t, ha="center", va="bottom", fontsize=9, color="#555555")
    up = (i % 2 == 0)
    y_name = 0.52 if up else -0.52
    y_why = 0.88 if up else -0.88
    va = "bottom" if up else "top"
    ax.plot([i, i], [0.14 if up else -0.14, y_name - (0.05 if up else -0.05)],
            color=color, lw=1, ls=":", zorder=2)
    ax.text(i, y_name, name, ha="center", va=va, fontsize=10.5,
            color=color, fontweight="bold" if keep else "normal")
    ax.text(i, y_why, why, ha="center", va=va, fontsize=8.6, color="#666666")

plt.tight_layout()
plt.savefig("/workspace/career-report/img/fig1_timeline.png", dpi=220, bbox_inches="tight")
plt.close()

# ---------------- 图2：能力差距雷达图 ----------------
labels = ["工程实现能力", "计算机基础", "算法与数据结构", "AI 应用开发", "工程规范与协作", "行业与岗位认知"]
current = [7.5, 5.5, 3.5, 6.5, 4.5, 4.0]
target = [9.0, 8.5, 8.0, 9.0, 8.0, 8.0]

angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
current += current[:1]
target += target[:1]
angles += angles[:1]

fig, ax = plt.subplots(figsize=(5.9, 6.0), subplot_kw=dict(polar=True))
ax.set_theta_offset(np.pi / 2)
ax.set_theta_direction(-1)
ax.set_ylim(0, 10)
ax.set_yticks([2, 4, 6, 8, 10])
ax.set_yticklabels(["2", "4", "6", "8", "10"], fontsize=7.5, color="#999999")
ax.set_xticks(angles[:-1])
ax.set_xticklabels(labels, fontsize=10)
ax.tick_params(axis="x", pad=16)
ax.grid(color="#DDDDDD", lw=0.8)
ax.spines["polar"].set_color("#DDDDDD")

ax.plot(angles, target, color=C_ACC, lw=1.8, ls="--", label="目标岗位要求（大四秋招）")
ax.fill(angles, target, color=C_ACC, alpha=0.10)
ax.plot(angles, current, color=C_MAIN, lw=2.0, label="当前自评（大二上）")
ax.fill(angles, current, color=C_MAIN, alpha=0.20)

ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.30), ncol=1, fontsize=9.5, frameon=False)
plt.tight_layout(rect=[0, 0.06, 1, 1])
plt.savefig("/workspace/career-report/img/fig2_radar.png", dpi=220, bbox_inches="tight")
plt.close()

# ---------------- 图3：四阶段行动路线 ----------------
tasks = [
    ("打地基：算法 · 计算机基础 · 笔试摸底", date(2026, 11, 15), date(2027, 3, 15)),
    ("项目作品化 + 手写小型组件", date(2027, 1, 15), date(2027, 3, 1)),
    ("简历 / 讲解稿 / 暑期实习投递", date(2027, 3, 1), date(2027, 5, 31)),
    ("暑期实习（长三角）", date(2027, 7, 1), date(2027, 8, 31)),
    ("大三：课程 + 项目深耕 + 日常实习", date(2027, 9, 1), date(2028, 6, 30)),
    ("秋招冲刺", date(2028, 9, 1), date(2028, 11, 30)),
]

fig, ax = plt.subplots(figsize=(11.2, 3.6))
for i, (name, s, e) in enumerate(tasks):
    y = len(tasks) - 1 - i
    ax.barh(y, (e - s).days, left=s, height=0.52,
            color=C_MAIN if i % 2 == 0 else "#4A7EAF", alpha=0.9, edgecolor="none")
    ax.text(s, y + 0.38, name, va="bottom", ha="left", fontsize=9.2, color="#333333")

ax.set_yticks([])
ax.set_xlim(date(2026, 11, 1), date(2029, 1, 1))
ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 7]))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y.%m"))
ax.tick_params(axis="x", labelsize=9, colors="#555555")
for spine in ["top", "right", "left"]:
    ax.spines[spine].set_visible(False)
ax.spines["bottom"].set_color("#CCCCCC")
ax.grid(axis="x", color="#EEEEEE", lw=0.8)
ax.set_axisbelow(True)

plt.tight_layout()
plt.savefig("/workspace/career-report/img/fig3_plan.png", dpi=220, bbox_inches="tight")
plt.close()

print("charts done")
