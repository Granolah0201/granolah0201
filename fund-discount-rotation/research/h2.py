import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np,pandas as pd,lab
D=os.path.dirname(os.path.abspath(__file__))+'/'
def panel2(which='train'):
    P=lab.panel(which); cal=P['adj'].index
    for k in lab.KEYS:
        x=pd.read_pickle(D+('s_' if which=='train' else 'x_')+k+'.pkl'); x=x[[c for c in x if c not in P[k]]]
        if which!='train': x=x[x.index>='2015']
        P[k]=pd.concat([P[k],x.reindex(x.index.union(cal)).ffill(limit=5).reindex(cal)],axis=1)
    return P
def reg(r,b,f,a=None,z=None,L=5):
    r=r[(r.index>=(a or r.index[0]))&(r.index<=(z or r.index[-1]))]; f=f.reindex(r.index).fillna(0); b=pd.DataFrame(b).reindex(r.index).fillna(0)
    X=np.c_[np.ones(len(r)),b.sub(f,axis=0).values]; y=(r-f).values; c=np.linalg.lstsq(X,y,rcond=None)[0]; u=y-X@c; S=(X*u[:,None]).T@(X*u[:,None])
    for l in range(1,L+1): G=(X[l:]*u[l:,None]).T@(X[:-l]*u[:-l,None]); S+=(1-l/(L+1))*(G+G.T)
    V=np.linalg.inv(X.T@X); V=V@S@V; return c[0],c[0]/V[0,0]**.5,c[1:]
LOG=[]
def line(n,r,b,f,cut,ann=252,W=None,ex=None,quiet=False):
    e=(1+r).cumprod(); x=r-f.reindex(r.index).fillna(0); q=[reg(r,b,f),reg(r,b,f,z=cut),reg(r,b,f,a=cut)]+([reg(r[~r.index.isin(ex)],b,f)] if ex is not None else [])
    d=dict(name=n,cagr=100*(e.iloc[-1]**(ann/len(r))-1),sharpe=x.mean()/x.std()*ann**.5,dd=100*(e/e.cummax()-1).min(),wday=100*r.min(),wmon=100*((1+r).resample('ME').prod()-1).min(),alpha=100*ann*q[0][0],t=q[0][1],t1=q[1][1],t2=q[2][1],tex=q[3][1] if ex is not None else np.nan,beta=q[0][2][0],to=W.diff().abs().sum(axis=1).sum()/len(r)*ann if W is not None else np.nan)
    LOG.append(d)
    if not quiet: print(f"{n[:44]:44s} CAGR {d['cagr']:6.1f} Sh {d['sharpe']:5.2f} DD {d['dd']:4.0f} day {d['wday']:4.0f} mon {d['wmon']:4.0f} b {d['beta']:5.2f} a {d['alpha']:6.1f} t {d['t']:4.1f} [{d['t1']:4.1f} {d['t2']:4.1f}] x08 {d['tex']:4.1f} turn {d['to']:4.0f}")
    return d
def save(f): pd.DataFrame(LOG).to_csv(D+f,index=False); print(len(LOG),'variants')
