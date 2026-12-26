"""Usage: python build_app_data.py <data folder>. Writes ../data/orders.parquet for the Streamlit app."""
import os,sys,duckdb
here=os.path.dirname(os.path.abspath(__file__)); sql=open(os.path.join(here,'zippto_queries.sql')).read()
os.chdir(sys.argv[1]); c=duckdb.connect()
for s in duckdb.extract_statements(sql): c.execute(s.query)
out=os.path.join(here,'..','data','orders.parquet')
c.execute(f"""COPY (SELECT dense_rank() OVER (ORDER BY customer_id)::USMALLINT cust, o.city, store_id store,
 (date_diff('day',DATE '2026-08-03',ist::date)//7+1)::UTINYINT AS week, date_diff('day',DATE '2026-08-03',ist::date)::UTINYINT AS day,
 hour(ist)::UTINYINT AS hr, experiment_group grp, gmv, discount, delivery_fee fee, refunded,
 (delivered_minutes<=promised_minutes)::UTINYINT ontime
 FROM o JOIN exp USING(customer_id) ORDER BY ist, order_id) TO '{out}' (FORMAT parquet, COMPRESSION zstd)""")
