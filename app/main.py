import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

from components import data_loader as dl
from components.theme import won, num, style_fig, CHANNEL_COLORS
from components.metrics import channel_kpis

st.set_page_config(page_title="마케팅 대시보드", page_icon="📊", layout="wide")

st.title("📊 마케팅 통합 대시보드")
st.caption("채널 광고 · 앱스플라이어(MMP) · Braze CRM 통합 분석 — 2025 Q1")

ch = dl.channel()
af = dl.appsflyer()
bc = dl.braze_campaigns()

# ── 기간 필터 ──────────────────────────────────────────
min_d, max_d = ch["일"].min().date(), ch["일"].max().date()
c1, c2 = st.columns([3, 1])
date_range = c1.date_input("기간", [min_d, max_d], min_value=min_d, max_value=max_d)
if len(date_range) != 2:
    st.stop()
d0, d1 = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])

chf = ch[ch["일"].between(d0, d1)]
k = channel_kpis(chf)

# ── 핵심 KPI ───────────────────────────────────────────
st.subheader("핵심 지표")
cols = st.columns(5)
cols[0].metric("총 광고비", won(k["비용"]))
cols[1].metric("총 매출", won(k["구매매출"]))
cols[2].metric("ROAS", f"{k['ROAS']:.2f}x")
cols[3].metric("총 회원가입", num(k["회원가입"]))
cols[4].metric("총 구매", num(k["구매"]))

st.divider()

# ── 일별 비용 vs 매출 + ROAS ──────────────────────────
left, right = st.columns([2, 1])

with left:
    st.markdown("##### 일별 광고비 · 매출 · ROAS")
    daily = chf.groupby("일")[["비용", "구매매출"]].sum().reset_index()
    daily["ROAS"] = daily["구매매출"] / daily["비용"]
    fig = go.Figure()
    fig.add_bar(x=daily["일"], y=daily["비용"], name="광고비", marker_color="#CBD5E1")
    fig.add_bar(x=daily["일"], y=daily["구매매출"], name="매출", marker_color="#4285F4")
    fig.add_scatter(x=daily["일"], y=daily["ROAS"], name="ROAS", yaxis="y2",
                    mode="lines+markers", line=dict(color="#F59E0B", width=2))
    fig.update_layout(
        barmode="group",
        yaxis=dict(title="금액(원)"),
        yaxis2=dict(title="ROAS", overlaying="y", side="right", showgrid=False),
    )
    st.plotly_chart(style_fig(fig, 380), use_container_width=True)

with right:
    st.markdown("##### 채널별 매출 비중")
    by_ch = chf.groupby("채널")["구매매출"].sum().reset_index()
    fig = px.pie(by_ch, values="구매매출", names="채널", hole=0.55,
                 color="채널", color_discrete_map=CHANNEL_COLORS)
    fig.update_traces(textinfo="percent+label")
    st.plotly_chart(style_fig(fig, 380), use_container_width=True)

st.divider()

# ── 채널 요약 테이블 ───────────────────────────────────
st.markdown("##### 채널별 성과 요약")
g = chf.groupby("채널").agg(
    노출=("노출", "sum"), 클릭=("클릭", "sum"), 광고비=("비용", "sum"),
    회원가입=("회원가입", "sum"), 구매=("구매", "sum"), 매출=("구매매출", "sum"),
).reset_index()
g["CTR"] = (g["클릭"] / g["노출"] * 100).round(2)
g["ROAS"] = (g["매출"] / g["광고비"]).round(2)
st.dataframe(
    g.style.format({
        "노출": "{:,.0f}", "클릭": "{:,.0f}", "광고비": "₩{:,.0f}",
        "회원가입": "{:,.0f}", "구매": "{:,.0f}", "매출": "₩{:,.0f}",
        "CTR": "{:.2f}%", "ROAS": "{:.2f}x",
    }).background_gradient(subset=["ROAS"], cmap="Greens"),
    use_container_width=True, hide_index=True,
)

st.info("좌측 사이드바에서 **채널 성과 / 앱스플라이어 / 어트리뷰션 비교 / Braze CRM** 페이지로 이동하세요.")
