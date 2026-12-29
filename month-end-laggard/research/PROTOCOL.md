# Trial rules (fixed before any search)
1. Search only on lab.panel('train') = 2003-2016. sealed/ (1927-2002 and 2017-2026) is opened once, by exam.py, for frozen finalists.
2. Every idea needs a reason WHO is on the losing side and why they keep doing it.
3. Log every variant tried (count matters) in log_<name>.csv: family, params, train t_alpha, sharpe.
4. To be a finalist: positive in both halves of train (2003-09, 2010-16); most neighbouring settings also positive;
   survives lag=1 (acting one day late) and double costs; long enough history or a stand-in to test on the old exam.
5. At most 3 finalists each. Frozen as code in finalists_<name>.py before the exam, rival must try to break them first.
6. Exam pass (all needed) on 2017-2026: excess return over T-bills > 0; alpha vs SPY > 0 with one-sided p < 0.05 after
   Holm correction across all finalists = "proven-ish"; uncorrected p < 0.10 = "promising"; else FAIL. Old exam sign must agree.
7. No changes after the exam. A changed rule is a new, unproven rule.
Known contamination: we are language models that have read about 2017-2026 markets, and the user's earlier studies saw SPY dips on all years.
Already known, do not resubmit: RSI(2) dip above 200-day on SPY, Down Monday, late-buy day 3, weekly RSI(2) on SPY.
Usable by the user: US retail account, about $1,000-10,000, long or inverse ETFs, no futures, checks once a day near the close or once a week.

# Freeze notes (written before sealed/ was opened)
Finalists (Holm over 3): A1 rebalance fill=close | A2 junk lag=1, dividends spread | B1 sector_weak_close fill=open. A3 withdrawn (rival kill).
Exam window 2017-01-01..2026-11-30 (last full month). Old exam: A1 VFINX/VUSTX with VUSTX dividends spread, 1986-2002; A2 itself 1980-2002, lag=1, spread; B1 SPDR sectors Dec 1998-2002 fill=open.
Also reported whatever the outcome: A1 vs SPY+TLT, A1 without best two months, trade win rate, laggard vs winner, gap size, other pairs (SPY/IEF, IWM/TLT, EFA/TLT, QQQ/TLT) as replications, not as new candidates.
