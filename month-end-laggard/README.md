# Month-end laggard (SPY vs TLT)

**Rule:** at the close that leaves 5 trading days in the month, buy whichever of SPY / TLT has the lower
month-to-date total return. Sell it at the last close of the month. About 12 trades a year.

| Period | Trades | Won | Average | Other fund instead |
|---|---|---|---|---|
| 1986-2002 (mutual fund stand-ins) | 197 | 60% | +0.41% | +0.25% |
| 2003-2016 (searched) | 168 | 63% | +0.64% | +0.02% |
| 2017-Nov 2026 (locked until the rule was frozen) | 119 | 61% | +0.65% | +0.03% |

Read this before trusting it:
- It made less than holding SPY in 2017-2026 (10.0% a year against 14.5%), with a worst drop of 7% against 34%.
- 2026 is weak: 4 winners in 11 trades.
- The idea is published (NBER working paper 33554, March 2025), so the locked years were not fully blind.
- A cautious guess for future trades is about +0.35% each, not +0.65%.

## Files
- `month_end_signal.py` - current status and past trades; `--dates` lists the next 12 months. Standard library only.
- `month_end_laggard.pine` - TradingView v6 indicator with alerts. Same logic, but not yet run inside TradingView.
- `page/index.html` - the report page.
- `research/` - rules set before the test (`PROTOCOL.md`), every logged variant (`log_*.csv`), the one-time exam
  (`exam.py`, `exam_out.txt`), an independent rebuild (`replicate_B.py`) and the 119 trades. Price data is not included,
  so these scripts are a record and will not run as they are.

Research, not financial advice.
