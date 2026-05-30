"""페이지의 핵심 데이터 변환 로직을 streamlit 없이 검증."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "app"))

import pandas as pd
from components import data_loader as dl
from components.theme import MEDIA_TO_CHANNEL, SEGMENT_ORDER, won, num
from components.metrics import channel_kpis, af_kpis, braze_kpis

ch = dl.channel()
af = dl.appsflyer()
camp = dl.braze_campaigns()
purch = dl.braze_purchases()
users = dl.braze_users()
print("로드 OK:", len(ch), len(af), len(camp), len(purch), len(users))

# main.py 로직
k = channel_kpis(ch)
assert k["ROAS"] > 0
daily = ch.groupby("일")[["비용", "구매매출"]].sum().reset_index()
daily["ROAS"] = daily["구매매출"] / daily["비용"]
print("main KPI OK | ROAS=%.2f, 매출=%s" % (k["ROAS"], won(k["구매매출"])))

# page1 캠페인 테이블
g = ch.groupby(["채널", "캠페인"]).agg(노출=("노출", "sum"), 매출=("구매매출", "sum")).reset_index()
print("page1 캠페인수:", len(g))

# page2 퍼널
fk = af_kpis(af)
assert fk["클릭"] >= fk["회원가입"] >= fk["구매"], "퍼널 단조성 깨짐"
print("page2 퍼널 OK:", fk["클릭"], fk["회원가입"], fk["구매"])

# page3 어트리뷰션
af2 = af.copy(); af2["채널"] = af2["미디어소스"].map(MEDIA_TO_CHANNEL)
assert af2["채널"].notna().all(), "미디어소스 매핑 누락"
cmp = pd.concat([ch.groupby("채널")["구매"].sum().rename("a"),
                 af2.groupby("채널")["구매"].sum().rename("b")], axis=1)
print("page3 매핑 OK | 채널:", list(cmp.index))

# page4 braze
bk = braze_kpis(camp)
print("page4 braze KPI OK | 전환율=%.2f%%, 전환매출=%s" % (bk["전환율"], won(bk["전환매출"])))
sc = users["_segment_truth"].value_counts().reindex(SEGMENT_ORDER)
assert sc.notna().all(), "세그먼트 누락"
ug = users.groupby("_segment_truth")["purchase_amount_90d"].mean()
print("page4 세그먼트 OK:", list(sc.index))
print("\n=== 모든 페이지 로직 검증 통과 ===")
