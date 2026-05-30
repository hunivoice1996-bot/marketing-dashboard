import pandas as pd
from pathlib import Path

RAW_DIR = Path(__file__).parents[1] / "data" / "raw" / "braze"
OUT_DIR = Path(__file__).parents[1] / "data" / "processed"


def load_campaigns() -> pd.DataFrame:
    files = sorted((RAW_DIR / "campaigns").glob("*.csv"))
    df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    df["sent_at"] = pd.to_datetime(df["sent_at"])
    return df


def load_purchases() -> pd.DataFrame:
    files = sorted(RAW_DIR.glob("purchases_*.csv"))
    df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    df["purchase_at"] = pd.to_datetime(df["purchase_at"])
    return df


def load_users() -> pd.DataFrame:
    # 가장 최신 스냅샷 1개만 사용
    files = sorted(RAW_DIR.glob("users_*.csv"))
    return pd.read_csv(files[-1])


def run():
    campaigns = load_campaigns()
    campaigns.to_parquet(OUT_DIR / "braze_campaigns.parquet", index=False)
    print(f"braze campaigns: {len(campaigns):,}행")

    purchases = load_purchases()
    purchases.to_parquet(OUT_DIR / "braze_purchases.parquet", index=False)
    print(f"braze purchases: {len(purchases):,}행")

    users = load_users()
    users.to_parquet(OUT_DIR / "braze_users.parquet", index=False)
    print(f"braze users: {len(users):,}행")


if __name__ == "__main__":
    run()
