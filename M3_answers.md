# M3: The 12 questions

Night = 00:00–04:00 IST. Since launch = 28 Sep 2026 onwards. Queries run on the tables built by the cleaning section of `src/zippto_queries.sql`.

| # | Question | Answer |
|---|---|---|
| 1 | Delivered orders after cleaning (16 weeks) | 316,981 |
| 2 | Net GMV by city since launch, ranked | Bengaluru ₹32,123,772; Mumbai ₹29,164,027; Gurugram ₹17,017,373; Hyderabad ₹16,815,853 |
| 3 | Night share of orders since launch | 16.89% (29,343 of 173,726) |
| 4 | AOV since launch, night and day | Night ₹475.08; day ₹575.30 |
| 5 | On-time % since launch | Night 80.31%; day 66.58% |
| 6 | Contribution margin per order since launch | Night −₹21.52; day ₹97.17 |
| 7 | City with most negative margin per night order | Hyderabad, −₹52.14 |
| 8 | Night repeat rate | 85.72% (7,687 of 8,968) |
| 9 | Refund rate since launch | Night 2.72%; day 1.81% |
| 10 | Duplicate order rows removed | 3,702 |
| 11 | Raw rows with UTC timestamps | 102,224 |
| 12 | Experiment: night orders per assigned user and lift | Free delivery 0.7467; control 0.6501; lift +14.85% |

## Queries

### Q1. Delivered orders after cleaning (16 weeks)
**316,981**
```sql
SELECT count(*) AS delivered_orders FROM o;
```

### Q2. Net GMV by city since launch, ranked
**Bengaluru ₹32,123,772; Mumbai ₹29,164,027; Gurugram ₹17,017,373; Hyderabad ₹16,815,853**
```sql
SELECT city, round(sum(gmv),2) gmv, round(sum(refunded),2) refunds, round(sum(gmv-refunded),2) net_gmv
FROM o WHERE since_launch GROUP BY city ORDER BY net_gmv DESC;
```

### Q3. Night share of orders since launch
**16.89% (29,343 of 173,726)**
```sql
SELECT count(*) FILTER (period='night') night_orders, count(*) all_orders,
  round(100.0*count(*) FILTER (period='night')/count(*),2) night_share_pct FROM o WHERE since_launch;
```

### Q4. AOV since launch, night and day
**Night ₹475.08; day ₹575.30**
```sql
SELECT period, count(*) orders, round(avg(gmv),2) aov FROM o WHERE since_launch GROUP BY period ORDER BY period DESC;
```

### Q5. On-time % since launch
**Night 80.31%; day 66.58%**
```sql
SELECT period, round(100.0*avg((delivered_minutes<=promised_minutes)::INT),2) on_time_pct
FROM o WHERE since_launch GROUP BY period ORDER BY period DESC;
```

### Q6. Contribution margin per order since launch
**Night −₹21.52; day ₹97.17**
```sql
WITH t AS (SELECT period, count(*) n, sum(cm_pre_store) pre FROM cm GROUP BY period),
     s AS (SELECT count(*)*2300.0 store_cost FROM store_nights)
SELECT period, n orders, round(pre/n,2) cm_before_store,
  round(CASE WHEN period='night' THEN store_cost/n ELSE 0 END,2) store_cost_per_order,
  round((pre - CASE WHEN period='night' THEN store_cost ELSE 0 END)/n,2) cm_per_order
FROM t, s ORDER BY period DESC;
```

### Q7. City with most negative margin per night order
**Hyderabad, −₹52.14**
```sql
WITH t AS (SELECT city, count(*) n, sum(cm_pre_store) pre FROM cm WHERE period='night' GROUP BY city),
     s AS (SELECT city, count(*)*2300.0 store_cost FROM store_nights GROUP BY city)
SELECT city, n night_orders, round((pre-store_cost)/n,2) cm_per_night_order
FROM t JOIN s USING(city) ORDER BY cm_per_night_order;
```

### Q8. Night repeat rate
**85.72% (7,687 of 8,968)**
```sql
WITH c AS (SELECT customer_id, count(*) k FROM o WHERE since_launch AND period='night' GROUP BY 1)
SELECT count(*) night_customers, count(*) FILTER (k>=2) repeaters,
  round(100.0*count(*) FILTER (k>=2)/count(*),2) repeat_rate_pct FROM c;
```

### Q9. Refund rate since launch
**Night 2.72%; day 1.81%**
```sql
SELECT period, round(sum(refunded),2) refunded, round(sum(gmv),2) gmv,
  round(100*sum(refunded)/sum(gmv),2) refund_rate_pct FROM o WHERE since_launch GROUP BY period ORDER BY period DESC;
```

### Q10. Duplicate order rows removed
**3,702**
```sql
SELECT (SELECT count(*) FROM raw) - (SELECT count(*) FROM dedup) AS duplicate_rows_removed;
```

### Q11. Raw rows with UTC timestamps
**102,224**
```sql
SELECT count(*) AS utc_rows FROM raw WHERE created_at LIKE '%Z';
```

### Q12. Experiment: night orders per assigned user and lift
**Free delivery 0.7467; control 0.6501; lift +14.85%**
```sql
WITH k AS (SELECT customer_id, count(*) n FROM o WHERE since_launch AND period='night' GROUP BY 1),
g AS (SELECT experiment_group grp, count(*) users, sum(coalesce(n,0)) night_orders
      FROM exp LEFT JOIN k USING(customer_id) GROUP BY 1)
SELECT f.users free_users, f.night_orders free_orders, round(f.night_orders/f.users,4) free_per_user,
  c.users control_users, c.night_orders control_orders, round(c.night_orders/c.users,4) control_per_user,
  round(100*((f.night_orders/f.users)/(c.night_orders/c.users)-1),2) lift_pct
FROM g f, g c WHERE f.grp='free_delivery' AND c.grp='control';
```
