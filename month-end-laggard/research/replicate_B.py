"""Independent replication of A1 from raw/*.json only. No lab.py, no finalists_A.py."""
import json,datetime as dt,csv,statistics as st,math,random
from zoneinfo import ZoneInfo
NY=ZoneInfo('America/New_York')
def load(t):
    r=json.load(open(f'raw/{t}.json'))['chart']['result'][0]; q=r['indicators']['quote'][0]; a=r['indicators']['adjclose'][0]['adjclose']
    dv={}
    for v in (r.get('events',{}).get('dividends') or {}).values(): dv[dt.datetime.fromtimestamp(v['date'],NY).date()]=v['amount']
    o={}
    for i,s in enumerate(r['timestamp']):
        if q['close'][i] is None: print(t,'missing close',dt.datetime.fromtimestamp(s,NY).date()); continue
        d=dt.datetime.fromtimestamp(s,NY).date(); assert d not in o,(t,d); o[d]=(q['close'][i],a[i],q['open'][i])
    return o,dv
S,DS=load('SPY'); T,DT=load('TLT'); D=sorted(set(S)&set(T)); print('SPY-only days since 2003',[str(d) for d in S if d not in T and d.year>=2003][:5],'TLT-only',[str(d) for d in T if d not in S][:5])
# own total-return index from raw close + cash dividends (reinvested at the ex-date close); not the vendor's adjusted price
def tri(P,DV):
    x={};lev=1.;p=None
    for d in sorted(P):
        c=P[d][0]
        if p is not None: lev*=(c+DV.get(d,0.))/p
        x[d]=lev;p=c
    return x
TS,TT=tri(S,DS),tri(T,DT)
months={}
for d in D: months.setdefault((d.year,d.month),[]).append(d)
K=sorted(months)
def trades(a,b,sig='tr',siglag=0,cost=.0003,idx=(TS,TT),k=5,entrylag=0):
    out=[]
    for i,m in enumerate(K[1:],1):
        if not (a<=m<=b): continue
        dd=months[m]; pe=months[K[i-1]][-1]; e=dd[-1-k+entrylag]; x=dd[-1]; g=dd[-1-k-siglag]
        A,B=(idx if sig=='tr' else ({d:S[d][0] for d in D},{d:T[d][0] for d in D})); gap=(A[g]/A[pe]-B[g]/B[pe])*100
        rs=(idx[0][x]/idx[0][e]-1-2*cost)*100; rt=(idx[1][x]/idx[1][e]-1-2*cost)*100
        out.append(dict(e=e,x=x,gap=gap,pick='TLT' if gap>0 else 'SPY',ret=rt if gap>0 else rs,oth=rs if gap>0 else rt))
    return out
def desc(o,nm):
    r=[z['ret'] for z in o]; ed=[z['ret']-z['oth'] for z in o]; n=len(r); t=lambda v:st.mean(v)/st.stdev(v)*len(v)**.5
    print(f"{nm:48s} n {n:3d} win {100*sum(x>0 for x in r)/n:4.0f}% avg {st.mean(r):+.2f} median {st.median(r):+.2f} t {t(r):4.1f} | other leg {st.mean(z['oth'] for z in o):+.2f} edge {st.mean(ed):+.2f} t {t(ed):4.1f} | worst {min(r):+.1f}"); return r
if __name__=='__main__':
    A0,B0=(2017,1),(2026,11); mine=trades(A0,B0); desc(mine,'MY REPLICATION 2017-01..2026-11')
    his=list(csv.DictReader(open('A1_trades_exam.csv'))); print('his n',len(his))
    bad=[]; diffs=[]
    for z,h in zip(mine,his):
        diffs.append(abs(z['ret']-float(h['ret'])))
        if str(z['e'])!=h['entry'] or str(z['x'])!=h['exit'] or z['pick']!=h['bought'] or diffs[-1]>.03: bad.append((str(z['e']),h['entry'],str(z['x']),h['exit'],z['pick'],h['bought'],round(z['ret'],3),round(float(h['ret']),3),round(z['gap'],3)))
    print('mismatches (dates, pick, or return off by >0.03pt):',len(bad),bad); print('largest return difference %.4f pt, mean %.4f'%(max(diffs),st.mean(diffs)))
    v=trades(A0,B0,idx=({d:S[d][1] for d in D},{d:T[d][1] for d in D})); desc(v,'same with vendor adjusted price'); 
    d1=trades(A0,B0,siglag=1); desc(d1,'signal from one session earlier'); print('   same pick %d/%d'%(sum(p['pick']==q['pick'] for p,q in zip(mine,d1)),len(mine)))
    p1=trades(A0,B0,sig='price'); desc(p1,'price-only (chart) signal'); print('   same pick %d/%d'%(sum(p['pick']==q['pick'] for p,q in zip(mine,p1)),len(mine)))
    desc(trades(A0,B0,siglag=1,sig='price'),'price-only AND one session earlier'); desc(trades(A0,B0,cost=.001),'0.10% per side'); desc(trades(A0,B0,cost=.001,siglag=1,sig='price'),'0.10% per side, price-only, day-old signal')
    desc(trades(A0,B0,entrylag=1,siglag=-0),'enter one session late, exit on time')
    s=sorted(mine,key=lambda z:-z['ret']); print('   best 5',[(str(z['e']),z['pick'],round(z['ret'],1)) for z in s[:5]],'worst 5',[(str(z['e']),z['pick'],round(z['ret'],1)) for z in s[-5:]])
    m20=[z for z in mine if (z['e'].year,z['e'].month)!=(2020,3)]; desc(m20,'without March 2020'); desc([z for z in m20 if z not in sorted(m20,key=lambda z:-z['ret'])[:3]],'without March 2020 and best 3 of the rest'); desc([z for z in m20 if z not in sorted(m20,key=lambda z:-z['ret'])[:3] and z not in sorted(m20,key=lambda z:z['ret'])[:3]],'   ... trimmed both ends (fair version)')
    for a,b,nm in (((2017,1),(2019,12),'2017-19'),((2020,1),(2022,12),'2020-22'),((2023,1),(2023,12),'2023'),((2024,1),(2026,11),'2024-2026'),((2026,1),(2026,11),'2026')): desc(trades(a,b),nm)
    for nm,pk in (('bought SPY','SPY'),('bought TLT','TLT')): desc([z for z in mine if z['pick']==pk],nm); desc([z for z in trades((2024,1),B0) if z['pick']==pk],'   2024-26')
    # is 4 of 11 unusual?
    n,k,p=11,4,sum(z['ret']>0 for z in mine if z['e'].year<2026)/108; print('2026: P(<=4 of 11 | win rate %.2f before 2026) = %.3f'%(p,sum(math.comb(n,j)*p**j*(1-p)**(n-j) for j in range(k+1))))
    random.seed(1); yr=[[z['ret'] for z in mine if z['e'].year==y] for y in range(2017,2027)]; allr=[z['ret'] for z in mine]; wins=[sum(x>0 for x in v) for v in yr]
    lo=sum(min(sum(random.choice(allr)>0 for _ in range(12)) for _ in range(9))<=4 or sum(random.choice(allr)>0 for _ in range(11))<=4 for _ in range(5000))/5000; print('wins by year',wins,'P(some year in ten has <=4 winners even if nothing changed) %.2f'%lo); print('by year avg',[(2017+i,round(st.mean(v),2)) for i,v in enumerate(yr)])
    x=list(range(119)); mx=st.mean(x); r=allr; b=sum((i-mx)*(v-st.mean(r)) for i,v in zip(x,r))/sum((i-mx)**2 for i in x); res=[v-st.mean(r)-b*(i-mx) for i,v in zip(x,r)]; se=(sum(e*e for e in res)/117/sum((i-mx)**2 for i in x))**.5; print('trend per year %.3f pt, t %.2f'%(12*b,b/se))
    w=dict(both=0); print('2026 detail',[(str(z['e']),z['pick'],round(z['gap'],1),round(z['ret'],2),round(z['oth'],2)) for z in mine if z['e'].year==2026])
    # coin flip on the pick, random dates, and drift
    r0=st.mean(allr); q=[(z['ret'],z['oth']) for z in mine]; sh=sum(z['pick']=='TLT' for z in mine)/119; tl=[(z['ret'],z['oth']) if z['pick']=='TLT' else (z['oth'],z['ret']) for z in mine]; print('random pick p %.4f'%(sum(st.mean(a if random.random()<sh else b for a,b in tl)>=r0 for _ in range(20000))/20000))
    print('other entry days (hold 5 sessions, 0.03%): days-left -> avg, edge')
    ix={d:i for i,d in enumerate(D)}
    for k in (20,17,14,11,8,5,3,1,0):
        o=[]
        for i,m in enumerate(K[1:],1):
            if not (A0<=m<=B0): continue
            dd=months[m]
            if len(dd)<=k: continue
            e=dd[-1-k]; j=ix[e]
            if j+5>=len(D): continue
            pe=D[j-16]; x=D[j+5]; g=TS[e]/TS[pe]-TT[e]/TT[pe]; rs=(TS[x]/TS[e]-1)*100-.06; rt=(TT[x]/TT[e]-1)*100-.06; o.append((rt,rs) if g>0 else (rs,rt))
        ed=[a-b for a,b in o]; print('   k=%2d avg %+.2f edge %+.2f t %.1f'%(k,st.mean(a for a,b in o),st.mean(ed),st.mean(ed)/st.stdev(ed)*len(ed)**.5))
    for a,b,nm in (((2003,1),(2016,12),'train 2003-16, my code'),((2017,1),(2026,11),'exam'),((2003,1),(2026,11),'both')): desc(trades(a,b),nm)
