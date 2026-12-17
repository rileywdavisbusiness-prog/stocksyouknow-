# Stocks You Know

Code behind [@stocksyouknow](https://instagram.com/stocksyouknow): an automated finance page about the stocks behind everyday brands and gaming companies.

Twice a day, a scheduled Python job pulls market data, draws a post image, writes its caption, and posts it: "What $1,000 Became" at noon, and "Today's Biggest Moves" at 4:30pm on weekdays (a second $1,000 post on weekends).

| File | What it does |
|---|---|
| `brand.py` | Page name, colors, and the list of tracked brands |
| `movers.py` | Daily post: biggest gainers and losers |
| `thousand.py` | Weekly post: what $1,000 invested N years ago is worth today vs the S&P 500 |
| `captions.py` | Writes each post's caption from the data |
| `daily.py` | The autopilot: picks the post for the time slot, skips holidays, logs results, posts |
| `post_instagram.py` | Publishes an image and its caption to Instagram |
| `earnings_week.py` | Weekly post (not scheduled yet): which tracked brands report earnings in the next 7 days |
| `logo.py` | Generates the profile picture |

Built with Python, pandas, matplotlib and yfinance.

*Data is for information only. Not financial advice.*
