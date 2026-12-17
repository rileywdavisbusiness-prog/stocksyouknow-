"""
daily.py - the AUTOPILOT. Windows runs this every weekday after the market closes.

What it does:
  1. Checks the market was actually open today (skips holidays).
  2. Makes the right posts for the day of the week.
  3. Saves them in posts/YYYY-MM-DD/ and writes what happened to posts/log.txt.

Weekly schedule:
  Mon-Fri  -> Today's Biggest Moves (movers.py)
  Wed      -> + What $1,000 Became, random brand (thousand.py)

Run by hand anytime:  python daily.py
Force a run even if the market was closed:  python daily.py --force
"""

import datetime as dt
import subprocess
import sys
from pathlib import Path

import yfinance as yf

HERE = Path(__file__).resolve().parent
TODAY = dt.date.today()
OUT = HERE / "posts" / str(TODAY)
LOG = HERE / "posts" / "log.txt"


def log(msg):
    line = f"{dt.datetime.now():%Y-%m-%d %H:%M}  {msg}"
    print(line)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def run(script, *args):
    """Run one post script, saving its image into today's folder."""
    result = subprocess.run([sys.executable, str(HERE / script), *args],
                            cwd=OUT, capture_output=True, text=True)
    if result.returncode == 0:
        log(f"OK    {script} {' '.join(args)}".rstrip())
    else:
        log(f"FAIL  {script}: {result.stderr.strip().splitlines()[-1:]}")


def market_was_open_today():
    """True if SPY has a price for today, i.e. the market traded."""
    last = yf.download("SPY", period="5d", progress=False).index[-1].date()
    return last == TODAY


if __name__ == "__main__":
    force = "--force" in sys.argv
    if TODAY.weekday() >= 5 and not force:
        log("Weekend - nothing to post.")
        sys.exit()
    if not force and not market_was_open_today():
        log("Market closed today (holiday) - nothing to post.")
        sys.exit()

    OUT.mkdir(parents=True, exist_ok=True)
    run("movers.py")
    if TODAY.weekday() == 2 or force:   # Wednesday (or a forced test run)
        run("thousand.py")
    log(f"Done. Posts are in {OUT}")

    # Auto-post to Instagram if it's switched on in .env (AUTO_POST=1)
    env_file = HERE / ".env"
    auto = env_file.exists() and "AUTO_POST=1" in env_file.read_text(encoding="utf-8")
    if auto and not force:
        for image in sorted(OUT.glob("*.png")):
            result = subprocess.run([sys.executable, str(HERE / "post_instagram.py"), str(image)],
                                    cwd=HERE, capture_output=True, text=True)
            if result.returncode == 0:
                log(f"POSTED {image.name}")
            else:
                log(f"POST FAILED {image.name}: {result.stderr.strip().splitlines()[-1:]}")
