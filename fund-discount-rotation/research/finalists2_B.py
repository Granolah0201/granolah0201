"""Round 2 finalist of researcher B (one only). Frozen before exam2. Takes a lab-style panel P, returns target weights (rest in T-bills)."""
import numpy as np,pandas as pd
# Second day of each SCHEDULED meeting. Written from memory. Cross-checked by web search: 2003, 2012, 2021, 2022 (Jun-Dec), 2023-2026.
# NOT cross-checked: 2004-2011, 2013-2020, Jan/Mar/May 2022. March 2020 uses the scheduled 18 Mar, not the emergency 15 Mar move.
FOMC={2002:'12-10',2003:'01-29 03-18 05-06 06-25 08-12 09-16 10-28 12-09',2004:'01-28 03-16 05-04 06-30 08-10 09-21 11-10 12-14',2005:'02-02 03-22 05-03 06-30 08-09 09-20 11-01 12-13',
2006:'01-31 03-28 05-10 06-29 08-08 09-20 10-25 12-12',2007:'01-31 03-21 05-09 06-28 08-07 09-18 10-31 12-11',2008:'01-30 03-18 04-30 06-25 08-05 09-16 10-29 12-16',2009:'01-28 03-18 04-29 06-24 08-12 09-23 11-04 12-16',
2010:'01-27 03-16 04-28 06-23 08-10 09-21 11-03 12-14',2011:'01-26 03-15 04-27 06-22 08-09 09-21 11-02 12-13',2012:'01-25 03-13 04-25 06-20 08-01 09-13 10-24 12-12',2013:'01-30 03-20 05-01 06-19 07-31 09-18 10-30 12-18',
2014:'01-29 03-19 04-30 06-18 07-30 09-17 10-29 12-17',2015:'01-28 03-18 04-29 06-17 07-29 09-17 10-28 12-16',2016:'01-27 03-16 04-27 06-15 07-27 09-21 11-02 12-14',
2017:'02-01 03-15 05-03 06-14 07-26 09-20 11-01 12-13',2018:'01-31 03-21 05-02 06-13 08-01 09-26 11-08 12-19',2019:'01-30 03-20 05-01 06-19 07-31 09-18 10-30 12-11',2020:'01-29 03-18 04-29 06-10 07-29 09-16 11-05 12-16',
2021:'01-27 03-17 04-28 06-16 07-28 09-22 11-03 12-15',2022:'01-26 03-16 05-04 06-15 07-27 09-21 11-02 12-14',2023:'02-01 03-22 05-03 06-14 07-26 09-20 11-01 12-13',2024:'01-31 03-20 05-01 06-12 07-31 09-18 11-07 12-18',
2025:'01-29 03-19 05-07 06-18 07-30 09-17 10-29 12-10',2026:'01-28 03-18 04-29 06-17 07-29 09-16 10-28 12-09'}
def dates(): return pd.to_datetime([f'{y}-{d}' for y,v in FOMC.items() for d in v.split()])
def fed_even_weeks(P,t='SPY'):
    """WEEKLY, calendar only. Day 0 = session of the scheduled Fed announcement. Own SPY for the five sessions -1..+3, 9..13, 19..23
    and 29..33 after it (buy at the close before each block, sell at its last close), T-bills in between. The next meeting's block takes over.
    Reason (Cieslak, Morse, Vissing-Jorgensen, J. Finance 2019): reassuring Fed news leaks out around meetings and in the biweekly
    rhythm of Board meetings; the payer is the investor who sells down risk ahead of it. Known in advance, so any fill is realistic.
    Benchmark SPY. fill='close', cost 0.03% per side. The paper's sample is 1994-2016, so the search years are NOT independent evidence."""
    ix=P['adj'].index; n=len(ix); d=[x for x in dates() if ix[0]<=x<=ix[-1]]; e=[int(ix.searchsorted(x,side='right'))-1 for x in d]; s=np.zeros(n)
    for k,i in enumerate(e):
        nx=e[k+1] if k+1<len(e) else n+99
        for w in (0,2,4,6):
            for j in range(i-2+5*w,i+3+5*w):
                if 0<=j<n and (w==0 or j<nx-2): s[j]=1.
    return pd.DataFrame({t:pd.Series(s,index=ix).where(P['adj'][t].notna(),0.)})
FINALISTS2={'B2 Fed even weeks':fed_even_weeks}
BENCH={'B2 Fed even weeks':'SPY'}; FILL={'B2 Fed even weeks':'close'}; COST={'B2 Fed even weeks':.0003}
