from lab import *
def _cal(ix):
    m=pd.Series(ix.to_period('M'),index=ix); g=m.groupby(m); dom=g.cumcount()+1; left=g.transform('size')-dom
    # the last (unfinished) month of a panel would look like month end: neutralise if it stops before the 26th
    if ix[-1].day<26: left=left.where(m!=m.iloc[-1],99)
    return pd.Series(dom.values,index=ix),pd.Series(left.values,index=ix)
def rebalance(P,st='SPY',bd='TLT',a=5):
    """A1 Month-end laggard. At the close with 5 trading days left in the month compare month-to-date total return of
    stocks (SPY) and long Treasuries (TLT). Buy whichever LAGGED. Sell at the last close of the month. T-bills otherwise.
    Losing side: pension/balanced/target-date funds that must sell winners and buy laggards into month end on a calendar.
    Old stand-ins: VFINX and VUSTX (1986-2002)."""
    A=P['adj']; ix=A.index; dom,left=_cal(ix)
    f=lambda s:A[s]/A[s][left==0].reindex(ix).shift(1).ffill()-1
    d=f(st)-f(bd); sig=d.where(left==a).ffill(limit=a-1); w=(left<=a)&(left>0)
    return pd.DataFrame({bd:(w&(sig>0))*1.,st:(w&(sig<0))*1.})
def junk(P,s='VWEHX',n=50,wait=22):
    """A2 Junk-bond fund trend. Hold the high-yield fund while its total-return price is above its 50-day average, else T-bills;
    after selling wait 22 trading days before rebuying (fund trading rules). Losing side: long-term holders of a fund whose
    thinly traded bonds are marked slowly. Old stand-in: itself since 1980."""
    a=P['adj'][s]; m=a.rolling(n).mean(); o=(a>m).values; ok=m.notna().values; st=0.;last=-999; out=np.zeros(len(a))
    for i in range(len(a)):
        if ok[i]:
            if st and not o[i]: st=0.;last=i
            elif not st and o[i] and i-last>=wait: st=1.
        out[i]=st
    return pd.DataFrame({s:out},index=a.index)
def trio(P,u=('SPY','TLT','GLD'),n=200):
    """A3 Slow trio. One third each SPY, TLT, GLD, each held only when its last weekly close is above its 200-day average."""
    B=P['adj'][list(u)]; m=B.rolling(n).mean(); W=((B>m)&m.notna())/len(u)*1.; return W.where(eow(B.index)).ffill().fillna(0.)
FINALISTS={'A1 month-end laggard':rebalance,'A2 junk fund trend':junk,'A3 slow trio':trio}
