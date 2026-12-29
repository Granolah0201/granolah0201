#!/usr/bin/env python3
"""Closed-end fund discount rotation: the weekly buy and sell list.

Rule
  discount = price / NAV - 1        (NAV = what one share of the fund really owns)
  z        = how unusual today's discount is against the fund's own last 126 days
  On the last trading day of each week, once the NAVs are out (evening, US time):
    hold the 10 funds with the lowest z, 10% of the money in each.
    Keep a fund while it is still among the 40 lowest. Otherwise swap it for the lowest z you do not own.
    Only funds that trade more than $300,000 a day (60-day median).
  Place the orders for the NEXT trading day's close.

Usage
  python3 fund_rotation.py                         # starting out: the 10 funds to buy
  python3 fund_rotation.py PDI GAB UTF ...         # your holdings: what to sell and what to buy
Needs numpy, pandas and access to query1.finance.yahoo.com.
"""
import concurrent.futures
import datetime as dt
import json
import os
import sys
import time
import urllib.request

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
HOLD, KEEP, WINDOW, MIN_DOLLARS = 10, 40, 126, 3e5


def chart(sym):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=2y&interval=1d&events=split"
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)["chart"]["result"][0]
        except Exception:
            time.sleep(1 + attempt)
    return None


def series(j, field):
    off = j["meta"]["gmtoffset"]
    day = pd.to_datetime(np.array(j["timestamp"]) + off, unit="s").normalize()
    s = pd.Series(j["indicators"]["quote"][0][field], index=day, dtype=float)
    s = s[~s.index.duplicated(keep="last")]
    end = j["meta"].get("currentTradingPeriod", {}).get("regular", {}).get("end", 0)
    today = pd.Timestamp(dt.datetime.fromtimestamp(end + off, dt.timezone.utc).date())
    return s[s.index < today] if time.time() < end else s  # leave out an unfinished session


def fund(sym):
    p, n = chart(sym), chart(f"X{sym}X")
    if not p or not n or "timestamp" not in p or "timestamp" not in n:
        return None
    price, nav = series(p, "close").dropna(), series(n, "close").dropna()
    for e in (p.get("events") or {}).get("splits", {}).values():  # Yahoo often forgets to rescale NAV after a reverse split
        day, f = pd.Timestamp(e["date"], unit="s").normalize(), e["denominator"] / e["numerator"]
        if max(f, 1 / f) < 2.9:
            continue
        ratio = price / nav.reindex(price.index)
        after = ratio[ratio.index >= day].median()
        before = ratio[ratio.index < day].rolling(61, center=True, min_periods=10).median()
        wrong = before.index[np.abs(np.log(before / f / after)) < np.log(1.5)]
        nav.loc[nav.index.isin(wrong)] *= f
    return sym, price, nav, price * series(p, "volume").reindex(price.index)


def main():
    mine = [a.upper() for a in sys.argv[1:]]
    names = open(os.path.join(HERE, "funds.txt")).read().split()
    with concurrent.futures.ThreadPoolExecutor(6) as ex:
        got = [g for g in ex.map(fund, sorted(set(names + mine))) if g]
    price, nav, dollars = (pd.DataFrame({g[0]: g[i] for g in got}).sort_index() for i in (1, 2, 3))
    full = price.index[price.notna().mean(axis=1) > 0.5]
    fresh = nav.reindex(full).notna().mean(axis=1)
    day = fresh.index[fresh > 0.5][-1]  # latest day with most NAVs published
    price, dollars = price.reindex(full).loc[:day], dollars.reindex(full).loc[:day]
    disc = price / nav.reindex(full).loc[:day].ffill(limit=5) - 1
    disc = disc.where((disc > -0.6) & (disc < 1.5))
    z = (disc.iloc[-1] - disc.tail(WINDOW).mean()) / disc.tail(WINDOW).std()
    ok = (dollars.tail(60).median() > MIN_DOLLARS) & (disc.tail(WINDOW).count() >= 0.8 * WINDOW)
    z = z[ok].dropna().sort_values()
    week = pd.Period(day, "W-FRI")
    print(f"Prices and NAVs of {day:%a %b %d, %Y}. {len(z)} funds qualify.")
    if pd.Timestamp.now().normalize() <= week.end_time.normalize() and day.dayofweek < 4:
        print("Note: the rule decides on the LAST trading day of the week. This list may still change.")
    usual = disc.tail(WINDOW).mean()

    def show(title, syms):
        print(f"\n{title}")
        for s in syms:
            rank = list(z.index).index(s) + 1 if s in z.index else None
            print(f"  {s:5s} price {price[s].iloc[-1]:7.2f}  discount {100*disc[s].iloc[-1]:+6.1f}% (usual {100*usual[s]:+6.1f}%)  "
                  f"z {z.get(s, np.nan):+5.2f}  rank {rank or 'not eligible'}")

    keep = [s for s in mine if s in z.index[:KEEP]][:HOLD]
    sell = [s for s in mine if s not in keep]
    buy = [s for s in z.index if s not in keep][: HOLD - len(keep)]
    if mine:
        show("SELL", sell) if sell else print("\nSELL: nothing")
        show("KEEP", keep)
    show("BUY, one tenth of the money in each", buy) if buy else print("\nBUY: nothing")
    show("AVOID or sell: the most overpriced for them", list(z.index[::-1][:10]))


if __name__ == "__main__":
    main()
