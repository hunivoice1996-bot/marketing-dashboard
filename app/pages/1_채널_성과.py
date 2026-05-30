import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

from components import data_loader as dl
from components.theme import won, num, style_fig, CHANNEL_COLORS
from components.metrics import channel_kpis

st.set_page_config(page_title="채널 성과", page_icon="📈", layout="wide")
st.title("📈 채널 광고 성과")

df = dl.channel()

# ── 필터 ───────────────────────────────────────────────
with st.sidebar:
    st.header("필터")
    dr = st.date_input("기간", [df["일"].min().date(), df["일"].max().date()])
    sel_ch = st.multiselect("채널", sorted(df["채널"].unique()), default=sorted(df["채널"].unique()))
    sel_cls = st.multiselect("채널분류", sorted(df["채널분류"].unique()), default=sorted(df["채널분류"].unique()))
    sel_obj = st.multiselect("캠페인목적", sorted(df["캠페인목적"].unique()), default=sorted(df["캠페인목적"].unique()))

if len(dr) != 2:
    st.stop()
d0, d1 = pd.Timestamp(dr[0]), pd.Timestamp(dr[1])
f = df[df["일"].between(d0, d1) & df["채널"].isin(sel_ch)
       & df["채널분류"].isin(sel_cls) & df["캠페인목적"].isin(sel_obj)]

if f.empty:
    st.warning("선택한 조건에 해당하는 데이터가 없습니다.")
    st.stop()

k = channel_kpis(f)

# ── KPI ────────────────────────────────────────────────
r1 = st.columns(5)
r1[0].metric("노출", num(k["노출"]))
r1[1].metric("클릭", num(k["클릭"]))
r1[2].metric("CTR", f"{k['CTR']:.2f}%")
r1[3].metric("CPC", won(k["CPC"]))
r1[4].metric("광고비", won(k["비용"]))
r2 = st.columns(5)
r2[0].metric("회원가입", num(k["회원가입"]))
r2[1].metric("구매", num(k["구매"]))
r2[2].metric("CPA", won(k["CPA"]))
r2[3].metric("매출", won(k["구매매출"]))
r2[4].metric("ROAS", f"{k['ROAS']:.2f}x")

st.divider()

# ── 일별 트렌드 ────────────────────────────────────────
st.markdown("##### 일별 광고비 · 매출 · ROAS")
daily = f.groupby("일")[["비용", "구매매출"]].sum().reset_index()
daily["ROAS"] = daily["구매매출"] / daily["비용"]
fig = go.Figure()
fig.add_bar(x=daily["일"], y=daily["비용"], name="광고비", marker_color="#CBD5E1")
fig.add_bar(x=daily["일"], y=daily["구매매출"], name="매출", marker_color="#4285F4")
fig.add_scatter(x=daily["일"], y=daily["ROAS"], name="ROAS", yaxis="y2",
                mode="lines", line=dict(color="#F59E0B", width=2))
fig.update_layout(barmode="group",
                  yaxis=dict(title="금액"),
                  yaxis2=dict(title="ROAS", overlaying="y", side="right", showgrid=False))
st.plotly_chart(style_fig(fig, 360), use_container_width=True)

# ── 채널별 / 목적별 ───────────────────────────────────
c1, c2 = st.columns(2)
with c1:
    st.markdown("##### 채널별 광고비 vs 매출")
    g = f.groupby("채널")[["비용", "구매매출"]].sum().reset_index()
    fig = go.Figure()
    fig.add_bar(x=g["채널"], y=g["비용"], name="광고비", marker_color="#CBD5E1")
    fig.add_bar(x=g["채널"], y=g["구매매출"], name="매출", marker_color="#4285F4")
    fig.update_layout(barmode="group")
    st.plotly_chart(style_fig(fig, 320), use_container_width=True)
with c2:
    st.markdown("##### 캠페인목적별 ROAS")
    g = f.groupby("캠페인목적").agg(비용=("비용", "sum"), 매출=("구매매출", "sum")).reset_index()
    g["ROAS"] = (g["매출"] / g["비용"]).round(2)
    g = g.sort_values("ROAS")
    fig = px.bar(g, x="ROAS", y="캠페인목적", orientation="h", text="ROAS",
                 color="ROAS", color_continuous_scale="Blues")
    fig.update_traces(texttemplate="%{text:.2f}x")
    fig.update_layout(coloraxis_showscale=False)
    st.plotly_chart(style_fig(fig, 320), use_container_width=True)

st.divider()

# ── 캠페인 성과 테이블 ─────────────────────────────────
st.markdown("##### 캠페인별 성과")
g = f.groupby(["채널", "캠페인"]).agg(
    노출=("노출", "sum"), 클릭=("클릭", "sum"), 광고비=("비용", "sum"),
    회원가입=("회원가입", "sum"), 구매=("구매", "sum"), 매출=("구매매출", "sum"),
).reset_index()
g["CTR"] = (g["클릭"] / g["노출"] * 100).round(2)
g["ROAS"] = (g["매출"] / g["광고비"]).round(2)
g = g.sort_values("매출", ascending=False)
st.dataframe(
    g.style.format({
        "노출": "{:,.0f}", "클릭": "{:,.0f}", "광고비": "₩{:,.0f}",
        "회원가입": "{:,.0f}", "구매": "{:,.0f}", "매출": "₩{:,.0f}",
        "CTR": "{:.2f}%", "ROAS": "{:.2f}x",
    }).background_gradient(subset=["ROAS"], cmap="Greens"),
    use_container_width=True, hide_index=True,
)

# ── TOP 소재 ───────────────────────────────────────────
st.markdown("##### TOP 10 소재 (매출 기준)")
top = (f.groupby("소재").agg(클릭=("클릭", "sum"), 구매=("구매", "sum"), 매출=("구매매출", "sum"))
       .reset_index().sort_values("매출", ascending=False).head(10))
st.dataframe(
    top.style.format({"클릭": "{:,.0f}", "구매": "{:,.0f}", "매출": "₩{:,.0f}"}),
    use_container_width=True, hide_index=True,
)
