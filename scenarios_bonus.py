import pandas as pd, numpy as np
d = pd.read_parquet('data/orders_clean.parquet'); p = d[d.since_launch]; n = p[p.is_night]
# scenario: every night order pays the fee that control pays (order volume scaled to the control rate)
ex = pd.read_csv('data/raw/experiment_assignment.csv').experiment_group.value_counts()
for city, x in n.groupby('city'):
    c = x[x.experiment_group=='control']; orders = len(c)/ex['control']*ex.sum(); v = c.margin_var.mean(); store = 4*2300*56
    print(city, 'actual orders', len(x), 'all-control orders', round(orders), 'var margin', round(v,2), 'margin/order', round(v-store/orders,2), 'break-even stores', round(orders*v/(2300*56),2))
# bonus 1: day ordering BEFORE launch, by later night users vs others
ids = set(n.customer_id); allc = pd.read_csv('data/raw/customers.csv').customer_id
pre = d[~d.since_launch].groupby('customer_id').size().reindex(allc).fillna(0)
post = p[~p.is_night].groupby('customer_id').size().reindex(allc).fillna(0)
print('pre', pre.groupby(pre.index.isin(ids)).mean().round(2).to_dict(), 'post day', post.groupby(post.index.isin(ids)).mean().round(2).to_dict())
# bonus 2: 4-week forecast = linear trend on 8 weekly totals, control vs free
w = n.groupby('week').size(); b, a = np.polyfit(range(len(w)), w.values, 1)
print(w.to_dict()); print('slope', b, 'forecast', [round(a+b*i) for i in range(8,12)], 'mean last 4', w.tail(4).mean())
