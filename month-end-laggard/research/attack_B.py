from harn_B import *
import finalists_A as FA
O=P['open']; b=SPYR-F; ZS={'full':(None,None),'H1':(None,'2009'),'H2':('2010',None),'2013-16':('2013',None)}
def reg(y,X,a=None,z=None,drop=False):
    X=pd.concat(X,axis=1); 
    if drop: k=~((y.index>='2008')&(y.index<'2010')); y=y[k];X=X[k]
    q=nw(y.loc[a:z].values,X.loc[a:z].values); return '%5.1f t %5.2f'%q[:2]
def line(nm,y,X): print(nm.ljust(46),' | '.join(k+' '+reg(y,X,*z) for k,z in ZS.items()),'| ex08-09',reg(y,X,drop=True))
ex=lambda s:R[s].fillna(0.)-F.where(A[s].notna(),0.)
SP,TL,GL=b,ex('TLT'),ex('GLD')
print('######## A1'); W=FA.rebalance(P); dom,left=FA._cal(IX)
for nm,kw in (('close fill',{}),('open fill',dict(fill='open')),('lag=1',dict(lag=1)),('double cost',dict(cost=.0006))):
    y=lab.run(W,P,**kw)-F; line(nm+' vs SPY',y,[SP]); line(nm+' vs SPY+TLT',y,[SP,TL])
y=lab.run(W,P)-F; win=((left<=5)&(left>0)).astype(float)
wS=lab.run(pd.DataFrame({'SPY':win}),P)-F; wT=lab.run(pd.DataFrame({'TLT':win}),P)-F
line('always SPY in window vs SPY+TLT',wS,[SP,TL]); line('always TLT in window vs SPY+TLT',wT,[SP,TL]); line('50/50 in window vs SPY+TLT',(wS+wT)/2,[SP,TL])
line('A1 beyond SPY,TLT AND window SPY, window TLT',y,[SP,TL,wS,wT])
w2=FA.rebalance(P); W_win=pd.DataFrame({'TLT':w2['SPY'],'SPY':w2['TLT']}); yw=lab.run(W_win,P)-F; line('hold the WINNER instead vs SPY+TLT',yw,[SP,TL])
# month-level table
mo=pd.Series(IX.to_period('M'),index=IX); end=IX[(left==0).values]; pos=pd.Series(range(len(IX)),index=IX)
def table(k,L=5,sigmode='mtd',back=16):
    """each month: enter at close with `k` days left, hold L days; signal=MTD or trailing `back`-day SPY-TLT gap"""
    out=[]
    for i in pos[(left==k).values]:
        if i+L>=len(IX) or i<back+5: continue
        d0=i-dom.iloc[i] if sigmode=='mtd' else i-back
        if d0<0 : continue
        g=lambda s,a,z:A[s].iloc[z]/A[s].iloc[a]-1
        out.append((IX[i],g('SPY',d0,i)-g('TLT',d0,i),g('SPY',i,i+L),g('TLT',i,i+L)))
    D=pd.DataFrame(out,columns=['d','gap','s','t']).set_index('d'); D['lag']=np.where(D.gap>0,D.t,D.s); D['win']=np.where(D.gap>0,D.s,D.t); D['edge']=D.lag-D.win; return D
t_=lambda x:x.mean()/x.std()*len(x)**.5
D=table(5); print('months',len(D),'picked TLT %.0f%%'%(100*(D.gap>0).mean()))
for z in ZS: 
    x=D.loc[ZS[z][0]:ZS[z][1]]; print(z,'laggard %.0fbp t %.2f | winner %.0fbp t %.2f | laggard-winner %.0fbp t %.2f | pick TLT: TLT %.0f SPY %.0f ; pick SPY: SPY %.0f TLT %.0f'%(1e4*x.lag.mean(),t_(x.lag),1e4*x.win.mean(),t_(x.win),1e4*x.edge.mean(),t_(x.edge),1e4*x.t[x.gap>0].mean(),1e4*x.s[x.gap>0].mean(),1e4*x.s[x.gap<0].mean(),1e4*x.t[x.gap<0].mean()))
x=D.drop(D['2008':'2009'].index); print('ex08-09 laggard-winner %.0fbp t %.2f'%(1e4*x.edge.mean(),t_(x.edge)))
rng=np.random.default_rng(0); sims=[np.where(rng.random(len(D))<(D.gap>0).mean(),D.t,D.s).mean() for _ in range(5000)]; print('random pick (same TLT share) p(choice) %.4f'%(np.array(sims)>=D.lag.mean()).mean())
s=D.lag.sort_values(ascending=False); print('sum of laggard returns %.1f%%; best 5 months %.1f%%, best 10 %.1f%%; median %.0fbp win %.0f%%'%(100*s.sum(),100*s[:5].sum(),100*s[:10].sum(),1e4*s.median(),100*(s>0).mean())); print('best',[(str(i.date()),round(100*v,1)) for i,v in s[:6].items()]); e=D.edge.sort_values(ascending=False); print('edge after dropping best 5/10 months t %.2f / %.2f'%(t_(e[5:]),t_(e[10:])))
print('GAP SIZE: corr(gap, TLT-SPY payoff) %.2f p %.3f; H1 %.2f H2 %.2f'%(*__import__('scipy.stats').stats.spearmanr(D.gap,D.t-D.s),*[__import__('scipy.stats').stats.spearmanr(D.gap[a:z],(D.t-D.s)[a:z])[0] for a,z in ((None,'2009'),('2010',None))]))
q=pd.qcut(D.gap.abs(),3,labels=['small','mid','big']); print(D.groupby(q,observed=True).edge.agg([lambda v:round(1e4*v.mean()),lambda v:round(t_(v),2),'size']).values.tolist())
print('REVERSAL next month: position of laggard minus winner after month end')
for L in (3,5,10):
    o=[]
    for dt,g in D.gap.items():
        i=pos[dt]+5
        if i+L<len(IX): o.append((dt,np.sign(g)*((A.TLT.iloc[i+L]/A.TLT.iloc[i])-(A.SPY.iloc[i+L]/A.SPY.iloc[i]))))
    v=pd.Series(dict(o)); print('  first %d days: %.0fbp t %.2f (H1 %.2f H2 %.2f)'%(L,1e4*v.mean(),t_(v),t_(v[:'2009']),t_(v['2010':])))
print('SAME RULE, OTHER DAYS (trailing 16d gap, hold 5d): entry with k days left -> edge bp, t, H1, H2; laggard bp')
for k in range(0,21):
    T=table(k,5,'trail',16); print('  k=%2d edge %4.0f t %5.2f (%5.2f/%5.2f) laggard %4.0f t %5.2f n %d'%(k,1e4*T.edge.mean(),t_(T.edge),t_(T.edge[:'2009']),t_(T.edge['2010':]),1e4*T.lag.mean(),t_(T.lag),len(T)))
# circular shift placebo with SPY+TLT regressors
X=np.c_[SP.values,TL.values]; t0=nw(y.values,X)[1]; o=[]
for i in range(400): 
    Ws=pd.DataFrame(np.roll(W.values,int(rng.integers(30,len(IX)-30)),axis=0),index=IX,columns=W.columns); o.append(nw((lab.run(Ws,P)-F).values,X)[1])
print('circular shift p %.3f (t0 %.2f, null mean %.2f sd %.2f)'%((np.array(o)>=t0).mean(),t0,np.mean(o),np.std(o)))
