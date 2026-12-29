"""Finalists of researcher B. Frozen before the exam. Each function takes a lab panel P and returns target weights (rest in T-bills)."""
import numpy as np,pandas as pd,lab
SECTORS=['XLB','XLE','XLF','XLI','XLK','XLP','XLU','XLV','XLY']
def ibs_basket(P,tickers,lo=.2,hi=.8):
    A=P['adj']; W=pd.DataFrame(0.,index=A.index,columns=[t for t in tickers if t in A.columns])
    for t in W.columns:
        h,l,c=P['high'][t],P['low'][t],P['close'][t]; ibs=((c-l)/(h-l).where(h>l)).clip(0,1)
        s=pd.Series(np.nan,index=A.index); s[ibs>hi]=0.; s[ibs<lo]=1.; W[t]=s.ffill().fillna(0.).where(A[t].notna(),0.)
    return W/len(tickers)
def sector_weak_close(P):
    """DAILY. Split the account in nine equal slots, one per original sector SPDR. After the close, compute for each
    IBS=(close-low)/(high-low). If IBS<0.2 (closed in the bottom fifth of the day's range) buy that slot; keep it until a day
    with IBS>0.8 (closed in the top fifth), then sell. Empty slots sit in T-bills.
    JUDGE IT WITH fill='open' (order placed in the evening, filled at the next open): that is the version a person can really
    do; fill='close' assumes the final close is known before the close and flatters it.
    Losing side: hurried sellers and funds that must unload into the close and pay for immediacy; they keep doing it because
    they need out today (risk limits, redemptions, stops) and do not trade for a few tenths of a percent.
    Before 2003: the SPDRs themselves from Dec 1998 (needs true high/low). Fidelity funds have closes only and can NOT test it;
    ibs_basket(P,['SPY','MDY','DIA','QQQ']) is the nearest stand-in for the 1990s."""
    return ibs_basket(P,SECTORS)
LEAD=['SMH','XLI','IWM','XLF','XLB','FSHOX']
LEAD_OLD=['FSELX','FSDAX','NAESX','FIDSX','FSDPX','FSHOX']
def leaders(P,names,mkt,hold,wins=(63,84,126)):
    A=P['adj']; v=[]
    for k in names:
        if k not in A.columns: continue
        x=A[k]/A[mkt]
        for n in wins: v.append(np.sign(x.pct_change(n,fill_method=None)))
    V=pd.concat(v,axis=1); s=V.mean(axis=1).where(V.notna().sum(axis=1)>=12)
    on=(s>0).astype(float).where(lab.eow(A.index)).ffill().fillna(0.)
    return pd.DataFrame({hold:on.where(A[hold].notna(),0.)})
def leaders_vote(P):
    """WEEKLY. On the last trading day of the week compare six economically sensitive groups with SPY over the last 63, 84 and
    126 trading days (18 comparisons): semis SMH, industrials XLI, small caps IWM, financials XLF, materials XLB, housing FSHOX.
    If more comparisons are won than lost, hold SPY for the next week, otherwise hold T-bills.
    Losing side: investors who watch only the index and react late to news that shows first in cyclical industries (slow
    diffusion of information, Hong-Torous-Valkanov 2007); they persist because attention is limited.
    Before 2003: leaders_vote_old, i.e. FSELX, FSDAX, NAESX, FIDSX, FSDPX, FSHOX against VFINX, holding VFINX."""
    return leaders(P,LEAD,'SPY','SPY')
def leaders_vote_old(P): return leaders(P,LEAD_OLD,'VFINX','VFINX')
def sector_weak_close_old(P): return ibs_basket(P,['SPY','MDY','DIA','QQQ'])
# Only ONE finalist. leaders_vote was demoted by its author before the exam: about half its alpha comes from 2008-09
# (t 0.91 without those years, 0.66 in 2010-16). It is kept here only so the rival can re-run it; do not count it as submitted.
FINALISTS={'sector_weak_close':sector_weak_close}
NEAR_MISSES={'leaders_vote':leaders_vote}
STANDINS={'sector_weak_close':sector_weak_close_old,'leaders_vote':leaders_vote_old}
FILL={'sector_weak_close':'open','leaders_vote':'close'}
