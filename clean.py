import pandas as pd
o = pd.read_csv('data/raw/orders.csv')
log = [('raw rows', len(o))]
utc = o.source_system.eq('legacy_pos')
log.append(('UTC-stamped rows (legacy_pos) converted to IST', int(utc.sum())))
o['ts'] = pd.NaT
o.loc[utc,'ts'] = pd.to_datetime(o.loc[utc,'created_at'], format='%Y-%m-%dT%H:%M:%SZ') + pd.Timedelta('330min')
o.loc[~utc,'ts'] = pd.to_datetime(o.loc[~utc,'created_at'], format='%m/%d/%Y %H:%M')
cmap = {'bombay':'Mumbai','mumbai':'Mumbai','bengaluru':'Bengaluru','bangalore':'Bengaluru','blr':'Bengaluru',
        'gurugram':'Gurugram','gurgaon':'Gurugram','hyderabad':'Hyderabad','hyd':'Hyderabad'}
fixed = o.city.str.strip().str.lower().map(cmap); assert fixed.notna().all()
log.append(('city spellings fixed', int((fixed != o.city).sum()))); o['city'] = fixed
n = len(o); o = o.sort_values(['order_id','status','source_system']).drop_duplicates(['order_id','status'])
log.append(('duplicate rows removed', n-len(o)))
log.append(('test rows removed', int(o.is_test.sum()))); o = o[~o.is_test]
log.append(('cancelled rows removed', int((o.status=='CANCELLED').sum())))
r = o[o.status=='REFUNDED'].copy(); r['order_id'] = r.order_id.str.replace('-R$','',regex=True)
log.append(('refund rows moved to own table', len(r)))
d = o[o.status=='DELIVERED'].copy()
assert d.order_id.is_unique and r.order_id.isin(d.order_id).all()
log.append(('clean delivered orders', len(d)))
r = r.groupby('order_id').gmv.sum().mul(-1)
d['refund'] = d.order_id.map(r).fillna(0)
d['hour'] = d.ts.dt.hour
d['band'] = pd.cut(d.hour,[-1,3,5,21,23],labels=['night 00-04','early 04-06','day 06-22','late 22-24']).astype(str)
d['is_night'] = d.hour < 4
d['since_launch'] = d.ts >= '2026-09-28'
d['week'] = d.ts.dt.to_period('W-SUN').dt.start_time
cost = pd.read_csv('data/raw/cost_rider_by_hour.csv')
d['rider_cost'] = d.hour.map(cost.set_index('hour').rider_cost_per_order)
d['margin_var'] = 0.22*(d.gmv-d.discount) + d.delivery_fee - d.rider_cost - 7
st = pd.read_csv('data/raw/stores.csv'); ex = pd.read_csv('data/raw/experiment_assignment.csv')
d = d.merge(st[['store_id','night_enabled']],on='store_id',how='left').merge(ex[['customer_id','experiment_group']],on='customer_id',how='left')
nights = (d.ts.max().normalize() - pd.Timestamp('2026-09-28')).days + 1
# night store cost, including empty store-nights, spread over that city's night orders
city_cost = st[st.night_enabled].groupby('city').size()*nights*2300
m = d.is_night & d.since_launch
d['store_cost'] = 0.0
d.loc[m,'store_cost'] = d.loc[m,'city'].map(city_cost / d[m].groupby('city').size())
d['margin'] = d.margin_var - d.store_cost
d.drop(columns=['created_at','is_test','status']).to_parquet('data/orders_clean.parquet', index=False)
pd.DataFrame(log,columns=['step','rows']).to_csv('data/cleaning_log.csv',index=False)
print(log, 'nights', nights, d.ts.min(), d.ts.max())
print('night stores', st[st.night_enabled].groupby('city').size().to_dict())
print('night orders pre-launch', int((d.is_night&~d.since_launch).sum()), 'post-launch at non-night stores', int((m&~d.night_enabled).sum()), 'city mismatch', int((d.city!=d.store_id.map(st.set_index('store_id').city)).sum()))
