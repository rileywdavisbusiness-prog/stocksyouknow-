"""
movers.py - DAILY POST: today's biggest stock moves among brands people know.

Run:  python movers.py      (after 4pm ET, so prices are final)
Output: movers_YYYY-MM-DD.png  (1080x1350, Instagram portrait size)
"""

import matplotlib.pyplot as plt
import yfinance as yf

import brand as b
import captions

# Treat "$" as a dollar sign, not the start of a math formula.
plt.rcParams["text.parse_math"] = False

TOP_N = 5  # how many gainers and losers to show

# ---- 1. GET THE DATA -------------------------------------------------------
# Last 5 trading days of closing prices for every ticker, in one download.
prices = yf.download(list(b.ALL), period="5d", auto_adjust=True, progress=False)["Close"]
prices = prices.dropna(axis=1, how="all")  # drop tickers that returned nothing
# Drop days where most prices are missing (Yahoo sometimes returns a half-empty
# latest day), so we always compare two complete days.
prices = prices.dropna(thresh=int(prices.shape[1] * 0.8))
if len(prices) < 2:
    raise SystemExit("Not enough complete days of data - try again later.")

# % change = (latest close / previous close - 1) * 100
pct = ((prices.iloc[-1] / prices.iloc[-2] - 1) * 100).dropna().sort_values()

as_of = prices.index[-1].date()
losers = pct.head(TOP_N)
gainers = pct.tail(TOP_N).sort_values(ascending=False)

print(f"Data as of {as_of}")
print("Gainers:\n", gainers.round(2))
print("Losers:\n", losers.round(2))

# ---- 2. MAKE THE IMAGE -----------------------------------------------------
fig = plt.figure(figsize=(10.8, 13.5), dpi=100, facecolor=b.BG)


def draw_panel(rect, series, color, label):
    """Draw one horizontal bar chart (gainers or losers)."""
    ax = fig.add_axes(rect, facecolor=b.BG)
    y = list(range(len(series)))[::-1]  # biggest move on top
    ax.barh(y, series.abs().values, color=color, height=0.62)
    for yi, (tkr, v) in zip(y, series.items()):
        tag = "  [GAMING]" if b.is_gaming(tkr) else ""
        ax.text(-0.02, yi, b.name_of(tkr), ha="right", va="center", color=b.FG,
                fontsize=22, fontweight="bold", transform=ax.get_yaxis_transform())
        ax.text(-0.02, yi - 0.36, tkr + tag, ha="right", va="center",
                color=b.ACCENT if tag else b.MUTED, fontsize=14,
                transform=ax.get_yaxis_transform())
        ax.text(abs(v), yi, f"  {v:+.1f}%", ha="left", va="center",
                color=color, fontsize=24, fontweight="bold")
    ax.set_xlim(0, max(series.abs().max(), 0.1) * 1.35)
    ax.axis("off")
    fig.text(rect[0] - 0.02, rect[1] + rect[3] + 0.015, label, color=color,
             fontsize=26, fontweight="bold", ha="right")


fig.text(0.06, 0.93, "Today's Biggest Moves", color=b.FG, fontsize=46, fontweight="bold")
fig.text(0.06, 0.895, f"{b.PAGE_NAME}  ·  {as_of:%b %d, %Y}", color=b.MUTED, fontsize=22)

draw_panel([0.40, 0.52, 0.52, 0.30], gainers, b.GREEN, "▲ UP")
draw_panel([0.40, 0.13, 0.52, 0.30], losers, b.RED, "▼ DOWN")

fig.text(0.06, 0.04, b.HANDLE, color=b.FG, fontsize=20, fontweight="bold")
fig.text(0.94, 0.04, f"Daily close vs prior close · {b.DISCLAIMER}",
         color=b.MUTED, fontsize=14, ha="right")

out = f"movers_{as_of}.png"
fig.savefig(out, facecolor=b.BG)
print(f"Saved {out}")

# ---- 3. WRITE THE CAPTION --------------------------------------------------
captions.save(f"movers_{as_of}.txt", captions.movers_caption(gainers, losers, as_of))
