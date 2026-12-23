# Zippto Night Owl

Reproducible analysis and interactive dashboard for the Data Analyst (Gen AI) Round 2 brief. It answers all 12 questions in [`report.md`](report.md), with the definitions and query identifiers shown alongside each answer.

## Run the analysis and dashboard

The official source data is under `data/`. Install the dependencies and run:

```powershell
python analyze.py
streamlit run app.py
```

`analyze.py` uses Python's standard library and regenerates `results.json`. The Streamlit app reads that result file; it has a city filter and displays city GMV, night/day comparisons, experiment results, and cost treatment. The source dataset is excluded from Git via `.gitignore`.

## Cleaning and definitions

- Convert `Z` timestamps to IST (+05:30); interpret naive timestamps as IST.
- Deduplicate on `order_id`, preferring the app record where app and legacy UTC copies coexist.
- Exclude test and non-delivered records from delivered-order metrics.
- Normalize city variants (`BLR`, `Bangalore`, `Bombay`, `Hyd`, `Gurgaon`, case/spacing variants) to four canonical cities.
- Match refund rows by removing the `-R` suffix; refunded GMV is the absolute negative GMV.
- Night is local hour 00:00–03:59; launch begins 28 Sep 2026.
- Contribution margin uses 22% of GMV after discount, plus delivery fee, less hour-specific rider cost and ₹7 packaging. It deducts the entire night-store cost for 16 night-enabled stores × 56 nights, including store-nights with no orders.
- Experiment rates divide night orders by all assigned users in each group, including users with zero night orders.

See [`report.md`](report.md) for the answer table and CFO memo. The generated [`results.json`](results.json) is the dashboard's data source.
