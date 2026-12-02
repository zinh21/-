import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                Table, TableStyle, Image, PageBreak)

# ── 폰트 설정 (환경에 맞게 경로 수정) ──
FONT_PATH = "C:/Windows/Fonts/malgun.ttf"   # 맥: "/System/Library/Fonts/AppleSDGothicNeo.ttc"
pdfmetrics.registerFont(TTFont("KR", FONT_PATH))

import matplotlib.font_manager as fm
fm.fontManager.addfont(FONT_PATH)
plt.rcParams["font.family"] = fm.FontProperties(fname=FONT_PATH).get_name()
plt.rcParams["axes.unicode_minus"] = False

# ── 함수 정의 ──
def f(t):
    return 20 + 40 * t - 5 * t ** 2

# ── 그래프 생성 ──
t = np.linspace(0, 4, 200)
plt.figure(figsize=(5, 3.2))
plt.plot(t, f(t), color="royalblue", linewidth=2)
pts = [0, 1, 2, 3, 4]
plt.scatter(pts, [f(x) for x in pts], color="red", zorder=3)
for x in pts:
    plt.annotate(str(f(x)), (x, f(x)), textcoords="offset points",
                 xytext=(0, 7), ha="center", fontsize=8)
plt.xlabel("학습 시간(시간)")
plt.ylabel("이해도(점)")
plt.title("학습 시간에 따른 이해도 변화")
plt.ylim(15, 110)
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("graph.png", dpi=200)
plt.close()

# ── 스타일 ──
title = ParagraphStyle("title", fontName="KR", fontSize=16, leading=22, spaceAfter=4)
sub = ParagraphStyle("sub", fontName="KR", fontSize=9, leading=13,
                     textColor=colors.grey, spaceAfter=8)
head = ParagraphStyle("head", fontName="KR", fontSize=12, leading=18,
                      spaceBefore=10, spaceAfter=4, textColor=colors.HexColor("#1F3A93"))
body = ParagraphStyle("body", fontName="KR", fontSize=10, leading=16, spaceAfter=3)

def P(text, style=body):
    return Paragraph(text, style)

story = []

# ══════════ 1쪽 ══════════
story += [
    P("미적분Ⅰ 수행평가 과정 보고서", title),
    P("탐구 주제: 초등학생의 학습 이해도 변화와 교사의 효과적인 보충 지도 시점 분석", sub),

    P("문제", head),
    P("초등학생이 새로운 수학 개념을 학습할 때 학습 시간이 늘어나면 이해도도 계속 높아질까? "
      "또 학습 시간이 길어질수록 이해도가 향상되는 속도에는 어떤 변화가 나타날까? "
      "교사는 학생의 학습 상태를 파악해 적절한 시점에 보충 설명이나 추가 학습을 제공해야 한다. "
      "학습 시간에 따른 이해도 변화를 함수로 나타내고 미분과 적분으로 분석해 보고자 한다."),

    P("문제 풀이에 필요한 개념 &amp; 아이디어", head),
    P("[개념]"),
    P("• 함수의 극한: 학습 시간이 특정 값에 가까워질 때 이해도 함수가 가까워지는 값을 알아보는 개념이다."),
    P("• 함수의 연속: 함수의 그래프가 끊어지지 않고 자연스럽게 이어지는 성질이다."),
    P("• 미분: 순간변화율을 구해 학습 이해도가 향상되는 속도를 분석하는 개념이다."),
    P("• 적분: 변화율을 누적하여 일정 시간 동안의 전체 이해도 증가량을 구하는 개념이다."),
    P("[핵심 아이디어]"),
    P("학습 시간에 따른 이해도를 이차함수로 나타내고, 도함수로 이해도 향상 속도를 분석한다. "
      "정적분으로 일정 시간 동안 증가한 이해도의 총량을 구해 학생에게 적절한 보충 지도 시점을 생각한다."),

    P("문제 풀이", head),
    P("학습 시간 t(시간)에 따른 이해도를 f(t)(점)라고 하고, 다음과 같은 이차함수를 설정한다."),
    P("<b>f(t) = 20 + 40t − 5t²  (0 ≤ t ≤ 4)</b>"),
    P("처음 이해도는 20점이며, 학습 시간이 증가할수록 이해도는 높아진다. 다만 시간이 지날수록 증가 속도는 "
      "느려지는 가상의 모델이다. f′(4)=0이고 f(4)=100(만점)이므로 정의역을 0≤t≤4로 설정하였다."),

    P("1. 함수의 극한과 연속", head),
    P("lim(t→4) f(t) = 20 + 40×4 − 5×4² = 20 + 160 − 80 = 100이다. "
      "따라서 학습 시간이 4시간에 가까워질 때 이해도는 100점에 가까워진다. "
      "이 함수는 다항함수이므로 0≤t≤4에서 연속이다."),

    P("2. 미분을 통한 학습 향상 속도", head),
    P("f′(t) = 40 − 10t이다. f′(t)는 학습 시간에 따른 이해도의 순간변화율이다. "
      "t가 0에서 4까지 증가하면 도함숫값은 40에서 0으로 감소하므로, "
      "학습 시간이 지날수록 이해도 향상 속도가 느려진다."),

    P("3. 적분을 통한 누적 학습 효과", head),
    P("처음부터 3시간까지 증가한 이해도의 총량은 도함수를 정적분하여 구한다."),
    P("∫₀³ (40 − 10t) dt = [40t − 5t²]₀³ = 120 − 45 = 75"),
    P("따라서 3시간 동안 이해도는 75점 증가한다. 처음 이해도가 20점이므로 3시간 후 이해도는 95점이다."),
    PageBreak(),
]

# ══════════ 2쪽 ══════════
tbl_data = [["학습 시간(시간)", "이해도(점)"]] + [[str(x), str(f(x))] for x in pts]
tbl = Table(tbl_data, colWidths=[45 * mm, 45 * mm])
tbl.setStyle(TableStyle([
    ("FONTNAME", (0, 0), (-1, -1), "KR"),
    ("FONTSIZE", (0, 0), (-1, -1), 10),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EEF9")),
    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
]))

story += [
    P("미적분Ⅰ 수행평가 과정 보고서 (2쪽)", title),
    P("탐구 주제: 초등학생의 학습 이해도 변화와 교사의 효과적인 보충 지도 시점 분석", sub),

    P("관심 분야 (진로 흥미) 설정 및 이유", head),
    P("초등교사를 희망하기 때문에 학생들의 학습 과정과 이해도 변화에 관심이 있다. "
      "초등학생은 개인마다 학습 속도와 이해하는 방식이 다르므로 교사는 학생의 학습 상태를 파악하고 "
      "적절한 교육 방법을 선택해야 한다. 이에 학습 시간에 따른 이해도 변화를 미적분으로 분석하여 "
      "효과적인 수업과 보충 지도의 방향을 탐구하고자 이 주제를 선정하였다."),

    P("융합 탐구 과정 및 내용", head),
    P("학생의 학습 이해도는 학습 시간이 늘어날수록 높아지지만, 이해도가 향상되는 속도는 점차 감소한다고 "
      "가정하였다. 이를 수학적으로 표현하기 위해 f(t)=20+40t−5t² (0≤t≤4)라는 이차함수를 설정하였다. "
      "처음 이해도는 20점이며, 4시간 후에는 100점에 도달하는 모델이다."),
    P("<b>도함수를 이용한 학습 향상 속도 분석</b>"),
    P("f′(t)=40−10t이다. 처음에는 f′(0)=40점/시간이고, 3시간 후에는 f′(3)=10점/시간, "
      "4시간 후에는 f′(4)=0점/시간이다. 따라서 학습 초기보다 3시간 후의 이해도 향상 속도가 느려진다."),
    P("<b>학습 효과가 시간당 5점이 되는 시점</b>"),
    P("40−10t=5 → 10t=35 → t=3.5이다. 따라서 학습을 시작한 지 3.5시간이 지나면 "
      "이해도 향상 속도는 시간당 5점이 된다."),
    P("이를 교육에 적용하면 교사는 무조건 학습 시간을 늘리기보다 학생의 이해도 향상 속도가 느려지는 "
      "시점에 새로운 설명 방식이나 복습 활동을 제공하는 것이 효과적일 수 있다."),

    P("그래프, 표", head),
    tbl,
    Spacer(1, 6),
    Image("graph.png", width=110 * mm, height=70 * mm),

    P("결론 및 알게 된 점", head),
    P("이번 탐구를 통해 미적분은 교육 분야에서도 활용될 수 있다는 것을 알게 되었다. 미분으로 학습 이해도가 "
      "향상되는 속도를 분석하고, 적분으로 일정 시간 동안 증가한 이해도의 총량을 구할 수 있었다. "
      "특히 이해도 향상 속도가 40점/시간에서 0점/시간까지 감소한다는 점이 인상적이었다. "
      "이를 통해 초등교사는 학생 개개인의 이해도와 학습 속도를 파악하고 적절한 시점에 복습이나 "
      "보충 설명을 제공하는 것이 중요하다고 생각했다."),

    P("추가 탐구 계획", head),
    P("이번 탐구에서는 모든 학생이 같은 학습 이해도 변화 함수를 따른다고 가정하였다. 하지만 실제로는 "
      "학생마다 학습 속도와 이해하는 방식이 다를 수 있다. 앞으로는 학생마다 서로 다른 함수를 적용해 "
      "이해도 변화를 비교하고, 설명 중심 수업과 반복 연습 중심 수업의 학습 효과 차이를 탐구하고 싶다."),
]

doc = SimpleDocTemplate("수행평가_수정본.pdf", pagesize=A4,
                        leftMargin=18 * mm, rightMargin=18 * mm,
                        topMargin=15 * mm, bottomMargin=15 * mm)
doc.build(story)
print("수행평가_수정본.pdf 생성 완료!")
