# -*- coding: utf-8 -*-
"""
평균적인 삶은 왜 평균 이하로 느껴지는가?
객관적 중산층과 주관적 중산층의 격차 — 시각화 대시보드
Design: Minimalist Monochrome  ·  Data: class_gap.db (가금복 · 의식가치관 · KGSS)
"""
import os, html
import sqlite3
import numpy as np
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from content import DOC  # 웹사이트_내용_구상안_0614_F.docx 원문 그대로

# ----------------------------------------------------------------------------
# 0. PAGE CONFIG
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="평균적인 삶은 왜 평균 이하로 느껴지는가",
    page_icon="▮",
    layout="wide",
    initial_sidebar_state="expanded",
)

DB_PATH = os.path.join(os.path.dirname(__file__), "class_gap.db")

# ----------------------------------------------------------------------------
# 1. MONOCHROME PALETTE
# ----------------------------------------------------------------------------
BLACK = "#000000"
WHITE = "#FFFFFF"
INK1, INK2, INK3, INK4 = "#111111", "#555555", "#8a8a8a", "#c9c9c9"
GRID = "#E5E5E5"
GRAYRAMP = [INK1, INK2, INK3, INK4]          # 4-category grayscale ramp
CHART_FONT = '"Pretendard","Apple SD Gothic Neo",sans-serif'

# ----------------------------------------------------------------------------
# 2. GLOBAL CSS  —  Minimalist Monochrome
# ----------------------------------------------------------------------------
st.markdown("""
<style>
@import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard.css');

:root{
  --bg:#FFFFFF; --fg:#000000; --muted:#F5F5F5; --mut-fg:#525252;
  --bd:#000000; --bd-light:#E5E5E5;
  --font:'Pretendard','Apple SD Gothic Neo',sans-serif;
}

/* ---- base ---- */
html, body, [class*="css"], .stApp, input, textarea, button{
  font-family:var(--font) !important; color:var(--fg); font-style:normal !important;
}
.stApp{
  background-color:var(--bg);
}
.stApp::before{
  content:""; position:fixed; inset:0; pointer-events:none; z-index:0; background:var(--bg);
  background-image:repeating-linear-gradient(0deg,transparent,transparent 3px,rgba(0,0,0,.013) 3px,rgba(0,0,0,.013) 4px);
}
.block-container{ max-width:1180px; padding-top:2.2rem; padding-bottom:6rem; position:relative; z-index:1; }

/* ---- kill all radius / shadows / italics ---- */
*{ border-radius:0 !important; box-shadow:none !important; }
i, em{ font-style:normal !important; }

/* ---- typography ---- */
h1,h2,h3,h4{ font-family:var(--font); letter-spacing:-.02em; color:#000; line-height:1.12; font-weight:800; }
p, li, .stMarkdown{ font-family:var(--font); }

/* ---- horizontal rules ---- */
hr{ border:none; border-top:4px solid #000; margin:2.4rem 0; }

/* ---- sidebar ---- */
[data-testid="stSidebar"]{ background:#fff; border-right:3px solid #000; }
[data-testid="stSidebar"] .block-container{ padding-top:1.6rem; }
[data-testid="stSidebar"] *{ color:#000; }

/* sidebar radio -> editorial nav list */
[data-testid="stSidebar"] div[role="radiogroup"]{ gap:0 !important; }
[data-testid="stSidebar"] div[role="radiogroup"] label{
  width:100%; margin:0 !important; padding:.7rem .2rem; border-top:1px solid #000;
  font-size:.84rem; letter-spacing:.01em; font-weight:600; cursor:pointer;
  transition:background .1s,color .1s;
}
[data-testid="stSidebar"] div[role="radiogroup"] label:last-child{ border-bottom:1px solid #000; }
[data-testid="stSidebar"] div[role="radiogroup"] label:hover{ background:#000; color:#fff; }
[data-testid="stSidebar"] div[role="radiogroup"] label:hover *{ color:#fff; }
[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child{ display:none; }
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked){ background:#000; }
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) *{ color:#fff !important; }

/* hide default streamlit chrome */
#MainMenu, header, footer{ visibility:hidden; }
[data-testid="stToolbar"]{ display:none; }

/* plotly chart frame */
[data-testid="stPlotlyChart"]{ border:1px solid #000; background:#fff; padding:4px; }

/* SQL panel — force white text on black so code is always visible */
.sqlbox, .sqlbox *{ color:#FFFFFF !important; }
.sqlbox pre, .sqlbox code{ color:#FFFFFF !important; background:#000 !important; }
</style>
""", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# 3. DATA LAYER  (class_gap.db 원본 그대로 사용)
# ----------------------------------------------------------------------------
@st.cache_resource
def get_conn():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

@st.cache_data(show_spinner=False)
def run(sql: str) -> pd.DataFrame:
    return pd.read_sql_query(sql, get_conn())

# ----------------------------------------------------------------------------
# 4. UI COMPONENTS (monochrome HTML primitives)
# ----------------------------------------------------------------------------
def page_header(name):
    st.markdown(
        f"<div style='border-bottom:4px solid #000;padding-bottom:.6rem;margin-bottom:1.6rem;'>"
        f"<h1 style='font-size:2.7rem;margin:0;font-weight:800;'>{name}</h1></div>",
        unsafe_allow_html=True)

def body(text, size="1.06rem"):
    st.markdown(
        f"<div style='font-size:{size};line-height:1.85;color:#111;max-width:860px;"
        f"margin-bottom:1rem;'>{html.escape(text)}</div>", unsafe_allow_html=True)

def sql_panel(query, note=None):
    # SQL 코드는 항상 흰색 글씨(검정 배경)로 표시 — 가시성 보장
    esc = html.escape(query.strip())
    notehtml = (f"<div style='font-size:.86rem;color:#dcdcdc;border-top:1px solid #444;"
                f"padding:.7rem .9rem;line-height:1.6;'>{html.escape(note)}</div>"
                if note else "")
    st.markdown(
        "<div class='sqlbox' style='border:1px solid #000;background:#000;'>"
        "<div style='font-size:.72rem;letter-spacing:.18em;color:#fff;font-weight:700;"
        "padding:.6rem .9rem;border-bottom:1px solid #444;'>SQL · class_gap.db</div>"
        f"<pre style='margin:0;padding:.9rem;color:#FFFFFF;background:#000;"
        f"font-size:.74rem;line-height:1.62;white-space:pre;overflow-x:auto;'>{esc}</pre>"
        f"{notehtml}</div>", unsafe_allow_html=True)

def finding_box(texts):
    inner = "".join(
        f"<div style='font-size:1.02rem;line-height:1.8;color:#111;"
        f"margin-bottom:{'0' if i == len(texts)-1 else '.7rem'};'>{html.escape(t)}</div>"
        for i, t in enumerate(texts))
    st.markdown(
        f"<div style='border-left:4px solid #000;padding:.3rem 0 .3rem 1.2rem;"
        f"margin:1.3rem 0 .4rem;'>{inner}</div>", unsafe_allow_html=True)

def analysis_head(title):
    st.markdown(
        f"<div style='border-top:2px solid #000;padding-top:1rem;margin-top:2.4rem;'>"
        f"<h3 style='font-size:1.5rem;margin:0;font-weight:800;'>{html.escape(title)}</h3>"
        f"</div>", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# 5. PLOTLY MONOCHROME THEME
# ----------------------------------------------------------------------------
def style(fig, h=420, ylab="", xlab="", legend=False):
    fig.update_layout(
        template=None, height=h,
        paper_bgcolor=WHITE, plot_bgcolor=WHITE,
        font=dict(family=CHART_FONT, color=BLACK, size=14),
        margin=dict(l=64, r=28, t=30, b=52),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0,
                    font=dict(family=CHART_FONT, size=12),
                    bgcolor="rgba(0,0,0,0)"),
        hoverlabel=dict(font=dict(family=CHART_FONT), bgcolor=BLACK,
                        font_color=WHITE, bordercolor=BLACK),
    )
    fig.update_xaxes(title=dict(text=xlab, font=dict(size=12, color="#555")),
                     showline=True, linecolor=BLACK, linewidth=1.4, mirror=True,
                     ticks="outside", tickcolor=BLACK, gridcolor=GRID, zeroline=False)
    fig.update_yaxes(title=dict(text=ylab, font=dict(size=12, color="#555")),
                     showline=True, linecolor=BLACK, linewidth=1.4, mirror=True,
                     ticks="outside", tickcolor=BLACK, gridcolor=GRID, zeroline=False)
    return fig

PCFG = {"displayModeBar": False, "responsive": True}
QLAB = ["1분위", "2분위", "3분위", "4분위", "5분위"]

# ============================================================================
#  SQL STRINGS  (the exact queries run against class_gap.db)
# ============================================================================
SQL_11 = """SELECT 소득5분위, 가정의경제수준,
       SUM(가중치) * 1.0 / SUM(SUM(가중치))
            OVER (PARTITION BY 소득5분위) AS ratio
FROM   uisik
WHERE  소득5분위 IS NOT NULL
  AND  가정의경제수준 BETWEEN 1 AND 5
GROUP BY 소득5분위, 가정의경제수준
ORDER BY 소득5분위, 가정의경제수준;"""

SQL_12 = """SELECT g.소득5분위, g.객관중산층비율,
       k.주관계층평균, k.kgss중산층비율
FROM ( SELECT 소득5분위,
              SUM(가중치*객관적중산층)/SUM(가중치) AS 객관중산층비율
       FROM gageum WHERE 소득5분위 BETWEEN 1 AND 5
       GROUP BY 소득5분위 ) g
JOIN ( SELECT 소득5분위,
              SUM(가중치*주관적계층)/SUM(가중치)   AS 주관계층평균,
              SUM(가중치*주관적중산층)/SUM(가중치) AS kgss중산층비율
       FROM kgss WHERE 소득5분위 BETWEEN 1 AND 5
              AND 주관적계층 IS NOT NULL
       GROUP BY 소득5분위 ) k
  ON g.소득5분위 = k.소득5분위
ORDER BY g.소득5분위;"""

SQL_21 = """SELECT 점유형태,
       SUM(가중치*주관적중산층)/SUM(가중치) AS 중산층비율,
       COUNT(*) AS n
FROM   uisik
WHERE  점유형태 IS NOT NULL AND 주관적중산층 IN (0,1)
GROUP BY 점유형태
ORDER BY 중산층비율 DESC;"""

SQL_22 = """SELECT 소득5분위, 점유형태,
       SUM(가중치*주관적중산층)/SUM(가중치) AS 중산층비율,
       COUNT(*) AS n
FROM   uisik
WHERE  점유형태 IS NOT NULL
  AND  소득5분위 BETWEEN 1 AND 5
  AND  주관적중산층 IN (0,1)
GROUP BY 소득5분위, 점유형태
ORDER BY 소득5분위, 점유형태;"""

SQL_23 = """SELECT g.소득5분위, g.부채자산비율, u.중산층비율
FROM ( SELECT 소득5분위,
              SUM(가중치*부채)/SUM(가중치*자산) AS 부채자산비율
       FROM gageum WHERE 소득5분위 BETWEEN 1 AND 5
       GROUP BY 소득5분위 ) g
JOIN ( SELECT 소득5분위,
              SUM(가중치*주관적중산층)/SUM(가중치) AS 중산층비율
       FROM uisik WHERE 소득5분위 BETWEEN 1 AND 5
              AND 주관적중산층 IN (0,1)
       GROUP BY 소득5분위 ) u
  ON g.소득5분위 = u.소득5분위
ORDER BY g.소득5분위;
/* 3분위 결합지표: 가금복(자산·부채) × 의식가치관(주관·만족도) */"""

SQL_24 = """SELECT 가구원수,
       SUM(가중치*주관적중산층)/SUM(가중치) AS 중산층비율,
       SUM(가중치*주관적계층)/SUM(가중치)   AS 계층평균,
       COUNT(*) AS n
FROM   kgss
WHERE  가구원수 IS NOT NULL AND 주관적중산층 IN (0,1)
GROUP BY 가구원수
ORDER BY 가구원수;
-- 소득 통제 회귀: logit( 주관적중산층 ~ 가구월소득(100만) + 가구원수 )
-- 가구원수 OR=1.191 (1.039–1.366) · 소득 OR=1.054 (1.009–1.102) · N=1,151"""

SQL_25 = """-- 원자료(개인 단위)를 비가중으로 로드 → Python(statsmodels) 로지스틱 회귀
SELECT 주관적중산층, 수입구간, 연령, 학력, 점유형태
FROM   uisik;
-- logit( 주관적중산층 ~ 수입구간 + C(연령) + C(학력) + C(점유형태) )
-- 기준범주: 학력=중졸이하, 점유형태=자가, 연령=최저그룹 · N=5,794"""

SQL_27 = """SELECT 종교,
       SUM(가중치*주관적중산층)/SUM(가중치) AS 중산층비율,
       COUNT(*) AS n
FROM   kgss
WHERE  종교 IS NOT NULL AND 종교 <> '기타' AND 주관적중산층 IN (0,1)
GROUP BY 종교 ORDER BY 중산층비율 DESC;
-- 신앙심: 동일 구조 · GROUP BY 신앙심 (0=없음 ~ 3=강함)
-- 소득 통제 후 종교 OR(기준=종교없음): 개신교 0.696* · 불교 1.104 · 천주교 1.100 · N=1,138"""

SQL_31 = """SELECT 주관적중산층,
       SUM(가중치*행복)/SUM(가중치)       AS 행복,
       SUM(가중치*삶의만족)/SUM(가중치)   AS 삶의만족,
       SUM(가중치*소득재산만족)/SUM(가중치) AS 소득재산만족,
       COUNT(*) AS n
FROM   uisik
WHERE  소득5분위 = 3 AND 주관적중산층 IN (0,1)
GROUP BY 주관적중산층
ORDER BY 주관적중산층;
/* 막대=가중평균 · 오차막대=비가중 95% CI · 주석=Cohen's d */"""

SQL_33 = """SELECT g.소득5분위, g.순자산_가중평균,
       u.중산층비율, u.행복_가중평균
FROM ( SELECT 소득5분위,
              SUM(가중치*순자산)/SUM(가중치) AS 순자산_가중평균
       FROM gageum WHERE 소득5분위 BETWEEN 1 AND 5
       GROUP BY 소득5분위 ) g
JOIN ( SELECT 소득5분위,
              SUM(가중치*주관적중산층)/SUM(가중치) AS 중산층비율,
              SUM(가중치*행복)/SUM(가중치)         AS 행복_가중평균
       FROM uisik WHERE 소득5분위 BETWEEN 1 AND 5
              AND 주관적중산층 IN (0,1)
       GROUP BY 소득5분위 ) u
  ON g.소득5분위 = u.소득5분위
ORDER BY g.소득5분위;"""

# ============================================================================
#  CHART BUILDERS  (시각화는 워드 부록을 따름 · 모노크롬 스타일 유지)
# ============================================================================
def chart_11():
    df = run(SQL_11)
    piv = df.pivot(index="소득5분위", columns="가정의경제수준", values="ratio").fillna(0) * 100
    cols = [1, 2, 3, 4, 5]
    labels = {1: "상", 2: "중상", 3: "중", 4: "중하", 5: "하"}
    z = piv[cols].values
    fig = go.Figure(go.Heatmap(
        z=z, x=[labels[c] for c in cols], y=QLAB,
        colorscale=[[0, WHITE], [1, INK1]], zmin=0, zmax=60,
        xgap=2, ygap=2,
        colorbar=dict(title="비율(%)", outlinecolor=BLACK, outlinewidth=1,
                      tickfont=dict(family=CHART_FONT), thickness=12, len=.85),
        hovertemplate="%{y} · %{x}<br>%{z:.1f}%<extra></extra>"))
    for i, q in enumerate(QLAB):
        for j, c in enumerate(cols):
            v = z[i, j]
            fig.add_annotation(x=labels[c], y=q, text=f"{v:.1f}", showarrow=False,
                               font=dict(family=CHART_FONT, size=12,
                                         color=WHITE if v > 32 else BLACK))
    return style(fig, h=430, ylab="소득 5분위", xlab="가정의 경제수준 인식")


def chart_12():
    df = run(SQL_12)
    df["객관중산층비율"] *= 100
    fig = go.Figure()
    fig.add_trace(go.Bar(x=QLAB, y=df["객관중산층비율"], name="객관 중산층 비율(%)",
                         marker=dict(color=INK4, line=dict(color=BLACK, width=1.4)),
                         hovertemplate="%{x}<br>객관 중산층 %{y:.1f}%<extra></extra>"))
    fig.add_trace(go.Scatter(x=QLAB, y=df["주관계층평균"], name="KGSS 주관 계층평균 (1~10)",
                             yaxis="y2", mode="lines+markers",
                             line=dict(color=BLACK, width=2.4),
                             marker=dict(color=BLACK, size=9, symbol="diamond"),
                             hovertemplate="%{x}<br>주관 계층평균 %{y:.2f}<extra></extra>"))
    style(fig, h=440, ylab="객관 중산층 비율 (%)", legend=True)
    fig.update_layout(yaxis2=dict(title=dict(text="주관 계층평균 (1~10)",
                                             font=dict(size=12, color="#555")),
                                  overlaying="y", side="right", range=[1, 10],
                                  showline=True, linecolor=BLACK, linewidth=1.4,
                                  ticks="outside", tickcolor=BLACK))
    fig.update_yaxes(range=[0, 100])
    return fig


def chart_21():
    df = run(SQL_21)
    order = ["자가", "전세", "월세", "기타"]
    df = df.set_index("점유형태").reindex(order).reset_index()
    df["중산층비율"] *= 100
    fig = go.Figure(go.Bar(
        x=df["점유형태"], y=df["중산층비율"],
        marker=dict(color=GRAYRAMP, line=dict(color=BLACK, width=1.6)),
        text=[f"{v:.1f}%" for v in df["중산층비율"]], textposition="outside",
        textfont=dict(family=CHART_FONT, size=14, color=BLACK),
        hovertemplate="%{x}<br>%{y:.1f}%<extra></extra>"))
    style(fig, h=430, ylab="주관적 중산층 비율 (%)", xlab="점유형태")
    fig.update_yaxes(range=[0, 58])
    return fig


def chart_22():
    df = run(SQL_22)
    df["중산층비율"] *= 100
    piv = df.pivot(index="소득5분위", columns="점유형태", values="중산층비율").fillna(0)
    fig = go.Figure()
    for c, col in zip(["자가", "전세", "월세", "기타"], GRAYRAMP):
        if c in piv.columns:
            fig.add_trace(go.Bar(name=c, x=QLAB, y=piv[c],
                                 marker=dict(color=col, line=dict(color=BLACK, width=1.2)),
                                 hovertemplate=f"%{{x}} · {c}<br>%{{y:.1f}}%<extra></extra>"))
    style(fig, h=440, ylab="주관적 중산층 비율 (%)", xlab="소득 5분위", legend=True)
    fig.update_layout(barmode="group", bargap=0.28, bargroupgap=0.06)
    return fig


def chart_23():
    df = run(SQL_23)
    df["부채자산비율"] *= 100
    df["중산층비율"] *= 100
    fig = go.Figure()
    fig.add_trace(go.Bar(x=QLAB, y=df["부채자산비율"], name="부채/자산 비율 (%)",
                         marker=dict(color=INK3, line=dict(color=BLACK, width=1.4)),
                         text=[f"{v:.1f}" for v in df["부채자산비율"]],
                         textposition="outside", textfont=dict(family=CHART_FONT, color=BLACK),
                         hovertemplate="%{x}<br>부채/자산 %{y:.1f}%<extra></extra>"))
    fig.add_trace(go.Scatter(x=QLAB, y=df["중산층비율"], name="주관적 중산층 비율 (%)",
                             yaxis="y2", mode="lines+markers",
                             line=dict(color=BLACK, width=2.4),
                             marker=dict(color=BLACK, size=9, symbol="diamond"),
                             hovertemplate="%{x}<br>중산층 %{y:.1f}%<extra></extra>"))
    style(fig, h=440, ylab="부채/자산 비율 (%)", xlab="소득 5분위", legend=True)
    fig.update_yaxes(range=[0, 24])
    fig.update_layout(yaxis2=dict(title=dict(text="주관적 중산층 비율 (%)",
                                             font=dict(size=12, color="#555")),
                                  overlaying="y", side="right", range=[0, 60],
                                  showline=True, linecolor=BLACK, linewidth=1.4,
                                  ticks="outside", tickcolor=BLACK))
    return fig


def chart_24():
    """가구원수별 — 이중축(막대: 중산층 비율 / 선: 주관 계층평균)."""
    df = run(SQL_24)
    df = df[df["가구원수"].between(1, 5)].copy()
    df["중산층비율"] *= 100
    x = [f"{int(v)}인" for v in df["가구원수"]]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=x, y=df["중산층비율"], name="주관 중산층 비율 (%)",
                         marker=dict(color=INK3, line=dict(color=BLACK, width=1.4)),
                         text=[f"{v:.1f}%" for v in df["중산층비율"]],
                         textposition="outside", textfont=dict(family=CHART_FONT, color=BLACK),
                         hovertemplate="%{x}<br>중산층 %{y:.1f}%<extra></extra>"))
    fig.add_trace(go.Scatter(x=x, y=df["계층평균"], name="주관 계층 평균 (1~10)",
                             yaxis="y2", mode="lines+markers",
                             line=dict(color=BLACK, width=2.4),
                             marker=dict(color=BLACK, size=9, symbol="diamond"),
                             hovertemplate="%{x}<br>계층평균 %{y:.2f}<extra></extra>"))
    style(fig, h=440, ylab="주관 중산층 비율 (%)", xlab="가구원수", legend=True)
    fig.update_yaxes(range=[0, 80])
    fig.update_layout(yaxis2=dict(title=dict(text="주관 계층 평균 (1~10)",
                                             font=dict(size=12, color="#555")),
                                  overlaying="y", side="right", range=[1, 10],
                                  showline=True, linecolor=BLACK, linewidth=1.4,
                                  ticks="outside", tickcolor=BLACK))
    return fig


def _logit_uisik():
    import statsmodels.formula.api as smf
    d = run("SELECT 주관적중산층,수입구간,연령,학력,점유형태 FROM uisik").dropna()
    d["연령"] = d["연령"].astype(int).astype(str)
    edu = {1: "중졸이하", 2: "고졸", 3: "대재/대졸", 4: "대학원졸"}
    d["학력"] = pd.Categorical(d["학력"].map(edu),
                              categories=["중졸이하", "고졸", "대재/대졸", "대학원졸"])
    d["점유형태"] = pd.Categorical(d["점유형태"], categories=["자가", "전세", "월세", "기타"])
    m = smf.logit("주관적중산층 ~ 수입구간 + C(연령) + C(학력) + C(점유형태)", d).fit(disp=0)
    ci = m.conf_int()
    out = pd.DataFrame({"OR": np.exp(m.params), "lo": np.exp(ci[0]), "hi": np.exp(ci[1]),
                        "p": m.pvalues}).drop("Intercept")
    rename = {"수입구간": "소득 (구간 1↑)", "C(연령)[T.3]": "연령 [그룹3]",
              "C(연령)[T.4]": "연령 [그룹4]", "C(연령)[T.5]": "연령 [그룹5]",
              "C(학력)[T.고졸]": "학력 [고졸]", "C(학력)[T.대재/대졸]": "학력 [대재/대졸]",
              "C(학력)[T.대학원졸]": "학력 [대학원졸]", "C(점유형태)[T.전세]": "점유 [전세]",
              "C(점유형태)[T.월세]": "점유 [월세]", "C(점유형태)[T.기타]": "점유 [기타]"}
    out.index = [rename.get(i, i) for i in out.index]
    return out


def forest(out):
    out = out.iloc[::-1]
    fig = go.Figure()
    fig.add_vline(x=1, line=dict(color=INK3, width=1.4, dash="dot"))
    fig.add_trace(go.Scatter(
        x=out["OR"], y=out.index, mode="markers",
        error_x=dict(type="data", symmetric=False,
                     array=out["hi"] - out["OR"], arrayminus=out["OR"] - out["lo"],
                     color=BLACK, thickness=1.6, width=6),
        marker=dict(color=BLACK, size=11, symbol="square",
                    line=dict(color=BLACK, width=1)),
        hovertemplate="%{y}<br>OR=%{x:.3f}<extra></extra>"))
    style(fig, h=max(360, 46 * len(out)), xlab="오즈비 (OR · 로그 스케일 · OR=1 기준선)")
    lo, hi = out["lo"].min(), out["hi"].max()
    cand = [0.25, 0.3, 0.4, 0.5, 0.7, 0.8, 1.0, 1.2, 1.5, 2.0, 2.5, 3.0, 4.0]
    tv = [t for t in cand if lo * 0.9 <= t <= hi * 1.1] or [0.5, 1.0, 2.0]
    if 1.0 not in tv:
        tv = sorted(tv + [1.0])
    fig.update_xaxes(type="log", tickmode="array", tickvals=tv,
                     ticktext=[f"{t:g}" for t in tv],
                     range=[np.log10(lo * 0.82), np.log10(hi * 1.18)],
                     minor=dict(ticks="", showgrid=False))
    fig.update_yaxes(automargin=True)
    return fig


def chart_27():
    """종교별 · 신앙심별 — 단순 막대 두 개를 나란히(부록 2.7)."""
    df_rel = run("SELECT 종교, SUM(가중치*주관적중산층)/SUM(가중치)*100 AS 중산층비율, "
                 "COUNT(*) AS n FROM kgss WHERE 종교 IS NOT NULL AND 종교 <> '기타' "
                 "AND 주관적중산층 IN (0,1) GROUP BY 종교 ORDER BY 중산층비율 DESC")
    df_fa = run("SELECT 신앙심, SUM(가중치*주관적중산층)/SUM(가중치)*100 AS 중산층비율, "
                "COUNT(*) AS n FROM kgss WHERE 신앙심 IS NOT NULL AND 주관적중산층 IN (0,1) "
                "GROUP BY 신앙심 ORDER BY 신앙심")
    df_fa["라벨"] = df_fa["신앙심"].map({0: "없음", 1: "약함", 2: "보통", 3: "강함"})

    fig = make_subplots(rows=1, cols=2, horizontal_spacing=0.12,
                        subplot_titles=("종교별", "신앙심별"))
    fig.add_trace(go.Bar(
        x=df_rel["종교"], y=df_rel["중산층비율"],
        marker=dict(color=INK2, line=dict(color=BLACK, width=1.4)),
        text=[f"{v:.1f}%<br>(n={int(n)})" for v, n in zip(df_rel["중산층비율"], df_rel["n"])],
        textposition="outside", textfont=dict(family=CHART_FONT, size=11, color=BLACK),
        hovertemplate="%{x}<br>%{y:.1f}%<extra></extra>"), row=1, col=1)
    fig.add_trace(go.Bar(
        x=df_fa["라벨"], y=df_fa["중산층비율"],
        marker=dict(color=INK3, line=dict(color=BLACK, width=1.4)),
        text=[f"{v:.1f}%<br>(n={int(n)})" for v, n in zip(df_fa["중산층비율"], df_fa["n"])],
        textposition="outside", textfont=dict(family=CHART_FONT, size=11, color=BLACK),
        hovertemplate="%{x}<br>%{y:.1f}%<extra></extra>"), row=1, col=2)

    fig.update_layout(
        template=None, height=430, paper_bgcolor=WHITE, plot_bgcolor=WHITE,
        font=dict(family=CHART_FONT, color=BLACK, size=14),
        margin=dict(l=56, r=28, t=46, b=44), showlegend=False,
        hoverlabel=dict(font=dict(family=CHART_FONT), bgcolor=BLACK,
                        font_color=WHITE, bordercolor=BLACK))
    for ann in fig.layout.annotations:
        ann.font = dict(family=CHART_FONT, size=13, color=BLACK)
    fig.update_xaxes(showline=True, linecolor=BLACK, linewidth=1.4, mirror=True,
                     ticks="outside", tickcolor=BLACK, gridcolor=GRID, zeroline=False)
    fig.update_yaxes(range=[0, 75], ticksuffix="%", title=dict(text="비율 (%)",
                     font=dict(size=12, color="#555")),
                     showline=True, linecolor=BLACK, linewidth=1.4, mirror=True,
                     ticks="outside", tickcolor=BLACK, gridcolor=GRID, zeroline=False)
    return fig


def chart_31():
    df = run(SQL_31).set_index("주관적중산층")
    raw = run("SELECT 주관적중산층,행복,삶의만족,소득재산만족 FROM uisik "
              "WHERE 소득5분위=3 AND 주관적중산층 IN(0,1)")
    metrics = [("행복", "행복"), ("삶의만족", "삶의 만족"), ("소득재산만족", "소득·재산 만족")]
    ds = {"행복": 0.34, "삶의만족": 0.40, "소득재산만족": 0.47}
    labs = [m[1] for m in metrics]

    def ci(col, grp):
        s = raw[raw["주관적중산층"] == grp][col]
        return 1.96 * s.std(ddof=1) / np.sqrt(len(s))

    fig = go.Figure()
    for grp, name, color in [(0, "비중산층", INK4), (1, "주관적 중산층", INK1)]:
        ys = [df.loc[grp, m[0]] for m in metrics]
        es = [ci(m[0], grp) for m in metrics]
        fig.add_trace(go.Bar(
            name=name, x=labs, y=ys,
            marker=dict(color=color, line=dict(color=BLACK, width=1.5)),
            error_y=dict(type="data", array=es, color=BLACK, thickness=1.5, width=6),
            hovertemplate=f"{name} · %{{x}}<br>%{{y:.2f}}<extra></extra>"))
    for m in metrics:
        fig.add_annotation(x=m[1], y=7.4, text=f"d={ds[m[0]]:.2f}", showarrow=False,
                           font=dict(family=CHART_FONT, size=11, color=BLACK))
    style(fig, h=450, ylab="가중평균 (1~10)", legend=True)
    fig.update_layout(barmode="group", bargap=0.32, bargroupgap=0.08)
    fig.update_yaxes(range=[0, 8])
    return fig


def chart_33():
    df = run(SQL_33)
    df["순자산_억"] = df["순자산_가중평균"] / 10000.0
    df["중산층비율"] *= 100
    fig = go.Figure()
    fig.add_trace(go.Bar(x=QLAB, y=df["순자산_억"], name="순자산 (억원)",
                         marker=dict(color=INK4, line=dict(color=BLACK, width=1.4)),
                         hovertemplate="%{x}<br>순자산 %{y:.1f}억<extra></extra>"))
    fig.add_trace(go.Scatter(x=QLAB, y=df["중산층비율"], name="주관 중산층 비율 (%)",
                             yaxis="y2", mode="lines+markers",
                             line=dict(color=BLACK, width=2.4, dash="dash"),
                             marker=dict(color=BLACK, size=9, symbol="diamond"),
                             hovertemplate="%{x}<br>중산층 %{y:.1f}%<extra></extra>"))
    fig.add_trace(go.Scatter(x=QLAB, y=df["행복_가중평균"], name="행복도 (1~10)",
                             yaxis="y3", mode="lines+markers",
                             line=dict(color=INK2, width=2.0),
                             marker=dict(color=INK2, size=8, symbol="circle-open",
                                         line=dict(width=2)),
                             hovertemplate="%{x}<br>행복 %{y:.2f}<extra></extra>"))
    style(fig, h=460, ylab="순자산 (억원)", xlab="소득 5분위", legend=True)
    fig.update_layout(
        margin=dict(l=64, r=120, t=40, b=52),
        yaxis2=dict(title=dict(text="주관 중산층(%)", font=dict(size=11, color="#555")),
                    overlaying="y", side="right", range=[20, 60],
                    showline=True, linecolor=BLACK, ticks="outside", tickcolor=BLACK),
        yaxis3=dict(title=dict(text="행복도", font=dict(size=11, color="#555")),
                    overlaying="y", side="right", range=[5, 7.5], anchor="free",
                    position=1.0, showline=True, linecolor=INK2, ticks="outside"))
    return fig

# ============================================================================
#  ANALYSIS BLOCK HELPER (chart | SQL side by side)
# ============================================================================
def block(a, fig, sql):
    """a = (title, method, viz_note, [findings]) — 해석은 워드 원문 그대로."""
    title, method, viz_note, findings = a
    analysis_head(title)
    if method:
        st.markdown(
            f"<div style='font-size:.98rem;line-height:1.7;color:#444;margin:.5rem 0 1rem;"
            f"max-width:860px;'>{html.escape(method)}</div>", unsafe_allow_html=True)
    c1, c2 = st.columns([1.45, 1], gap="medium")
    with c1:
        st.plotly_chart(fig, use_container_width=True, config=PCFG)
    with c2:
        sql_panel(sql, viz_note)
    finding_box(findings)

# ============================================================================
#  NAVIGATION
# ============================================================================
SECTIONS = [
    "00 · 표지",
    "01 · 문제제기",
    "02 · 선행연구 검토",
    "03 · 데이터 선정",
    "04 · 전처리 · 방법",
    "05 · 분석 · 시각화",
    "06 · 결론과 제언",
    "07 · 참고문헌",
]

with st.sidebar:
    st.markdown(
        f"<div style='font-size:1.3rem;font-weight:800;line-height:1.25;"
        f"border-bottom:4px solid #000;padding-bottom:.8rem;'>{html.escape(DOC['title'])}</div>"
        f"<div style='font-size:.7rem;letter-spacing:.06em;color:#555;font-weight:600;"
        f"margin:.7rem 0 1.4rem;'>객관적 중산층 × 주관적 중산층 격차<br>"
        f"시각화 대시보드 · class_gap.db</div>", unsafe_allow_html=True)
    choice = st.radio("nav", SECTIONS, label_visibility="collapsed")
    # (요청 7) 사이드바 하단 회색 작은 글씨 삭제

sec = choice.split(" · ", 1)[1]   # 가운뎃점이 여러 개인 섹션명도 정확히 매칭

# ============================================================================
#  00 — 표지  (요청 2: 분석 로드맵 / 항목 수 박스 제거)
# ============================================================================
if sec == "표지":
    st.markdown(
        f"<h1 style='font-size:5.4rem;font-weight:800;line-height:1.02;margin:1.4rem 0 0;'>"
        f"{html.escape(DOC['title'])}</h1>", unsafe_allow_html=True)
    st.markdown(
        "<div style='display:flex;align-items:center;gap:1rem;margin:1.8rem 0 2.4rem;'>"
        "<div style='width:120px;border-top:8px solid #000;'></div>"
        "<div style='width:14px;height:14px;border:2px solid #000;'></div></div>",
        unsafe_allow_html=True)

    st.markdown(
        "<div style='font-size:.8rem;letter-spacing:.14em;color:#000;font-weight:700;"
        "margin-bottom:1rem;'>분석 로드맵</div>", unsafe_allow_html=True)
    cols = st.columns(2)
    for i, line in enumerate(DOC["roadmap"]):
        head, _, rest = line.partition(".")
        cols[i % 2].markdown(
            f"<div style='border-top:4px solid #000;padding:1rem 0 1.1rem;min-height:108px;'>"
            f"<div style='font-size:1.5rem;font-weight:800;'>{html.escape(head.strip())}</div>"
            f"<div style='font-size:1rem;color:#222;font-weight:600;line-height:1.6;"
            f"margin-top:.35rem;'>{html.escape(rest.strip())}</div></div>",
            unsafe_allow_html=True)

# ============================================================================
#  01 — 문제제기  (요청 1: 핵심 키워드 제거)
# ============================================================================
elif sec == "문제제기":
    page_header("문제제기")
    body(DOC["problem"])

# ============================================================================
#  02 — 선행연구 검토  (요청 1: 핵심 키워드 제거)
# ============================================================================
elif sec == "선행연구 검토":
    page_header("선행연구 검토")
    for label, paras in DOC["lit"]:
        st.markdown(
            f"<div style='font-size:1.1rem;font-weight:700;color:#000;"
            f"margin:1.4rem 0 .6rem;'>{html.escape(label)}</div>", unsafe_allow_html=True)
        for p in paras:
            body(p)

# ============================================================================
#  03 — 데이터 선정  (요청 4: 전처리 가독성 재작성 / 가운뎃점 제거)
# ============================================================================
elif sec == "데이터 선정":
    page_header("데이터 선정")
    n_g = run("SELECT COUNT(*) c FROM gageum")["c"][0]
    n_u = run("SELECT COUNT(*) c FROM uisik")["c"][0]
    n_k = run("SELECT COUNT(*) c FROM kgss")["c"][0]

    def count_for(name):
        if "가계금융" in name:
            return n_g
        if "의식" in name:
            return n_u
        return n_k

    for name, prep, used in DOC["datasets"]:
        n = count_for(name)
        st.markdown(
            f"<div style='border:1px solid #000;margin-top:1.4rem;'>"
            f"<div style='display:flex;justify-content:space-between;align-items:center;"
            f"background:#000;color:#fff;padding:.8rem 1.1rem;gap:1rem;'>"
            f"<span style='font-size:1.15rem;font-weight:700;'>{html.escape(name)}</span>"
            f"<span style='font-size:1.4rem;font-weight:800;white-space:nowrap;'>"
            f"{n:,}</span></div>"
            f"<div style='padding:1.1rem 1.3rem;'>"
            f"<div style='font-size:.74rem;color:#888;font-weight:700;'>전처리 방법</div>"
            f"<div style='font-size:1rem;color:#111;line-height:1.7;margin:.25rem 0 .9rem;'>"
            f"{html.escape(prep)}</div>"
            f"<div style='font-size:.74rem;color:#888;font-weight:700;'>사용 항목</div>"
            f"<div style='font-size:1rem;color:#111;line-height:1.7;margin-top:.25rem;'>"
            f"{html.escape(used)}</div></div></div>", unsafe_allow_html=True)

    fig = go.Figure(go.Bar(
        y=["가금복", "의식·가치관", "KGSS"], x=[n_g, n_u, n_k], orientation="h",
        marker=dict(color=[INK1, INK2, INK3], line=dict(color=BLACK, width=1.5)),
        text=[f"{v:,}" for v in [n_g, n_u, n_k]], textposition="outside",
        textfont=dict(family=CHART_FONT, size=14, color=BLACK),
        hovertemplate="%{y}<br>%{x:,}건<extra></extra>"))
    style(fig, h=300, xlab="관측치 수")
    fig.update_xaxes(range=[0, n_g * 1.18])
    st.markdown("<div style='height:1.4rem;'></div>", unsafe_allow_html=True)
    c1, c2 = st.columns([1.45, 1], gap="medium")
    with c1:
        st.plotly_chart(fig, use_container_width=True, config=PCFG)
    with c2:
        sql_panel("SELECT COUNT(*) FROM gageum;\n"
                  "SELECT COUNT(*) FROM uisik;\n"
                  "SELECT COUNT(*) FROM kgss;",
                  "세 데이터셋의 관측치 규모를 가로 막대로 대비.")

# ============================================================================
#  04 — 전처리 · 방법  (요청 4: JOIN 분석 박스 제거)
# ============================================================================
elif sec == "전처리 · 방법":
    page_header("전처리 · 방법")
    body(DOC["principle"])

# ============================================================================
#  05 — 분석 · 시각화  (요청 5: 시각화=부록 / 해석=원문 그대로)
# ============================================================================
elif sec == "분석 · 시각화":
    page_header("분석 · 시각화")

    def part(title, intro):
        st.markdown(
            f"<div style='border-top:8px solid #000;margin:2.6rem 0 1rem;padding-top:1rem;'>"
            f"<h2 style='font-size:2.4rem;font-weight:800;margin:0;'>{html.escape(title)}</h2>"
            f"</div>"
            f"<div style='font-size:1.05rem;line-height:1.75;color:#444;max-width:820px;'>"
            f"{html.escape(intro)}</div>", unsafe_allow_html=True)

    part(DOC["partI_t"], DOC["partI_i"])
    block(DOC["a11"], chart_11(), SQL_11)
    block(DOC["a12"], chart_12(), SQL_12)

    part(DOC["partII_t"], DOC["partII_i"])
    block(DOC["a21"], chart_21(), SQL_21)
    block(DOC["a22"], chart_22(), SQL_22)
    block(DOC["a23"], chart_23(), SQL_23)
    block(DOC["a24"], chart_24(), SQL_24)
    block(DOC["a25"], forest(_logit_uisik()), SQL_25)
    block(DOC["a27"], chart_27(), SQL_27)

    part(DOC["partIII_t"], DOC["partIII_i"])
    block(DOC["a31"], chart_31(), SQL_31)

    # 3.2 차이의 통계적 견고성 — 표 + 해석(원문 그대로)
    t32, m32, f32, rows32 = DOC["a32"]
    analysis_head(t32)
    st.markdown(
        f"<div style='font-size:.98rem;line-height:1.7;color:#444;margin:.5rem 0 1rem;"
        f"max-width:860px;'>{html.escape(m32)}</div>", unsafe_allow_html=True)
    head = ["지표", "평균 차이", "Cohen's d", "t-검정 p", "MWU p"]
    thead = "".join(f"<th style='text-align:left;padding:.55rem .8rem;border-bottom:2px solid "
                    f"#000;font-size:.82rem;'>{h}</th>" for h in head)
    trows = ""
    for r in rows32:
        cells = "".join(f"<td style='padding:.55rem .8rem;border-bottom:1px solid #E5E5E5;"
                        f"font-size:.95rem;'>{html.escape(c)}</td>" for c in r)
        trows += f"<tr>{cells}</tr>"
    st.markdown(
        f"<table style='border-collapse:collapse;width:100%;max-width:760px;'>"
        f"<thead><tr>{thead}</tr></thead><tbody>{trows}</tbody></table>",
        unsafe_allow_html=True)
    finding_box(f32)

    block(DOC["a33"], chart_33(), SQL_33)

# ============================================================================
#  06 — 결론과 제언  (요청 6: 토의 · 한계 · 정책 제언 · 삶의 방향성 제언)
# ============================================================================
elif sec == "결론과 제언":
    page_header("결론과 제언")

    def section_label(text):
        st.markdown(
            f"<div style='border-top:2px solid #000;margin-top:2.2rem;padding-top:1rem;"
            f"font-size:1.25rem;font-weight:800;'>{html.escape(text)}</div>",
            unsafe_allow_html=True)

    # 토의
    section_label(DOC["discussion_label"])
    for p in DOC["discussion"]:
        body(p)

    # 한계
    section_label(DOC["limit_label"])
    body(DOC["limit"])

    # 정책 제언
    section_label(DOC["policy_label"])
    st.markdown(
        f"<div style='font-size:1.05rem;font-weight:700;color:#000;margin:.4rem 0 .2rem;'>"
        f"{html.escape(DOC['policy_sub'])}</div>", unsafe_allow_html=True)
    for s in DOC["policy"]:
        st.markdown(
            f"<div style='border-left:4px solid #000;padding:.3rem 0 .3rem 1.2rem;"
            f"margin:1rem 0;font-size:1.02rem;line-height:1.8;color:#111;'>"
            f"{html.escape(s)}</div>", unsafe_allow_html=True)

    # 삶의 방향성 제언
    section_label(DOC["life_label"])
    body(DOC["life_intro"])
    body(DOC["life_quote_intro"])
    st.markdown(
        f"<div style='border-left:4px solid #000;padding:.6rem 0 .6rem 1.3rem;"
        f"margin:1rem 0;font-size:1.12rem;line-height:1.7;color:#000;font-weight:600;'>"
        f"&ldquo;{html.escape(DOC['life_quote'])}&rdquo;</div>", unsafe_allow_html=True)
    for p in DOC["life_paras"]:
        body(p)

# ============================================================================
#  07 — 참고문헌
# ============================================================================
elif sec == "참고문헌":
    page_header("참고문헌")
    st.markdown(
        "<div style='font-size:.85rem;font-weight:700;color:#000;border-bottom:1px solid #000;"
        "padding-bottom:.5rem;margin-top:1.4rem;'>데이터 출처</div>", unsafe_allow_html=True)
    for i, r in enumerate(DOC["data_refs"]):
        st.markdown(
            f"<div style='display:flex;gap:1rem;border-bottom:1px solid #E5E5E5;"
            f"padding:.85rem 0;'>"
            f"<span style='font-size:.85rem;color:#000;font-weight:700;'>D{i+1}</span>"
            f"<span style='font-size:1rem;line-height:1.7;color:#111;'>{html.escape(r)}</span>"
            f"</div>", unsafe_allow_html=True)

    st.markdown(
        "<div style='font-size:.85rem;font-weight:700;color:#000;border-bottom:1px solid #000;"
        "padding-bottom:.5rem;margin-top:2rem;'>참고문헌</div>", unsafe_allow_html=True)
    for i, r in enumerate(DOC["lit_refs"]):
        st.markdown(
            f"<div style='display:flex;gap:1rem;border-bottom:1px solid #E5E5E5;"
            f"padding:.85rem 0;'>"
            f"<span style='font-size:.85rem;color:#000;font-weight:700;'>L{i+1}</span>"
            f"<span style='font-size:1rem;line-height:1.7;color:#111;'>{html.escape(r)}</span>"
            f"</div>", unsafe_allow_html=True)
