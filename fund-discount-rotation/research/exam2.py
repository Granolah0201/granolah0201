import sys,json,hashlib,os; DRY='--dry' in sys.argv
from h2 import *; from e1 import cefpanel,pnl,bench,topn,zs,eow; from finalists2_A import *; from scipy.stats import norm
if not DRY:
    if os.path.exists('EXAM2_USED'): sys.exit('exam already used')
    for k,h in json.load(open('FROZEN2.json')).items(): assert hashlib.sha256(open(k,'rb').read()).hexdigest()==h,k
    open('EXAM2_USED','w').write(str(pd.Timestamp.now()))
Z='2016-12-31' if DRY else '2026-11-30'; S='2010-01-01' if DRY else '2017-01-01'; M='2013-01-01' if DRY else '2022-01-01'
adj=pd.read_pickle(lab.HERE+('/train/adj.pkl' if DRY else '/sealed/new_adj.pkl'))
def cef(K,adj,S,Z,M,ief='IEF',name=''):
    cal=K['cal']; f=(adj['^IRX'].reindex(cal).ffill().bfill()/100/252).shift(1).fillna(0); spy,bo=[adj[x].reindex(cal).ffill().pct_change(fill_method=None) for x in('SPY',ief)]; ew=bench(K,f); B=pd.DataFrame(dict(ew=ew,spy=spy,ief=bo)); W=discount_rotation(K); cut=lambda x:x[(x.index>=S)&(x.index<=Z)]
    ex=cal[(cal>='2020-02-15')&(cal<='2020-12-31')]
    go=lambda n,W,**k:(lambda r:(line(n,cut(r[0]),B,f,M,W=cut(r[1]),ex=ex),r[0]))(pnl(W,K,f=f,**k))
    print(name,'x08 column = without Feb-Dec 2020; brackets = before/after',M); d,r=go('discount_rotation',W); a,t,_=reg(cut(r),B[['spy']],f); print('   vs SPY only: alpha %.1f t %.2f'%(25200*a,t))
    line('all funds equal weight',cut(ew),B[['spy','ief']],f,M); line('SPY hold',cut(spy.fillna(0)),B[['ief']],f,M); go('double cost 0.30%',W,cost=.003); go('0.05% cost',W,cost=.0005); go('one more day late',W,lag=2); go('RICHEST 10 (should lose)',topn(K,-zs(K,126),10,out=40))
    u=(adj.SPY.reindex(cal)>adj.SPY.reindex(cal).rolling(200).mean()).astype(float).where(eow(cal)).ffill().fillna(0); go('only while SPY>200d (report only)',W.mul(u,axis=0).reindex(W.index).fillna(0))
    print('   by year',(((1+cut(r)).groupby(cut(r).index.year).prod()-1)*100).round(1).to_dict()); print('   avg fund',(((1+cut(ew)).groupby(cut(ew).index.year).prod()-1)*100).round(1).to_dict()); print('   SPY     ',(((1+cut(spy).fillna(0)).groupby(cut(spy).index.year).prod()-1)*100).round(1).to_dict())
    w=W.reindex(cal).ffill().fillna(0); C=(1+K['R'].fillna(0)).cumprod(); E=(1+ew).cumprod(); tr=[]
    for s in w:
        on=w[s].shift(1).fillna(0)>0; e=np.where(on&~on.shift(1,fill_value=False))[0]; x=np.where(~on&on.shift(1,fill_value=False))[0]
        tr+=[(s,cal[i],cal[j],100*(C[s].iloc[j]/C[s].iloc[i]-1)-.3,100*(E.iloc[j]/E.iloc[i]-1)) for i,j in zip(e,x)]
    T=pd.DataFrame(tr,columns='fund entry exit ret avgfund'.split()); T=T[(T.entry>=S)&(T.entry<=Z)].sort_values('entry'); y=(pd.Timestamp(Z)-pd.Timestamp(S)).days/365
    print('   trades %d (%.0f a year) won %.0f%% avg %.2f%% (avg fund %.2f%%) beat it %.0f%% median days %d worst %.1f best %.1f funds used %d'%(len(T),len(T)/y,100*(T.ret>0).mean(),T.ret.mean(),T.avgfund.mean(),100*(T.ret>T.avgfund).mean(),(T.exit-T.entry).dt.days.median(),T.ret.min(),T.ret.max(),T.fund.nunique())); return d,r,T
def btc(c,irx,S,Z,M,name='',cost=.0025,b='BTC-USD'):
    f=(irx.reindex(c.index).ffill().bfill()/100/365).shift(1).fillna(0); R=c.pct_change(fill_method=None); cut=lambda x:x[(x.index>=S)&(x.index<=Z)]
    def go(n,w,cost=cost,lag=0,wk=False):
        if wk: w=w.where(pd.Series(w.index.dayofweek<5,index=w.index)).ffill()
        w=w.fillna(0).shift(lag).fillna(0); h=w.shift(1).fillna(0); r=h*R.fillna(0)+(1-h)*f-w.diff().abs().fillna(0).shift(1).fillna(0)*cost; return line(n,cut(r),R,f,M,ann=365,W=cut(w).to_frame()),r
    print(name,'brackets = before/after',M); w=btc_calm_trend(c); d,r=go('btc_calm_trend',w); go('hold',w*0+1,cost=0); go('  weekdays only, one day late (fund)',w,lag=1,wk=True); go('  double cost',w,cost=2*cost); go('  sizing only, no trend',((.3/(R.rolling(20).std()*365**.5)).clip(upper=1)/.2).round()*.2)
    print('   by year',(((1+cut(r)).groupby(cut(r).index.year).prod()-1)*100).round(0).to_dict(),'\n   hold   ',(((1+cut(R)).groupby(cut(R).index.year).prod()-1)*100).round(0).to_dict(),'avg invested %.2f, trade days a year %.0f'%(cut(w).mean(),365*(cut(w).diff().abs()>0).mean())); return d,r
K=cefpanel('s_' if DRY else 'x_'); K={k:(v[v<=Z] if k=='cal' else v[v.index<=Z]) for k,v in K.items()}
print('=== NEW YEARS'); d1,r1,T=cef(K,adj,S,Z,M,name='CLOSED-END FUNDS'); T.to_csv('dry_trades.csv' if DRY else 'cef_trades_exam.csv',index=False)
cc=pd.read_pickle(D+('s_c_close.pkl' if DRY else 'x_c_close.pkl')); cz='2019-12-31' if DRY else Z; cs='2017-01-01' if DRY else '2020-01-01'; cm='2018-06-01' if DRY else '2023-01-01'
B1,E1=[pd.read_pickle(D+f'bin_A/{x}.pkl') for x in('BTCUSDT','ETHUSDT')]; B1.name='BTC-USD'; E1.name='ETH-USD'; B1,E1=[x[x.index<=cz] for x in(B1,E1)]; cs2='2018-01-01' if DRY else cs
d2,r2=btc(B1,adj['^IRX'],cs2,cz,'2019-01-01' if DRY else cm,'BITCOIN, exchange price (this one counts)'); btc(cc['BTC-USD'].dropna(),adj['^IRX'],cs,cz,cm,'BITCOIN, Yahoo price'); btc(E1,adj['^IRX'],'2018-04-01' if DRY else cs,cz,'2019-01-01' if DRY else cm,'ETHER (repeat test)')
r2.to_pickle('btc_r.pkl'); r1.to_pickle('cef_r.pkl')
p=dict(discount_rotation=1-norm.cdf(d1['t']),btc_calm_trend=1-norm.cdf(d2['t']),r1_month_end=.0017,r1_sector_weak=.1730,r1_junk=.3362); c=0
for i,(n,q) in enumerate(sorted(p.items(),key=lambda x:x[1])): c=max(c,min(1,q*(5-i))); print(f'{n:22s} one-sided p {q:.4f}  adjusted for all 5 finalists {c:.4f}')
print('=== OLD YEARS')
if not DRY:
    oa=pd.read_pickle(lab.HERE+'/sealed/old_adj.pkl'); oa=pd.concat([oa,pd.read_pickle(lab.HERE+'/train/adj.pkl').iloc[:5]]); K0=cefpanel('s_'); K0={k:(v[v<='2002-12-31'] if k=='cal' else v[v.index<='2002-12-31']) for k,v in K0.items()}
    cef(K0,oa,'1999-07-01','2002-12-31','2001-04-01',ief='VFITX',name='CLOSED-END FUNDS 1999-2002')
    q=pd.read_csv('btc_cm.csv',usecols=['time','PriceUSD'],parse_dates=['time']).set_index('time').PriceUSD.dropna(); q=q[(q.index<='2014-12-31')]; q.name='BTC-USD'; btc(q,oa['^IRX'].iloc[-900:],'2011-01-01','2014-12-31','2013-01-01','BITCOIN 2011-14, 0.5% cost',cost=.005)
