import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_plate as mp
import numpy as np
from PIL import Image, ImageDraw

meta = json.load(open(mp.META))
keys = [(k["x"], k["y"], k["w"], None) for k in meta["keys"]]
pocket = (10 * mp.U + (mp.BOARD_W - 10 * mp.U - mp.POCKET_W) / 2, 76.0)
xs, ys, zs, solid = mp.build(keys, (mp.BOARD_W, mp.BOARD_H), pocket, 14.05, split=True)
cx, cy = (xs[1:] + xs[:-1]) / 2, (ys[1:] + ys[:-1]) / 2
left = cx[None, :] < mp.seam_x_at(cy)[:, None]
s = 4
img = Image.new("RGB", (int(xs[-1] * s) + 20, int(ys[-1] * s) + 20), "white")
d = ImageDraw.Draw(img)
top = solid[-1]
for j in range(len(cy)):
    for i in range(len(cx)):
        if top[j, i]:
            col = (60, 110, 200) if left[j, i] else (220, 120, 60)
            d.rectangle([10 + xs[i] * s, 10 + ys[j] * s, 10 + xs[i + 1] * s, 10 + ys[j + 1] * s], fill=col)
img.save(os.path.join(mp.OUT, "plate_split_preview.png"))
print("ok")
