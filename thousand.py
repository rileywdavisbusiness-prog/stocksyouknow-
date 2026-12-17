"""
thousand.py - WEEKLY POST: "What $1,000 Became"
Shows what $1,000 put into a brand's stock N years ago is worth today,
compared with the same $1,000 in the S&P 500.

Run:
  python thousand.py            -> random brand, 5 years
  python thousand.py NKE        -> Nike, 5 years
  python thousand.py RBLX 3     -> Roblox, 3 years
Output: thousand_TICKER_YYYY-MM-DD.png  (1080x1350)
"""

import random
import sys

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import yfinance as yf

import brand as b
import captions

# Treat "$" as a dollar sign, not the start of a math formula.
plt.rcParams["text.parse_math"] = False

# ---- 1. WHICH STOCK, HOW FAR BACK ------------------------------------------
ticker = sys.argv[1].upper() if len(sys.argv) > 1 else random.choice(list(b.ALL))
years = int(sys.argv[2]) if len(sys.argv) > 2 else 5
BENCH = "SPY"  # fund that tracks the S&P 500

# ---- 2. GET THE DATA -------------------------------------------------------
# auto_adjust=True folds in splits and dividends, so this is the real return.
data = yf.download([ticker, BENCH], period=f"{years}y", auto_adjust=True,
                   progress=False)["Close"].dropna()
if data.empty:
    sys.exit(f"No data for {ticker}")

start, end = data.index[0].date(), data.index[-1].date()
value = 1000 * data[ticker] / data[ticker].iloc[0]   # $1,000 growing over time
bench = 1000 * data[BENCH] / data[BENCH].iloc[0]

final, bench_final = value.iloc[-1], bench.iloc[-1]
actual_years = (end - start).days / 365.25            # shorter if the IPO was recent
print(f"{b.name_of(ticker)}: $1,000 on {start} -> ${final:,.0f} on {end}"
      f"  (S&P 500: ${bench_final:,.0f})")

# ---- 3. MAKE THE IMAGE -----------------------------------------------------
up = final >= 1000
color = b.GREEN if up else b.RED
fig = plt.figure(figsize=(10.8, 13.5), dpi=100, facecolor=b.BG)

if b.is_gaming(ticker):
    fig.text(0.06, 0.955, "GAMING & TECH SERIES", color=b.ACCENT, fontsize=18,
             fontweight="bold")
fig.text(0.06, 0.90, "What $1,000 Became", color=b.FG, fontsize=46, fontweight="bold")
period = f"{actual_years:.0f} years" if actual_years >= 1.5 else f"{actual_years:.1f} years"
fig.text(0.06, 0.865, f"$1,000 in {b.name_of(ticker)} ({ticker}), {start:%b %Y} → today",
         color=b.MUTED, fontsize=20)

# Big headline number
fig.text(0.06, 0.74, f"${final:,.0f}", color=color, fontsize=96, fontweight="bold")
change = (final / 1000 - 1) * 100
fig.text(0.06, 0.70, f"{change:+.0f}% over {period}", color=color, fontsize=26,
         fontweight="bold")
fig.text(0.06, 0.665, f"Same $1,000 in the S&P 500: ${bench_final:,.0f}",
         color=b.MUTED, fontsize=22)

# Line chart
ax = fig.add_axes([0.10, 0.13, 0.82, 0.48], facecolor=b.BG)
ax.plot(bench.index, bench.values, color=b.MUTED, lw=2.5, label="S&P 500")
ax.plot(value.index, value.values, color=color, lw=4, label=b.name_of(ticker))
ax.axhline(1000, color=b.MUTED, lw=1, ls=":", alpha=0.6)
ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
# One date label per year for long charts, every 3 months for short ones.
if actual_years >= 2.5:
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
else:
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
ax.tick_params(colors=b.MUTED, labelsize=15)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
for side in ("left", "bottom"):
    ax.spines[side].set_color("#2a2e36")
ax.grid(axis="y", color="#2a2e36", lw=1)
leg = ax.legend(loc="upper left", fontsize=17, frameon=False)
for t in leg.get_texts():
    t.set_color(b.FG)

fig.text(0.06, 0.04, b.HANDLE, color=b.FG, fontsize=20, fontweight="bold")
fig.text(0.94, 0.04, f"Includes dividends · Past results ≠ future · {b.DISCLAIMER}",
         color=b.MUTED, fontsize=14, ha="right")

out = f"thousand_{ticker}_{end}.png"
fig.savefig(out, facecolor=b.BG)
print(f"Saved {out}")

# ---- 4. WRITE THE CAPTION --------------------------------------------------
captions.save(f"thousand_{ticker}_{end}.txt",
              captions.thousand_caption(ticker, start, final, bench_final, period))
