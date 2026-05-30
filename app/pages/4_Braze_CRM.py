import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

from components import data_loader as dl
from components.theme import (won, num, style_fig, BRAZE_CHANNEL_COLORS,
                              SEGMENT_ORDER, SEGMENT_COLORS)
from components.metrics import braze_kpis

st.set_page_config(page_title="Braze CRM", page_icon="📨", layout="wide")
st.title("📨 Braze CRM 분석")

camp = dl.braze_campaigns()
purch = dl.braze_purchases()
users = dl.braze_users()

# 라운드(월) 파생
camp = camp.copy()
camp["라운드"] = camp["sent_at"].dt.to_period("M").astype(str)

with st.sidebar:
    st.header("필터")
    sel_ch = st.multiselect("채널", sorted(camp["channel"].unique()),
                            default=sorted(camp["channel"].unique()))
    sel_seg = st.multiselect("타겟 세그먼트", SEGMENT_ORDER, default=SEGMENT_ORDER)

cf = camp[camp["channel"].isin(sel_ch) & camp["target_segment"].isin(sel_seg)]

tab1, tab2, tab3, tab4 = st.tabs(["캠페인 성과", "세그먼트 분석", "A/B & 메시지", "구매·유저"])

# ── 탭1: 캠페인 성과 ───────────────────────────────────
with tab1:
    k = braze_kpis(cf)
    c = st.columns(6)
    c[0].metric("발송", num(k["발송"]))
    c[1].metric("전달율", f"{k['전달율']:.1f}%")
    c[2].metric("오픈율", f"{k['오픈율']:.1f}%")
    c[3].metric("클릭율", f"{k['클릭율']:.1f}%")
    c[4].metric("전환율", f"{k['전환율']:.2f}%")
    c[5].metric("전환매출", won(k["전환매출"]))

    st.divider()
    a, b = st.columns(2)
    with a:
        st.markdown("##### 채널별 오픈율 · 클릭율 · 전환율")
        rows = []
        for chn, grp in cf.groupby("channel"):
            kk = braze_kpis(grp)
            rows.append({"채널": chn, "오픈율": kk["오픈율"], "클릭율": kk["클릭율"], "전환율": kk["전환율"]})
        m = pd.DataFrame(rows).melt(id_vars="채널", var_name="지표", value_name="값")
        fig = px.bar(m, x="채널", y="값", color="지표", barmode="group")
        fig.update_layout(yaxis_title="%")
        st.plotly_chart(style_fig(fig, 320), use_container_width=True)
    with b:
        st.markdown("##### 라운드별 발송량")
        g = cf.groupby(["라운드", "channel"]).size().reset_index(name="발송")
        fig = px.bar(g, x="라운드", y="발송", color="channel",
                     color_discrete_map=BRAZE_CHANNEL_COLORS)
        st.plotly_chart(style_fig(fig, 320), use_container_width=True)

    st.markdown("##### 캠페인(Canvas)별 성과")
    rows = []
    for name, grp in cf.groupby("canvas_name"):
        kk = braze_kpis(grp)
        rows.append({"캠페인": name, "발송": kk["발송"], "오픈율": kk["오픈율"],
                     "클릭율": kk["클릭율"], "전환율": kk["전환율"], "전환매출": kk["전환매출"]})
    t = pd.DataFrame(rows).sort_values("전환매출", ascending=False)
    st.dataframe(
        t.style.format({"발송": "{:,.0f}", "오픈율": "{:.1f}%", "클릭율": "{:.1f}%",
                        "전환율": "{:.2f}%", "전환매출": "₩{:,.0f}"})
         .background_gradient(subset=["전환율"], cmap="Greens"),
        use_container_width=True, hide_index=True,
    )

# ── 탭2: 세그먼트 분석 ─────────────────────────────────
with tab2:
    a, b = st.columns(2)
    with a:
        st.markdown("##### 세그먼트별 전환율")
        rows = []
        for seg, grp in cf.groupby("target_segment"):
            kk = braze_kpis(grp)
            rows.append({"세그먼트": seg, "전환율": kk["전환율"], "발송": kk["발송"]})
        t = pd.DataFrame(rows)
        t["세그먼트"] = pd.Categorical(t["세그먼트"], SEGMENT_ORDER, ordered=True)
        t = t.sort_values("세그먼트")
        fig = px.bar(t, x="세그먼트", y="전환율", color="세그먼트",
                     color_discrete_map=SEGMENT_COLORS, text="전환율")
        fig.update_traces(texttemplate="%{text:.2f}%")
        fig.update_layout(showlegend=False)
        st.plotly_chart(style_fig(fig, 340), use_container_width=True)
    with b:
        st.markdown("##### 유저 세그먼트 분포")
        sc = users["_segment_truth"].value_counts().reindex(SEGMENT_ORDER).reset_index()
        sc.columns = ["세그먼트", "유저수"]
        fig = px.pie(sc, values="유저수", names="세그먼트", hole=0.5,
                     color="세그먼트", color_discrete_map=SEGMENT_COLORS)
        st.plotly_chart(style_fig(fig, 340), use_container_width=True)

    st.markdown("##### 세그먼트별 90일 구매 지표 (유저 기준)")
    g = users.groupby("_segment_truth").agg(
        유저수=("external_id", "count"),
        평균구매횟수=("purchase_count_90d", "mean"),
        평균구매액=("purchase_amount_90d", "mean"),
        푸시동의율=("push_enabled", "mean"),
        마케팅동의율=("marketing_opt_in", "mean"),
    ).reindex(SEGMENT_ORDER).reset_index().rename(columns={"_segment_truth": "세그먼트"})
    st.dataframe(
        g.style.format({"유저수": "{:,.0f}", "평균구매횟수": "{:.2f}", "평균구매액": "₩{:,.0f}",
                        "푸시동의율": "{:.0%}", "마케팅동의율": "{:.0%}"}),
        use_container_width=True, hide_index=True,
    )

# ── 탭3: A/B & 메시지 ──────────────────────────────────
with tab3:
    st.markdown("##### A/B Variant 성과 비교")
    rows = []
    for v, grp in cf.groupby("variant"):
        kk = braze_kpis(grp)
        rows.append({"Variant": v, "발송": kk["발송"], "오픈율": kk["오픈율"],
                     "클릭율": kk["클릭율"], "전환율": kk["전환율"]})
    t = pd.DataFrame(rows)
    a, b = st.columns([1, 1])
    with a:
        m = t.melt(id_vars="Variant", value_vars=["오픈율", "클릭율", "전환율"],
                   var_name="지표", value_name="값")
        fig = px.bar(m, x="지표", y="값", color="Variant", barmode="group")
        fig.update_layout(yaxis_title="%")
        st.plotly_chart(style_fig(fig, 320), use_container_width=True)
    with b:
        st.dataframe(
            t.style.format({"발송": "{:,.0f}", "오픈율": "{:.1f}%",
                            "클릭율": "{:.1f}%", "전환율": "{:.2f}%"}),
            use_container_width=True, hide_index=True,
        )

    st.markdown("##### 메시지 톤(tone)별 전환율")
    rows = []
    for tone, grp in cf.groupby("_tone_truth"):
        kk = braze_kpis(grp)
        rows.append({"톤": tone, "발송": kk["발송"], "오픈율": kk["오픈율"], "전환율": kk["전환율"]})
    t = pd.DataFrame(rows).sort_values("전환율", ascending=False)
    fig = px.bar(t, x="톤", y="전환율", color="전환율", text="전환율",
                 color_continuous_scale="Teal")
    fig.update_traces(texttemplate="%{text:.2f}%")
    fig.update_layout(coloraxis_showscale=False)
    st.plotly_chart(style_fig(fig, 300), use_container_width=True)

# ── 탭4: 구매·유저 ─────────────────────────────────────
with tab4:
    c = st.columns(3)
    c[0].metric("총 구매건수", num(len(purch)))
    c[1].metric("총 구매금액", won(purch["amount"].sum()))
    c[2].metric("객단가(AOV)", won(purch["amount"].mean()))

    st.markdown("##### 일별 구매금액 추이")
    daily = purch.groupby(purch["purchase_at"].dt.date)["amount"].sum().reset_index()
    daily.columns = ["일자", "구매금액"]
    fig = px.area(daily, x="일자", y="구매금액")
    fig.update_traces(line_color="#16A34A")
    st.plotly_chart(style_fig(fig, 320), use_container_width=True)

    a, b = st.columns(2)
    with a:
        st.markdown("##### 유입 출처(attribution_source)별 유저 수")
        s = users["attribution_source"].value_counts().head(10).reset_index()
        s.columns = ["출처", "유저수"]
        fig = px.bar(s, x="유저수", y="출처", orientation="h")
        fig.update_layout(yaxis=dict(autorange="reversed"))
        st.plotly_chart(style_fig(fig, 320), use_container_width=True)
    with b:
        st.markdown("##### 국가별 유저 분포")
        cc = users["country"].value_counts().reset_index()
        cc.columns = ["국가", "유저수"]
        fig = px.pie(cc, values="유저수", names="국가", hole=0.5)
        st.plotly_chart(style_fig(fig, 320), use_container_width=True)
