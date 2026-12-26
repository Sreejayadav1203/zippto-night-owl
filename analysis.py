"""Usage: python analysis.py <folder with the CSVs>. Prints every figure used in reports M1, M2, M4 and the bonuses."""
import sys, os, numpy as np, pandas as pd, duckdb
from scipy import stats
pd.set_option('display.width',220); pd.set_option('display.max_rows',300); pd.set_option('display.max_columns',40)
here=os.path.dirname(os.path.abspath(__file__)); sql=open(os.path.join(here,'zippto_queries.sql')).read()
os.chdir(sys.argv[1]); c=duckdb.connect()
for s in duckdb.extract_statements(sql): c.execute(s.query)
def q(t,s): print('\n##',t); print(c.execute(s).df().to_string(index=False))
def out(t,df): print('\n##',t); print(df.to_string())

# ---------- M1
q('M1 raw','select count(*) rows_, count(distinct order_id) ids, count(*) filter(where created_at like \'%Z\') utc, count(*) filter(where lower(is_test)=\'true\') test_rows, count(*) filter(where status=\'REFUNDED\') refund_rows, count(*) filter(where status=\'CANCELLED\') cancel_rows, count(*) filter(where status=\'DELIVERED\') delivered_rows from raw')
q('M1 city spellings raw','select city, count(*) n from raw group by 1 order by 1')
q('M1 noncanonical city rows',"select count(*) from raw where city not in ('Bengaluru','Mumbai','Gurugram','Hyderabad')")
q('M1 dups',"select (select count(*) from raw)-(select count(*) from (select distinct * from raw)) exact_copies, (select count(*) from raw)-(select count(*) from dedup) all_dups")
q('M1 dups by status,test',"with g as (select status,is_test,order_id,count(*)-1 x from raw group by all) select status,is_test,sum(x) from g group by all order by all")
q('M1 after dedup',"select lower(is_test) t,status,count(*) from dedup group by all order by all")
q('M1 utc date/night shift',"""select count(*) filter(where cast(strptime(created_at,'%Y-%m-%dT%H:%M:%SZ') as date)<>ist::date) date_changes,
 count(*) filter(where (hour(strptime(created_at,'%Y-%m-%dT%H:%M:%SZ'))<4) <> (hour(ist)<4)) night_flag_changes from dedup where source_system='legacy_pos' and status='DELIVERED' and lower(is_test)='false'""")
q('M1 night share if UTC not converted',"""with a as (select case when source_system='legacy_pos' then ist - interval 330 minute else ist end t from o) select count(*) filter(where t>='2026-09-28' and hour(t)<4) night, 100.0*count(*) filter(where t>='2026-09-28' and hour(t)<4)/count(*) filter(where t>='2026-09-28') share from a""")
q('M1 GMV before/after',"select (select sum(gmv::double) from raw where status='DELIVERED') raw_delivered_gmv, (select sum(gmv) from o) clean_gmv, (select sum(refunded) from o) refunds")
q('M1 integrity',"""select
 (select count(*) from dedup where status='DELIVERED' and delivered_minutes is null) delivered_missing_min,
 (select count(*) from o join stores s using(store_id) where o.city<>s.city) city_store_mismatch,
 (select count(*) from o join read_csv('riders.csv') r using(rider_id) where o.city<>r.city) city_rider_mismatch,
 (select count(*) from o where customer_id not in (select customer_id from exp)) no_assignment,
 (select count(*) from o where discount<0 or gmv<=0) bad_money,
 (select count(*) from o join read_csv('customers.csv') cu using(customer_id) where o.ist::date<cu.signup_date) order_before_signup,
 (select count(*) from o join read_csv('customers.csv') cu using(customer_id) where o.city<>cu.city) order_city_ne_home""")

# ---------- order-level frame
o=c.execute("select * from o").df()
st=pd.read_csv('stores.csv'); e=pd.read_csv('experiment_assignment.csv'); cu=pd.read_csv('customers.csv')
o['hr']=o.ist.dt.hour
o['rider']=np.select([o.hr<4,(o.hr<6)|(o.hr>=22)],[58,42],34)
o['netrev']=.22*(o.gmv-o.discount)+o.delivery_fee
o['date']=o.ist.dt.normalize()
night=o.period=='night'
k=o[night].groupby(['store_id','date']).order_id.transform('size')
o['store']=0.0; o.loc[night,'store']=2300/k
o['cm']=o.netrev-o.rider-7-o.store
o['band']=pd.cut(o.hr,[-1,1,3,5,11,17,21,23],labels=['00-02','02-04','04-06','06-12','12-18','18-22','22-24'])
s=o[o.since_launch].copy()

# ---------- M2
def econ(g):
    t=g.agg(orders=('order_id','size'),gmv=('gmv','mean'),discount=('discount','mean'),net_rev=('netrev','mean'),fee=('delivery_fee','mean'),rider=('rider','mean'),store=('store','mean'),cm=('cm','mean'),total_cm=('cm','sum'))
    t['packaging']=7.0; return t.round(2)
out('M2 period',econ(s.groupby('period')))
out('M2 band',econ(s.groupby('band',observed=True)))
out('M2 city x band',econ(s.groupby(['city','band'],observed=True)))
out('M2 city x period',econ(s.groupby(['city','period'])))
x=s[s.period=='night'].groupby(['city','store_id']).agg(orders=('order_id','size'),cm=('cm','sum')); x['per_night']=x.orders/56; out('M2 night by store',x.round(1))

# ---------- M4
def ztest(a,b):
    d=a.mean()-b.mean(); se=np.sqrt(a.var()/len(a)+b.var()/len(b)); return dict(free=a.mean(),control=b.mean(),diff=d,lo=d-1.96*se,hi=d+1.96*se,lift_pct=100*d/b.mean() if b.mean() else np.nan,p=2*stats.norm.sf(abs(d/se)))
u=e.merge(cu,on='customer_id').set_index('customer_id')
def per(df,col,name,fn='size'):
    u[name]=df.groupby('customer_id')[col].agg(fn).reindex(u.index).fillna(0)
pre=o[~o.since_launch]
per(pre,'order_id','pre_orders'); per(pre,'gmv','pre_gmv','sum'); per(pre,'cm','pre_cm','sum')
for nm,df in [('night',s[s.period=='night']),('day',s[s.period=='day']),('total',s)]:
    per(df,'order_id',nm+'_orders'); per(df,'gmv',nm+'_gmv','sum'); per(df,'cm',nm+'_cm_all','sum')
    df=df.assign(cm_pre=df.netrev-df.rider-7, cm_ref=df.netrev-df.rider-7-df.refunded)
    per(df,'cm_pre',nm+'_cm','sum'); per(df,'cm_ref',nm+'_cm_after_refunds','sum'); per(df,'refunded',nm+'_ref','sum')
u['night_conv']=(u.night_orders>0).astype(float); u['pre_any']=(u.pre_orders>0).astype(float)
u['tenure']=(pd.Timestamp('2026-09-28')-pd.to_datetime(u.signup_date)).dt.days
u['pre_aov']=u.pre_gmv/u.pre_orders.replace(0,np.nan)
f=u[u.experiment_group=='free_delivery']; k_=u[u.experiment_group=='control']
n=len(u); print('\n## M4 SRM',len(f),len(k_),'p=',stats.chisquare([len(f),len(k_)]).pvalue)
tb=pd.crosstab(u.city,u.experiment_group); out('M4 city balance',tb); print('p=',stats.chi2_contingency(tb)[1])
rows={}
for m in ['tenure','pre_any','pre_orders','pre_gmv','pre_cm','pre_aov']:
    r=ztest(f[m].dropna(),k_[m].dropna()); r['smd']=r['diff']/np.sqrt((f[m].var()+k_[m].var())/2); rows[m]=r
out('M4 balance',pd.DataFrame(rows).T.round(4))
rows={}
for m in ['night_conv','night_orders','day_orders','total_orders','night_cm','day_cm','total_cm','night_cm_after_refunds','total_cm_after_refunds','night_gmv','total_gmv']:
    rows[m]=ztest(f[m],k_[m])
# AOV and refund rate: ratio metrics, delta method with customer as the unit
def ratio(g,num,den):
    R=g[num].sum()/g[den].sum(); z=g[num]-R*g[den]; return R, z.var()/len(g)/g[den].mean()**2
for nm,num,den in [('night_AOV','night_gmv','night_orders'),('day_AOV','day_gmv','day_orders'),('night_margin_per_order','night_cm','night_orders'),('night_refund_rate','night_ref','night_gmv')]:
    a,va=ratio(f,num,den); b,vb=ratio(k_,num,den); d=a-b; se=np.sqrt(va+vb)
    rows[nm]=dict(free=a,control=b,diff=d,lo=d-1.96*se,hi=d+1.96*se,lift_pct=100*d/b,p=2*stats.norm.sf(abs(d/se)))
out('M4 effects per assigned user',pd.DataFrame(rows).T.round(4))
rows={}
for m in ['night_orders','day_orders','total_orders','total_cm','night_cm']:
    cov=u.pre_orders if 'orders' in m else u.pre_cm
    th=np.cov(u[m],cov)[0,1]/cov.var(); adj=u[m]-th*(cov-cov.mean())
    rows[m]=ztest(adj[f.index],adj[k_.index])
out('M4 CUPED (pre-period adjusted)',pd.DataFrame(rows).T.round(4))
rows={}
s['wk']=(s.date-pd.Timestamp('2026-09-28')).dt.days//7+1
for w in range(1,9):
    cnt=s[(s.wk==w)&(s.period=='night')].groupby('customer_id').size().reindex(u.index).fillna(0)
    r=ztest(cnt[f.index],cnt[k_.index]); cv=(cnt>0).astype(float); r['conv_diff_pp']=100*(cv[f.index].mean()-cv[k_.index].mean()); rows[w]=r
wk=pd.DataFrame(rows).T; out('M4 weekly night orders per user',wk.round(4))
sl=stats.linregress(wk.index.astype(float),wk.lift_pct.astype(float)); print('lift trend pts/week',sl.slope,'p',sl.pvalue)
# per-user slope test for novelty: (weeks 5-8) minus (weeks 1-4)
half=s[s.period=='night'].assign(h=lambda d:np.where(d.wk<=4,1,2)).groupby(['customer_id','h']).size().unstack().reindex(u.index).fillna(0)
ch=half[2]-half[1]; out('M4 novelty: change in night orders, weeks 5-8 vs 1-4',pd.DataFrame([ztest(ch[f.index],ch[k_.index])]).round(4))

# ---------- Bonus: day orders of night users (difference in differences)
u['nu']=np.where(u.night_orders>0,'night user','never at night')
g=u[u.pre_orders>0].groupby('nu')[['pre_orders','day_orders','night_orders']].mean(); g['day_change']=g.day_orders-g.pre_orders; out('BONUS night users day orders',g.round(4))
ctl=u[(u.experiment_group=='control')]
g=ctl.groupby('nu')[['pre_orders','day_orders']].mean(); out('BONUS control only',g.round(4))
ch=u.day_orders-u.pre_orders; print('DiD night-user minus other',ztest(ch[u.night_orders>0],ch[u.night_orders==0]))

# ---------- Bonus: forecast
d=s[s.period=='night'].groupby(['date','city']).size().unstack()
def fc(train,h):
    lvl=train.tail(28).mean(); dow=(train/train.mean()).groupby(train.index.dayofweek).mean()
    idx=pd.date_range(train.index[-1]+pd.Timedelta('1D'),periods=h)
    return pd.DataFrame(dow.loc[idx.dayofweek].values*lvl.values,index=idx,columns=train.columns)
for split in [28,42]:
    p=fc(d.iloc[:split],14); a=d.iloc[split:split+14]
    print('backtest train',split,'daily MAPE by city',(abs(p-a)/a).mean().round(3).to_dict(),'2wk total error %',round(100*(p.values.sum()/a.values.sum()-1),2))
p=fc(d,28); wkf=p.groupby(np.arange(28)//7).sum().round(0); wkf.index=p.index[::7]
res=(d-d.groupby(d.index.dayofweek).transform('mean')); err=res.sum(axis=1).std()*np.sqrt(7)
wkf['total']=wkf.sum(axis=1); out('BONUS forecast weekly night orders',wkf); print('approx 95% weekly total +/-',round(1.96*err))
out('actual weekly',d.groupby(np.arange(len(d))//7).sum().assign(total=lambda t:t.sum(axis=1)))
