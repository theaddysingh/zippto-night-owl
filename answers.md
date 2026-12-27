# Answer table

## Q1
```
 delivered_orders
           316981
```
```sql
SELECT COUNT(*) delivered_orders FROM o;
```

## Q2
```
     city     net_gmv
Bengaluru 32123771.74
   Mumbai 29164027.49
 Gurugram 17017372.66
Hyderabad 16815852.52
```
```sql
SELECT city, ROUND(SUM(gmv-refund),2) net_gmv FROM o WHERE since_launch GROUP BY city ORDER BY 2 DESC;
```

## Q3
```
 night_share_pct
           16.89
```
```sql
SELECT ROUND(100.0*AVG(is_night::INT),2) night_share_pct FROM o WHERE since_launch;
```

## Q4
```
 is_night    aov
    False 575.30
     True 475.08
```
```sql
SELECT is_night, ROUND(AVG(gmv),2) aov FROM o WHERE since_launch GROUP BY 1;
```

## Q5
```
 is_night  on_time_pct
    False        66.58
     True        80.31
```
```sql
SELECT is_night, ROUND(100.0*AVG((delivered_minutes<=promised_minutes)::INT),2) on_time_pct FROM o WHERE since_launch GROUP BY 1;
```

## Q6
```
 is_night  margin_per_order
    False             97.17
     True            -21.52
```
```sql
SELECT is_night, ROUND(SUM(margin)/COUNT(*),2) margin_per_order FROM o WHERE since_launch GROUP BY 1;
```

## Q7
```
     city  night_margin_per_order
Hyderabad                  -52.14
 Gurugram                  -50.65
   Mumbai                   -9.41
Bengaluru                   -1.77
```
```sql
SELECT city, ROUND(SUM(margin)/COUNT(*),2) night_margin_per_order FROM o WHERE since_launch AND is_night GROUP BY 1 ORDER BY 2;
```

## Q8
```
 night_repeat_pct
            85.72
```
```sql
SELECT ROUND(100.0*AVG((n>=2)::INT),2) night_repeat_pct FROM (SELECT customer_id, COUNT(*) n FROM o WHERE since_launch AND is_night GROUP BY 1);
```

## Q9
```
 is_night  refund_rate_pct
    False            1.810
     True            2.719
```
```sql
SELECT is_night, ROUND(100.0*SUM(refund)/SUM(gmv),3) refund_rate_pct FROM o WHERE since_launch GROUP BY 1;
```

## Q10
```
 rows
 3702
```
```sql
SELECT rows FROM log WHERE step='duplicate rows removed';
```

## Q11
```
 utc_rows
   102224
```
```sql
SELECT COUNT(*) utc_rows FROM read_csv_auto('data/raw/orders.csv') WHERE source_system='legacy_pos';
```

## Q12
```
            g  orders  users  per_user  lift_pct
      control   13589  20902  0.650129      0.00
free_delivery   15754  21098  0.746706     14.85
```
```sql
WITH u AS (SELECT experiment_group g, COUNT(*) users FROM read_csv_auto('data/raw/experiment_assignment.csv') GROUP BY 1),
n AS (SELECT experiment_group g, COUNT(*) orders FROM o WHERE since_launch AND is_night GROUP BY 1),
p AS (SELECT g, orders, users, orders*1.0/users per_user FROM n JOIN u USING(g))
SELECT *, ROUND(100*(per_user/(SELECT per_user FROM p WHERE g='control')-1),2) lift_pct FROM p;
```
