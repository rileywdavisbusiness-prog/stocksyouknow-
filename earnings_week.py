"""
earnings_week.py - SUNDAY POST: "Earnings This Week" (daily.py runs it Sunday at 4:30pm)
Lists which brands we track report earnings in the next 7 days, grouped by day.

Run:  python earnings_week.py
Output: earnings_week_YYYY-MM-DD.png + .txt  (1080x1350)
If fewer than 3 tracked brands report in the next 7 days, it makes nothing (no empty posts).
"""

import datetime as dt
import sys

import matplotlib.pyplot as plt
import yfinance as yf

import brand as b

plt.rcParams["text.parse_math"] = False

TODAY = dt.date.today()
END = TODAY + dt.timedelta(days=7)

# ---- 1. FIND WHO REPORTS ---------------------------------------------------
# yfinance's calendar gives each company's next expected earnings date.
by_day = {}
for ticker in b.ALL:
    try:
        dates = yf.Ticker(ticker).calendar.get("Earnings Date", [])
    except Exception:
        continue                       # some tickers (like NTDOY) have no calendar
    for d in dates[:1]:                # first date = the next report
        if TODAY <= d <= END:
            by_day.setdefault(d, []).append(ticker)

days = sorted(by_day)
total = sum(len(v) for v in by_day.values())
print({str(d): v for d, v in by_day.items()})
if total < 3:   # a post with 1-2 names looks empty; quiet weeks (like late Dec) get skipped
    print(f"Only {total} tracked brand(s) report in the next 7 days - no post this week.")
    sys.exit(0)

# ---- 2. MAKE THE IMAGE -----------------------------------------------------
fig = plt.figure(figsize=(10.8, 13.5), dpi=100, facecolor=b.BG)
fig.text(0.06, 0.92, "Earnings This Week", color=b.FG, fontsize=46, fontweight="bold")
fig.text(0.06, 0.885, f"{b.PAGE_NAME}  ·  {TODAY:%b %d} – {END:%b %d, %Y}",
         color=b.MUTED, fontsize=22)

y = 0.80
row_h = min(0.075, 0.66 / (len(days) + total))     # shrink rows if it's a busy week
for d in days:
    fig.text(0.06, y, f"{d:%A, %b %d}", color=b.ACCENT, fontsize=24, fontweight="bold")
    y -= row_h
    for t in by_day[d]:
        tag = "  · GAMING & TECH" if b.is_gaming(t) else ""
        fig.text(0.10, y, b.name_of(t), color=b.FG, fontsize=30, fontweight="bold")
        fig.text(0.94, y, t + tag, color=b.MUTED, fontsize=18, ha="right")
        y -= row_h
    y -= row_h * 0.4

fig.text(0.06, 0.08, "Dates are expected and can change. Check the company's investor page.",
         color=b.MUTED, fontsize=15)
fig.text(0.06, 0.04, b.HANDLE, color=b.FG, fontsize=20, fontweight="bold")
fig.text(0.94, 0.04, b.DISCLAIMER, color=b.MUTED, fontsize=14, ha="right")

out = f"earnings_week_{TODAY}"
fig.savefig(out + ".png", facecolor=b.BG)
print(f"Saved {out}.png")

# ---- 3. CAPTION ------------------------------------------------------------
names = ", ".join(b.name_of(t) for d in days for t in by_day[d])
caption = "\n".join([
    f"Earnings this week from brands you know 🗓️",
    "",
    f"{total} reporting: {names}.",
    "",
    "Earnings day = the company shares its sales, profit, and what it expects next. "
    "Stocks often move a lot that day.",
    "",
    "Which one are you watching? 👇",
    "",
    f"Follow {b.HANDLE} for the stocks behind brands you use 📈",
    f"Dates are expected and can change. {b.DISCLAIMER}.",
    "",
    "#stocks #stockmarket #earnings #investing #finance #personalfinance",
])
with open(out + ".txt", "w", encoding="utf-8") as f:
    f.write(caption)
print(f"Saved {out}.txt")
