#!/usr/bin/env python3
"""Month-end laggard: which of SPY / TLT to buy for the last 5 trading days of the month.

Rule
  1. Decide at the close that leaves exactly 5 trading days in the month.
  2. Compare month-to-date total return (dividends included) of SPY and TLT.
  3. Buy the one that has done WORSE. Sell it at the last close of the month.

Usage:
  python3 month_end_signal.py          # status now, plus past trades by year
  python3 month_end_signal.py --dates  # decision and exit dates for the next 12 months
Needs only the standard library and access to query1.finance.yahoo.com.
"""
import argparse
import datetime as dt
import json
import time
import urllib.request

HOLD, COST = 5, 0.0003  # trading days held; cost per side


def easter(y):
    a, b, c = y % 19, y // 100, y % 100
    d, e = divmod(b, 4)
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    m = (32 + 2 * e + 2 * i - h - k) % 7
    n = (a + 11 * h + 22 * m) // 451
    month, day = divmod(h + m - 7 * n + 114, 31)
    return dt.date(y, month, day + 1)


def is_session(d):
    """US trading day? Only holidays that can fall in the back half of a month matter here."""
    if d.weekday() >= 5 or d == easter(d.year) - dt.timedelta(2):
        return False
    nth = (d.day - 1) // 7 + 1
    if (d.month, d.weekday(), nth) in {(1, 0, 3), (2, 0, 3), (11, 3, 4)}:
        return False
    if d.month == 5 and d.weekday() == 0 and d.day >= 25:
        return False
    if d.month == 6 and d.year >= 2022 and (d.day == 19 or (d.day, d.weekday()) in {(18, 4), (20, 0)}):
        return False
    if d.month == 12 and (d.day == 25 or (d.day, d.weekday()) in {(24, 4), (26, 0)}):
        return False
    return True


def sessions_left(d):
    """Trading days after d in d's month."""
    n, x = 0, d + dt.timedelta(1)
    while x.month == d.month:
        n += is_session(x)
        x += dt.timedelta(1)
    return n


def month_dates(y, m):
    days = [d for d in (dt.date(y, m, 1) + dt.timedelta(i) for i in range(31)) if d.month == m and is_session(d)]
    return days[-1 - HOLD], days[-1]


def fetch(sym):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1=1027900000&period2=4102444800&interval=1d"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        res = json.load(r)["chart"]["result"][0]
    end = res["meta"]["currentTradingPeriod"]["regular"]["end"]
    off = res["meta"]["gmtoffset"]
    adj = res["indicators"]["adjclose"][0]["adjclose"]
    out = {}
    for t, a in zip(res["timestamp"], adj):
        day = dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date()
        today = dt.datetime.fromtimestamp(end + off, dt.timezone.utc).date()
        if a and not (day == today and time.time() < end):  # skip an unfinished session
            out[day] = a
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dates", action="store_true")
    if ap.parse_args().dates:
        today = dt.date.today()
        for i in range(12):
            y, m = divmod(today.year * 12 + today.month - 1 + i, 12)
            a, b = month_dates(y, m + 1)
            print(f"{a:%b %Y}: decide and buy at the close {a:%a %b %d}, sell at the close {b:%a %b %d}")
        return
    spy, tlt = fetch("SPY"), fetch("TLT")
    days = sorted(set(spy) & set(tlt))
    last_of = {}
    for d in days:
        last_of[(d.year, d.month)] = d
    now, trades = days[-1], []
    for (y, m), end in sorted(last_of.items()):
        prev = last_of.get((y - (m == 1), 12 if m == 1 else m - 1))
        month = [d for d in days if (d.year, d.month) == (y, m)]
        if prev is None:
            continue
        done = end != now or sessions_left(now) == 0
        entry = month[-1 - HOLD] if done and len(month) > HOLD else next((d for d in month if sessions_left(d) == HOLD), None)
        ref = entry or now
        ms, mt = spy[ref] / spy[prev] - 1, tlt[ref] / tlt[prev] - 1
        name, px = ("TLT", tlt) if ms > mt else ("SPY", spy)
        if done and entry:
            trades.append((entry, end, name, 100 * (px[end] / px[entry] - 1 - 2 * COST)))
        elif not done:
            print(f"Last close {now}. Month to date at {ref}: SPY {100*ms:+.2f}%, TLT {100*mt:+.2f}%")
            if entry:
                print(f"OPEN TRADE: {name} bought at the close {entry}, {100*(px[now]/px[entry]-1):+.2f}% so far, "
                      f"sell at the close {month_dates(y, m)[1]}")
            else:
                print(f"No trade yet. Decide at the close {month_dates(y, m)[0]}; laggard so far is {name}")
    print("\nYear  trades  won  sum of results")
    for y in sorted({t[0].year for t in trades}):
        q = [t[3] for t in trades if t[0].year == y]
        print(f"{y}  {len(q):6d}  {sum(x > 0 for x in q):3d}  {sum(q):+6.1f}%")
    q = [t[3] for t in trades]
    print(f"All   {len(q):6d}  {100*sum(x > 0 for x in q)/len(q):.0f}%  average {sum(q)/len(q):+.2f}% per trade")


if __name__ == "__main__":
    main()
