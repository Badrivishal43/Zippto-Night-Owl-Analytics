-- Q1 Delivered orders across all 16 weeks
SELECT COUNT(*) AS delivered FROM clean WHERE status='DELIVERED';

-- Q2 Net GMV since launch by city (INR)
SELECT RANK() OVER (ORDER BY SUM(net_gmv) DESC) AS position,
       city, ROUND(SUM(net_gmv),2) AS net_gmv_inr
FROM post GROUP BY city ORDER BY position;

-- Q3 Night share of post-launch deliveries
SELECT ROUND(100.0*SUM(CASE WHEN period='Night' THEN 1 ELSE 0 END)/COUNT(*),2) AS night_pct
FROM post;

-- q4 Average gross order value
SELECT period, ROUND(AVG(gmv),2) AS aov_inr FROM post GROUP BY period;

-- Q5 On-time deliveries include those exactly at the promised time
SELECT period, ROUND(100*AVG(CASE WHEN delivered_minutes<=promised_minutes THEN 1.0 ELSE 0 END),2) AS on_time_pct
FROM post GROUP BY period;

-- Q6 Fixed costs come from the full store calendar including idle nights
SELECT period, ROUND((SUM(variable_margin) -
       CASE WHEN period='Night' THEN (SELECT SUM(store_cost) FROM nights) ELSE 0 END)
       /COUNT(*),2) AS margin_per_order_inr
FROM post GROUP BY period;

-- Q7 Lowest night margin per order, weighted by order count
SELECT city, ROUND(SUM(margin)/SUM(orders),2) AS margin_per_order_inr
FROM nights GROUP BY city HAVING SUM(orders)>0
ORDER BY SUM(margin)/SUM(orders) LIMIT 1;

-- Q8 Repeat rate among customers who ordered at night
WITH buyers AS (
  SELECT customer_id, COUNT(*) AS n FROM post
  WHERE period='Night' GROUP BY customer_id
)
SELECT COUNT(*) AS buyers, SUM(n>=2) AS repeat_buyers,
       ROUND(100.0*SUM(n>=2)/COUNT(*),2) AS repeat_pct FROM buyers;

-- Q9 Refunded value as a percentage of gross GMV
SELECT period, ROUND(100.0*SUM(gmv-net_gmv)/SUM(gmv),2) AS refund_pct
FROM post GROUP BY period;

-- Q10 Extra raw order IDs removed after M1 verified equivalent records
SELECT COUNT(*)-COUNT(DISTINCT order_id) AS duplicates FROM raw_orders;

-- Q11 UTC records before filtering
SELECT COUNT(*) AS utc_rows FROM raw_orders WHERE source_system='legacy_pos';

-- Q12 Keep assigned customers with zero night orders in the denominator
WITH counts AS (
  SELECT a.experiment_group AS arm, a.customer_id, COUNT(p.order_id) AS n
  FROM assignments a LEFT JOIN post p
    ON a.customer_id=p.customer_id AND p.period='Night'
  GROUP BY a.experiment_group,a.customer_id
), rates AS (
  SELECT AVG(CASE WHEN arm='free_delivery' THEN n END) AS treatment,
         AVG(CASE WHEN arm='control' THEN n END) AS control FROM counts
)
SELECT ROUND(treatment,6) AS free_delivery_per_user,
       ROUND(control,6) AS control_per_user,
       ROUND(100*(treatment/NULLIF(control,0)-1),2) AS lift_pct FROM rates;
