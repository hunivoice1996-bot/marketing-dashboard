"""파생 지표 계산 헬퍼."""
import pandas as pd


def safe_div(a, b):
    return a / b if b else 0.0


def channel_kpis(df: pd.DataFrame) -> dict:
    cost = df["비용"].sum()
    rev = df["구매매출"].sum()
    imp = df["노출"].sum()
    clk = df["클릭"].sum()
    return {
        "노출": imp,
        "클릭": clk,
        "비용": cost,
        "회원가입": df["회원가입"].sum(),
        "구매": df["구매"].sum(),
        "구매매출": rev,
        "ROAS": safe_div(rev, cost),
        "CTR": safe_div(clk, imp) * 100,
        "CPC": safe_div(cost, clk),
        "CPA": safe_div(cost, df["구매"].sum()),
    }


def af_kpis(df: pd.DataFrame) -> dict:
    clk = df["클릭"].sum()
    return {
        "클릭": clk,
        "회원가입": df["회원가입"].sum(),
        "구매": df["구매"].sum(),
        "구매매출": df["구매매출"].sum(),
        "가입전환율": safe_div(df["회원가입"].sum(), clk) * 100,
        "구매전환율": safe_div(df["구매"].sum(), clk) * 100,
    }


def braze_kpis(df: pd.DataFrame) -> dict:
    sent = len(df)
    delivered = df["delivered"].sum()
    return {
        "발송": sent,
        "전달": delivered,
        "오픈": df["opened"].sum(),
        "클릭": df["clicked"].sum(),
        "전환": df["converted"].sum(),
        "전환매출": df["conversion_value"].sum(),
        "전달율": safe_div(delivered, sent) * 100,
        "오픈율": safe_div(df["opened"].sum(), delivered) * 100,
        "클릭율": safe_div(df["clicked"].sum(), delivered) * 100,
        "전환율": safe_div(df["converted"].sum(), delivered) * 100,
        "수신거부율": safe_div(df["unsubscribed"].sum(), delivered) * 100,
    }
