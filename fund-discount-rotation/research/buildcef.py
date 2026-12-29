import json,glob,os,numpy as np,pandas as pd
K={k:{} for k in('close','adj','vol','nav')}; rep=[]
def day(ts,off): return pd.to_datetime(np.array(ts)+off,unit='s').normalize()
for p in sorted(glob.glob('cef/*.nav.json')):
    s=os.path.basename(p)[:-9]; jn=json.load(open(p)); j=json.load(open(f'cef/{s}.json'))
    if 'timestamp' not in j or 'timestamp' not in jn: continue
    off=j['meta']['gmtoffset']; q=j['indicators']['quote'][0]; ix=day(j['timestamp'],off); u=lambda x:x[~x.index.duplicated(keep='last')]
    c=u(pd.Series(q['close'],index=ix,dtype=float)).dropna(); v=u(pd.Series(q['volume'],index=ix,dtype=float)); n=u(pd.Series(jn['indicators']['quote'][0]['close'],index=day(jn['timestamp'],jn['meta']['gmtoffset']),dtype=float)).dropna(); ev=j.get('events',{})
    dv=pd.Series({day([e['date']],off)[0]:e['amount'] for e in ev.get('dividends',{}).values()},dtype=float).sort_index(); 
    for e in sorted(ev.get('splits',{}).values(),key=lambda e:-e['date']):
        t=day([e['date']],off)[0]; F=e['denominator']/e['numerator']
        if abs(np.log(F))<.15 or t>c.index[-1]: continue
        # Physical tests only. NAV: is price/NAV off by the split factor for months at a time? Dividend: does NAV fall by the dividend on ex-days, or by dividend/F?
        if max(F,1/F)<2.9: continue
        pn=(c/n.reindex(c.index)).dropna(); a_=pn[pn.index>=t].head(60); b_=pn[pn.index<t]; info=[]; raw=n.copy()
        if len(a_)>5 and len(b_)>60:
            ref=a_.median(); m=b_.rolling(121,center=True,min_periods=20).median().ffill().bfill(); k=pd.Series(1.,index=b_.index); d0=np.abs(np.log(m/ref))
            for q in(F,1/F): d=np.abs(np.log(m/q/ref)); k[(d0>np.log(2))&(d<np.log(1.5))]=q
            kk=k.reindex(n.index[n.index<t]).ffill().bfill(); n[n.index<t]*=kk
            info+=['nav x%.3g on %d of %d days (%s to %s)'%(q,(k==q).sum(),len(k),k.index[k==q][0].date(),k.index[k==q][-1].date()) for q in k.unique() if q!=1]
            sw=k.index[k!=1][0] if (k!=1).any() and k.iloc[0]==1 else t
            nd=-(n.diff()/n.shift(1)).reindex(dv.index); y=(dv/n.shift(1).reindex(dv.index)); g=(y>.004)&(dv.index<sw)&nd.notna(); 
            if g.sum()>=24:
                q=(nd[g]/y[g]).median(); 
                yy=(dv/c.reindex(dv.index)).dropna(); yy=yy[yy>0]; jump=yy[yy.index<sw].tail(24).median()/yy[yy.index>=sw].head(12).median()
                if .65<q*F<1.5 and abs(np.log(jump/F))<abs(np.log(jump)): dv[dv.index<sw]/=F; info.append('dividends /%.3g before %s (NAV fell by only %.2f of them, %d ex-days)'%(F,sw.date(),q,g.sum()))
                else: info.append('dividends kept (NAV fell by %.2f of them, %d ex-days, yield before/after %.1fx)'%(q,g.sum(),jump))
        rep.append((s,str(t.date()),round(F,3),*info))
    r=(c+dv.groupby(level=0).sum().reindex(c.index).fillna(0))/c.shift(1)-1
    K['close'][s]=c; K['adj'][s]=(1+r.fillna(0)).cumprod(); K['vol'][s]=v; K['nav'][s]=n
if __name__=='__main__':
    for x in rep: print(*x)
    for k,v in K.items():
        v=pd.DataFrame(v).sort_index(); v=v[v.index<'2026-12-29']; v[(v.index<'2017')&(v.index>='1998')].to_pickle(f's_cef_{k}.pkl'); v[v.index>='2015-06'].to_pickle(f'x_cef_{k}.pkl')
    A,C,N=(pd.DataFrame(K[k]) for k in('adj','close','nav')); pn=(C/N); pn=pn[pn.index<'2026-12-29']
    print('funds with median P/NAV outside 0.6-1.5 in any year:',{s:pn[s].groupby(pn.index.year).median().loc[lambda x:(x>1.5)|(x<.6)].round(2).to_dict() for s in pn if ((lambda m:(m>1.5)|(m<.6))(pn[s].groupby(pn.index.year).median())).any()})
    ty=(A.pct_change(fill_method=None)-C.pct_change(fill_method=None)).groupby(A.index.year).sum(); print('fund-years with dividend yield over 25%:',{(s,y):round(ty[s][y],2) for s in ty for y in ty.index if ty[s][y]>.25})
