"""
daily.py - the AUTOPILOT. Runs twice a day (on your PC via Windows Task Scheduler,
or in the cloud via GitHub Actions: .github/workflows/post.yml).

What it does:
  1. Makes the right post for this time slot.
  2. Saves it in posts/YYYY-MM-DD/ and writes what happened to posts/log.txt.
  3. Posts it to Instagram if AUTO_POST=1 is in .env.

Two posts a day:
  Noon, every day        -> What $1,000 Became, a brand we haven't posted yet   (--slot midday)
  4:30pm, Mon-Fri        -> Today's Biggest Moves (skipped on market holidays)   (--slot evening, the default)
  4:30pm, Saturday       -> a second What $1,000 Became (no market moves on weekends)
  4:30pm, Sunday         -> Earnings This Week (or a $1,000 post if fewer than 3 brands report)

Run by hand anytime:
  python daily.py                      -> evening slot
  python daily.py --slot midday        -> midday slot
  python daily.py --force              -> safe test: makes the posts in posts/test/ and never posts them
"""

import datetime as dt
import os
import random
import re
import subprocess
import sys
import time
from pathlib import Path

import yfinance as yf

import brand as b

HERE = Path(__file__).resolve().parent
TODAY = dt.date.today()
OUT = HERE / "posts" / str(TODAY)
LOG = HERE / "posts" / "log.txt"
POSTED_LOG = HERE / "posts" / "posted.txt"


def log(msg):
    line = f"{dt.datetime.now():%Y-%m-%d %H:%M}  {msg}"
    print(line)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def run(script, *args, tries=3):
    """
    Run one post script, saving its image into today's folder.
    Yahoo Finance sometimes refuses a download (more often from cloud computers),
    so a failed try waits 30 seconds and tries again, up to 3 times.
    """
    for attempt in range(1, tries + 1):
        result = subprocess.run([sys.executable, str(HERE / script), *args],
                                cwd=OUT, capture_output=True, text=True)
        if result.returncode == 0:
            log(f"OK    {script} {' '.join(args)}".rstrip()
                + (f" (try {attempt})" if attempt > 1 else ""))
            return True
        if attempt < tries:
            time.sleep(30)
    log(f"FAIL  {script}: {result.stderr.strip().splitlines()[-1:]}")
    return False


def market_was_open_today():
    """True if SPY has a price for today, i.e. the market traded."""
    for _ in range(3):
        data = yf.download("SPY", period="5d", progress=False)
        if not data.empty:
            return data.index[-1].date() == TODAY
        time.sleep(30)
    return TODAY.weekday() < 5     # couldn't check: assume a normal weekday is open


def next_brand():
    """
    Pick a brand for "What $1,000 Became" that we haven't posted recently.
    Brands never posted come first; after that, the one posted longest ago.
    """
    posted = POSTED_LOG.read_text(encoding="utf-8").splitlines() if POSTED_LOG.exists() else []
    made_today = [p.name for p in OUT.glob("thousand_*.png")] if OUT.exists() else []
    history = [m.group(1) for line in posted + made_today
               if (m := re.search(r"thousand_([A-Z]+)_", line))]
    never = [t for t in b.ALL if t not in history]
    if never:
        return random.choice(never)
    # Everyone has had a turn: pick whoever was posted longest ago.
    last_seen = {t: i for i, t in enumerate(history)}
    return min(b.ALL, key=lambda t: last_seen.get(t, -1))


def post_new_images():
    """Post every image in today's folder that isn't on Instagram yet."""
    for image in sorted(OUT.glob("*.png")):
        result = subprocess.run([sys.executable, str(HERE / "post_instagram.py"), str(image)],
                                cwd=HERE, capture_output=True, text=True)
        out = result.stdout.strip()
        if result.returncode != 0:
            log(f"POST FAILED {image.name}: {result.stderr.strip().splitlines()[-1:]}")
        elif "Already posted" not in out:
            log(f"POSTED {image.name}")


if __name__ == "__main__":
    force = "--force" in sys.argv
    slot = sys.argv[sys.argv.index("--slot") + 1] if "--slot" in sys.argv else "evening"
    weekend = TODAY.weekday() >= 5
    if force:   # test runs go in their own folder so they can never be posted by mistake
        OUT = HERE / "posts" / "test" / str(TODAY)
    OUT.mkdir(parents=True, exist_ok=True)

    sunday = TODAY.weekday() == 6
    if slot == "evening" and sunday:
        # Sunday evening: Earnings This Week. It skips quiet weeks (fewer than 3 brands
        # reporting), and then we post a $1,000 one instead so the day still gets 2 posts.
        run("earnings_week.py")
        if not list(OUT.glob("earnings_week_*.png")):
            run("thousand.py", next_brand())
    elif slot == "midday" or (weekend and not force):
        run("thousand.py", next_brand())
    else:
        if not force and not market_was_open_today():
            log("Market closed today (holiday) - no Biggest Moves post.")
        else:
            run("movers.py")
    log(f"Done ({slot}). Posts are in {OUT.relative_to(HERE).as_posix()}")

    # Auto-post to Instagram if it's switched on: AUTO_POST=1 in .env (your PC)
    # or as a setting in the cloud (GitHub Actions).
    env_file = HERE / ".env"
    auto = (os.environ.get("AUTO_POST") == "1" if "AUTO_POST" in os.environ
            else env_file.exists() and "AUTO_POST=1" in env_file.read_text(encoding="utf-8"))
    if auto and not force:
        post_new_images()
