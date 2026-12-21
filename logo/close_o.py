"""The O of POPFUL: the source picture has a white ring over a U shape (carried over from the Japanese logo's small circle).
Takes the ring out and closes the letter, in the colours of the letters around it: patch/logo_en.npy in, patch/logo_en.npy out
(or the path given).  Run after convert.py; a second run changes nothing.

    python3 logo/close_o.py [out.npy]
"""
import sys, os
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
DARK, LIGHT, EDGE, RIM, SOFT, GOLD, GOLD2 = 97, 98, 100, 101, 99, 104, 107
# outer edge of the letter, row: (first, last column)
OUT = {22: (53, 57), 23: (50, 60), 24: (49, 62), 25: (48, 63), 26: (47, 64), 27: (46, 65), 28: (46, 65), 29: (46, 65),
       30: (46, 65), 31: (46, 65), 32: (46, 65), 33: (46, 65), 34: (45, 66), 35: (45, 66), 36: (45, 66), 37: (44, 66),
       38: (44, 66), 39: (44, 66), 40: (44, 66), 41: (44, 66), 42: (44, 66), 43: (44, 66)}
# the hole in the middle, and the gold inside it
HOLE = {30: (53, 56), 31: (52, 57), 32: (51, 58), 33: (50, 59), 34: (50, 59), 35: (50, 59), 36: (50, 59), 37: (50, 59), 38: (50, 59),
        39: (50, 59), 40: (51, 58), 41: (52, 57), 42: (53, 56)}
GOLDEN = {34: (54, 55), 35: (53, 56), 36: (53, 56), 37: (53, 56), 38: (54, 55)}
# the gold spur between the O and the second P, shortened to leave room for the O's round shoulder
SPUR = ((21, 52, DARK), (21, 56, DARK), (21, 57, DARK), (21, 58, GOLD2), (22, 58, DARK), (22, 59, DARK), (22, 60, DARK), (22, 61, GOLD2),
        (22, 62, DARK), (23, 61, DARK), (23, 62, DARK), (23, 63, DARK), (24, 63, DARK), (24, 64, DARK), (25, 64, DARK), (25, 65, DARK),
        (26, 65, DARK), (26, 66, DARK), (27, 66, DARK))
# the right side drawn by hand (shape: Netrunner12): row: (first column, colours); the left edge of the second P moves over with it
RIGHT = {24: (60, (99,)),
         25: (61, (99,)),
         26: (62, (99,)),
         27: (63, (99,)),
         28: (63, (99,)),
         29: (63, (99, 100, 101, 97, 97, 106, 100)),
         30: (63, (99, 100, 101, 97, 97, 97, 101, 99)),
         31: (64, (99, 100, 101, 97, 97, 101, 99)),
         32: (64, (98, 99, 100, 106, 97, 106, 100)),
         33: (64, (98, 99, 100, 101, 97, 97, 100)),
         34: (65, (99, 100, 101, 97, 97, 100)),
         35: (65, (99, 100, 101, 97, 97)),
         36: (65, (99, 100, 101)),
         42: (67, (106,))}
a = np.load('patch/logo_en.npy'); b = a.copy(); H, W = a.shape
m = np.zeros((H, W), bool)
for y, (p, q) in OUT.items(): m[y, p:q + 1] = True
for y, (p, q) in HOLE.items(): m[y, p:q + 1] = False
KEEP = 37                                       # from this row down the outer sides of the letter are already right
for y, (p, q) in OUT.items():
    for x in range(p - 1, q + 2):               # everything of the old ring and U in the way becomes outline first
        if y < KEEP and not (x < p and a[y, x] in (LIGHT, EDGE, RIM, SOFT, 106)): b[y, x] = DARK
        if y >= KEEP and 48 <= x <= 62: b[y, x] = DARK
    for x in range(p, q + 1):
        if not m[y, x] or (y >= KEEP and not 47 <= x <= 62): continue
        lf, rt, up, dn = m[y, x - 1], m[y, x + 1], m[y - 1, x], m[y + 1, x] or y == 43
        rt2 = m[y, x + 2] or y >= KEEP
        if y >= KEEP: lf = lf or x < 49; rt = rt or x > 60
        b[y, x] = (RIM if not rt else EDGE if not rt2 or not dn else EDGE if not lf else SOFT if not up else LIGHT)
for y, x, v in ((37, 44, 106), (37, 45, RIM), (37, 46, EDGE), (38, 45, EDGE), (38, 46, EDGE), (39, 46, EDGE)): b[y, x] = v      # tip of the old U
for y, (p, q) in GOLDEN.items(): b[y, p:q + 1] = GOLD
for y, x in ((34, 53), (38, 56)): b[y, x] = GOLD2
for y, x, v in SPUR: b[y, x] = v
for y, (x, v) in RIGHT.items(): b[y, x:x + len(v)] = v
# v2.0.1 touch-ups (user, 2026-12-21), row: [(column, colour), ...]: the top right of the O curves out to full width instead of
# running straight down first (rows 29-31, with the second P's edge one over in row 29); the lower left side and the hole's left
# side get one thin, light edge line like the rest of the letter; the gold point between P and F is lightened to one even tan.
POLISH = {
          23: [(86, 102)],
          24: [(87, 107), (89, 102)],
          25: [(89, 102)],
          26: [(88, 102), (89, 102)],
          27: [(89, 102)],
          28: [(89, 102)],
          29: [(63, 98), (64, 99), (65, 100), (66, 101), (68, 97), (69, 101), (70, 99)],
          30: [(51, 98), (52, 100), (63, 98), (64, 99), (65, 100), (66, 101)],
          31: [(50, 98), (51, 100), (64, 98), (65, 99), (66, 100), (67, 101)],
          32: [(49, 98), (50, 100)],
          33: [(48, 98), (49, 100)],
          34: [(48, 98), (49, 100)],
          35: [(48, 98), (49, 100)],
          36: [(48, 98), (49, 100)],
          37: [(44, 100), (45, 98), (46, 98), (49, 100)],
          38: [(44, 100), (45, 98), (46, 98), (49, 100)],
          39: [(45, 98), (46, 98), (49, 100)],
          40: [(43, 100), (44, 98), (45, 98), (46, 98), (50, 100)],
          41: [(42, 100), (43, 98), (44, 98), (45, 98), (51, 100)],
          42: [(42, 100), (43, 98), (44, 98), (45, 98), (52, 100)],
          43: [(43, 98), (44, 98), (45, 98)],
          44: [(42, 100), (43, 98), (44, 98), (45, 98)],
          45: [(44, 98)],
          46: [(44, 98)],
          47: [(44, 100), (45, 98)],
          48: [(44, 100), (45, 98)],
}
for y, cells in POLISH.items():
    for x, v in cells: b[y, x] = v
if (a[23:36, 44:62] == 103).any(): np.save(sys.argv[1] if len(sys.argv) > 1 else 'patch/logo_en.npy', b)      # 103 = the white of the ring
