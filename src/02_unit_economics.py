"""Run from project root with python src/02_unit_economics.py"""
from pathlib import Path
import json
import pandas as pd
import numpy as np

root = Path(__file__).resolve().parents[1]
raw, processed, reports = root/'data/raw', root/'data/processed', root/'reports'
reports.mkdir(exist_ok=True)
cost = json.loads((raw/'cost_sheet.json').read_text(encoding='utf-8'))
rates = pd.read_csv(raw/'cost_rider_by_hour.csv').set_index('hour').rider_cost_per_order
stores = pd.read_csv(raw/'stores.csv').set_index('store_id')
enabled = stores.index[stores.night_enabled]
d = pd.read_csv(processed/'orders_clean.csv', parse_dates=['created_ist'])
assert d.order_id.is_unique and d.status.eq('DELIVERED').all() and len(d)==316981
dates = pd.date_range('2026-09-28', periods=56)
d = d.loc[d.created_ist >= dates[0]].copy()
d['date_ist'] = d.created_ist.dt.normalize()
assert d.date_ist.isin(dates).all()
d['hour'] = d.created_ist.dt.hour
night = d.hour < 4
d['period'] = np.where(night,'Night','Day')
assert d.loc[night,'store_id'].isin(enabled).all()
assert d.city.eq(d.store_id.map(stores.city)).all()

# Follow cost_sheet.json literally. Keep net GMV as a separate measure.
d['net_revenue'] = cost['gross_margin_on_goods']*(d.gmv-d.discount)+d.delivery_fee
d['rider_cost'] = d.hour.map(rates)
d['packaging'] = cost['packaging_cost_per_order']
assert d[['net_revenue','rider_cost','packaging']].notna().all().all()
d['variable_margin'] = d.net_revenue-d.rider_cost-d.packaging

# One record for every enabled store and date, including zero-demand nights.
keys = ['store_id','date_ist']
grid = pd.MultiIndex.from_product([enabled,dates], names=keys)
s = d.loc[night].groupby(keys).agg(orders=('order_id','size'),
    variable_margin=('variable_margin','sum')).reindex(grid,fill_value=0).reset_index()
fixed = cost['night_store_cost_per_store_per_night_inr']
s['city'] = s.store_id.map(stores.city)
s['store_cost'] = fixed
s['margin'] = s.variable_margin-fixed
s['period'] = 'Night'
s.to_csv(reports/'store_nights.csv',index=False)
counts = d.loc[night].groupby(keys).order_id.transform('size')
d['allocated_store_cost'] = 0.0
d.loc[night,'allocated_store_cost'] = fixed/counts
d['order_margin'] = d.variable_margin-d.allocated_store_cost
d.to_csv(processed/'post_launch_economics.csv',index=False)

# Empty nights have no order to carry their cost. Add it separately to totals.
empty = s.loc[s.orders==0].copy()
assert np.isclose(d.allocated_store_cost.sum()+empty.store_cost.sum(),len(s)*fixed)
def summarize(by,name):
    result = d.groupby(by).agg(orders=('order_id','size'),gmv=('gmv','sum'),
        net_gmv=('net_gmv','sum'),net_revenue=('net_revenue','sum'),
        rider_cost=('rider_cost','sum'),packaging=('packaging','sum'),
        variable_margin=('variable_margin','sum'),allocated=('allocated_store_cost','sum'))
    result['idle_cost'] = empty.groupby(by).store_cost.sum().reindex(result.index,fill_value=0)
    result['store_cost'] = result.allocated+result.idle_cost
    result['margin'] = result.variable_margin-result.store_cost
    result['margin_per_order'] = result.margin/result.orders
    assert np.isclose(result.margin.sum(),d.variable_margin.sum()-len(s)*fixed)
    result.round(4).to_csv(reports/name)
    return result
overall = summarize(['period'],'day_night.csv')
cities = summarize(['city','period'],'city_period.csv')
# Hourly view only: divide idle nights evenly over the four operating hours.
empty = pd.concat([empty.assign(hour=h,store_cost=fixed/4) for h in range(4)])
hours = summarize(['hour'],'hourly.csv')
assert np.isclose(overall.loc['Night','margin'],s.margin.sum())
print('Store-nights:',len(s),'Empty:',(s.orders==0).sum())
print(overall.T.round(2))
print(cities[['orders','margin','margin_per_order']].round(2))
print('Loss-making hours IST:',hours.index[hours.margin<0].tolist())
v = overall.loc['Night','variable_margin']/night.sum()
if v>0:
    print('Break-even orders per store-night at observed mix:',int(np.ceil(fixed/v)))
print('Reports saved to',reports)
