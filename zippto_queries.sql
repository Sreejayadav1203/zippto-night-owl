-- Zippto Night Owl (DuckDB). Run from the folder holding the CSVs:  duckdb < zippto_queries.sql
-- Cost constants are copied from cost_sheet.json: margin 0.22, packaging 7, night store 2300.

-- CLEANING -------------------------------------------------------------
CREATE TABLE raw AS SELECT * FROM read_csv('orders.csv', header=true, all_varchar=true);
CREATE TABLE stores AS SELECT * FROM read_csv('stores.csv');
CREATE TABLE exp AS SELECT * FROM read_csv('experiment_assignment.csv');
CREATE TABLE rider_cost AS SELECT * FROM read_csv('cost_rider_by_hour.csv');

-- legacy_pos is stamped in UTC ('...Z'); app is IST. One row per (order_id, status).
CREATE TABLE dedup AS
SELECT * EXCLUDE(city, gmv, discount, delivery_fee, promised_minutes, delivered_minutes),
  CASE lower(trim(city))
    WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru' WHEN 'bengaluru' THEN 'Bengaluru'
    WHEN 'bombay' THEN 'Mumbai' WHEN 'mumbai' THEN 'Mumbai'
    WHEN 'gurgaon' THEN 'Gurugram' WHEN 'gurugram' THEN 'Gurugram'
    WHEN 'hyd' THEN 'Hyderabad' WHEN 'hyderabad' THEN 'Hyderabad' END AS city,
  gmv::DOUBLE gmv, discount::DOUBLE discount, delivery_fee::DOUBLE delivery_fee,
  promised_minutes::DOUBLE promised_minutes, delivered_minutes::DOUBLE delivered_minutes,
  CASE WHEN source_system='legacy_pos'
       THEN strptime(created_at,'%Y-%m-%dT%H:%M:%SZ') + INTERVAL 330 MINUTE
       ELSE strptime(created_at,'%Y-%m-%d %H:%M:%S') END AS ist
FROM raw
QUALIFY row_number() OVER (PARTITION BY order_id, status ORDER BY source_system) = 1;

CREATE TABLE refunds AS
SELECT regexp_replace(order_id,'-R$','') order_id, sum(-gmv) refunded, min(ist) refund_ist
FROM dedup WHERE status='REFUNDED' AND lower(is_test)='false' GROUP BY 1;

-- Delivered, non-test orders. Night/day and since-launch come from the ORDER time.
CREATE TABLE o AS
SELECT d.*, coalesce(r.refunded,0) refunded,
  CASE WHEN hour(d.ist)<4 THEN 'night' ELSE 'day' END AS period,
  d.ist >= TIMESTAMP '2026-09-28' AS since_launch
FROM dedup d LEFT JOIN refunds r USING(order_id)
WHERE d.status='DELIVERED' AND lower(d.is_test)='false';

-- Every night-enabled store x every night since launch (56 nights), ordered or not.
CREATE TABLE store_nights AS
SELECT s.store_id, s.city, n.night::DATE night
FROM stores s, generate_series(DATE '2026-09-28', DATE '2026-11-22', INTERVAL 1 DAY) n(night)
WHERE s.night_enabled;

-- Per-order contribution before night store cost.
CREATE TABLE cm AS
SELECT o.*, 0.22*(gmv-discount)+delivery_fee-c.rider_cost_per_order-7.0 AS cm_pre_store
FROM o JOIN rider_cost c ON c.hour=hour(o.ist) WHERE since_launch;

-- Q1
SELECT count(*) AS delivered_orders FROM o;
-- Q2
SELECT city, round(sum(gmv),2) gmv, round(sum(refunded),2) refunds, round(sum(gmv-refunded),2) net_gmv
FROM o WHERE since_launch GROUP BY city ORDER BY net_gmv DESC;
-- Q3
SELECT count(*) FILTER (period='night') night_orders, count(*) all_orders,
  round(100.0*count(*) FILTER (period='night')/count(*),2) night_share_pct FROM o WHERE since_launch;
-- Q4
SELECT period, count(*) orders, round(avg(gmv),2) aov FROM o WHERE since_launch GROUP BY period ORDER BY period DESC;
-- Q5
SELECT period, round(100.0*avg((delivered_minutes<=promised_minutes)::INT),2) on_time_pct
FROM o WHERE since_launch GROUP BY period ORDER BY period DESC;
-- Q6
WITH t AS (SELECT period, count(*) n, sum(cm_pre_store) pre FROM cm GROUP BY period),
     s AS (SELECT count(*)*2300.0 store_cost FROM store_nights)
SELECT period, n orders, round(pre/n,2) cm_before_store,
  round(CASE WHEN period='night' THEN store_cost/n ELSE 0 END,2) store_cost_per_order,
  round((pre - CASE WHEN period='night' THEN store_cost ELSE 0 END)/n,2) cm_per_order
FROM t, s ORDER BY period DESC;
-- Q7
WITH t AS (SELECT city, count(*) n, sum(cm_pre_store) pre FROM cm WHERE period='night' GROUP BY city),
     s AS (SELECT city, count(*)*2300.0 store_cost FROM store_nights GROUP BY city)
SELECT city, n night_orders, round((pre-store_cost)/n,2) cm_per_night_order
FROM t JOIN s USING(city) ORDER BY cm_per_night_order;
-- Q8
WITH c AS (SELECT customer_id, count(*) k FROM o WHERE since_launch AND period='night' GROUP BY 1)
SELECT count(*) night_customers, count(*) FILTER (k>=2) repeaters,
  round(100.0*count(*) FILTER (k>=2)/count(*),2) repeat_rate_pct FROM c;
-- Q9
SELECT period, round(sum(refunded),2) refunded, round(sum(gmv),2) gmv,
  round(100*sum(refunded)/sum(gmv),2) refund_rate_pct FROM o WHERE since_launch GROUP BY period ORDER BY period DESC;
-- Q10
SELECT (SELECT count(*) FROM raw) - (SELECT count(*) FROM dedup) AS duplicate_rows_removed;
-- Q11
SELECT count(*) AS utc_rows FROM raw WHERE created_at LIKE '%Z';
-- Q12
WITH k AS (SELECT customer_id, count(*) n FROM o WHERE since_launch AND period='night' GROUP BY 1),
g AS (SELECT experiment_group grp, count(*) users, sum(coalesce(n,0)) night_orders
      FROM exp LEFT JOIN k USING(customer_id) GROUP BY 1)
SELECT f.users free_users, f.night_orders free_orders, round(f.night_orders/f.users,4) free_per_user,
  c.users control_users, c.night_orders control_orders, round(c.night_orders/c.users,4) control_per_user,
  round(100*((f.night_orders/f.users)/(c.night_orders/c.users)-1),2) lift_pct
FROM g f, g c WHERE f.grp='free_delivery' AND c.grp='control';
