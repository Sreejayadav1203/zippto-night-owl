# M1: Data quality

## Issues, rows affected and fixes

| Issue | Raw rows affected | Fix |
|---|---|---|
| Duplicate rows (same order_id and status) | 3,702 extra rows: 1,133 identical copies, 2,569 differing only in city spelling or timestamp format | Keep one row per (order_id, status), after converting timestamps |
| City spelled 13 ways for 4 cities | 102,359 rows use a non-standard spelling | Trim, lower-case and map (Bangalore, BLR → Bengaluru; Bombay → Mumbai; Gurgaon → Gurugram; Hyd → Hyderabad) |
| Mixed time zones | 102,224 rows are UTC (`legacy_pos`); the rest are IST (`app`) | Add 5 h 30 min to `legacy_pos` rows |
| Test orders (`is_test`, ₹1, customer C_TEST_QA) | 917 rows | Excluded |
| Refunds stored as negative rows | 10,128 rows (10,005 after removing duplicates) | Strip the `-R` suffix from order_id and attach to the original order |
| Refunds stamped 6 hours after the order | All refunds | Night/day and launch period come from the original order's time |
| Cancelled orders | 8,793 rows | Excluded from delivered orders |

## Counts before and after

| Step | Rows | Removed |
|---|---|---|
| Raw file | 340,249 | |
| Remove duplicates | 336,547 | 3,702 (delivered 3,477, cancelled 102, refunds 123) |
| Remove test rows | 335,647 | 900 (test rows left after de-duplication) |
| Set aside cancelled | 326,986 | 8,661 |
| Attach refunds to their orders | **316,981 delivered orders** | 10,005 |

| Measure | Before | After |
|---|---|---|
| Delivered rows | 321,328 | 316,981 |
| Delivered GMV | ₹18.16 crore | ₹17.96 crore (refunds of ₹33.7 lakh shown separately) |
| City values | 13 | 4 |

## Why the time zone fix matters
Among clean delivered orders, converting UTC to IST moves 8,769 to a different date and changes the night/day label of 15,484. Without it, the night share since launch would read 13.76% instead of 16.89%.

## Checks that found no problem
Delivered orders with no delivery time, store city or rider city differing from order city, customers missing from the experiment file, non-positive GMV or negative discount, orders before signup, and order city differing from the customer's city: all zero. No night orders came from stores that are not night-enabled.
