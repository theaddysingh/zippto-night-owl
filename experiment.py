import pandas as pd, numpy as np
from scipy import stats
d = pd.read_parquet('data/orders_clean.parquet')
ex = pd.read_csv('data/raw/experiment_assignment.csv').set_index('customer_id')
cu = pd.read_csv('data/raw/customers.csv').set_index('customer_id')
u = ex.join(cu)
post = d[d.since_launch]; pre = d[~d.since_launch]; night = post[post.is_night]
def add(name, s): u[name] = s.reindex(u.index).fillna(0)
add('pre_orders', pre.groupby('customer_id').size()); add('pre_gmv', pre.groupby('customer_id').gmv.sum())
add('night_orders', night.groupby('customer_id').size()); u['converted'] = (u.night_orders>0).astype(float)
add('night_margin_var', night.groupby('customer_id').margin_var.sum())
add('total_margin_var', post.groupby('customer_id').margin_var.sum())
add('day_orders', post[~post.is_night].groupby('customer_id').size())
n = u.experiment_group.value_counts()
print('counts', n.to_dict(), 'SRM p', stats.chisquare(n.values).pvalue)
print('city balance p', stats.chi2_contingency(pd.crosstab(u.city,u.experiment_group)).pvalue)
a = u[u.experiment_group=='free_delivery']; b = u[u.experiment_group=='control']
def cmp(x,y):
    diff = x.mean()-y.mean(); se = np.sqrt(x.var()/len(x)+y.var()/len(y))
    return [round(v,4) for v in (x.mean(), y.mean(), diff, diff-1.96*se, diff+1.96*se)] + [float(f'{stats.ttest_ind(x,y,equal_var=False).pvalue:.3g}')]
cols = ['metric','free','control','diff','ci_low','ci_high','p']
R = [[m]+cmp(a[m],b[m]) for m in ['pre_orders','pre_gmv','converted','night_orders','day_orders','night_margin_var','total_margin_var']]
for m in ['gmv','margin_var']:
    # per-order metrics, averaged per user so that users are the unit
    g = night.groupby(['experiment_group','customer_id'])[m].mean()
    R.append(['night_order_'+m]+cmp(g['free_delivery'],g['control']))
res = pd.DataFrame(R,columns=cols); res.to_csv('data/experiment_results.csv',index=False); print(res.to_string(index=False))
w = night.groupby(['week','experiment_group']).size().unstack()/n
w['lift_pct'] = (w.free_delivery/w.control-1)*100; w.to_csv('data/weekly_lift.csv'); print(w)
