import pandas as pd
import streamlit as st
from pathlib import Path

PROCESSED = Path(__file__).parents[2] / "data" / "processed"


@st.cache_data(ttl=3600)
def channel() -> pd.DataFrame:
    return pd.read_parquet(PROCESSED / "channel_merged.parquet")


@st.cache_data(ttl=3600)
def appsflyer() -> pd.DataFrame:
    return pd.read_parquet(PROCESSED / "appsflyer_merged.parquet")


@st.cache_data(ttl=3600)
def braze_campaigns() -> pd.DataFrame:
    return pd.read_parquet(PROCESSED / "braze_campaigns.parquet")


@st.cache_data(ttl=3600)
def braze_purchases() -> pd.DataFrame:
    return pd.read_parquet(PROCESSED / "braze_purchases.parquet")


@st.cache_data(ttl=3600)
def braze_users() -> pd.DataFrame:
    return pd.read_parquet(PROCESSED / "braze_users.parquet")
