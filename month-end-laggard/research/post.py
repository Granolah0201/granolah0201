# After-exam checks: practicality and combinations. Nothing here is new evidence for the rule.
from finalists_A import *
from finalists_A import _cal
N=panel('new'); Z='2026-11-30'; F=N; A=N['adj']; ix=A.index
# live month: exchange calendar says sessions after Dec 23, 2026 are Dec 24,28,29,30,31
m=ix[(ix>='2026-12-01')]; base=ix[ix<'2026-12-01'][-1]; e=pd.Timestamp('2026-12-23')
for s in('SPY','TLT'): print(s,'Nov30 %.2f Dec23 %.2f MTD %.2f%% (price only %.2f%%) | Dec28 %.2f since entry %.2f%%'%(N['close'][s][base],N['close'][s][e],100*(A[s][e]/A[s][base]-1),100*(N['close'][s][e]/N['close'][s][base]-1),N['close'][s].iloc[-1],100*(A[s].iloc[-1]/A[s][e]-1)))
print(m[-6:].strftime('%a %b %d').tolist())
P={k:v[v.index<=Z] for k,v in N.items()}; A=P['adj']; ix=A.index; W=rebalance(P); dom,left=_cal(ix)
c=P['close']['SPY']; a='2003-06-01'
g=c.diff(); ag=g.clip(lower=0).iloc[1:].ewm(alpha=.5,adjust=False).mean(); al=(-g.clip(upper=0)).iloc[1:].ewm(alpha=.5,adjust=False).mean(); r2=(100-100/(1+ag/al)).reindex(ix)
pos=pd.Series(np.nan,index=ix); up=c>c.rolling(200).mean(); s5=c.rolling(5).mean(); st=0; o=[]
for b,x in zip(((r2<10)&up).values,(c>s5).values):
    if st and x: st=0
    elif not st and b: st=1
    o.append(st)
dip=pd.Series(o,index=ix,dtype=float); mon=(left<=5)&(left>0)
both=W.copy(); both['SPY']=np.where(W.sum(axis=1)>0,W['SPY'],dip)
over=pd.DataFrame({'SPY':1.-W['TLT'],'TLT':W['TLT']})
hold=pd.DataFrame({'SPY':1.},index=ix); D=pd.DataFrame({'SPY':dip})
for nm,X in(('Hold SPY',hold),('Month-end rule, T-bills between',W),('RSI(2) dip, T-bills between',D),('Both: month-end first, dips between',both),('Hold SPY, swap to TLT in month-end week if SPY led',over)):
    r=run(X,P); print(); 
    for lab_,b,z in(('2003-16','2003-06-01','2016-12-31'),('2017-26','2017-01-01',Z),('all','2003-06-01',Z)): s=show(nm[:36]+' '+lab_,r,P,a=b,z=z)
    print('   trades/yr %.1f  days invested %.0f%%  $1000 -> $%.0f'%(((X.diff().abs().sum(axis=1)/ (2 if X is over else 1))[ix>='2017'].sum()/9.9/(1 if X is over else 2)),100*(X.sum(axis=1)>0)[ix>='2017'].mean(),1000*(1+r[r.index>='2017']).prod()))
O=panel('old')
r=run(W,P,fill='open'); show('A1 next open both ways 2017-26',r,P,a='2017-01-01'); r=run(W,P,cost=.001); show('A1 0.10%/side 2017-26',r,P,a='2017-01-01')
t=pd.read_csv('A1_trades_exam.csv'); s=t.ret; print('longest losing streak',max(len(list(gp)) for k,gp in __import__('itertools').groupby(s<=0) if k),'last 24 months win %.0f%% avg %.2f'%(100*(s.tail(24)>0).mean(),s.tail(24).mean()),'range 95%% of avg %.2f..%.2f'%(s.mean()-1.96*s.std()/len(s)**.5,s.mean()+1.96*s.std()/len(s)**.5), 'avg win %.2f loss %.2f'%(s[s>0].mean(),s[s<=0].mean()))
