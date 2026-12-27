import pandas as pd
d = pd.read_parquet('data/orders_clean.parquet'); p = d[d.since_launch]
t = lambda x: '```\n' + x.to_string() + '\n```\n'
r = '# Zippto Night Owl: analysis report\n\n## M1. Data quality\n' + t(pd.read_csv('data/cleaning_log.csv'))
r += '''
- Duplicates: same order_id and status from both source systems. Exact-row matching finds only 1,133 of 3,702. Kept the app (IST) copy.
- Timestamps: legacy_pos is UTC, so +05:30; app is already IST. Without this, the night window is wrong.
- City: 13 spellings mapped to 4. Test orders: is_test (customer C_TEST_QA, GMV 1). Refunds: negative rows joined on order_id without the -R suffix.
- Cancelled orders excluded. Checks passed: unique order_id, every refund matches a delivered order, no order/store city mismatch.

## M2. Unit economics (since launch)
Margin = 22% x (GMV - discount) + delivery fee - rider - packaging - night store cost. Refunds are not deducted in the headline; deducting 22% of refunded GMV gives night -24.36, day 94.88.

Margin per order by hour band and city:
''' + t(p.groupby(['band','city']).margin.mean().unstack().round(2))
r += '\n**Night orders are not margin-positive** (-21.52). Before store cost they earn 48.71; store cost is about 70 per order.\n\n## M4. Experiment: free delivery vs control\nRandomisation: split 21,098 / 20,902 (SRM p=0.34), city balance p=0.49, pre-launch orders and GMV not different. Welch tests, 95% CI, per user (per-order rows are user averages).\n'
r += t(pd.read_csv('data/experiment_results.csv')) + '\nConversion and AOV: no significant change. Night frequency: up. Margin: down. Day orders: no significant change.\n\nWeekly night orders per user (novelty check):\n' + t(pd.read_csv('data/weekly_lift.csv').round(4))
r += '''
## Bonus
- Night users vs others, day orders per user: 3.45 vs 3.40 before launch, 3.44 vs 3.44 after. Night users do not order meaningfully more by day.
- 4-week night order forecast (linear trend on 8 weeks): 3,436, 3,384, 3,332, 3,281 a week. This is a rough estimate; the recent level is about 3,570.

## Limitations
Store cost is a flat allocation. Store-reduction outcomes are assumptions that need a trial. The experiment covers 8 weeks.
'''
open('report.md','w').write(r)
