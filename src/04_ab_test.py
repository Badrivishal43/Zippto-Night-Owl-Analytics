"""Eight-week intention-to-treat comparison. Run after M2."""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import chisquare, norm

root = Path(__file__).resolve().parents[1]
out = root/'reports'
raw = root/'data/raw'
data = root/'data/processed'
a = pd.read_csv(raw/'experiment_assignment.csv').set_index('customer_id')
assert a.index.is_unique and len(a)==42000
arms = ['control','free_delivery']
sizes = a.experiment_group.value_counts().reindex(arms)
assert sizes.sum()==len(a)
srm = chisquare(sizes)
print(sizes, '50/50 SRM p =', srm.pvalue)
pd.DataFrame({'assigned':sizes,'expected':len(a)/2,'chi_square':srm.statistic,'srm_p':srm.pvalue}).to_csv(out/'M4_assignment.csv')
post = pd.read_csv(data/'post_launch_economics.csv',parse_dates=['created_ist'])
night = post[post.period=='Night'].copy()
assert night.customer_id.isin(a.index).all() and len(night)==29343
night['week'] = (night.created_ist-pd.Timestamp('2026-09-28')).dt.days//7+1
assert night.week.between(1,8).all()
clean = pd.read_csv(data/'orders_clean.csv',usecols=['customer_id','created_ist','gmv'],parse_dates=['created_ist'])
pre = clean[clean.created_ist<'2026-09-28']
rows=[]
def compare(label,x,den=None):
    # Each observation is a randomized customer. For AOV use the ratio
    # of totals with customer-level delta-method standard errors.
    means=[]; variances=[]
    for arm in arms:
        ids=a.index[a.experiment_group==arm]
        y=x.reindex(ids,fill_value=0)
        w=pd.Series(1.,index=ids) if den is None else den.reindex(ids,fill_value=0)
        m=y.sum()/w.sum()
        means.append(m)
        variances.append(((y-m*w)/w.mean()).var()/len(ids))
    c,t=means
    diff=t-c
    se=np.sqrt(sum(variances))
    rows.append([label,c,t,diff,100*diff/abs(c) if c else np.nan,
                 diff-1.96*se,diff+1.96*se,2*norm.sf(abs(diff/se))])
compare('Baseline orders/user',pre.groupby('customer_id').size())
compare('Baseline GMV/user',pre.groupby('customer_id').gmv.sum())
g=night.groupby('customer_id')
compare('Conversion (%)',g.size().gt(0).astype(float)*100)
compare('Night orders/user',g.size())
compare('AOV INR',g.gmv.sum(),g.size())
compare('Variable margin/user INR',g.variable_margin.sum())
compare('Allocated margin/user INR',g.order_margin.sum())
compare('Allocated margin/order INR',g.order_margin.sum(),g.size())
weekly=night.groupby(['customer_id','week']).size().unstack(fill_value=0).reindex(a.index,fill_value=0)
for week in range(1,9):
    compare('Week '+str(week),weekly[week])
compare('Late minus early weekly orders/user',weekly.loc[:,5:8].mean(axis=1)-weekly.loc[:,1:4].mean(axis=1))
r=pd.DataFrame(rows,columns=['metric','control','free_delivery','difference','change_pct_of_abs_control','ci_low','ci_high','p_value'])
assert round(r.iloc[3,4],2)==14.85
for name,part in [('balance',r.iloc[:2]),('effects',r.iloc[2:8]),('weekly',r.iloc[8:])]:
    part.to_csv(out/f'M4_{name}.csv',index=False)
print(r.to_string(index=False))
