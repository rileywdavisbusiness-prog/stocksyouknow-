"""
brand.py - ONE place for your page's name, look, and stock lists.
Every post script imports from here, so changing something here
changes every post at once.
"""

# ---- Page identity (change these once you lock in a name) -------------------
PAGE_NAME = "Stocks You Know"
HANDLE = "@stocksyouknow"
DISCLAIMER = "Not financial advice"

# Instagram account ID number (not secret). Needed for "Unified login" tokens.
IG_USER_ID = "17841418776078330"

# ---- Colors ----------------------------------------------------------------
BG = "#0f1115"      # background
FG = "#f2f2f2"      # main text
MUTED = "#8a8f98"   # small grey text
GREEN = "#22c55e"
RED = "#ef4444"
ACCENT = "#a78bfa"  # purple, used for the gaming series

# ---- Everyday brands -------------------------------------------------------
# (No betting companies: as an NCAA athlete, stay fully away from sports betting.)
EVERYDAY = {
    "AAPL": "Apple", "MSFT": "Microsoft", "GOOGL": "Google", "AMZN": "Amazon",
    "META": "Meta", "TSLA": "Tesla", "NFLX": "Netflix", "SPOT": "Spotify",
    "SNAP": "Snapchat", "RDDT": "Reddit", "PINS": "Pinterest", "UBER": "Uber",
    "LYFT": "Lyft", "ABNB": "Airbnb", "DASH": "DoorDash", "NKE": "Nike",
    "LULU": "Lululemon", "DECK": "Deckers (Hoka)", "ONON": "On Running",
    "SBUX": "Starbucks", "MCD": "McDonald's", "CMG": "Chipotle", "WING": "Wingstop",
    "KO": "Coca-Cola", "PEP": "PepsiCo", "CELH": "Celsius", "MNST": "Monster",
    "DIS": "Disney", "COST": "Costco", "WMT": "Walmart", "TGT": "Target",
    "HOOD": "Robinhood", "PYPL": "PayPal", "XYZ": "Block (Cash App)",
    "SHOP": "Shopify", "ETSY": "Etsy", "EBAY": "eBay",
}

# ---- Gaming & tech series --------------------------------------------------
GAMING = {
    "NVDA": "Nvidia", "AMD": "AMD", "INTC": "Intel", "SONY": "Sony",
    "NTDOY": "Nintendo", "RBLX": "Roblox", "TTWO": "Take-Two (GTA)",
    "U": "Unity", "LOGI": "Logitech", "CRSR": "Corsair",
}

ALL = {**EVERYDAY, **GAMING}


def name_of(ticker):
    """Ticker -> display name, e.g. 'NKE' -> 'Nike'."""
    return ALL.get(ticker, ticker)


def is_gaming(ticker):
    return ticker in GAMING
