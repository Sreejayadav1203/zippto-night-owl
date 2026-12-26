# Zippto Night Owl

Should a 10-minute grocery app keep delivering from midnight to 4 AM?

**Answer:** night orders lose ₹21.52 each today (₹6.3 lakh in 8 weeks). End free night delivery, then test running nights with fewer stores.

**Report:** [Zippto_Night_Owl_Report.pdf](Zippto_Night_Owl_Report.pdf)

| Requirement | File |
|---|---|
| M1 Data quality | [reports/M1_data_quality.md](reports/M1_data_quality.md) |
| M2 Unit economics | [reports/M2_unit_economics.md](reports/M2_unit_economics.md) |
| M3 12 questions | [reports/M3_answers.md](reports/M3_answers.md), [CSV answer table](reports/M3_answer_table.csv) |
| M4 Experiment | [reports/M4_experiment.md](reports/M4_experiment.md) |
| M5 Dashboard | Streamlit app: `streamlit_app.py` |
| M6 CFO memo | [reports/M6_CFO_memo.pdf](reports/M6_CFO_memo.pdf) ([text](reports/M6_CFO_memo.md)) |
| M7 AI judgment | [reports/M7_AI_judgment.md](reports/M7_AI_judgment.md) |
| Bonus | [reports/Bonus.md](reports/Bonus.md) |

## Reproduce
The dataset is not included. Put the competition CSVs in a folder, then:

```bash
pip install -r requirements.txt
python src/analysis.py   path/to/data   # M1, M2, M4, bonus figures
python src/scenarios.py  path/to/data   # memo scenarios
python src/build_answers.py   path/to/data
python src/build_app_data.py  path/to/data
streamlit run streamlit_app.py
```
`src/zippto_queries.sql` holds the cleaning and the 12 queries. `data/orders.parquet` holds cleaned order-level values derived from the competition dataset, with customer IDs replaced by numbers. The raw CSVs are not included.
