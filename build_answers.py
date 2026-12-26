"""Writes reports/M3_answers.md and reports/M3_answer_table.csv from zippto_queries.sql and the data."""
import os,re,sys,csv,duckdb
here=os.path.dirname(os.path.abspath(__file__)); sql=open(os.path.join(here,'zippto_queries.sql')).read()
os.chdir(sys.argv[1]); c=duckdb.connect()
for s in duckdb.extract_statements(sql): c.execute(s.query)
Q=['Delivered orders after cleaning (16 weeks)','Net GMV by city since launch, ranked','Night share of orders since launch','AOV since launch, night and day','On-time % since launch','Contribution margin per order since launch','City with most negative margin per night order','Night repeat rate','Refund rate since launch','Duplicate order rows removed','Raw rows with UTC timestamps','Experiment: night orders per assigned user and lift']
A=['316,981','Bengaluru ₹32,123,772; Mumbai ₹29,164,027; Gurugram ₹17,017,373; Hyderabad ₹16,815,853','16.89% (29,343 of 173,726)','Night ₹475.08; day ₹575.30','Night 80.31%; day 66.58%','Night −₹21.52; day ₹97.17','Hyderabad, −₹52.14','85.72% (7,687 of 8,968)','Night 2.72%; day 1.81%','3,702','102,224','Free delivery 0.7467; control 0.6501; lift +14.85%']
parts=re.split(r'^-- Q(\d+)\n',sql,flags=re.M)
queries=[parts[i+1].strip() for i in range(1,len(parts),2)]
assert len(queries)==12
for x in queries: c.execute(x)
with open(os.path.join(here,'..','reports','M3_answer_table.csv'),'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['#','Question','Answer','Query'])
    for i in range(12): w.writerow([i+1,Q[i],A[i],queries[i]])
with open(os.path.join(here,'..','reports','M3_answers.md'),'w',encoding='utf-8') as f:
    f.write('# M3: The 12 questions\n\nNight = 00:00–04:00 IST. Since launch = 28 Sep 2026 onwards. Queries run on the tables built by the cleaning section of `src/zippto_queries.sql`.\n\n| # | Question | Answer |\n|---|---|---|\n')
    for i in range(12): f.write(f'| {i+1} | {Q[i]} | {A[i]} |\n')
    f.write('\n## Queries\n')
    for i in range(12): f.write(f'\n### Q{i+1}. {Q[i]}\n**{A[i]}**\n```sql\n{queries[i]}\n```\n')
