"""Shared lab. TRAIN = 2003-01-01..2016-12-31 only. Never open sealed/ outside exam.py.
panel(): dict of DataFrames open/high/low/close/adj/vol on the SPY (US trading day) calendar.
 'adj' is total-return price, 'close' is split-adjusted only. ^IRX is the 3m T-bill yield in percent.
run(W): W = DataFrame of target weights decided with information up to and INCLUDING close t.
 lag=0 fills at close t; lag=1 fills at close t+1 (use to check fragility); fill='open' fills at next open.
 Un-invested weight earns T-bills. cost is per side as a fraction of traded value (0.0003 = 3bp)."""
import os,numpy as np,pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); KEYS=('open','high','low','close','adj','vol')
def panel(which='train'):
    pre={'train':'train/','new':'sealed/new_','old':'sealed/old_'}[which]
    P={k:pd.read_pickle(f'{HERE}/{pre}{k}.pkl') for k in KEYS}
    cal=P['adj']['SPY'].dropna().index if which!='old' else P['adj']['^GSPC'].dropna().index
    out={}
    for k in KEYS:
        x=P[k]; out[k]=x.reindex(x.index.union(cal)).ffill(limit=5).reindex(cal) if k!='vol' else x.reindex(cal)
    return out
def bill(P): return (P['adj']['^IRX'].ffill().bfill()/100/252)
def run(W,P,lag=0,fill='close',cost=0.0003,start=None):
    A=P['adj'][W.columns]; W=W.reindex(A.index).ffill().fillna(0.); W=W.where(A.notna(),0.)
    if lag: W=W.shift(lag).fillna(0.)
    H=W.shift(1).fillna(0.); R=A.pct_change(fill_method=None).fillna(0.)
    if fill=='open':
        ao=P['open'][W.columns]*A/P['close'][W.columns]; on=(ao/A.shift(1)-1).fillna(0.); day=(A/ao-1).fillna(0.)
        g=(H.shift(1).fillna(0.)*on).sum(axis=1)+(H*day).sum(axis=1)
    else: g=(H*R).sum(axis=1)
    r=g+(1-H.sum(axis=1))*bill(P).shift(1).fillna(0.)
    r=r-W.diff().abs().sum(axis=1).fillna(0.).shift(1).fillna(0.)*cost
    return r if start is None else r[r.index>=start]
def stats(r,P,bench='SPY',a=None,z=None):
    r=r[(r.index>=(a or r.index[0]))&(r.index<=(z or r.index[-1]))]; b=P['adj'][bench].pct_change(fill_method=None).reindex(r.index).fillna(0.); f=bill(P).shift(1).reindex(r.index).fillna(0.)
    e=(1+r).cumprod(); y=len(r)/252; x=(r-f).values; m=(b-f).values
    X=np.c_[np.ones(len(x)),m]; c,*_=np.linalg.lstsq(X,x,rcond=None); u=x-X@c
    L=5; S=(X*u[:,None]).T@(X*u[:,None])
    for l in range(1,L+1):
        G=(X[l:]*u[l:,None]).T@(X[:-l]*u[:-l,None]); S+=(1-l/(L+1))*(G+G.T)
    V=np.linalg.inv(X.T@X)@S@np.linalg.inv(X.T@X)
    wk=(1+r).resample('W-FRI').prod()-1; yr=(1+r).groupby(r.index.year).prod()-1
    return dict(cagr=100*(e.iloc[-1]**(1/y)-1),vol=100*r.std()*252**.5,sharpe=x.mean()/x.std()*252**.5,maxdd=100*(e/e.cummax()-1).min(),beta=c[1],alpha=100*252*c[0],t_alpha=c[0]/V[0,0]**.5,wkwin=100*(wk>0).mean(),worstyr=100*yr.min(),losyrs=int((yr<0).sum()),nyrs=len(yr))
def show(name,r,P,**k):
    s=stats(r,P,**k); print(f"{name[:46]:46s} CAGR {s['cagr']:5.1f} vol {s['vol']:4.1f} Sh {s['sharpe']:5.2f} DD {s['maxdd']:5.0f} beta {s['beta']:5.2f} alpha {s['alpha']:5.1f} (t {s['t_alpha']:4.1f}) wkwin {s['wkwin']:3.0f} worstyr {s['worstyr']:5.1f} losing {s['losyrs']}/{s['nyrs']}"); return s
def trades(on,P,sym,fill='close',cost=0.0003):
    """on: bool Series, in position from close t. Returns per-trade frame."""
    a=P['adj'][sym]; on=on.reindex(a.index).fillna(False).astype(bool); st=on&~on.shift(1,fill_value=False); en=~on&on.shift(1,fill_value=False)
    e=a.index[st]; x=a.index[en]; n=min(len(e),len(x)); e,x=e[:n],x[:n]
    return pd.DataFrame(dict(entry=e,exit=x,ret=100*(a[x].values/a[e].values-1-2*cost)))
def eow(ix):
    """last trading day of each week"""
    w=pd.Series(ix.to_period('W-FRI'),index=ix); return pd.Series(w.values!=w.shift(-1).values,index=ix)
def eom(ix):
    w=pd.Series(ix.to_period('M'),index=ix); return pd.Series(w.values!=w.shift(-1).values,index=ix)
