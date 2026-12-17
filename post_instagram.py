"""
post_instagram.py - publishes a post image + its caption to Instagram.

How it works:
  1. Uploads the image to GitHub, so it has a public link.
  2. Gives Instagram that link + the caption (Instagram downloads the image).
  3. Tells Instagram to publish it.

Run:
  python post_instagram.py --check                      -> test your token, no posting
  python post_instagram.py posts/starter/thousand_NVDA_2026-12-16.png
  python post_instagram.py <image> --dry-run            -> do everything except publish

The token is read from .env on your PC (never uploaded), or in the cloud from the
IG_ACCESS_TOKEN secret in GitHub (Settings > Secrets and variables > Actions). Two token types work:
  - "Unified login" system-user token (starts with EAA): never expires. Talks to
    graph.facebook.com and needs IG_USER_ID in brand.py.
  - Instagram-login token (starts with IG): lasts 60 days, refreshed automatically.
"""

import datetime as dt
import os
import subprocess
import sys
import time
from pathlib import Path

import requests

import brand as b

HERE = Path(__file__).resolve().parent
ENV_FILE = HERE / ".env"
POSTED_LOG = HERE / "posts" / "posted.txt"     # images already posted (stops double posts)
# On your Windows PC git lives here; in the cloud (GitHub Actions) it's just "git".
GIT = r"C:\Program Files\Git\cmd\git.exe" if os.name == "nt" else "git"


# ---- .env helpers ----------------------------------------------------------
def load_env():
    """Settings from .env on your PC, or from GitHub's Secrets box in the cloud."""
    env = {}
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                key, value = line.split("=", 1)
                env[key.strip()] = value.strip()
    for key in ("IG_ACCESS_TOKEN", "AUTO_POST"):
        if os.environ.get(key):
            env[key] = os.environ[key]
    return env


def short(path):
    """posts/... path, so the posted list works on any computer (and shows no folder names)."""
    p = str(path).replace("\\", "/")
    return p.split("stocks-you-know/", 1)[-1] if "stocks-you-know/" in p else p


def save_env_value(key, value):
    lines = ENV_FILE.read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines):
        if line.split("=", 1)[0].strip() == key:
            lines[i] = f"{key}={value}"
            break
    else:
        lines.append(f"{key}={value}")
    ENV_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")


def token():
    t = load_env().get("IG_ACCESS_TOKEN", "")
    if not t:
        sys.exit("No IG_ACCESS_TOKEN in .env yet - paste your token there first.")
    return t


# ---- Instagram API ---------------------------------------------------------
def is_ig_login_token():
    return token().startswith("IG")


def api_base():
    host = "graph.instagram.com" if is_ig_login_token() else "graph.facebook.com"
    return f"https://{host}/v23.0"


def api(method, path, **params):
    params["access_token"] = token()
    r = requests.request(method, f"{api_base()}/{path}", params=params, timeout=60)
    data = r.json()
    if "error" in data:
        raise RuntimeError(f"Instagram error: {data['error'].get('message')}")
    return data


def refresh_token_if_due():
    """Swap the token for a fresh 60-day one about once a week."""
    if not is_ig_login_token():
        return                                   # system-user tokens never expire
    env = load_env()
    last = env.get("IG_TOKEN_REFRESHED", "")
    if last and (dt.date.today() - dt.date.fromisoformat(last)).days < 7:
        return
    r = requests.get("https://graph.instagram.com/refresh_access_token",
                     params={"grant_type": "ig_refresh_token", "access_token": token()},
                     timeout=60).json()
    if "access_token" in r:
        save_env_value("IG_ACCESS_TOKEN", r["access_token"])
        save_env_value("IG_TOKEN_REFRESHED", str(dt.date.today()))
        print("Token refreshed (good for another 60 days).")
    else:
        # A brand-new token can't be refreshed for 24h; that's fine, try next time.
        print("Token refresh skipped:", r.get("error", {}).get("message", r))


def whoami():
    """Returns {'user_id': ..., 'username': ...} for the account we post to."""
    if is_ig_login_token():
        return api("GET", "me", fields="user_id,username")
    if not b.IG_USER_ID:
        sys.exit("Set IG_USER_ID in brand.py (your Instagram account's ID number).")
    info = api("GET", b.IG_USER_ID, fields="id,username")
    return {"user_id": info["id"], "username": info.get("username", "?")}


# ---- GitHub upload (gives the image a public link) -------------------------
def git(*args):
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}   # never hang waiting for input
    out = subprocess.run([GIT, *args], cwd=HERE, capture_output=True, text=True, env=env)
    if out.returncode != 0:
        raise RuntimeError(f"git {args[0]} failed: {out.stderr.strip()}")
    return out.stdout.strip()


def upload_to_github(files):
    """Commit + push the files, return the public link for the first one."""
    rel = [str(Path(f).resolve().relative_to(HERE)).replace("\\", "/") for f in files]
    git("add", "--", *rel)
    if git("diff", "--cached", "--name-only"):
        git("commit", "-q", "-m", f"Post {Path(rel[0]).name}")
    git("push", "-q", "origin", "main")
    remote = git("remote", "get-url", "origin")                # https://github.com/user/repo.git
    user_repo = remote.split("github.com/")[1].removesuffix(".git")
    return f"https://raw.githubusercontent.com/{user_repo}/main/{rel[0]}"


def wait_until_public(url, tries=24):
    """GitHub can take a few seconds before a new file is reachable."""
    for _ in range(tries):
        if requests.head(url, timeout=30).status_code == 200:
            return
        time.sleep(5)
    raise RuntimeError(f"Image never became public: {url}")


# ---- Publish ---------------------------------------------------------------
def publish(image_path, dry_run=False):
    image = Path(image_path).resolve()
    caption_file = image.with_suffix(".txt")
    caption = caption_file.read_text(encoding="utf-8") if caption_file.exists() else ""

    posted = POSTED_LOG.read_text(encoding="utf-8").splitlines() if POSTED_LOG.exists() else []
    if short(image) in [short(p) for p in posted]:
        print(f"Already posted, skipping: {image.name}")
        return

    refresh_token_if_due()
    user_id = whoami()["user_id"]

    files = [image] + ([caption_file] if caption_file.exists() else [])
    url = upload_to_github(files)
    wait_until_public(url)
    print("Public image link:", url)

    # Step 1: Instagram downloads the image and builds a "container"
    container = api("POST", f"{user_id}/media", image_url=url, caption=caption)["id"]
    for _ in range(30):                                     # wait until it's processed
        status = api("GET", container, fields="status_code")["status_code"]
        if status == "FINISHED":
            break
        if status == "ERROR":
            raise RuntimeError("Instagram couldn't process the image.")
        time.sleep(5)

    if dry_run:
        print("Dry run: everything worked, NOT publishing.")
        return

    # Step 2: publish it
    media_id = api("POST", f"{user_id}/media_publish", creation_id=container)["id"]
    POSTED_LOG.parent.mkdir(exist_ok=True)
    with POSTED_LOG.open("a", encoding="utf-8") as f:
        f.write(short(image) + "\n")
    print(f"Posted {image.name} to Instagram (media id {media_id})")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--check" in sys.argv:
        me = whoami()
        print(f"Token works. Connected to @{me['username']} (id {me['user_id']})")
    elif args:
        publish(args[0], dry_run="--dry-run" in sys.argv)
    else:
        print(__doc__)
