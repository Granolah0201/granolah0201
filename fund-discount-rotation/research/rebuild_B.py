# independent rebuild from raw json. no import of buildcef/e1/finalists2_A/h2/lab. run with -I
import json,os,math,pickle,sys
import numpy as np,pandas as pd
R0='/tmp/claude-0/s/619873087952/scratchpad/lab/'; D=R0+'r2/'
def day(ts,off): return pd.DatetimeIndex([pd.Timestamp((t+off)//86400*86400,unit='s') for t in ts])
def ser(j,k,adj=False):
    q=j['indicators']['adjclose'][0]['adjclose'] if adj else j['indicators']['quote'][0][k]; s=pd.Series(q,index=day(j['timestamp'],j['meta']['gmtoffset']),dtype=float); return s[~s.index.duplicated(keep='last')]
raw=lambda x:json.load(open(R0+f'raw/{x}.json'))['chart']['result'][0]
spyj=raw('SPY'); cal=ser(spyj,'close').dropna().index; cal=cal[(cal>='2013-01-01')&(cal<='2026-12-28')]
B={x:ser(raw(x),None,True) for x in('SPY','IEF')}; ir=[x for x in os.listdir(R0+'raw') if 'IRX' in x][0]; B['IRX']=ser(raw(ir[:-5]),'close'); B=pd.DataFrame(B).reindex(cal)
P={k:{} for k in('close','open','high','low','vol','nav','div','vadj')}; notes=[]; SPL={}; ends={}
for fn in sorted(os.listdir(D+'cef')):
    if not fn.endswith('.nav.json'): continue
    s=fn[:-9]; j=json.load(open(D+f'cef/{s}.json')); n=json.load(open(D+'cef/'+fn))
    if 'close' not in j['indicators']['quote'][0] or 'close' not in n['indicators']['quote'][0]: print('no data in file:',s); continue
    c=ser(j,'close').dropna(); nav=ser(n,'close').dropna(); ends[s]=(c.index[-1],nav.index[-1]); ev=j.get('events') or {}
    dv=pd.Series({day([v['date']],j['meta']['gmtoffset'])[0]:float(v['amount']) for v in (ev.get('dividends') or {}).values()},dtype=float).sort_index()
    sp=[(day([v['date']],j['meta']['gmtoffset'])[0],v['denominator']/v['numerator']) for v in (ev.get('splits') or {}).values()]; SPL[s]=sorted(sp)
    for t,k in sorted(sp,reverse=True):
        if 1/1.5<k<1.5 or t<cal[0]: continue
        x=np.log(c/nav.reindex(c.index)).dropna(); post=x[x.index>=t][:40]; pre=x[x.index<t]
        if len(pre)<30: continue
        ref=post.median() if len(post)>=5 else math.log(.93); sm=pre.rolling(5,center=True,min_periods=1).median(); lk=math.log(k)
        m=pd.Series([min((0,1,-1),key=lambda q:abs(v-q*lk-ref)) for v in sm],index=pre.index)      # NAV multiplier k^m
        if (m!=0).any():
            mm=m.reindex(nav.index[nav.index<t]).ffill().bfill(); nav[nav.index<t]=nav[nav.index<t]*np.exp(lk*mm); notes.append(f"{s} split {t.date()} k={k:g}: NAV rescaled on {(m!=0).sum()} of {len(m)} days, {m.index[m!=0][0].date()}..{m.index[m!=0][-1].date()}")
        sw=m.index[m!=0][0] if (m!=0).any() and (m.iloc[:20]==0).all() and (m.iloc[-20:]!=0).all() else t   # day the vendor switched the PRICE scale
        y=(dv/c.reindex(dv.index)).dropna(); a,b=y[y.index<sw][-24:],y[y.index>=t][:12]
        if len(a)>=4 and len(b)>=2:
            r=a.median()/b.median()
            if abs(math.log(r/k))<abs(math.log(r)): dv[dv.index<sw]/=k; notes.append(f"{s} split {t.date()}: dividends before {sw.date()} divided by {k:g} (yield per payment {100*a.median():.2f}% before vs {100*b.median():.2f}% after)")
    for k in('open','high','low'): P[k][s]=ser(j,k)
    P['close'][s]=c; P['vol'][s]=ser(j,'volume'); P['nav'][s]=nav; P['vadj'][s]=ser(j,None,True); P['div'][s]=dv.groupby(level=0).sum()
P={k:pd.DataFrame({s:x.reindex(cal) for s,x in v.items()}) for k,v in P.items()}; P['B']=B; P['SPL']=SPL; P['ends']=ends
pickle.dump(P,open(D+'reb_B/panel.pkl','wb')); print('\n'.join(notes)); print(len(P['close'].columns),'funds;',len(cal),'days; price series ending before Dec 2026:',{s:str(e[0].date()) for s,e in ends.items() if e[0]<pd.Timestamp('2026-12-20')}); print('NAV ending early:',{s:str(e[1].date()) for s,e in ends.items() if e[1]<pd.Timestamp('2026-12-15')})
