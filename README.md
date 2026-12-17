# Stocks You Know

Code behind [@stocksyouknow](https://instagram.com/stocksyouknow): an automated finance page about the stocks behind everyday brands and gaming companies.

Every weekday after the market closes, a scheduled Python job pulls market data, draws the post images, and writes their captions.

| File | What it does |
|---|---|
| `brand.py` | Page name, colors, and the list of tracked brands |
| `movers.py` | Daily post: biggest gainers and losers |
| `thousand.py` | Weekly post: what $1,000 invested N years ago is worth today vs the S&P 500 |
| `captions.py` | Writes each post's caption from the data |
| `daily.py` | The autopilot: skips weekends and holidays, runs the right posts, logs results |
| `logo.py` | Generates the profile picture |

Built with Python, pandas, matplotlib and yfinance.

*Data is for information only. Not financial advice.*
