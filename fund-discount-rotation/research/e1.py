from h2 import *
def cefpanel(pre='s_'):
    K={k:pd.read_pickle(D+f'{pre}cef_{k}.pkl') for k in('close','adj','vol','nav')}; c=K['close']; cal=c.index[c.notna().sum(axis=1)>c.shape[1]*.15]; C=c.reindex(cal); C=C[[x for x in C if x in K['nav']]]; N=K['nav'].reindex(cal,columns=C.columns).ffill(limit=5); A=K['adj'].reindex(cal,columns=C.columns); V=K['vol'].reindex(cal,columns=C.columns)
    R=A.pct_change(fill_method=None); bad=(R.abs()>.5); R=R.mask(bad)
    d=C/N-1; d=d.where((d>-.6)&(d<1.5)); jump=(N.pct_change(fill_method=None).abs()>.4); d=d.mask(jump)
    liq=(C*V).rolling(60,min_periods=40).median()>3e5; return dict(C=C,N=N,R=R,d=d,liq=liq,cal=cal)
def eow(ix): w=pd.Series(ix.to_period('W-FRI'),index=ix); return pd.Series(w.values!=w.shift(-1).values,index=ix)
def zs(K,n=252): d=K['d']; return (d-d.rolling(n,min_periods=int(n*.8)).mean())/d.rolling(n,min_periods=int(n*.8)).std()
def pnl(W,K,cost=.0015,lag=1,f=None):
    W=W.reindex(K['cal']).ffill().fillna(0); H=W.shift(1+lag).fillna(0); R=K['R'][W.columns].fillna(0); r=(H*R).sum(axis=1)+(1-H.sum(axis=1))*(f if f is not None else 0)
    return r-H.diff().abs().sum(axis=1).fillna(0)*cost,W
def topn(K,z,n=10,out=None,zmax=None,sched=None):
    """each week hold the n lowest z; keep a holding until it leaves the lowest `out`"""
    sched=eow(K['cal']) if sched is None else sched; out=out or n; held=[]; rows={}
    zz=z.where(K['liq']); 
    for t in K['cal'][sched.values]:
        x=zz.loc[t].dropna(); 
        if zmax is not None: x=x[x<zmax] if not len(held) else x[(x<zmax)|x.index.isin(held)]
        if len(zz.loc[t].dropna())<20: rows[t]={}; continue
        x=x.sort_values(); keep=[h for h in held if h in x.index[:out]]; held=(keep+[c for c in x.index if c not in keep])[:n] if len(keep)<n else keep[:n]; rows[t]={h:1/n for h in held}
    return pd.DataFrame.from_dict(rows,orient='index').reindex(index=[t for t in K['cal'][sched.values]],columns=K['C'].columns).fillna(0.)
def bench(K,f):
    e=K['liq'].where(eow(K['cal']).values[:,None]*np.ones((1,K['liq'].shape[1]),bool)).ffill().fillna(0).astype(float); e=e.div(e.sum(axis=1).replace(0,np.nan),axis=0).fillna(0); return pnl(e,K,cost=0,f=f)[0]
if __name__=='__main__':
    K=cefpanel(); cal=K['cal']; P=lab.panel(); old={k:pd.read_pickle(lab.HERE+f'/train/{k}.pkl') for k in('adj',)}['adj']
    irx=old['^IRX'].reindex(cal).ffill().bfill()/100/252; f=irx.shift(1).fillna(0); st='2003-01-02'; spy=old.SPY.reindex(cal).pct_change(fill_method=None); ief=old.IEF.reindex(cal).pct_change(fill_method=None); ew=bench(K,f); B=pd.DataFrame(dict(ew=ew,spy=spy,ief=ief))
    print('eligible funds',K['liq'].sum(axis=1).resample('YE').mean().round().astype(int).to_dict()); ex=cal[(cal>='2008')&(cal<'2010')]
    def go(n,W,**k): r,w=pnl(W,K,f=f,**k); return line(n,r[r.index>=st],B,f,'2009-12-31',W=w[w.index>=st],ex=ex)
    line('all funds equal weight',ew[ew.index>=st],B[['spy','ief']],f,'2009-12-31',ex=ex)
    z=zs(K); go('z252 lowest 10 weekly',topn(K,z))
    for n in(5,20): go(f'z252 lowest {n}',topn(K,z,n))
    for o in(20,30): go(f'z252 lowest 10, sell when out of {o}',topn(K,z,10,out=o))
    for n in(63,126,504): go(f'z{n} lowest 10 keep20',topn(K,zs(K,n),10,out=20))
    go('raw discount widest 10 keep20',topn(K,K['d'],10,out=20)); go('discount minus own mean, keep20',topn(K,K['d']-K['d'].rolling(252,min_periods=200).mean(),10,out=20))
    go('5d change in discount, lowest 10',topn(K,K['d'].diff(5),10)); go('price 5d reversal lowest 10',topn(K,K['C'].pct_change(5,fill_method=None),10)); go('HIGHEST z 10 (should lose)',topn(K,-z,10,out=20))
    b=topn(K,z,10,out=20); go('base one more day late',b,lag=2); go('base a week late',b,lag=6); go('base double cost',b,cost=.003); go('base 0.5% cost',b,cost=.005)
    m=lab.eom(cal); go('monthly, z252 10 keep20',topn(K,z,10,out=20,sched=m))
    save('log_E1.csv')
