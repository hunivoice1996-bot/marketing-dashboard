import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

from components import data_loader as dl
from components.theme import won, num, style_fig, MEDIA_TO_CHANNEL
from components.metrics import af_kpis

st.set_page_config(page_title="앱스플라이어", page_icon="📱", layout="wide")
st.title("📱 앱스플라이어 (MMP) 분석")
st.caption("Mobile Measurement Partner 기준 미디어소스별 어트리뷰션")

df = dl.appsflyer()

with st.sidebar:
    st.header("필터")
    dr = st.date_input("기간", [df["일"].min().date(), df["일"].max().date()])
    sel = st.multiselect("미디어소스", sorted(df["미디어소스"].unique()),
                         default=sorted(df["미디어소스"].unique()))

if len(dr) != 2:
    st.stop()
d0, d1 = pd.Timestamp(dr[0]), pd.Timestamp(dr[1])
f = df[df["일"].between(d0, d1) & df["미디어소스"].isin(sel)]
if f.empty:
    st.warning("데이터가 없습니다.")
    st.stop()

k = af_kpis(f)
cols = st.columns(5)
cols[0].metric("클릭", num(k["클릭"]))
cols[1].metric("회원가입", num(k["회원가입"]))
cols[2].metric("구매", num(k["구매"]))
cols[3].metric("가입전환율", f"{k['가입전환율']:.2f}%")
cols[4].metric("구매전환율", f"{k['구매전환율']:.2f}%")

st.divider()

c1, c2 = st.columns([1, 1])
with c1:
    st.markdown("##### 전환 퍼널 (클릭 → 가입 → 구매)")
    fig = go.Figure(go.Funnel(
        y=["클릭", "회원가입", "구매"],
        x=[k["클릭"], k["회원가입"], k["구매"]],
        textinfo="value+percent initial",
        marker=dict(color=["#93C5FD", "#3B82F6", "#1D4ED8"]),
    ))
    st.plotly_chart(style_fig(fig, 360), use_container_width=True)

with c2:
    st.markdown("##### 미디어소스별 구매매출")
    g = f.groupby("미디어소스")["구매매출"].sum().reset_index()
    fig = px.bar(g, x="미디어소스", y="구매매출", text="구매매출", color="미디어소스")
    fig.update_traces(texttemplate="%{text:,.0f}")
    fig.update_layout(showlegend=False)
    st.plotly_chart(style_fig(fig, 360), use_container_width=True)

st.divider()

st.markdown("##### 일별 회원가입 추이")
daily = f.groupby(["일", "미디어소스"])["회원가입"].sum().reset_index()
fig = px.area(daily, x="일", y="회원가입", color="미디어소스")
st.plotly_chart(style_fig(fig, 320), use_container_width=True)

st.markdown("##### 미디어소스별 성과 요약")
g = f.groupby("미디어소스").agg(
    클릭=("클릭", "sum"), 회원가입=("회원가입", "sum"),
    구매=("구매", "sum"), 매출=("구매매출", "sum"),
).reset_index()
g["가입전환율"] = (g["회원가입"] / g["클릭"] * 100).round(2)
g["구매전환율"] = (g["구매"] / g["클릭"] * 100).round(2)
st.dataframe(
    g.style.format({
        "클릭": "{:,.0f}", "회원가입": "{:,.0f}", "구매": "{:,.0f}",
        "매출": "₩{:,.0f}", "가입전환율": "{:.2f}%", "구매전환율": "{:.2f}%",
    }),
    use_container_width=True, hide_index=True,
)
