#!/usr/bin/env python3
"""Stacks several toys' contact sheets into one picture:  sheets.py OUT.png IDS..."""
import sys, glob
from PIL import Image
D = "/home/user/apperaxxing/fidgets/toys/"; ims = [Image.open(glob.glob(D + "%02d_*/out/sheet.png" % int(i))[0]).convert("RGB").resize((1296, 432)) for i in sys.argv[2:]]
o = Image.new("RGB", (1296, 432 * len(ims)))
for k, x in enumerate(ims): o.paste(x, (0, 432 * k))
o.save(sys.argv[1])
