import pandas as pd, streamlit as st
st.set_page_config(page_title='Zippto Night Owl', layout='wide')
@st.cache_data
def load(): return pd.read_parquet('data/orders_clean.parquet')
d = load()
st.title('Zippto Night Owl')
for col, label in [('city','City'),('band','Hour band'),('week','Week'),('experiment_group','Experiment group')]:
    pick = st.sidebar.multiselect(label, sorted(d[col].unique()), format_func=lambda v: str(v)[:10])
    if pick: d = d[d[col].isin(pick)]
if d.empty: st.warning('No orders match these filters.'); st.stop()
k = st.columns(6)
k[0].metric('Orders', f'{len(d):,}'); k[1].metric('GMV', f'₹{d.gmv.sum()/1e7:.2f} Cr')
k[2].metric('AOV', f'₹{d.gmv.mean():.0f}'); k[3].metric('Margin / order', f'₹{d.margin.mean():.2f}')
k[4].metric('Repeat rate', f'{(d.customer_id.value_counts()>=2).mean():.1%}')
k[5].metric('On-time', f'{(d.delivered_minutes<=d.promised_minutes).mean():.1%}')
by = st.selectbox('Drill down by', ['city','store_id','band','hour','week','experiment_group'])
g = d.groupby(by).agg(orders=('order_id','size'), gmv=('gmv','sum'), aov=('gmv','mean'), margin_per_order=('margin','mean'))
for c in g.columns:
    st.subheader(c.replace('_',' ').capitalize()); st.bar_chart(g[c])
st.dataframe(g.round(2))
st.caption('Delivered orders, IST, GMV before refunds. Night store cost is allocated to post-launch night orders by city.')
