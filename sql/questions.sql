-- Q1
SELECT COUNT(*) delivered_orders FROM o;
-- Q2
SELECT city, ROUND(SUM(gmv-refund),2) net_gmv FROM o WHERE since_launch GROUP BY city ORDER BY 2 DESC;
-- Q3
SELECT ROUND(100.0*AVG(is_night::INT),2) night_share_pct FROM o WHERE since_launch;
-- Q4
SELECT is_night, ROUND(AVG(gmv),2) aov FROM o WHERE since_launch GROUP BY 1;
-- Q5
SELECT is_night, ROUND(100.0*AVG((delivered_minutes<=promised_minutes)::INT),2) on_time_pct FROM o WHERE since_launch GROUP BY 1;
-- Q6
SELECT is_night, ROUND(SUM(margin)/COUNT(*),2) margin_per_order FROM o WHERE since_launch GROUP BY 1;
-- Q7
SELECT city, ROUND(SUM(margin)/COUNT(*),2) night_margin_per_order FROM o WHERE since_launch AND is_night GROUP BY 1 ORDER BY 2;
-- Q8
SELECT ROUND(100.0*AVG((n>=2)::INT),2) night_repeat_pct FROM (SELECT customer_id, COUNT(*) n FROM o WHERE since_launch AND is_night GROUP BY 1);
-- Q9
SELECT is_night, ROUND(100.0*SUM(refund)/SUM(gmv),3) refund_rate_pct FROM o WHERE since_launch GROUP BY 1;
-- Q10
SELECT rows FROM log WHERE step='duplicate rows removed';
-- Q11
SELECT COUNT(*) utc_rows FROM read_csv_auto('data/raw/orders.csv') WHERE source_system='legacy_pos';
-- Q12
WITH u AS (SELECT experiment_group g, COUNT(*) users FROM read_csv_auto('data/raw/experiment_assignment.csv') GROUP BY 1),
n AS (SELECT experiment_group g, COUNT(*) orders FROM o WHERE since_launch AND is_night GROUP BY 1),
p AS (SELECT g, orders, users, orders*1.0/users per_user FROM n JOIN u USING(g))
SELECT *, ROUND(100*(per_user/(SELECT per_user FROM p WHERE g='control')-1),2) lift_pct FROM p;
