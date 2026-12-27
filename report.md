# Zippto Night Owl: analysis report

## M1. Data quality
```
                                             step    rows
0                                        raw rows  340249
1  UTC-stamped rows (legacy_pos) converted to IST  102224
2                            city spellings fixed  102359
3                          duplicate rows removed    3702
4                               test rows removed     900
5                          cancelled rows removed    8661
6                  refund rows moved to own table   10005
7                          clean delivered orders  316981
```

- Duplicates: same order_id and status from both source systems. Exact-row matching finds only 1,133 of 3,702. Kept the app (IST) copy.
- Timestamps: legacy_pos is UTC, so +05:30; app is already IST. Without this, the night window is wrong.
- City: 13 spellings mapped to 4. Test orders: is_test (customer C_TEST_QA, GMV 1). Refunds: negative rows joined on order_id without the -R suffix.
- Cancelled orders excluded. Checks passed: unique order_id, every refund matches a delivered order, no order/store city mismatch.

## M2. Unit economics (since launch)
Margin = 22% x (GMV - discount) + delivery fee - rider - packaging - night store cost. Refunds are not deducted in the headline; deducting 22% of refunded GMV gives night -24.36, day 94.88.

Margin per order by hour band and city:
```
city         Bengaluru  Gurugram  Hyderabad  Mumbai
band                                               
day 06-22        97.91     98.46      97.78   97.91
late 22-24       88.85     90.26      91.37   90.41
night 00-04      -1.77    -50.65     -52.14   -9.41
```

**Night orders are not margin-positive** (-21.52). Before store cost they earn 48.71; store cost is about 70 per order.

## M3. The 12 questions
Answers and queries: [answers.md](answers.md)

## M4. Experiment: free delivery vs control
Randomisation: split 21,098 / 20,902 (SRM p=0.34), city balance p=0.49, pre-launch orders and GMV not different. Welch tests, 95% CI, per user (per-order rows are user averages).
```
                   metric       free    control     diff   ci_low  ci_high              p
0              pre_orders     3.4076     3.4141  -0.0065  -0.0648   0.0517   8.260000e-01
1                 pre_gmv  1961.7794  1972.9106 -11.1312 -46.1879  23.9255   5.340000e-01
2               converted     0.2153     0.2118   0.0035  -0.0043   0.0114   3.770000e-01
3            night_orders     0.7467     0.6501   0.0966   0.0670   0.1262   1.660000e-10
4              day_orders     3.4539     3.4213   0.0326  -0.0260   0.0912   2.750000e-01
5        night_margin_var    27.8211    40.2984 -12.4774 -14.1554 -10.7993   5.500000e-48
6        total_margin_var   364.3706   371.8357  -7.4650 -13.7720  -1.1580   2.040000e-02
7         night_order_gmv   473.8930   474.3380  -0.4450  -6.4473   5.5572   8.840000e-01
8  night_order_margin_var    36.8883    61.9329 -25.0446 -26.3624 -23.7269  2.440000e-282
```

Conversion and AOV: no significant change. Night frequency: up. Margin: down. Day orders: no significant change.

Weekly night orders per user (novelty check):
```
         week  control  free_delivery  lift_pct
0  2026-09-28   0.0794         0.1084   36.5735
1  2026-10-05   0.0789         0.1003   27.1882
2  2026-10-12   0.0851         0.0954   12.0466
3  2026-10-19   0.0790         0.0904   14.4234
4  2026-10-26   0.0801         0.0883   10.1906
5  2026-11-02   0.0815         0.0917   12.5093
6  2026-11-09   0.0819         0.0880    7.4668
7  2026-11-16   0.0843         0.0842   -0.0289
```

## M5. Dashboard
Live link: https://zippto-night-owl-mwfksw8tiwyxrkujwd4bqf.streamlit.app/

## M6. CFO memo
[CFO_memo.md](CFO_memo.md)

## M7. AI judgment
- Where AI helped: I used Claude to write the cleaning code, SQL, experiment analysis, dashboard, report and memo.
- How it was checked: the AI reran the pipeline in a fresh environment and got the same answer table. The live dashboard shows the same 316,981 delivered orders.
- Where a simple approach goes wrong: removing only exact duplicate rows finds 1,133, but matching order_id and status finds 3,702.

## Bonus
- Night users vs others, day orders per user: 3.45 vs 3.40 before launch, 3.44 vs 3.44 after. Night users do not order meaningfully more by day.
- 4-week night order forecast (linear trend on 8 weeks): 3,436, 3,384, 3,332, 3,281 a week. This is a rough estimate; the recent level is about 3,570.

## Limitations
Store cost is a flat allocation. Store-reduction outcomes are assumptions that need a trial. The experiment covers 8 weeks.
