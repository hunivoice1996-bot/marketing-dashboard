import pandas as pd
from pathlib import Path

RAW_DIR = Path(__file__).parents[1] / "data" / "raw" / "appsflyer"
OUT_FILE = Path(__file__).parents[1] / "data" / "processed" / "appsflyer_merged.parquet"


def load_all() -> pd.DataFrame:
    files = sorted(RAW_DIR.glob("*.csv"))
    df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    df["일"] = pd.to_datetime(df["일"])
    return df


def run():
    df = load_all()
    df.to_parquet(OUT_FILE, index=False)
    print(f"appsflyer: {len(df):,}행 → {OUT_FILE}")


if __name__ == "__main__":
    run()
