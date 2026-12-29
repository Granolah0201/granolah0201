"""Round 2 finalists of researcher A. Frozen before the locked years were opened."""
import pandas as pd
from e1 import zs,topn
def discount_rotation(K):
    """WEEKLY, closed-end funds. discount = price / NAV - 1. z = (discount - its 126-day mean) / its 126-day standard deviation.
    Last trading day of each week, after the NAVs are out: among funds with 60-day median dollar volume over $300k, hold the 10 lowest z,
    10% each; keep a holding while it stays among the 40 lowest. Orders fill at the NEXT day's close (pnl lag=1). Cost 0.15% per side.
    Who pays: small investors selling at whatever price they get; large funds cannot use it because the funds are too small.
    Benchmark: equal weight of all eligible funds + SPY + IEF."""
    return topn(K,zs(K,126),10,out=40)
def btc_calm_trend(p):
    """DAILY, bitcoin. score = share of (10,20,50,100)-day averages the close is above. size = score x min(1, 30% / 20-day yearly volatility),
    rounded to the nearest 20%. Trade at that daily close (00:00 UTC). Cost 0.25% per side, rest in T-bills. Benchmark: holding bitcoin.
    Who pays: late buyers and forced sellers; prices adjust slowly because there is no agreed fair value."""
    v=sum((p>p.rolling(n).mean()).astype(float) for n in(10,20,50,100))/4; rv=p.pct_change(fill_method=None).rolling(20).std()*365**.5
    return ((v*(.30/rv).clip(upper=1))/.2).round()*.2
FINALISTS2=('discount_rotation','btc_calm_trend')
