# 마케팅 통합 대시보드

채널 광고 · 앱스플라이어(MMP) · Braze CRM RAW 데이터를 적재해 Streamlit으로 시각화하는 대시보드입니다. (2025 Q1 샘플 데이터)

## 페이지

| 페이지 | 내용 |
|---|---|
| 홈(개요) | 전체 KPI · 일별 비용/매출/ROAS · 채널 매출 비중 |
| 채널 성과 | 채널/캠페인/소재별 성과, CTR·CPC·CPA·ROAS |
| 앱스플라이어 | MMP 기준 전환 퍼널, 미디어소스별 분석 |
| 어트리뷰션 비교 | 채널 자체집계 vs MMP 갭 분석 |
| Braze CRM | 캠페인·세그먼트·A/B·구매 분석 |

## 로컬 실행

```bash
pip install -r requirements.txt
python -m etl.run_daily          # data/raw → data/processed 파케이 생성
streamlit run app/main.py
```

## 데이터 갱신

`data/raw/channel/` · `data/raw/appsflyer/` 에 `YYYY-MM-DD.csv`를 추가한 뒤
`python -m etl.run_daily` 실행 → 대시보드 새로고침.

## 폴더 구조

```
marketing-dashboard/
├── app/                # Streamlit 앱
│   ├── main.py         # 진입점(홈)
│   ├── pages/          # 멀티페이지
│   └── components/     # data_loader · theme · metrics
├── etl/                # CSV → parquet 적재 파이프라인
├── data/
│   ├── raw/            # 원본 CSV
│   └── processed/      # 가공된 parquet
└── requirements.txt
```

## 배포

[Streamlit Community Cloud](https://share.streamlit.io/) 에서 이 저장소를 연결하고
메인 파일을 `app/main.py` 로 지정하면 외부 공개 URL이 발급됩니다.
