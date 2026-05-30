import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from components import data_loader as dl
from components.theme import num, won, style_fig, MEDIA_TO_CHANNEL

st.set_page_config(page_title="어트리뷰션 비교", page_icon="🔀", layout="wide")
st.title("🔀 채널 자체집계 vs 앱스플라이어(MMP) 비교")
st.caption("광고 플랫폼이 자체 보고한 전환과 MMP가 어트리뷰션한 전환의 차이(갭) 분석")

ch = dl.channel().copy()
af = dl.appsflyer().copy()
af["채널"] = af["미디어소스"].map(MEDIA_TO_CHANNEL)

with st.sidebar:
    st.header("필터")
    dr = st.date_input("기간", [ch["일"].min().date(), ch["일"].max().date()])
    metric = st.radio("비교 지표", ["회원가입", "구매", "구매매출", "클릭"], index=1)

if len(dr) != 2:
    st.stop()
d0, d1 = pd.Timestamp(dr[0]), pd.Timestamp(dr[1])
chf = ch[ch["일"].between(d0, d1)]
aff = af[af["일"].between(d0, d1)]

# 채널 단위 집계
ch_g = chf.groupby("채널")[metric].sum().rename("채널집계")
af_g = aff.groupby("채널")[metric].sum().rename("MMP집계")
cmp = pd.concat([ch_g, af_g], axis=1).fillna(0).reset_index()
cmp["갭(채널-MMP)"] = cmp["채널집계"] - cmp["MMP집계"]
cmp["MMP반영률"] = (cmp["MMP집계"] / cmp["채널집계"] * 100).round(1)

fmt = won if metric == "구매매출" else num

# ── 전체 요약 ──────────────────────────────────────────
tot_ch, tot_af = cmp["채널집계"].sum(), cmp["MMP집계"].sum()
c = st.columns(3)
c[0].metric(f"채널 자체집계 {metric}", fmt(tot_ch))
c[1].metric(f"MMP 집계 {metric}", fmt(tot_af))
c[2].metric("MMP 반영률", f"{tot_af/tot_ch*100:.1f}%",
            help="MMP가 어트리뷰션한 비율. 100% 미만이면 채널이 더 많이 주장한다는 의미.")

st.divider()

# ── 채널별 비교 막대 ───────────────────────────────────
st.markdown(f"##### 채널별 {metric}: 자체집계 vs MMP")
fig = go.Figure()
fig.add_bar(x=cmp["채널"], y=cmp["채널집계"], name="채널 자체집계", marker_color="#F59E0B")
fig.add_bar(x=cmp["채널"], y=cmp["MMP집계"], name="MMP 집계", marker_color="#4285F4")
fig.update_layout(barmode="group")
st.plotly_chart(style_fig(fig, 360), use_container_width=True)

# ── 일별 갭 추이 ───────────────────────────────────────
st.markdown(f"##### 일별 {metric} 갭 추이 (채널 - MMP)")
ch_d = chf.groupby("일")[metric].sum().rename("채널집계")
af_d = aff.groupby("일")[metric].sum().rename("MMP집계")
dd = pd.concat([ch_d, af_d], axis=1).fillna(0).reset_index()
dd["갭"] = dd["채널집계"] - dd["MMP집계"]
fig = go.Figure()
fig.add_scatter(x=dd["일"], y=dd["채널집계"], name="채널 자체집계",
                mode="lines", line=dict(color="#F59E0B"))
fig.add_scatter(x=dd["일"], y=dd["MMP집계"], name="MMP 집계",
                mode="lines", line=dict(color="#4285F4"))
st.plotly_chart(style_fig(fig, 320), use_container_width=True)

st.markdown("##### 채널별 갭 상세")
st.dataframe(
    cmp.style.format({
        "채널집계": "{:,.0f}", "MMP집계": "{:,.0f}",
        "갭(채널-MMP)": "{:,.0f}", "MMP반영률": "{:.1f}%",
    }).background_gradient(subset=["MMP반영률"], cmap="RdYlGn"),
    use_container_width=True, hide_index=True,
)

st.info("💡 일반적으로 광고 플랫폼은 자체 전환을 과대 보고하는 경향이 있어 **MMP 반영률이 100% 미만**입니다. "
        "반영률이 낮은 채널일수록 플랫폼 리포트를 보수적으로 해석해야 합니다.")
