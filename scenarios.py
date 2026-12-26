"""Usage: python scenarios.py <data folder>. Decision scenarios, per 8 weeks of nights."""
import os,sys,duckdb
here=os.path.dirname(os.path.abspath(__file__)); sql=open(os.path.join(here,'zippto_queries.sql')).read()
os.chdir(sys.argv[1]); c=duckdb.connect()
for s in duckdb.extract_statements(sql): c.execute(s.query)
for label,cond,weeks in [('all 8 weeks',"true",8),('weeks 5-8 only',"ist>=TIMESTAMP '2026-10-26'",4)]:
    for grp in ['control','free_delivery']:
        df=c.execute(f"""with t as (select cm.city, count(*) n, sum(cm_pre_store) pre from cm join exp using(customer_id)
          where period='night' and experiment_group='{grp}' and {cond} group by 1)
          select city, n*(select count(*) from exp)/(select count(*) from exp where experiment_group='{grp}')*8/{weeks} orders,
          pre*(select count(*) from exp)/(select count(*) from exp where experiment_group='{grp}')*8/{weeks} pre from t order by 1""").df().set_index('city')
        df['profit']=df.pre-4*56*2300; df['orders_per_night']=df.orders/56; df['two_store_profit']=df.pre-2*56*2300
        df['retention_needed_2_stores']=2*56*2300/df.pre
        print('\n##',label,'| everyone behaves like',grp); print(df.round(2).to_string())
        print('all four cities',round(df.profit.sum()),'| Bengaluru+Mumbai',round(df.profit[['Bengaluru','Mumbai']].sum()))
