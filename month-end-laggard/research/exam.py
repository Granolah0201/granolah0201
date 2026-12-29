import sys,os,json,hashlib
if os.path.exists('EXAM_USED'): sys.exit('exam already used')
fz=json.load(open('FROZEN.json'))
for f,h in fz.items(): assert hashlib.sha256(open(f,'rb').read()).hexdigest()==h,f
from finalists_A import *
from finalists_A import _cal
from finalists_B import sector_weak_close
from scipy.stats import norm
open('EXAM_USED','w').write(str(pd.Timestamp.now()))
N=panel('new'); O=panel('old'); Z='2026-11-30'
N={k:v[v.index<=Z] for k,v in N.items()}
def spread(P,s):
    """daily-accrual fund: replace month-end lump dividends by even accrual over the month"""
    P={k:v.copy() for k,v in P.items()}; a=P['adj'][s]; c=P['close'][s]; ra=a.pct_change(fill_method=None); rc=c.pct_change(fill_method=None); inc=(ra-rc).fillna(0.)
    inc=inc.where(inc.abs()>2e-5,0.); m=inc.index.to_period('M'); even=inc.groupby(m).transform('sum')/inc.groupby(m).transform('size')
    x=(rc.fillna(0.)+even); st=a.first_valid_index(); x=x[x.index>=st]; P['adj'][s]=((1+x).cumprod()).reindex(a.index); return P
def reg(r,P,xs,a,z):
    f=bill(P).shift(1); r=r[(r.index>=a)&(r.index<=z)]; f=f.reindex(r.index).fillna(0); R=P['adj'][xs].pct_change(fill_method=None).reindex(r.index).fillna(0)
    X=np.c_[np.ones(len(r)),*[(R[x]-f).values for x in xs]]; y=(r-f).values; b=np.linalg.lstsq(X,y,rcond=None)[0]; u=y-X@b; S=(X*u[:,None]).T@(X*u[:,None])
    for l in range(1,6): G=(X[l:]*u[l:,None]).T@(X[:-l]*u[:-l,None]); S+=(1-l/6)*(G+G.T)
    V=np.linalg.inv(X.T@X); V=V@S@V; return 25200*b[0],b[0]/V[0,0]**.5
N2=spread(N,'VWEHX'); O2=spread(spread(O,'VUSTX'),'VWEHX'); S={}
R={'A1 month-end laggard':(run(rebalance(N),N),N),'A2 junk trend lag1':(run(junk(N2),N2,lag=1,cost=0),N2),'B1 sector weak close (open)':(run(sector_weak_close(N),N,fill='open'),N)}
print('=== NEW EXAM 2017-01..2026-11'); show('SPY hold',run(pd.DataFrame({'SPY':1.},index=N['adj'].index),N),N,a='2017-01-01'); show('60/40 SPY/TLT',run(pd.DataFrame({'SPY':.6,'TLT':.4},index=N['adj'].index),N),N,a='2017-01-01')
for n,(r,P) in R.items():
    S[n]=show(n,r,P,a='2017-01-01'); show('    2017-21',r,P,a='2017-01-01',z='2021-12-31'); show('    2022-26',r,P,a='2022-01-01')
p=sorted((1-norm.cdf(s['t_alpha']),n) for n,s in S.items()); c=0
for i,(q,n) in enumerate(p): c=max(c,min(1,q*(3-i))); print(f'{n:30s} one-sided p {q:.4f}  Holm {c:.4f}')
print('A1 vs SPY+TLT alpha %.1f t %.2f'%reg(R['A1 month-end laggard'][0],N,['SPY','TLT'],'2017-01-01',Z)); print('A2 vs SPY+IEF+fund alpha %.1f t %.2f'%reg(R['A2 junk trend lag1'][0],N2,['SPY','IEF','VWEHX'],'2017-01-01',Z))
print('=== OLD EXAM')
Q={k:v.copy() for k,v in O2.items()}
Wo=rebalance(Q,'VFINX','VUSTX'); ro=run(Wo,Q); show('A1 stand-ins 1986-2002',ro,Q,a='1986-08-01',bench='VFINX'); print('  vs both held: alpha %.1f t %.2f'%reg(ro,Q,['VFINX','VUSTX'],'1986-08-01','2002-12-31'))
rj=run(junk(Q),Q,lag=1,cost=0); show('A2 1980-2002',rj,Q,a='1980-06-01',bench='VFINX'); show('   fund held',run(pd.DataFrame({'VWEHX':1.},index=Q['adj'].index),Q),Q,a='1980-06-01',bench='VFINX')
show('B1 sectors 1999-2002',run(sector_weak_close(O),O,fill='open'),O,a='1999-01-04')
print('=== A1 trades')
def legs(P,st,bd,a,z,a5=5):
    A=P['adj']; ix=A.index; dom,left=_cal(ix); f=lambda s:A[s]/A[s][left==0].reindex(ix).shift(1).ffill()-1; d=(f(st)-f(bd)); out=[]
    for e in ix[(left==a5)&(ix>=a)&(ix<=z)]:
        i=ix.get_loc(e); 
        if i+a5>=len(ix) or d[e]!=d[e]: continue
        x=ix[i+a5]; rs=100*(A[st][x]/A[st][e]-1)-.06; rb=100*(A[bd][x]/A[bd][e]-1)-.06; nx=ix[min(i+a5+5,len(ix)-1)]
        out.append((e,x,100*d[e],bd if d[e]>0 else st,rb if d[e]>0 else rs,rs if d[e]>0 else rb,100*((A[st][nx]/A[st][x])-(A[bd][nx]/A[bd][x]))*(-1 if d[e]>0 else 1)))
    return pd.DataFrame(out,columns='entry exit gap bought ret other nextweek'.split())
rng=np.random.default_rng(0)
def rep(n,t):
    pk=rng.random((20000,len(t)))<.5; sim=np.where(pk,t.ret.values,t.other.values).mean(1); s=np.sort(t.ret)
    print(f'{n:24s} n={len(t)} win {100*(t.ret>0).mean():.0f}% avg {t.ret.mean():+.2f} (t {t.ret.mean()/t.ret.std()*len(t)**.5:.1f}) no best2 {s[:-2].mean():+.2f} worst {s[0]:.1f} | winner instead {t.other.mean():+.2f} | coinflip p {(sim>=t.ret.mean()).mean():.3f} | |gap| corr {t.gap.abs().corr(t.ret,method="spearman"):+.2f} | laggard next wk {t.nextweek.mean():+.2f}')
t=legs(N,'SPY','TLT','2017-01-01',Z); t.to_csv('A1_trades_exam.csv',index=False); rep('SPY/TLT 2017-26',t); rep('  2017-21',t[t.entry<'2022']); rep('  2022-26',t[t.entry>='2022']); rep('  bought SPY',t[t.bought=='SPY']); rep('  bought TLT',t[t.bought=='TLT'])
for s,b in(('SPY','IEF'),('IWM','TLT'),('EFA','TLT'),('QQQ','TLT')): rep(f'{s}/{b} 2017-26',legs(N,s,b,'2017-01-01',Z))
rep('VFINX/VUSTX 1986-2002',legs(Q,'VFINX','VUSTX','1986-08-01','2002-12-31'))
print(t.groupby(t.entry.dt.year).ret.agg(['count','sum',lambda x:(x>0).sum()]).round(2).T.to_string()); print(t.tail(8).round(2).to_string())
