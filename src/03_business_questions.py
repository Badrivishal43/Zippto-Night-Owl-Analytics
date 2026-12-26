from pathlib import Path
import sqlite3
import pandas as pd

root = Path(__file__).resolve().parents[1]
db = sqlite3.connect(':memory:')
def load(table, path, cols):
    df = pd.read_csv(root/path, usecols=cols.split())
    df.to_sql(table, db, index=False, chunksize=5000)
load('clean','data/processed/orders_clean.csv','status')
load('post','data/processed/post_launch_economics.csv','order_id customer_id city period gmv net_gmv delivered_minutes promised_minutes variable_margin')
load('nights','reports/store_nights.csv','city store_cost margin orders')
load('raw_orders','data/raw/orders.csv','order_id source_system')
load('assignments','data/raw/experiment_assignment.csv','customer_id experiment_group')
db.execute('CREATE INDEX by_user ON post(customer_id,period)')
assert db.execute('SELECT COUNT(*)=COUNT(DISTINCT customer_id) FROM assignments').fetchone()[0]
assert db.execute('SELECT SUM(orders) FROM nights').fetchone()==db.execute("SELECT COUNT(*) FROM post WHERE period='Night'").fetchone()
sql = (root/'sql/03_questions.sql').read_text(encoding='utf-8-sig')
rows = []
for block in sql.strip().split(';'):
    if not block.strip():
        continue
    title, query = block.strip().split('\n',1)
    number, question = title[3:].split(' ',1)
    result = pd.read_sql_query(query,db)
    answer = ' | '.join(', '.join(f'{k}={v}' for k,v in row.items()) for row in result.to_dict('records'))
    print(number,answer)
    rows.append([number, question, answer, query+';'])
assert len(rows)==12
pd.DataFrame(rows,columns=['ID','Question','Answer','SQL']).to_csv(root/'reports/M3_answers.csv',index=False,encoding='utf-8-sig')
db.close()
