"""
captions.py - writes the caption that goes with each post, straight from the data.
The post scripts call these functions and save the caption as a .txt file
next to the image, ready to copy-paste (or for the auto-poster to use later).
"""

import yfinance as yf

import brand as b

BASE_TAGS = "#stocks #stockmarket #investing #finance #personalfinance #moneytips"
GAMING_TAGS = "#gaming #gamingnews #videogames #tech"
FOOTER = f"Follow {b.HANDLE} for the stocks behind brands you use 📈\n{b.DISCLAIMER}."


def since_text(ticker, move):
    """
    Puts a big move in context by finding the last time the stock moved this much.
    e.g. -5.0% -> "its worst day since Mar 2026". Returns "" if it's not notable.
    """
    try:
        close = yf.download(ticker, period="2y", auto_adjust=True, progress=False)["Close"].squeeze()
        daily = close.pct_change().mul(100).dropna()
        today, prior = daily.index[-1], daily.iloc[:-1]
        bigger = prior[prior >= move] if move > 0 else prior[prior <= move]
        word = "best" if move > 0 else "worst"
        if bigger.empty:
            return f"its {word} day in over 2 years"
        last = bigger.index[-1]
        if (today - last).days > 60:        # only worth saying if it's been a while
            return f"its {word} day since {last:%b %Y}"
    except Exception:
        pass                                # caption still works without this line
    return ""


def save(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Saved {path}")


def movers_caption(gainers, losers, as_of):
    """Caption for the daily Biggest Moves post."""
    top_up, top_down = gainers.index[0], losers.index[0]
    up_ctx = since_text(top_up, gainers.iloc[0])
    down_ctx = since_text(top_down, losers.iloc[0])

    lines = [f"Today's biggest moves in brands you know ({as_of:%b %d}) 📊", ""]
    lines.append(f"📈 {b.name_of(top_up)} led the way, up {gainers.iloc[0]:.1f}%"
                 + (f", {up_ctx}" if up_ctx else ""))
    lines.append(f"📉 {b.name_of(top_down)} fell {abs(losers.iloc[0]):.1f}%"
                 + (f", {down_ctx}" if down_ctx else ""))
    lines += ["", "Which one surprised you? 👇", "", FOOTER, ""]

    tags = BASE_TAGS
    if any(b.is_gaming(t) for t in list(gainers.index) + list(losers.index)):
        tags += " " + GAMING_TAGS
    lines.append(tags)
    return "\n".join(lines)


def thousand_caption(ticker, start, final, bench_final, period):
    """Caption for the What $1,000 Became post."""
    name = b.name_of(ticker)
    beat = final > bench_final
    verdict = (f"That beat the S&P 500 by ${final - bench_final:,.0f} 🔥" if beat
               else f"The S&P 500 did ${bench_final - final:,.0f} better 😬")
    lines = [
        f"If you put $1,000 into {name} in {start:%B %Y}…",
        "",
        f"💰 Today it'd be worth ${final:,.0f} ({period})",
        f"📊 Same $1,000 in the S&P 500: ${bench_final:,.0f}",
        verdict,
        "",
        "Which brand should we run the numbers on next? 👇",
        "",
        FOOTER,
        "",
        BASE_TAGS + (" " + GAMING_TAGS if b.is_gaming(ticker) else "")
        + " #" + "".join(c for c in name.split()[0] if c.isalnum()).lower(),
    ]
    return "\n".join(lines)
