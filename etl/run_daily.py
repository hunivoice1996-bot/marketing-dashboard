"""
매일 실행: python etl/run_daily.py
새 CSV를 data/raw/ 하위에 넣은 뒤 이 스크립트를 실행하면 processed/ 파케이 갱신.
"""
from etl.load_channel import run as run_channel
from etl.load_appsflyer import run as run_appsflyer
from etl.load_braze import run as run_braze

if __name__ == "__main__":
    run_channel()
    run_appsflyer()
    run_braze()
    print("ETL 완료")
