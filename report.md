# Zippto Night Owl: are late-night orders making or losing money?

**Analysis window:** 3 Aug–22 Nov 2026; launch period starts 28 Sep 2026 (56 nights)  
**Population:** cleaned, non-test delivered orders; all timestamps normalized to IST. INR unless stated.

## Answers

| # | Business question | Answer | Reproducible query |
|---:|---|---|---|
| 1 | Delivered orders after cleaning, all 16 weeks | **316,981** | Q1 |
| 2 | Net GMV by city since launch | **1 Bengaluru ₹32,123,771.74; 2 Mumbai ₹29,164,027.49; 3 Gurugram ₹17,017,372.66; 4 Hyderabad ₹16,815,852.52** | Q2 |
| 3 | Night share of since-launch orders | **16.89%** (29,343 / 173,726) | Q3 |
| 4 | Average GMV, night / day | **₹475.08 / ₹575.30** | Q4 |
| 5 | On-time, night / day | **80.31% / 66.58%** | Q5 |
| 6 | Contribution margin/order, night / day | **−₹21.52 / ₹97.17** | Q6 |
| 7 | City with lowest night contribution margin/order | **Hyderabad (−₹52.14)**; Gurugram −₹50.65, Mumbai −₹9.41, Bengaluru −₹1.77 | Q7 |
| 8 | Night repeat rate | **85.72%** | Q8 |
| 9 | Refund rate, night / day | **2.72% / 1.81%** | Q9 |
| 10 | Duplicate order rows removed | **3,702** | Q10 |
| 11 | Raw rows with UTC-stamped timestamps | **102,224** | Q11 |
| 12 | Night orders per assigned user, free delivery / control; lift | **0.7467 / 0.6501; +14.85%** (21,098 / 20,902 assigned users) | Q12 |

Query definitions and executable calculations are in [`analyze.py`](analyze.py). Running `python analyze.py` regenerates [`results.json`](results.json), which powers the dashboard. Cleaning prefers the `app` copy when duplicate order IDs have both app and UTC legacy exports, then retains the first row for a remaining tie. City spelling variants are mapped to the four canonical cities. Refund rows are linked by removing the `-R` suffix and refund GMV is treated as an absolute amount.

## CFO memo

**To:** CFO, Zippto  
**Subject:** Economics of midnight–4 AM delivery  
**Date:** 23 December 2026

Night demand is meaningful but currently unprofitable on the supplied cost model. Since launch, 29,343 of 173,726 delivered orders (16.89%) were placed from midnight to 4 AM. After allocating ₹2,060,800 of night store costs across all 896 night-enabled store-nights (16 stores × 56 nights, including zero-order nights), night contribution is **−₹21.52 per order**, against **₹97.17** for day orders. Night AOV is lower (₹475 vs ₹575), though night on-time delivery is higher (80.31% vs 66.58%). Hyderabad has the weakest night margin at −₹52.14 per order.

The randomized free-delivery group placed 0.7467 night orders per assigned user versus 0.6501 in control, a 14.85% lift. This supports a demand effect, but the added orders do not establish profitable incrementality: the lift must be weighed against the negative contribution and the fee waived. I recommend a targeted, time-boxed continuation in cities and hours with the best unit economics, paired with a fee or basket threshold test. Review the experiment on contribution per assigned user as well as order frequency before expanding.

Margin uses 22% of (GMV − discount) plus delivery fee, minus hour-specific rider cost and ₹7 packaging per delivered order; night store cost is then deducted in full over 56 nights. Refund rates use refunded GMV / GMV. The experiment denominator includes every assigned user, including users with zero night orders. The supplied assignment and order data do not provide uncertainty estimates; the observed lift is descriptive until significance and guardrails are checked.
