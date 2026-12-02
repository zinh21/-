import io
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import numpy as np
import streamlit as st
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                Table, TableStyle, Image, PageBreak)

# ── 폰트 ──
FONT_CANDIDATES = [
    "fonts/NanumGothic.ttf",
    "/usr/share/fonts/truetype/nanum/NanumGothic.ttf",
    "C:/Windows/Fonts/malgun.ttf",
]
FONT_PATH = next((p for p in FONT_CANDIDATES if os.path.exists(p)), None)
if FONT_PATH is None:
    st.error("한글 폰트를 찾을 수 없습니다. packages.txt에 fonts-nanum을 추가했는지 확인하세요.")
    st.stop()

pdfmetrics.registerFont(TTFont("KR", FONT_PATH))
fm.fontManager.addfont(FONT_PATH)
plt.rcParams["font.family"] = fm.FontProperties(fname=FONT_PATH).get_name()
plt.rcParams["axes.unicode_minus"] = False

# ══════════════════════════════════════════
# 원문 고정 문장 (숫자 자리만 {} 로 비워 둠)
# ══════════════════════════════════════════
TOPIC = "탐구 주제: 초등학생의 학습 이해도 변화와 교사의 효과적인 보충 지도 시점 분석"

TEXT_PROBLEM = (
    "초등학생이 새로운 수학 개념을 학습할 때 학습 시간이 늘어나면 이해도도 계속 높아질까? "
    "또 학습 시간이 길어질수록 이해도가 향상되는 속도에는 어떤 변화가 나타날까? "
    "교사는 학생의 학습 상태를 파악해 적절한 시점에 보충 설명이나 추가 학습을 제공해야 한다. "
    "학습 시간에 따른 이해도 변화를 함수로 나타내고 미분과 적분으로 분석해 보고자 한다."
)

TEXT_CONCEPTS = [
    "• 함수의 극한: 학습 시간이 특정 값에 가까워질 때 이해도 함수가 가까워지는 값을 알아보는 개념이다.",
    "• 함수의 연속: 함수의 그래프가 끊어지지 않고 자연스럽게 이어지는 성질이다.",
    "• 미분: 순간변화율을 구해 학습 이해도가 향상되는 속도를 분석하는 개념이다.",
    "• 적분: 변화율을 누적하여 일정 시간 동안의 전체 이해도 증가량을 구하는 개념이다.",
]

TEXT_IDEA = (
    "학습 시간에 따른 이해도를 이차함수로 나타내고, 도함수로 이해도 향상 속도를 분석한다. "
    "정적분으로 일정 시간 동안 증가한 이해도의 총량을 구해 학생에게 적절한 보충 지도 시점을 생각한다."
)

TEXT_SOLVE_INTRO = "학습 시간 t(시간)에 따른 이해도를 f(t)(점)라고 하고, 다음과 같은 이차함수를 설정한다."

TEXT_SETUP = (
    "처음 이해도는 {c}점이며, 학습 시간이 증가할수록 이해도는 높아진다. "
    "다만 시간이 지날수록 증가 속도는 느려지는 가상의 모델이다."
)

TEXT_LIMIT = (
    "lim (t→{T}) f(t) = {c} + {b}×{T} − {k}×{T}² = {fT}이다. "
    "따라서 학습 시간이 {T}시간에 가까워질 때 이해도는 {fT}점에 가까워진다. "
    "이 함수는 다항함수이므로 0≤t≤{T}에서 연속이다."
)

TEXT_DERIV = (
    "f′(t) = {deriv}이다. f′(t)는 학습 시간에 따른 이해도의 순간변화율이다. "
    "t가 0에서 {T}까지 증가하면 도함숫값은 {b}에서 0으로 감소하므로, "
    "학습 시간이 지날수록 이해도 향상 속도가 느려진다."
)

TEXT_INTEG = "처음부터 {t1}시간까지 증가한 이해도의 총량은 도함수를 정적분하여 구한다."
TEXT_INTEG_EQ = (
    "∫<sub>0</sub><super>{t1}</super> ({deriv}) dt = "
    "[{b}t − {k}t²]<sub>0</sub><super>{t1}</super> = {bt1} − {kt1} = {area}"
)
TEXT_INTEG_RESULT = (
    "따라서 {t1}시간 동안 이해도는 {area}점 증가한다. "
    "처음 이해도가 {c}점이므로 {t1}시간 후 이해도는 {ft1}점이다."
)

TEXT_INTEREST = (
    "초등교사를 희망하기 때문에 학생들의 학습 과정과 이해도 변화에 관심이 있다. "
    "초등학생은 개인마다 학습 속도와 이해하는 방식이 다르므로 교사는 학생의 학습 상태를 파악하고 "
    "적절한 교육 방법을 선택해야 한다. 이에 학습 시간에 따른 이해도 변화를 미적분으로 분석하여 "
    "효과적인 수업과 보충 지도의 방향을 탐구하고자 이 주제를 선정하였다."
)

TEXT_FUSION_1 = (
    "학생의 학습 이해도는 학습 시간이 늘어날수록 높아지지만, 이해도가 향상되는 속도는 점차 감소한다고 "
    "가정하였다. 이를 수학적으로 표현하기 위해 f(t)={func} (0≤t≤{T})라는 이차함수를 설정하였다. "
    "처음 이해도는 {c}점이며, {T}시간 후에는 {fT}점에 도달하는 모델이다."
)
TEXT_FUSION_2 = (
    "f′(t)={deriv}이다. 처음에는 f′(0)={b}점/시간이고, {t1}시간 후에는 f′({t1})={d1}점/시간이다. "
    "따라서 학습 초기보다 {t1}시간 후의 이해도 향상 속도가 느려진다."
)
TEXT_FUSION_3 = (
    "{deriv}={rate} → {k2}t={bm} → t={t_rate}이다. "
    "따라서 학습을 시작한 지 {t_rate}시간이 지나면 이해도 향상 속도는 시간당 {rate}점이 된다."
)
TEXT_FUSION_4 = (
    "이를 교육에 적용하면 교사는 무조건 학습 시간을 늘리기보다 학생의 이해도 향상 속도가 "
    "느려지는 시점에 새로운 설명 방식이나 복습 활동을 제공하는 것이 효과적일 수 있다."
)

TEXT_CONCLUSION = (
    "이번 탐구를 통해 미적분은 교육 분야에서도 활용될 수 있다는 것을 알게 되었다. "
    "미분으로 학습 이해도가 향상되는 속도를 분석하고, 적분으로 일정 시간 동안 증가한 이해도의 "
    "총량을 구할 수 있었다. 특히 학습 시간이 길어질수록 이해도 향상 속도가 감소한다는 점이 "
    "인상적이었다. 이를 통해 초등교사는 학생 개개인의 이해도와 학습 속도를 파악하고 적절한 시점에 "
    "복습이나 보충 설명을 제공하는 것이 중요하다고 생각했다."
)

TEXT_FUTURE = (
    "이번 탐구에서는 모든 학생이 같은 학습 이해도 변화 함수를 따른다고 가정하였다. 하지만 실제로는 "
    "학생마다 학습 속도와 이해하는 방식이 다를 수 있다. 앞으로는 학생마다 서로 다른 함수를 적용해 "
    "이해도 변화를 비교하고, 설명 중심 수업과 반복 연습 중심 수업의 학습 효과 차이를 탐구하고 싶다."
)


def fmt(x):
    return f"{round(x, 4):g}"


def build_pdf(c, b, k, t1, rate):
    def f(t):
        return c + b * t - k * t ** 2

    T = b / (2 * k)                 # f'(T) = 0
    fT = f(T)
    t_rate = (b - rate) / (2 * k)   # f'(t) = rate
    area = b * t1 - k * t1 ** 2

    vals = dict(
        c=fmt(c), b=fmt(b), k=fmt(k), k2=fmt(2 * k), T=fmt(T), fT=fmt(fT),
        t1=fmt(t1), area=fmt(area), ft1=fmt(f(t1)), d1=fmt(b - 2 * k * t1),
        bt1=fmt(b * t1), kt1=fmt(k * t1 ** 2),
        rate=fmt(rate), bm=fmt(b - rate), t_rate=fmt(t_rate),
        func=f"{fmt(c)}+{fmt(b)}t−{fmt(k)}t²",
        deriv=f"{fmt(b)}−{fmt(2 * k)}t",
    )

    def V(s):
        return s.format(**vals)

    # 표에 쓸 점
    pts = [float(x) for x in range(0, int(T) + 1)]
    if abs(pts[-1] - T) > 1e-9:
        pts.append(T)

    # 그래프
    t = np.linspace(0, T, 200)
    fig = plt.figure(figsize=(5, 3))
    plt.plot(t, f(t), color="royalblue", linewidth=2, marker="o", markevery=[
        int(round(x / T * 199)) for x in pts])
    plt.xlabel("학습 시간(시간)")
    plt.ylabel("이해도(점)")
    plt.title("학습 시간에 따른 이해도 변화")
    plt.xticks(pts)
    plt.ylim(c, fT + 5)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    img_buf = io.BytesIO()
    plt.savefig(img_buf, format="png", dpi=200)
    plt.close(fig)
    img_buf.seek(0)

    # ── 스타일 ──
    small = ParagraphStyle("small", fontName="KR", fontSize=8, leading=11, textColor=colors.grey)
    title = ParagraphStyle("title", fontName="KR", fontSize=15, leading=20, spaceAfter=2)
    topic_s = ParagraphStyle("topic", fontName="KR", fontSize=9.5, leading=14, spaceAfter=6)
    label = ParagraphStyle("label", fontName="KR", fontSize=9, leading=13,
                           textColor=colors.HexColor("#1F3A93"))
    body = ParagraphStyle("body", fontName="KR", fontSize=9, leading=13.5, spaceAfter=2)

    def P(text, style=body):
        return Paragraph(text, style)

    def page_header(model_no, page_no):
        return [
            P(f"학교 수행평가 양식 순서 · 이차함수 모델 {model_no}", small),
            P("미적분Ⅰ 수행평가 과정 보고서", title),
            P(f"학교 양식의 항목 순서에 맞춘 옮겨 적기용 정리본 · {page_no}쪽", small),
            Spacer(1, 2),
            P(TOPIC, topic_s),
        ]

    def form_table(rows):
        data = [[P(lab, label), cells] for lab, cells in rows]
        tb = Table(data, colWidths=[28 * mm, 146 * mm])
        tb.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EEF2FA")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ]))
        return tb

    # ══════ 1쪽 ══════
    story = page_header(1, 1)
    story.append(form_table([
        ("문제", [P(TEXT_PROBLEM)]),
        ("문제 풀이에<br/>필요한 개념<br/>&amp; 아이디어",
         [P("[개념]")] + [P(x) for x in TEXT_CONCEPTS] +
         [P("[핵심 아이디어]"), P(TEXT_IDEA)]),
        ("문제 풀이", [
            P(TEXT_SOLVE_INTRO),
            P(V("<b>f(t) = {func} (0 ≤ t ≤ {T})</b>")),
            P(V(TEXT_SETUP)),
            P("<b>1. 함수의 극한과 연속</b>"),
            P(V(TEXT_LIMIT)),
            P("<b>2. 미분을 통한 학습 향상 속도</b>"),
            P(V(TEXT_DERIV)),
            P("<b>3. 적분을 통한 누적 학습 효과</b>"),
            P(V(TEXT_INTEG)),
            P(V(TEXT_INTEG_EQ)),
            P(V(TEXT_INTEG_RESULT)),
        ]),
    ]))
    story.append(PageBreak())

    # ══════ 2쪽 ══════
    tbl_data = [["학습 시간(시간)", "이해도(점)"]] + \
               [[fmt(x), fmt(f(x))] for x in pts]
    tbl = Table(tbl_data, colWidths=[28 * mm, 22 * mm])
    tbl.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "KR"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EEF9")),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
    ]))
    graph_row = Table([[tbl, Image(img_buf, width=80 * mm, height=48 * mm)]],
                      colWidths=[56 * mm, 86 * mm])
    graph_row.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))

    story += page_header(2, 2)
    story.append(form_table([
        ("관심 분야<br/>(진로 흥미)<br/>설정 및 이유", [P(TEXT_INTEREST)]),
        ("융합 탐구<br/>과정 및 내용", [
            P(V(TEXT_FUSION_1)),
            P("<b>도함수를 이용한 학습 향상 속도 분석</b>"),
            P(V(TEXT_FUSION_2)),
            P(V("<b>학습 효과가 시간당 {rate}점이 되는 시점</b>")),
            P(V(TEXT_FUSION_3)),
            P(TEXT_FUSION_4),
        ]),
        ("그래프, 표", [graph_row]),
        ("결론 및<br/>알게 된 점", [P(TEXT_CONCLUSION)]),
        ("추가 탐구<br/>계획", [P(TEXT_FUTURE)]),
    ]))

    out = io.BytesIO()
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=12 * mm, bottomMargin=12 * mm)
    doc.build(story)
    return out.getvalue(), T, fT


# ── Streamlit 화면 ──
st.title("📘 미적분Ⅰ 수행평가 PDF 생성기")
st.write("원문 문장은 그대로 두고 숫자만 f(t) = c + bt − kt² 에 맞춰 바꿉니다.")

col1, col2, col3 = st.columns(3)
c = col1.number_input("처음 이해도 c", value=20.0, step=1.0)
b = col2.number_input("b (t의 계수)", value=40.0, min_value=1.0, step=1.0)
k = col3.number_input("k (t²의 계수 크기)", value=5.0, min_value=0.1, step=0.5)

T = b / (2 * k)
st.info(f"f′(t) = 0이 되는 시점 T = {T:g}시간 → 정의역은 0 ≤ t ≤ {T:g}")

t1 = st.slider("적분·도함수 확인 시점 (시간)", 0.5, float(T), min(3.0, float(T)), 0.5)
rate = st.number_input("향상 속도를 확인할 값 (점/시간)", value=5.0, step=1.0)

if c + b ** 2 / (4 * k) > 100:
    st.warning("최대 이해도가 100점을 넘습니다. 계수를 다시 확인해 보세요.")

if st.button("PDF 만들기"):
    pdf_bytes, T, fT = build_pdf(c, b, k, t1, rate)
    st.success(f"완성! T = {T:g}시간일 때 이해도 {fT:g}점")
    st.download_button("📥 PDF 다운로드", data=pdf_bytes,
                       file_name="수행평가_수정본.pdf", mime="application/pdf")
