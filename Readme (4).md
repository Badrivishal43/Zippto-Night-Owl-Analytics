# Zippto Night Owl | Should late-night delivery continue?

**Badri Vishal** · India AI Open, Round 2 · Data Analytics

[Open the interactive dashboard](https://badrivishal43.github.io/Zippto-Night-Owl-Analytics/dashboard.html) · [Read the project report](reports/Zippto_Report.pdf) · [View all 12 SQL answers](reports/M3_answers.csv)

**Recommendation** — End blanket free delivery and pilot a minimum basket threshold. Night orders generated ₹14.29 lakh before store costs, but keeping stores open cost ₹20.61 lakh. The resulting eight-week shortfall was **₹6.32 lakh**.

## Economics after launch

The service launched on 28 September 2026. The comparison covers eight weeks through 22 November. Night includes orders placed from midnight up to 4 AM IST, excluding 4 AM.

| Metric | Day | Night |
|---|---:|---:|
| Delivered orders | 144,383 | 29,343 |
| Average order value | ₹575.30 | ₹475.08 |
| Contribution per order | ₹97.17 | −₹21.52 |
| On-time deliveries | 66.58% | 80.31% |
| Refunded value as a share of GMV | 1.81% | 2.72% |

Bengaluru came closest to breaking even at −₹1.77 per night order, followed by Mumbai at −₹9.41. Gurugram lost ₹50.65 and Hyderabad lost ₹52.14 per order. Prioritize the first two cities for the pilot and review store-level demand in the other two before committing to full night staffing.

The calculation follows the supplied cost sheet. Net revenue equals 22% of discounted GMV plus delivery fees. Contribution subtracts hourly rider costs, ₹7 packaging per delivery and ₹2,300 per enabled store per night. Refunds reduce the separately reported net GMV. The calculation covers all 896 store-nights, including a check for nights without orders. At the observed sales mix, stores needed about 48 orders per night to break even and averaged 32.75.

## Did free delivery work?

The experiment assigned 21,098 customers to free delivery and 20,902 to control. All assigned users count toward frequency and conversion, including those who placed zero orders.

| Eight-week outcome | Control | Free delivery |
|---|---:|---:|
| Night orders per assigned user | 0.6501 | 0.7467 |
| Customers placing a night order | 21.18% | 21.53% |
| Variable contribution per assigned user | ₹40.30 | ₹27.82 |

The offer increased orders per user by **14.85%** (95% confidence interval for the absolute increase of 0.067 to 0.126 orders). Variable contribution fell **₹12.48 per user** before shared store costs. Weekly lift fell from 36.57% to approximately zero by the final week.

Among night buyers, 85.72% placed at least two night orders. This describes repeat usage. The experiment tested the delivery fee, so it cannot establish whether keeping stores open improves retention.

## Explore the dashboard

Filter by city, hour band, week or experiment group. Click a city to see stores or an hour band to see individual hours. Select **Hyderabad** and **Late Night** to reproduce 5,061 deliveries and −₹52.14 per order.

The public dashboard uses precomputed aggregates in [dashboard.html](dashboard.html). The [Power BI Desktop file](Zippto%20Dashboard.pbix) is a separate downloadable report. Evening Peak covers 6–10 PM IST. Repeat rate counts buyers with at least two deliveries within the current selection.

## Reproduce the analysis

Use Python 3.12 or 3.13. The analysis uses pandas, NumPy, SciPy and SQLite through Python. Obtain the original Zippto Night Owl v1.1 dataset from the project portal and extract it directly into `data/raw/`. Keep the source files unchanged.

Required files include `orders.csv`, `customers.csv`, `stores.csv`, `riders.csv`, `experiment_assignment.csv`, `cost_rider_by_hour.csv` and `cost_sheet.json`.

Run from the repository root in Windows PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install pandas numpy scipy
python src/01_data_cleaning.py
python src/02_unit_economics.py
python src/03_business_questions.py
python src/04_ab_test.py
```

The cleaning step standardizes city names and converts UTC timestamps to IST before deduplication. From 340,249 raw rows, it removes 3,702 duplicates, 900 test rows and 8,661 cancellations. It links 10,005 refund rows back to their original orders, leaving **316,981 deliveries** across 16 weeks.

Check `data/processed/orders_clean.csv` before running the economics script. The [SQL queries](sql/03_questions.sql) run through the third script. Review the [analysis outputs](reports/) for the day/night comparison, city margins, experiment effects and weekly trends. Rerunning the analysis does not automatically refresh the published HTML snapshot.
