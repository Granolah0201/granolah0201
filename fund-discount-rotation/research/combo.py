# after the exam: arithmetic on the two rules that passed, equal weights, nothing tuned
from h2 import *; import lab; from finalists_A import rebalance
N=lab.panel('new'); N={k:v[v.index<='2026-11-30'] for k,v in N.items()}; f=lab.bill(N).shift(1).fillna(0); m=lab.run(rebalance(N),N); c=pd.read_pickle('cef_r.pkl').reindex(m.index).fillna(0); b=pd.read_pickle('btc_r.pkl'); spy=N['adj'].SPY.pct_change(fill_method=None); ief=N['adj'].IEF.pct_change(fill_method=None)
def mix(rs,w,every=21):
    X=pd.concat(rs,axis=1).loc['2017':].fillna(0).values; o=[]; v=np.array(w,float)
    for i,x in enumerate(X):
        v=v*(1+x); s=v.sum(); o.append(s); 
        if i%every==every-1: v=s*np.array(w)
    return pd.Series(o,index=m.loc['2017':].index).pct_change().fillna(o[0]-1)
for n,r in {'SPY':spy.loc['2017':],'60/40 SPY/IEF':mix([spy,ief],[.6,.4]),'month-end rule':m.loc['2017':],'fund rotation':c.loc['2017':],'half and half':mix([m,c],[.5,.5]),'half SPY half month-end':mix([m,spy],[.5,.5])}.items():
    line(n,r,spy,f,'2022-01-01'); y=((1+r).groupby(r.index.year).prod()-1)*100; print('    $1000 ->',round(1000*(1+r).prod()),'worst year %.1f'%y.min(),'losing years',int((y<0).sum()),y.round(0).astype(int).tolist())
print('corr month-end vs funds',m.loc['2017':].corr(c.loc['2017':]).round(2))
T=pd.read_csv('cef_trades_exam.csv',parse_dates=['entry','exit']); T['y']=T.entry.dt.year; g=T.groupby('y'); print(g.agg(n=('ret','size'),win=('ret',lambda x:100*(x>0).mean()),avg=('ret','mean'),fund=('avgfund','mean')).round(2).T.to_string()); print('avg win %.2f avg loss %.2f'%(T.ret[T.ret>0].mean(),T.ret[T.ret<=0].mean()))
