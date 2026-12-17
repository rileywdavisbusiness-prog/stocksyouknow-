"""
logo.py - makes the profile picture (logo.png, 1080x1080).

Profile pictures are shown as small circles, so everything important
sits in the middle. Initials come from PAGE_NAME in brand.py, so if you
rename the page, just run this again.

Run:  python logo.py
"""

import matplotlib.pyplot as plt
from matplotlib.patches import Circle

import brand as b

plt.rcParams["text.parse_math"] = False

initials = "".join(word[0] for word in b.PAGE_NAME.split()).upper()  # "Stocks You Know" -> "SYK"

fig = plt.figure(figsize=(10.8, 10.8), dpi=100, facecolor=b.BG)
ax = fig.add_axes([0, 0, 1, 1], facecolor=b.BG)
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.axis("off")

# Thin ring just inside the circle crop, so it looks finished on any app
ax.add_patch(Circle((0.5, 0.5), 0.46, fill=False, ec="#2a2e36", lw=10))

# Rising chart line under the letters (the "stocks" part of the logo)
xs = [0.22, 0.36, 0.46, 0.58, 0.78]
ys = [0.28, 0.35, 0.30, 0.38, 0.47]
ax.plot(xs, ys, color=b.GREEN, lw=26, solid_capstyle="round", solid_joinstyle="round")
ax.add_patch(Circle((xs[-1], ys[-1]), 0.045, color=b.GREEN))

# Initials
ax.text(0.5, 0.66, initials, ha="center", va="center", color=b.FG,
        fontsize=185, fontweight="bold")

fig.savefig("logo.png", facecolor=b.BG)
print("Saved logo.png")
