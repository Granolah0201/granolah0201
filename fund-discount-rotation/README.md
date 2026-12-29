# Closed-end fund discount rotation (weekly)

**Rule:** discount = price / NAV - 1. Score it against the fund's own last 126 trading days. On the last trading day of each
week hold the 10 lowest scores, 10% each, and keep a fund while it stays among the 40 lowest. Trade at the next day's close.
Only funds trading more than $300,000 a day.

| | 2003-2016 (searched) | 2017-Nov 2026 (locked until frozen) |
|---|---|---|
| Edge over [average fund, SPY, IEF], a year | 6.7% (t 3.5) | 5.2% (t 2.8, adjusted p 0.01 over 5 finalists) |
| Return a year | 16.5% | 13.8% (average fund 7.1%, SPY 14.5%) |
| Worst drop | -47% | -38% |

Locked years: 981 trades, 63% won, +1.43% average after 0.15% per side, against +0.79% for the average fund.

Read this before trusting it:
- It does not beat SPY. Edge against SPY alone is 3.6% a year, t 1.1.
- At 0.30% per side the edge since 2024 is about zero.
- 2024-2026 alone is not significant (t 1.2), and a few volatile months carry much of the result.
- The data only has funds that still trade in December 2026. The 1999-2002 test had too few funds to mean anything.
- Yahoo mishandles some reverse splits. `research/buildcef.py` and `fund_rotation.py` repair the known pattern.

## Files
- `fund_rotation.py` - weekly buy and sell list. Give it your holdings to see what to sell: `python3 fund_rotation.py PDI GAB UTF`
- `funds.txt` - the funds it scans.
- `page/index.html` - the report page.
- `research/` - rules set before the test, every logged variant, the one-time exam, the independent rebuild and all 981 trades
  (dates are fill dates). Price data is not included, so these scripts are a record and will not run as they are.

Research, not financial advice.
