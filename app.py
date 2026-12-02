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

# ── 폰트 찾기 (서버/내 컴퓨터 모두 대응) ──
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


def fmt(x):
    return f"{x:g}"


def build_pdf(c, b, k, t1, rate):
    """f(t) = c + b*t - k*t^2 로 PDF(bytes)를 만든다."""
    def f(t):
        return c + b * t - k * t ** 2

    T = b / (2 * k)                  # f'(T) = 0 이 되는 시점
    fT = f(T)
    t_rate = (b - rate) / (2 * k)    # f'(t) = rate 가 되는 시점
    area = b * t1 - k * t1 ** 2      # ∫0^t1 (b - 2kt) dt
    func_str = f"{fmt(c)} + {fmt(b)}t − {fmt(k)}t²"
    deriv_str = f"{fmt(b)} − {fmt(2 * k)}t"

    # 표에 쓸 점들
    pts = [float(x) for x in range(0, int(T) + 1)]
    if abs(pts[-1] - T) > 1e-9:
        pts.append(T)

    # 그래프
    t = np.linspace(0, T, 200)
    fig = plt.figure(figsize=(5, 3.2))
    plt.plot(t, f(t), color="royalblue", linewidth=2)
    plt.scatter(pts, [f(x) for x in pts], color="red", zorder=3)
    for x in pts:
        plt.annotate(fmt(round(f(x), 2)), (x, f(x)), textcoords="offset points",
                     xytext=(0, 7), ha="center", fontsize=8)
    plt.xlabel("학습 시간(시간)")
    plt.ylabel("이해도(점)")
    plt.title("학습 시간에 따른 이해도 변화")
    plt.ylim(c - 5, fT + 10)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    img_buf = io.BytesIO()
    plt.savefig(img_buf, format="png", dpi=200)
    plt.close(fig)
    img_buf.seek(0)

    # 스타일
    title = ParagraphStyle("title", fontName="KR", fontSize=16, leading=22, spaceAfter=4)
    sub = ParagraphStyle("sub", fontName="KR", fontSize=9, leading=13,
                         textColor=colors.grey, spaceAfter=8)
    head = ParagraphStyle("head", fontName="KR", fontSize=12, leading=18, spaceBefore=10,
                          spaceAfter=4, textColor=colors.HexColor("#1F3A93"))
    body = ParagraphStyle("body", fontName="KR", fontSize=10, leading=16, spaceAfter=3)

    def P(text, style=body):
        return Paragraph(text, style)

    topic = "탐구 주제: 초등학생의 학습 이해도 변화와 교사의 효과적인 보충 지도 시점 분석"

    story = [
        P("미적분Ⅰ 수행평가 과정 보고서", title),
        P(topic, sub),
        P("문제", head),
        P("초등학생이 새로운 수학 개념을 학습할 때 학습 시간이 늘어나면 이해도도 계속 높아질까? "
          "또 학습 시간이 길어질수록 이해도가 향상되는 속도에는 어떤 변화가 나타날까? "
          "학습 시간에 따른 이해도 변화를 함수로 나타내고 미분과 적분으로 분석해 보고자 한다."),
        P("문제 풀이에 필요한 개념 &amp; 아이디어", head),
        P("[개념]"),
        P("• 함수의 극한: 학습 시간이 특정 값에 가까워질 때 이해도 함수가 가까워지는 값"),
        P("• 함수의 연속: 함수의 그래프가 끊어지지 않고 이어지는 성질"),
        P("• 미분: 순간변화율을 구해 학습 이해도가 향상되는 속도를 분석하는 개념"),
        P("• 적분: 변화율을 누적하여 일정 시간 동안의 전체 이해도 증가량을 구하는 개념"),
        P("[핵심 아이디어]"),
        P("학습 시간에 따른 이해도를 이차함수로 나타내고, 도함수로 향상 속도를, "
          "정적분으로 증가한 이해도의 총량을 구해 보충 지도 시점을 생각한다."),
        P("문제 풀이", head),
        P(f"<b>f(t) = {func_str}  (0 ≤ t ≤ {fmt(T)})</b>"),
        P(f"처음 이해도는 {fmt(c)}점이다. f′({fmt(T)}) = 0이고 f({fmt(T)}) = {fmt(fT)}이므로 "
          f"정의역을 0 ≤ t ≤ {fmt(T)}로 설정하였다."),
        P("1. 함수의 극한과 연속", head),
        P(f"lim(t→{fmt(T)}) f(t) = {fmt(fT)}이다. 다항함수이므로 구간에서 연속이다."),
        P("2. 미분을 통한 학습 향상 속도", head),
        P(f"f′(t) = {deriv_str}이다. t가 0에서 {fmt(T)}까지 증가하면 도함숫값은 "
          f"{fmt(b)}에서 0으로 감소하므로 이해도 향상 속도가 점점 느려진다."),
        P("3. 적분을 통한 누적 학습 효과", head),
        P(f"∫₀^{fmt(t1)} ({deriv_str}) dt = [{fmt(b)}t − {fmt(k)}t²] = {fmt(round(area, 4))}"),
        P(f"{fmt(t1)}시간 동안 이해도는 {fmt(round(area, 4))}점 증가하고, "
          f"그때의 이해도는 {fmt(round(f(t1), 4))}점이다."),
        PageBreak(),
    ]

    tbl_data = [["학습 시간(시간)", "이해도(점)"]] + \
               [[fmt(round(x, 2)), fmt(round(f(x), 2))] for x in pts]
    tbl = Table(tbl_data, colWidths=[45 * mm, 45 * mm])
    tbl.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), "KR"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EEF9")),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
    ]))

    rate_text = (f"f′(t) = {fmt(rate)}에서 t = {fmt(round(t_rate, 4))}이다."
                 if 0 <= t_rate <= T else
                 f"f′(t) = {fmt(rate)}이 되는 시점은 정의역 밖이다.")

    story += [
        P("미적분Ⅰ 수행평가 과정 보고서 (2쪽)", title),
        P(topic, sub),
        P("관심 분야 (진로 흥미) 설정 및 이유", head),
        P("초등교사를 희망하기 때문에 학생들의 학습 과정과 이해도 변화에 관심이 있다. "
          "학습 시간에 따른 이해도 변화를 미적분으로 분석하여 효과적인 수업과 보충 지도의 "
          "방향을 탐구하고자 이 주제를 선정하였다."),
        P("융합 탐구 과정 및 내용", head),
        P(f"f(t) = {func_str} (0 ≤ t ≤ {fmt(T)})로 이해도 변화를 모델링하였다."),
        P("<b>도함수를 이용한 학습 향상 속도 분석</b>"),
        P(f"f′(0) = {fmt(b)}점/시간, f′({fmt(t1)}) = {fmt(round(b - 2 * k * t1, 4))}점/시간, "
          f"f′({fmt(T)}) = 0점/시간이다."),
        P(f"<b>학습 효과가 시간당 {fmt(rate)}점이 되는 시점</b>"),
        P(rate_text),
        P("교사는 무조건 학습 시간을 늘리기보다 향상 속도가 느려지는 시점에 새로운 설명 방식이나 "
          "복습 활동을 제공하는 것이 효과적일 수 있다."),
        P("그래프, 표", head),
        tbl,
        Spacer(1, 6),
        Image(img_buf, width=110 * mm, height=70 * mm),
        P("결론 및 알게 된 점", head),
        P("미분으로 이해도 향상 속도를, 적분으로 증가한 이해도의 총량을 구할 수 있었다. "
          f"향상 속도가 {fmt(b)}점/시간에서 0점/시간까지 감소한다는 점이 인상적이었다."),
        P("추가 탐구 계획", head),
        P("학생마다 서로 다른 함수를 적용해 이해도 변화를 비교하고, 설명 중심 수업과 "
          "반복 연습 중심 수업의 학습 효과 차이를 탐구하고 싶다."),
    ]

    out = io.BytesIO()
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=15 * mm, bottomMargin=15 * mm)
    doc.build(story)
    return out.getvalue(), T, fT


# ── Streamlit 화면 ──
st.title("📘 미적분Ⅰ 수행평가 PDF 생성기")
st.write("이차함수 f(t) = c + bt − kt² 로 학습 이해도 변화를 분석합니다.")

col1, col2, col3 = st.columns(3)
c = col1.number_input("처음 이해도 c", value=20.0, step=1.0)
b = col2.number_input("b (t의 계수)", value=40.0, min_value=1.0, step=1.0)
k = col3.number_input("k (t²의 계수 크기)", value=5.0, min_value=0.1, step=0.5)

T = b / (2 * k)
st.info(f"f′(t) = 0이 되는 시점 T = {T:g}시간 → 정의역은 0 ≤ t ≤ {T:g}")

t1 = st.slider("적분 구간의 끝 (시간)", 0.5, float(T), min(3.0, float(T)), 0.5)
rate = st.number_input("향상 속도를 확인할 값 (점/시간)", value=5.0, step=1.0)

if c + b ** 2 / (4 * k) > 100:
    st.warning("최대 이해도가 100점을 넘습니다. 계수를 다시 확인해 보세요.")

if st.button("PDF 만들기"):
    pdf_bytes, T, fT = build_pdf(c, b, k, t1, rate)
    st.success(f"완성! T = {T:g}시간일 때 이해도 {fT:g}점")
    st.download_button("📥 PDF 다운로드", data=pdf_bytes,
                       file_name="수행평가_수정본.pdf", mime="application/pdf")
